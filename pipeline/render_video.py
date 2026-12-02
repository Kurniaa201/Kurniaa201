"""Render video dari timeline.json tanpa browser (lebih cepat dari Remotion di container kecil).
- Ken Burns + crossfade: OpenCV (warpAffine sub-piksel, halus)
- Subtitle satu baris dengan kata aktif emas + kartu bab: ASS (libass) di ffmpeg
- Audio: voice + musik, dinormalisasi ke -17 LUFS

Pakai: python render_video.py timeline.json public_dir out.mp4 [--crf 20] [--from detik --to detik]
"""
import sys, json, os, subprocess, argparse, math
import numpy as np, cv2

ap = argparse.ArgumentParser()
ap.add_argument("timeline"); ap.add_argument("public"); ap.add_argument("out")
ap.add_argument("--crf", type=int, default=20); ap.add_argument("--preset", default="medium")
ap.add_argument("--from", dest="t0", type=float, default=0); ap.add_argument("--to", dest="t1", type=float, default=None)
ap.add_argument("--fonts", default=None)
ap.add_argument("--subsize", type=int, default=76, help="ukuran huruf subtitle (video 7-8 awal: 64)")
a = ap.parse_args()
T = json.load(open(a.timeline)); PUB = a.public
FPS = T["fps"]; W, H = 1920, 1080; XF = T["xfade"]
DUR = T["durationInFrames"] / FPS
t_end = a.t1 if a.t1 else DUR
fontsdir = a.fonts or os.path.join(PUB, "fonts", "ttf")
work = os.path.splitext(a.out)[0] + "_tmp"; os.makedirs(work, exist_ok=True)

# ---------- 1. ASS: subtitle + kartu bab ----------
def ts(t):
    t = max(0, t - a.t0); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"
GOLD = "&H006AC4E9&"; WHITE = "&H00FFFFFF&"
ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       f"Style: Sub,Cormorant Garamond,{a.subsize},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,3.4,2.4,2,40,40,80,1",
       "Style: Num,Cinzel,112,&H006AC4E9,&H006AC4E9,&H00000000,&H80000000,-1,0,0,0,100,100,8,0,1,0,3,5,0,0,0,1",
       "Style: Title,Cormorant Garamond,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,0,3,5,0,0,0,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
esc = lambda s: s.replace("{", "(").replace("}", ")")
for ln in T["lines"]:
    ws = ln["words"]
    if ln["end"] < a.t0 or ln["start"] > t_end: continue
    for i, w in enumerate(ws):
        s = ln["start"] if i == 0 else w["s"]
        e = ws[i + 1]["s"] if i + 1 < len(ws) else ln["end"]
        if e - s < 0.01: continue
        txt = " ".join((("{\\c" + GOLD + "}" + esc(x["w"]) + "{\\c" + WHITE + "}") if j == i else esc(x["w"])) for j, x in enumerate(ws))
        ass.append(f"Dialogue: 1,{ts(s)},{ts(e)},Sub,,0,0,0,,{txt}")
for c in T["chapters"]:
    if c["end"] < a.t0 or c["start"] > t_end: continue
    big = len(c["num"]) <= 4
    ny = 400 if big else 420
    num = c["num"] if big else "{\\fs60\\fsp10}" + c["num"]
    ass.append(f"Dialogue: 2,{ts(c['start'])},{ts(c['end'])},Num,,0,0,0,,{{\\fad(800,800)\\pos(960,{ny})}}{num}")
    # garis emas yang memanjang dari tengah (clip beranimasi)
    ass.append(f"Dialogue: 2,{ts(c['start'])},{ts(c['end'])},Num,,0,0,0,,{{\\fad(800,800)\\an7\\pos(780,486)\\bord0\\shad0\\1c{GOLD}\\clip(959,470,961,500)\\t(200,1400,0.5,\\clip(780,470,1140,500))\\p1}}m 0 0 l 360 0 360 4 0 4{{\\p0}}")
    ass.append(f"Dialogue: 2,{ts(c['start'])},{ts(c['end'])},Title,,0,0,0,,{{\\fad(800,800)\\pos(960,568)}}{esc(c['title'])}")
assf = os.path.join(work, "subs.ass"); open(assf, "w", encoding="utf-8").write("\n".join(ass) + "\n")

# ---------- 2. audio ----------
audio = os.path.join(work, "audio.wav")
vol = T.get("musicVolume", 0.1)
ins = ["-i", os.path.join(PUB, T["voice"])]
flt = "[0:a]aformat=sample_rates=48000:channel_layouts=stereo[v]"
if T.get("music"):
    ins += ["-i", os.path.join(PUB, T["music"])]
    flt += f";[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={vol}[m];[v][m]amix=inputs=2:duration=first:normalize=0[x]"
else:
    flt += ";[v]anull[x]"
flt += f";[x]atrim={a.t0}:{t_end},asetpts=PTS-STARTPTS,loudnorm=I=-17:TP=-1.5:LRA=11[o]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", flt, "-map", "[o]", "-ar", "48000", audio], check=True)

# ---------- 3. gambar ----------
cache = {}
def load(p, kind):
    k = (p, kind)
    if k not in cache:
        if len(cache) > 12: cache.pop(next(iter(cache)))
        im = cv2.imread(os.path.join(PUB, p), cv2.IMREAD_COLOR)
        if kind == "blur":
            im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
        cache[k] = im.astype(np.float32)
    return cache[k]

def ease(p): return 0.5 - 0.5 * math.cos(math.pi * p)

def render_scene(sc, t):
    p = min(1, max(0, (t - sc["start"]) / max(0.1, sc["end"] - sc["start"] + XF)))
    e = ease(p)
    s = sc["s0"] + (sc["s1"] - sc["s0"]) * e
    x = sc["x0"] + (sc["x1"] - sc["x0"]) * e
    y = sc["y0"] + (sc["y1"] - sc["y0"]) * e
    img = load(sc["img"], "img"); ih, iw = img.shape[:2]
    if sc["fit"] == "cover":
        base = max(W / iw, H / ih)
    else:
        base = min(W / iw, H / ih)
    k = base * s
    # CSS: scale(s) translate(x%,y%) dari tengah -> pergeseran x% dari lebar kotak, lalu diskalakan
    tx = W / 2 + s * (x / 100 * W) - k * iw / 2
    ty = H / 2 + s * (y / 100 * H) - k * ih / 2
    M = np.float32([[k, 0, tx], [0, k, ty]])
    if sc["fit"] == "cover":
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    bg = load(sc["img"].replace("img/", "img/blur/"), "blur").copy()
    fg = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    mask = cv2.warpAffine(np.ones((ih, iw), np.float32), M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)[..., None]
    return bg * (1 - mask) + fg * mask

# vignette ringan + gradasi bawah (sama dengan versi Remotion), transisi halus tanpa cincin
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
sm = lambda e0, e1, v: (lambda q: q * q * (3 - 2 * q))(np.clip((v - e0) / (e1 - e0), 0, 1))
vig = 1 - 0.32 * sm(0.6, 1.45, r)
grad = 1 - 0.45 * sm(0.72 * H, H, yy)
SHADE = (vig * grad)[..., None].astype(np.float32)
CARD = (1 - 0.62 * np.exp(-(r ** 2) / (2 * 0.55 ** 2)))[..., None].astype(np.float32)

def card_k(t):
    for c in T["chapters"]:
        if c["start"] <= t < c["end"]:
            return float(np.interp(t, [c["start"], c["start"] + 0.8, c["end"] - 0.8, c["end"]], [0, 1, 1, 0]))
    return 0.0

scenes = T["scenes"]
def frame_at(t):
    # lapisan berurutan: adegan berikutnya muncul di atas adegan sebelumnya (tanpa kedip gelap)
    vis = [sc for sc in scenes if sc["start"] - XF <= t <= sc["end"] + XF]
    ops = []
    for sc in vis:
        op = float(np.interp(t, [sc["start"] - XF, sc["start"], sc["end"], sc["end"] + XF], [0, 1, 1, 0]))
        if sc["start"] <= 0.01: op = 1.0 if t <= sc["end"] else op
        ops.append(op)
    full = [i for i, o in enumerate(ops) if o >= 0.999]
    if full: vis = vis[full[-1]:]
    out = np.full((H, W, 3), 17, np.float32)
    for sc in vis:
        op = float(np.interp(t, [sc["start"] - XF, sc["start"], sc["end"], sc["end"] + XF], [0, 1, 1, 0]))
        if sc["start"] <= 0.01: op = 1.0 if t <= sc["end"] else op
        if op <= 0: continue
        if op >= 0.999: out = render_scene(sc, t)
        else: out = out * (1 - op) + render_scene(sc, t) * op
    out = out * SHADE
    k = card_k(t)
    if k > 0: out = out * (1 - k + k * CARD)
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------- 4. encode ----------
n0 = int(round(a.t0 * FPS)); n1 = int(round(t_end * FPS))
vf = f"ass='{assf}':fontsdir='{fontsdir}',format=yuv420p"
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-i", audio, "-vf", vf, "-c:v", "libx264", "-preset", a.preset, "-crf", str(a.crf), "-tune", "film",
       "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", a.out]
pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
import time; t_start = time.time()
for n in range(n0, n1):
    pr.stdin.write(frame_at(n / FPS).tobytes())
    if (n - n0) % 900 == 0:
        el = time.time() - t_start; done = n - n0 + 1
        print(f"{done}/{n1 - n0} frame, {done / max(el, 1e-3):.1f} fps, sisa ~{(n1 - n) / max(done / max(el, 1e-3), 1e-3) / 60:.0f} mnt", flush=True)
pr.stdin.close(); pr.wait()
print("selesai", a.out)
