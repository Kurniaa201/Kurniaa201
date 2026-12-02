"""Saring katalog Met: buang tema religius/telanjang, unduh gambar kecil, hitung kecerahan/saturasi/rasio.
Pakai: python met_pool.py catalog.json small_dir pool.json"""
import sys, json, os, re, urllib.request, concurrent.futures as cf
from PIL import Image, ImageStat
cat, d, out = sys.argv[1:4]; os.makedirs(d, exist_ok=True)
BAD = r"madonna|virgin|christ|saint|\bst\.|holy|annunciation|crucif|adoration|nativity|lamentation|pieta|pietà|angel|apostle|evangel|baptism|resurrection|deposition|entombment|magi|biblical|bible|moses|david|judith|susanna|lot |abraham|isaac|jacob|joseph|mary|jesus|god|lord|prophet|sibyl|martyr|altar|triptych|diptych|church|cathedral|chapel|monk|nun|friar|pope|cardinal|bishop|abbot|crucifix|cross|gospel|samson|salome|tobias|esther|rebecca|ruth|herod|venus|nude|naked|bather|bathing|leda|danae|danaë|bacchus|bacchanal|nymph|satyr|cupid|mars and|diana|psyche|toilette|odalisque|susannah|eve\b|adam\b|three graces|judgment of paris|rape of|death of|dead|skull|vanitas|execution|martyrdom|battle|massacre|corpse|hunt|dead game|slaughter"
pool = [o for o in json.load(open(cat)) if not re.search(BAD, (o["title"] or "").lower())
        and (o["classification"] or "").lower() in ("paintings", "")]
print("lolos kata kunci:", len(pool), flush=True)
def proc(o):
    p = f"{d}/{o['objectID']}.jpg"
    try:
        if not os.path.exists(p):
            with urllib.request.urlopen(o["primaryImageSmall"], timeout=40) as r: open(p, "wb").write(r.read())
        im = Image.open(p).convert("RGB"); w, h = im.size
        hsv = im.convert("HSV"); st = ImageStat.Stat(hsv)
        g = ImageStat.Stat(im.convert("L"))
        o.update(w=w, h=h, ar=round(w / h, 3), bri=round(g.mean[0] / 2.55, 1), sat=round(st.mean[1] / 2.55, 1),
                 gray=st.stddev[0] < 8 or st.mean[1] < 12)
        return o
    except Exception as e:
        return None
with cf.ThreadPoolExecutor(12) as ex:
    res = [r for r in ex.map(proc, pool) if r]
json.dump(res, open(out, "w"), ensure_ascii=False)
ok = [r for r in res if r["bri"] >= 45 and r["sat"] >= 25 and r["ar"] >= 0.55 and not r["gray"]]
print("terunduh:", len(res), "lolos filter:", len(ok))
