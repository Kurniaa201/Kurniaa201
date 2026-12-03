"""Render satu set thumbnail dari file spesifikasi.
Pakai: python make_thumbs.py projects/thumbs-vN.json
{"out": "out-vN", "imgdir": "video/public/img", "base": {...opsi bersama...},
 "texts": {"pk": {"lines": [...], ...}, "dk": {...}},
 "images": [{"img": 437836, "focus": [0.45, 0.33], ...opsi lain}, ...]}
Hasil: out/thumb-<kode><nomor>.jpg
"""
import sys, json, os, subprocess, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(sys.argv[1]))
only = sys.argv[2:]  # opsional: hanya kode tertentu, mis. pk1 dk1
for n, im in enumerate(C["images"], 1):
    for code, t in C["texts"].items():
        if only and f"{code}{n}" not in only: continue
        spec = {**C.get("base", {}), **t, **{k: v for k, v in im.items() if k != "img"}}
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f: json.dump(spec, f)
        src = os.path.join(R, C.get("imgdir", "video/public/img"), f"{im['img']}.jpg")
        out = os.path.join(R, C["out"], f"thumb-{code}{n}.jpg")
        subprocess.run([sys.executable, os.path.join(R, "pipeline/thumb_statue.py"), src, out, f.name], check=True, stdout=subprocess.DEVNULL)
        os.unlink(f.name); print(out)
