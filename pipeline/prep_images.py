"""Siapkan gambar untuk render cepat: perkecil (cover: lebar 2100, contain: tinggi 1200) dan buat latar blur.
Pakai: python prep_images.py img_dir"""
import sys, os
from PIL import Image, ImageFilter, ImageEnhance
import numpy as np
def trim(im):
    """Buang bingkai/tepi gelap atau polos hasil scan, lalu sisipkan 1,5%."""
    a = np.asarray(im.convert("L"), np.float32); h, w = a.shape
    def bad(v): return v.mean() < 45 or v.std() < 6
    t, b, l, r = 0, h, 0, w
    while t < h * 0.12 and bad(a[t, l:r]): t += 1
    while b > h * 0.88 and bad(a[b - 1, l:r]): b -= 1
    while l < w * 0.12 and bad(a[t:b, l]): l += 1
    while r > w * 0.88 and bad(a[t:b, r - 1]): r -= 1
    ix, iy = round((r - l) * 0.015), round((b - t) * 0.015)
    return im.crop((l + ix, t + iy, r - ix, b - iy))
d = sys.argv[1]; os.makedirs(f"{d}/blur", exist_ok=True)
for f in sorted(os.listdir(d)):
    if not f.endswith(".jpg"): continue
    p = f"{d}/{f}"; im = Image.open(p).convert("RGB")
    im = trim(im); ar = im.width / im.height
    if ar >= 1.15:
        tw = 2100; th = round(tw / ar)
        if th < 1250: th = 1250; tw = round(th * ar)
    else:
        th = 1200; tw = round(th * ar)
    if True: im.resize((tw, th), Image.LANCZOS).save(p, quality=90)
    bp = f"{d}/blur/{f}"
    if not os.path.exists(bp):
        b = im.copy(); b.thumbnail((480, 480))
        bw, bh = 480, 270; s = max(bw / b.width, bh / b.height)
        b = b.resize((round(b.width * s) + 1, round(b.height * s) + 1))
        l, t = (b.width - bw) // 2, (b.height - bh) // 2
        b = b.crop((l, t, l + bw, t + bh)).filter(ImageFilter.GaussianBlur(14))
        b = ImageEnhance.Brightness(b).enhance(0.8); b.save(bp, quality=85)
print("ok")
