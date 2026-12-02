"""Bangun timeline Remotion dari transkripsi + naskah.
Subtitle memakai teks NASKAH (ejaan & nama benar) yang diselaraskan ke timestamp Whisper.
Pakai: python build_timeline.py parts.json out_timeline.json"""
import sys, json, re, random, difflib, os
from PIL import Image
P = json.load(open(sys.argv[1])); base = os.path.dirname(os.path.abspath(sys.argv[1]))
rel = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
W = json.load(open(rel(P["words"])))
dur = P["duration"]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
# --- 1. penyelarasan naskah <-> whisper
script = []
for f in P["script"]:
    for para in open(rel(f)).read().split("\n\n"):
        toks = para.split()
        for k, t in enumerate(toks):
            t = P.get("replace", {}).get(t, t)  # samakan dengan audio bila narasi berbeda dari naskah
            script.append({"w": t, "pe": k == len(toks) - 1})
a = [norm(x["w"]) for x in script]; b = [norm(x["w"]) for x in W]
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
for blk in sm.get_matching_blocks():
    for k in range(blk.size):
        script[blk.a + k]["s"] = W[blk.b + k]["s"]; script[blk.a + k]["e"] = W[blk.b + k]["e"]
matched = sum(1 for x in script if "s" in x); print(f"selaras: {matched}/{len(script)} kata")
# interpolasi kata yang tidak cocok (mis. angka '7' vs 'tujuh')
idx = [i for i, x in enumerate(script) if "s" in x]
for i, x in enumerate(script):
    if "s" in x: continue
    lo = max([j for j in idx if j < i], default=None); hi = min([j for j in idx if j > i], default=None)
    t0 = script[lo]["e"] if lo is not None else 0.0; t1 = script[hi]["s"] if hi is not None else dur
    n0 = lo if lo is not None else -1; n1 = hi if hi is not None else len(script)
    f0 = (i - n0) / (n1 - n0); f1 = (i + 1 - n0) / (n1 - n0)
    x["s"] = t0 + (t1 - t0) * f0; x["e"] = t0 + (t1 - t0) * f1
# --- 2. baris subtitle (satu baris, maks N karakter, utamakan putus di tanda baca)
MAXC = P.get("maxChars", 44)
# potong per kalimat/jeda, lalu bagi rata (utamakan putus di koma) agar tak ada kata yatim
chunks, cur = [], []
for i, x in enumerate(script):
    cur.append(x)
    gap = script[i + 1]["s"] - x["e"] if i + 1 < len(script) else 9
    if re.search(r"[.?!]\"?$", x["w"]) or x["pe"] or gap > 0.7:
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
txt = lambda ws: " ".join(y["w"] for y in ws)
def split(ws):
    n = len(txt(ws))
    if n <= MAXC or len(ws) < 2: return [ws]
    k = -(-n // MAXC); tgt = n / k
    best = None
    for j in range(1, len(ws)):
        a, b = len(txt(ws[:j])), len(txt(ws[j:]))
        if a > MAXC * (k - 1) + 4 and k > 2: continue
        cost = abs(a - tgt) - (7 if re.search(r"[,;:]$", ws[j - 1]["w"]) else 0)
        if a > MAXC: cost += 100
        if best is None or cost < best[0]: best = (cost, j)
    j = best[1]
    return [ws[:j]] + split(ws[j:])
lines = [ln for c in chunks for ln in split(c)]
L = []
for j, ln in enumerate(lines):
    st = ln[0]["s"]; nxt = lines[j + 1][0]["s"] if j + 1 < len(lines) else dur
    en = min(nxt, ln[-1]["e"] + 0.5)
    L.append({"start": round(st, 3), "end": round(en, 3),
              "words": [{"w": y["w"], "s": round(y["s"], 3), "e": round(y["e"], 3)} for y in ln]})
# --- 3. cari waktu frasa dalam naskah
flat = [norm(x["w"]) for x in script]
def at(ph):
    if isinstance(ph, (int, float)): return float(ph)
    q = [norm(t) for t in ph.split()]
    for i in range(len(flat) - len(q) + 1):
        if flat[i:i + len(q)] == q: return script[i]["s"]
    raise SystemExit(f"frasa tidak ditemukan: {ph}")
# --- 4. kartu bab
chapters = []
for c in P["chapters"]:
    t = at(c["at"]); chapters.append({"start": round(t - 0.3, 3), "end": round(t + c.get("dur", 4.5), 3), "num": c["num"], "title": c["title"]})
# --- 5. adegan: jangkar tematik + isi dari pool
rnd = random.Random(P.get("seed", 7))
imgdir = rel(P["imgdir"])
def info(i):
    im = Image.open(f"{imgdir}/{i}.jpg"); return im.width / im.height
anchors = sorted([(at(s["at"]), str(s["img"]), s.get("c")) for s in P["scenes"]], key=lambda x: x[0])
used = {a[1] for a in anchors}
pool = [str(i) for i in P["pool"] if str(i) not in used]; rnd.shuffle(pool)
target = P.get("sceneLen", 6.5)
pts = [(0.0, None, None)] + anchors + [(dur, "END", None)]
scenes = []
for (t0, img, c), (t1, _, _) in zip(pts, pts[1:]):
    span = t1 - t0
    if span <= 0.5: continue
    n_fill = max(0, round(span / target) - (1 if img else 0))
    seq = ([(img, c)] if img else []) + [(pool.pop() if pool else rnd.choice(P["pool"]), None) for _ in range(n_fill)]
    if not seq: seq = [(pool.pop(), None)]
    step = span / len(seq)
    for k, (im, cc) in enumerate(seq):
        scenes.append({"start": t0 + k * step, "end": t0 + (k + 1) * step, "img": str(im), "c": cc})
out = []
for k, s in enumerate(scenes):
    ar = info(s["img"]); fit = "contain" if (s["c"] or ar < 1.15) else "cover"
    zin = rnd.random() < 0.6
    s0, s1 = (1.04, 1.16) if zin else (1.16, 1.04)
    if fit == "contain": s0, s1 = (1.0, 1.06) if zin else (1.06, 1.0)
    dx = rnd.uniform(-2.2, 2.2) if fit == "cover" else 0; dy = rnd.uniform(-1.5, 1.5) if fit == "cover" else 0
    out.append({"start": round(s["start"], 3), "end": round(s["end"], 3), "img": f"img/{s['img']}.jpg", "fit": fit,
                "s0": s0, "s1": s1, "x0": round(-dx / 2, 2), "x1": round(dx / 2, 2), "y0": round(-dy / 2, 2), "y1": round(dy / 2, 2)})
fps = 30
T = {"fps": fps, "durationInFrames": int(round(dur * fps)), "voice": P["voiceFile"], "music": P.get("musicFile", ""),
     "musicVolume": P.get("musicVolume", 0.1), "xfade": 0.8, "scenes": out, "lines": L, "chapters": chapters}
json.dump(T, open(sys.argv[2], "w"), ensure_ascii=False)
print(f"adegan: {len(out)}, baris subtitle: {len(L)}, bab: {len(chapters)}, gambar unik: {len({s['img'] for s in out})}")
for c in chapters: m, s = divmod(int(c['start'] + 0.3), 60); print(f"  {m:02d}:{s:02d} {c['num']} {c['title']}")
