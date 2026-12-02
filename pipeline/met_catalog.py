"""Ambil katalog Met (Open Access) untuk departemen tertentu -> JSON metadata.
Pakai: python met_catalog.py out.json [deptId ...]   (11 = European Paintings)"""
import sys, json, urllib.request, concurrent.futures as cf, time
API = "https://collectionapi.metmuseum.org/public/collection/v1"
def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=30) as r: return json.load(r)
        except Exception as e:
            time.sleep(1.5 * (i + 1))
    return None
out = sys.argv[1]; depts = sys.argv[2:] or ["11"]
ids = []
for d in depts:
    r = get(f"{API}/objects?departmentIds={d}")
    ids += (r or {}).get("objectIDs") or []
ids = sorted(set(ids)); print("ids", len(ids), flush=True)
keep = ["objectID","title","artistDisplayName","objectDate","primaryImage","primaryImageSmall",
        "isPublicDomain","classification","department","medium","tags"]
res = []
with cf.ThreadPoolExecutor(8) as ex:
    for n, o in enumerate(ex.map(lambda i: get(f"{API}/objects/{i}"), ids)):
        if o and o.get("isPublicDomain") and o.get("primaryImageSmall"):
            o["tags"] = [t["term"] for t in (o.get("tags") or [])]
            res.append({k: o.get(k) for k in keep})
        if n % 250 == 0: print(n, len(res), flush=True)
json.dump(res, open(out, "w"), ensure_ascii=False)
print("selesai", len(res))
