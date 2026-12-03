"""Render banyak thumbnail sekaligus dari satu file konfigurasi.
Pakai: python thumb_batch.py projects/thumbs.json [filter-nama]
Konfigurasi: {"defaults": {...}, "sets": {"pk": {"lines": [...], ...}},
              "items": [{"out": "out-v9/thumb-pk1.jpg", "set": "pk", "img": "video/public/img/437836.jpg", "focus": [..], "zoom": 1.0}]}
"""
import sys, json, os, subprocess, tempfile
cfg_p = sys.argv[1]; flt = sys.argv[2] if len(sys.argv) > 2 else ""
C = json.load(open(cfg_p)); root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for it in C["items"]:
    if flt and flt not in it["out"]: continue
    spec = {**C.get("defaults", {}), **C["sets"][it["set"]], **{k: v for k, v in it.items() if k not in ("out", "set", "img")}}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f: json.dump(spec, f)
    subprocess.run([sys.executable, os.path.join(root, "pipeline/thumb_statue.py"), os.path.join(root, it["img"]), os.path.join(root, it["out"]), f.name], check=True)
    os.unlink(f.name)
