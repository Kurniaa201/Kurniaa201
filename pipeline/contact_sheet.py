"""Contact sheet bernomor untuk meninjau gambar. Pakai: python contact_sheet.py pool.json small_dir outprefix [minbri] [minsat]"""
import sys, json
from PIL import Image, ImageDraw
pool, d, pre = sys.argv[1:4]; mb = float(sys.argv[4]) if len(sys.argv) > 4 else 32; ms = float(sys.argv[5]) if len(sys.argv) > 5 else 22
r = [x for x in json.load(open(pool)) if x["bri"] >= mb and x["sat"] >= ms and x["ar"] >= 0.55 and not x["gray"]]
r.sort(key=lambda x: -x["ar"])
C, R, W, H = 8, 6, 300, 200
for p in range(0, len(r), C * R):
    sh = Image.new("RGB", (C * W, R * (H + 22)), "white"); dr = ImageDraw.Draw(sh)
    for i, o in enumerate(r[p:p + C * R]):
        im = Image.open(f"{d}/{o['objectID']}.jpg").convert("RGB"); im.thumbnail((W - 4, H - 4))
        x, y = (i % C) * W, (i // C) * (H + 22)
        sh.paste(im, (x + (W - im.width) // 2, y + (H - im.height) // 2))
        dr.text((x + 4, y + H + 4), f"{o['objectID']} {o['title'][:30]}", fill="black")
    sh.save(f"{pre}{p // (C * R) + 1:02d}.jpg", quality=80)
print(len(r), "gambar")
