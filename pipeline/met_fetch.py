"""Unduh gambar asli Met (Open Access) untuk ID terpilih, kecilkan ke lebar maks 2400, simpan <id>.jpg.
Pakai: python met_fetch.py picks.txt outdir"""
import sys, os, json, urllib.request, concurrent.futures as cf
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
API = "https://collectionapi.metmuseum.org/public/collection/v1/objects/"
ids = open(sys.argv[1]).read().split(); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
def go(i):
    p = f"{out}/{i}.jpg"
    if os.path.exists(p): return i, "ada"
    try:
        o = json.load(urllib.request.urlopen(API + i, timeout=30))
        if not o.get("isPublicDomain"): return i, "BUKAN domain publik"
        url = o.get("primaryImage") or o.get("primaryImageSmall")
        tmp = p + ".tmp"; open(tmp, "wb").write(urllib.request.urlopen(url, timeout=120).read())
        im = Image.open(tmp).convert("RGB")
        if im.width > 2400: im = im.resize((2400, round(im.height * 2400 / im.width)), Image.LANCZOS)
        if im.height > 2400: im = im.resize((round(im.width * 2400 / im.height), 2400), Image.LANCZOS)
        im.save(p, quality=90); os.remove(tmp)
        return i, f"ok {im.size} {o['title'][:40]}"
    except Exception as e:
        return i, f"GAGAL {e}"
with cf.ThreadPoolExecutor(6) as ex:
    for i, m in ex.map(go, ids):
        if not m.startswith("ok"): print(i, m)
print("jumlah", len(ids))
