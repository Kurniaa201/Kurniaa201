"""Thumbnail gaya "patung dramatis" (seperti video populer channel):
latar hitam, teks tebal Montserrat emas/putih bertumpuk di kiri, garis oranye, "STOIKISME";
patung marmer The Met di kanan dengan warna biru dingin + cahaya tepi oranye.

Pakai: python thumb_statue.py cutout.png out.jpg spec.json
  cutout.png : patung tanpa latar (rembg), RGBA
  spec.json  : {"mode": "full" (satu lukisan penuh, sisi kiri dibayangi; "at", "dark", "shade") atau "painting" (lukisan dari video, input = jpg) atau default patung (input = png tanpa latar),
                "focus": [fx, fy], "zoom": 1.0, "lfade": 0.32  (khusus mode lukisan),
                "lines": [["TEKS","g"|"w"], ...], "scale": 1.0, "cx": 0.70, "top": 0.04, "flip": false,
                "rim": "right"|"left", "maxsize": 120}
"""
import sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = __file__.rsplit("/", 2)[0] + "/video/public/fonts/ttf/"
SS = 2                      # supersampling
W, H = 1280 * SS, 720 * SS
GOLD = (246, 196, 69); WHITE = (245, 245, 245); RED = (226, 82, 43)

cut_p, out_p, spec_p = sys.argv[1:4]
S = json.load(open(spec_p))

# ---------- latar ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
bg = np.zeros((H, W, 3), np.float32) + np.array([8, 9, 12], np.float32)
cx = S.get("cx", 0.70) * W
glow = np.exp(-(((xx - cx) / (0.30 * W)) ** 2 + ((yy - 0.42 * H) / (0.55 * H)) ** 2))
bg += glow[..., None] * np.array([14, 24, 40], np.float32)          # kabut biru tua di belakang patung

sm = lambda e0, e1, v: (lambda q: q * q * (3 - 2 * q))(np.clip((v - e0) / (e1 - e0), 0, 1))
if S.get("mode") == "full":
    # ---------- satu lukisan utuh; bayangan gelap transparan di sisi kiri (tanpa blur/cermin) ----------
    im = Image.open(cut_p).convert("RGB")
    ar = im.width / im.height
    if ar >= W / H * 0.92:                       # cukup lebar: isi seluruh bingkai
        z = max(W / im.width, H / im.height) * S.get("zoom", 1.0)
    else:                                        # potret: tampilkan utuh setinggi bingkai, rata kanan
        z = H / im.height * S.get("zoom", 1.3)
    iw, ih = int(im.width * z), int(im.height * z)
    im = im.resize((iw, ih), Image.LANCZOS)
    fx, fy = S.get("focus", [0.5, 0.4])
    out = np.zeros((H, W, 3), np.float32) + np.array(S.get("bgcol", [16, 16, 19]), np.float32)
    if iw >= W:
        cx0 = int(np.clip(fx * iw - W / 2, 0, iw - W)); cy0 = int(np.clip(fy * ih - H / 2, 0, ih - H))
        out[:] = np.asarray(im.crop((cx0, cy0, cx0 + W, cy0 + H))).astype(np.float32)
    else:
        cy0 = int(np.clip(fy * ih - H / 2, 0, ih - H))
        pc = np.asarray(im.crop((0, cy0, iw, cy0 + H))).astype(np.float32)
        x0 = W - iw - int(S.get("rmargin", 0) * W)
        # sisi kiri yang kosong diisi warna gelap dari tepi lukisan itu sendiri (bukan blur/cermin)
        edge = pc[:, :max(4, iw // 40)].mean(axis=(0, 1))
        out[:, :x0] = edge * S.get("edgek", 0.45)
        out[:, x0:x0 + iw] = pc
    out = np.clip((out - 128) * S.get("contrast", 1.05) + 128 + S.get("bright", 0), 0, 255)
    gx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    dark = S.get("dark", 0.80) * (1 - sm(S.get("d0", 0.22), S.get("d1", 0.62), gx))   # bayangan kiri, tidak pekat
    out = out * (1 - dark[..., None]) + np.array([6, 7, 9], np.float32) * dark[..., None]
elif S.get("mode") == "full":
    # ---------- satu lukisan memenuhi seluruh bingkai; sisi kiri diberi bayangan gelap (bukan blur/cermin) ----------
    im = Image.open(cut_p).convert("RGB")
    fx, fy = S.get("focus", [0.5, 0.35])           # titik wajah/subjek pada lukisan (0..1)
    tx_, ty_ = S.get("at", [0.68, 0.42])            # posisi subjek yang diinginkan di thumbnail
    z = max(W / im.width, H / im.height)
    z = max(z, tx_ * W / max(fx * im.width, 1), (1 - tx_) * W / max((1 - fx) * im.width, 1)) * S.get("zoom", 1.0)
    iw, ih = int(im.width * z), int(im.height * z)
    im = im.resize((iw, ih), Image.LANCZOS)
    cx0 = int(np.clip(fx * iw - tx_ * W, 0, iw - W)); cy0 = int(np.clip(fy * ih - ty_ * H, 0, ih - H))
    pc = np.asarray(im.crop((cx0, cy0, cx0 + W, cy0 + H))).astype(np.float32)
    pc = np.clip((pc - 128) * S.get("contrast", 1.06) + 128 + S.get("bright", 3), 0, 255)
    g0, g1 = S.get("shade", [0.12, 0.62])          # rentang gradasi bayangan dari kiri
    dmin = S.get("dark", 0.30)                       # kecerahan tersisa di sisi paling gelap
    m = dmin + (1 - dmin) * sm(g0, g1, np.linspace(0, 1, W, dtype=np.float32))[None, :]
    m = m * (1 - 0.30 * sm(0.80, 1.0, np.linspace(0, 1, H, dtype=np.float32))[:, None])
    out = pc * m[..., None]
elif S.get("mode") == "wide":
    # ---------- lukisan lebar: wajah di kanan, lukisan berlanjut di belakang teks dengan bayangan gelap ----------
    # bukan blur, bukan cermin: bagian kiri lukisan yang asli, hanya digelapkan bertahap.
    im = Image.open(cut_p).convert("RGB")
    pw = S.get("pw", 0.86) * W                       # lebar lukisan di bingkai
    z = pw / im.width
    iw, ih = int(im.width * z), int(im.height * z)
    im = im.resize((iw, ih), Image.LANCZOS)
    fx, fy = S.get("focus", [0.5, 0.33])
    ox = int(S.get("fxpos", 0.63) * W - fx * iw)      # wajah di posisi x ini
    if ox + iw < W: ox = W - iw                      # lukisan selalu sampai ke tepi kanan
    oy = int(np.clip(fy * ih - 0.42 * H, 0, max(ih - H, 0)))
    canvas = np.zeros((H, W, 3), np.float32)
    x0 = max(ox, 0); x1 = min(ox + iw, W)
    crop = np.asarray(im.crop((x0 - ox, oy, x1 - ox, oy + H))).astype(np.float32)
    canvas[:, x0:x1] = crop[:, :x1 - x0]
    tone = np.array(S.get("tone", [12, 12, 15]), np.float32)
    if x0 > 0:                                        # sisa di kiri: tepi lukisan memudar perlahan ke warna gelap (tanpa garis)
        canvas[:, :x0] = tone
        fe = min(int(S.get("edgefade", 0.18) * W), x1 - x0)
        ramp = sm(0.0, 1.0, np.linspace(0, 1, fe, dtype=np.float32))[None, :, None]
        canvas[:, x0:x0 + fe] = tone * (1 - ramp) + canvas[:, x0:x0 + fe] * ramp
    canvas = np.clip((canvas - 128) * S.get("contrast", 1.06) + 128 + S.get("bright", 3), 0, 255)
    gx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    dark = S.get("shade", 0.74)                       # kegelapan maks di sisi teks (1 = hitam pekat)
    sh = dark * (1 - sm(S.get("s0", 0.30), S.get("s1", 0.58), gx))
    sh = sh + 0.30 * sm(0.78, 1.0, np.linspace(0, 1, H, dtype=np.float32))[:, None]   # sedikit gelap di bawah
    out = canvas * (1 - np.clip(sh, 0, 0.95)[..., None]) + tone * np.clip(sh, 0, 0.95)[..., None]
elif S.get("mode") == "painting":
    # ---------- lukisan dari video: wajah di kanan, bayangan hitam transparan di kiri ----------
    im = Image.open(cut_p).convert("RGB")
    rx0 = int(S.get("px", 0.25) * W); rw, rh = W - rx0, H
    z = max(rw / im.width, rh / im.height) * S.get("zoom", 1.0)
    iw, ih = int(im.width * z), int(im.height * z)
    im = im.resize((iw, ih), Image.LANCZOS)
    fx, fy = S.get("focus", [0.5, 0.35])
    cx0 = int(np.clip(fx * iw - rw / 2, 0, iw - rw)); cy0 = int(np.clip(fy * ih - rh / 2, 0, ih - rh))
    pc = np.asarray(im.crop((cx0, cy0, cx0 + rw, cy0 + rh))).astype(np.float32)
    pc = np.clip((pc - 128) * S.get("contrast", 1.08) + 128 + S.get("bright", 4), 0, 255)
    ay = 1 - 0.45 * sm(0.75, 1.0, np.linspace(0, 1, rh, dtype=np.float32))[:, None]
    pc = pc * ay[..., None]
    # sisi kiri (di balik bayangan): pakai bagian asli lukisan di sebelah kiri potongan bila ada;
    # bila tidak ada (lukisan potret), ulangi pita tipis latar di tepi kiri lukisan (bukan cermin wajah)
    canvas = np.zeros((H, W, 3), np.float32)
    canvas[:, rx0:] = pc
    if rx0 > 0:
        full = np.asarray(im).astype(np.float32)
        if cx0 >= rx0:
            left = full[cy0:cy0 + rh, cx0 - rx0:cx0]
            left = np.clip((left - 128) * S.get("contrast", 1.08) + 128 + S.get("bright", 4), 0, 255) * ay[..., None]
        else:
            sw = max(8, int(S.get("strip", 0.10) * rw))
            strip = pc[:, :sw]
            tile = np.concatenate([strip[:, ::-1], strip], axis=1)
            reps = rx0 // tile.shape[1] + 2
            left = np.tile(tile, (1, reps, 1))[:, -rx0:]
        canvas[:, :rx0] = left
    # bayangan hitam transparan di sisi teks: pekat di kiri, memudar ke kanan (tanpa blur)
    gx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    dm = S.get("dark", 0.78) * (1 - sm(S.get("d0", 0.30), S.get("d1", 0.62), gx))
    dm = np.repeat(dm, H, axis=0)[..., None]
    out = canvas * (1 - dm) + bg * dm
else:
    # ---------- patung ----------
    im = Image.open(cut_p).convert("RGBA")
    if S.get("flip"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
    bbox = im.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    im = im.crop(bbox)
    th = int(H * 1.08 * S.get("scale", 1.0))
    tw = int(im.width * th / im.height)
    im = im.resize((tw, th), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    rgb, al = a[..., :3], a[..., 3]

    L = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    L8 = (np.clip(L, 0, 1) * 255).astype(np.uint8)
    L = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8)).apply(L8).astype(np.float32) / 255
    L = np.clip((L - 0.10) / 0.82, 0, 1) ** 1.35

    def lerp(c0, c1, t): return np.array(c0, np.float32) * (1 - t[..., None]) + np.array(c1, np.float32) * t[..., None]
    sm = lambda e0, e1, v: (lambda q: q * q * (3 - 2 * q))(np.clip((v - e0) / (e1 - e0), 0, 1))
    col = lerp((5, 9, 16), (54, 76, 106), sm(0.0, 0.6, L))
    col = col * (1 - sm(0.6, 1.0, L)[..., None]) + lerp((54, 76, 106), (186, 206, 228), sm(0.6, 1.0, L)) * sm(0.6, 1.0, L)[..., None]

    # cahaya tepi oranye dari satu sisi
    k = int(0.06 * tw)
    side = S.get("rim", "right")
    sh = np.zeros_like(al)
    if side == "right": sh[:, :-k] = al[:, k:]
    else: sh[:, k:] = al[:, :-k]
    rim = np.clip(al - sh, 0, 1)
    rim = cv2.GaussianBlur(rim, (0, 0), k * 0.8) * 2.6
    rim = np.clip(rim, 0, 1) * (0.35 + 0.65 * L) * al
    # sedikit cahaya hangat di atas kepala
    top = np.zeros_like(al); top[k:, :] = al[:-k, :]
    rimt = cv2.GaussianBlur(np.clip(al - top, 0, 1), (0, 0), k) * 1.2 * (0.3 + 0.7 * L) * al
    gx = np.linspace(0, 1, tw, dtype=np.float32)[None, :]
    spill = sm(0.45, 1.0, gx if side == 'right' else 1 - gx) * (0.15 + 0.85 * L) * al * 0.45
    col = col * (1 - 0.5 * spill[..., None]) + spill[..., None] * np.array([235, 120, 40], np.float32)
    col = col + rim[..., None] * np.array([255, 128, 38], np.float32) * 1.35 + rimt[..., None] * np.array([255, 150, 70], np.float32) * 0.5

    # pudar ke hitam di bawah (menyembunyikan alas/penyangga) dan di sisi kiri
    fy = 1 - sm(0.70, 0.97, np.linspace(0, 1, th, dtype=np.float32))[:, None]
    fx = sm(0.0, S.get("lfade", 0.22), np.linspace(0, 1, tw, dtype=np.float32))[None, :] if side == "right" else 1
    alpha = al * fy * fx
    ox = int(cx - tw / 2); oy = int(S.get("top", 0.04) * H)

    out = bg.copy()
    x0, y0 = max(ox, 0), max(oy, 0); x1, y1 = min(ox + tw, W), min(oy + th, H)
    sub_a = alpha[y0 - oy:y1 - oy, x0 - ox:x1 - ox][..., None]
    sub_c = col[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - sub_a) + sub_c * sub_a
# vignette
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
out *= (1 - 0.35 * sm(0.7, 1.5, r))[..., None]
img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

# ---------- teks ----------
d = ImageDraw.Draw(img)
blockW = int(S.get("bw", 0.40) * W); tx = int(S.get("tx", 0.235) * W)
maxsize = int(S.get("maxsize", 120) * SS)
rows = []
for ln in S["lines"]:
    text, c = ln[0], ln[1]
    size = int(ln[2] * SS) if len(ln) > 2 else maxsize   # batas ukuran per baris (opsional)
    while True:
        f = ImageFont.truetype(FONTS + "Montserrat-900.ttf", size)
        b = d.textbbox((0, 0), text, font=f)
        if b[2] - b[0] <= blockW or size < 20: break
        size -= 2
    rows.append((text, GOLD if c == "g" else WHITE, f, b))
gap = int(0.02 * H)
total = sum(b[3] - b[1] for *_, b in rows) + gap * (len(rows) - 1) + int(0.035 * H) + int(0.04 * H) + int(0.03 * H)
y = (H - total) // 2
shadow = Image.new("L", img.size, 0); sd = ImageDraw.Draw(shadow)
pos = []
for text, c, f, b in rows:
    w_ = b[2] - b[0]; x = tx - w_ // 2 - b[0]
    pos.append((x, y - b[1], text, c, f)); y += (b[3] - b[1]) + gap
for x, y_, text, c, f in pos: sd.text((x + 4 * SS, y_ + 4 * SS), text, font=f, fill=200)
shadow = shadow.filter(ImageFilter.GaussianBlur(6 * SS))
img = Image.composite(Image.new("RGB", img.size, (0, 0, 0)), img, shadow)
d = ImageDraw.Draw(img)
for x, y_, text, c, f in pos: d.text((x, y_), text, font=f, fill=c)
y += int(0.02 * H)
lw = int(0.16 * W); d.rounded_rectangle((tx - lw // 2, y, tx + lw // 2, y + 5 * SS), radius=3 * SS, fill=RED)
y += int(0.07 * H)
fs = ImageFont.truetype(FONTS + "Montserrat-800.ttf", 15 * SS)
label = "S T O I K I S M E"
b = d.textbbox((0, 0), label, font=fs); d.text((tx - (b[2] - b[0]) // 2, y), label, font=fs, fill=(230, 230, 230))

img.resize((1280, 720), Image.LANCZOS).save(out_p, quality=92)
print("ok", out_p)
