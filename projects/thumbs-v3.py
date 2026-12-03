"""Thumbnail video 3 "Semakin Anda TIDAK PEDULI, Semakin Anda Dihargai": gaya teks tebal, dua konsep per gambar.

  wide     : lukisan berlanjut di belakang teks dengan bayangan gelap lembut
  painting : latar hitam pekat, lukisan di kanan memudar ke hitam

Pakai: python projects/thumbs-v3.py <python-venv>   (dari root repo)
Gambar sumber: /home/user/work/hires/trim/<id>.jpg (resolusi tinggi Met Open Access, dipangkas prep_images.trim)
"""
import json, subprocess, sys
from PIL import Image

V = sys.argv[1]
SPEC = '/home/user/work/bust/spec.json'
D = 'out-v3'
T = {'tp': [['SEMAKIN ANDA', 'w'], ['TIDAK PEDULI', 'g'], ['SEMAKIN ANDA', 'w'], ['DIHARGAI', 'g']],
     'mp': [['BERHENTI', 'g'], ['MENGEJAR', 'w'], ['PENGAKUAN', 'g']]}
MAX = {'tp': 110, 'mp': 132}
# (id Met, fokus x, fokus y, lebar lukisan, konsep[, zoom khusus mode hitam])
IMGS = [(435802, .50, .15, .80, 'wide'),             # Portrait of a Young Man, Bronzino
        (437851, .36, .37, .80, 'painting'),         # Portrait of a Young Man, Cosmè Tura (tepi kanan dipotong 5%)
        (436631, .55, .25, .80, 'wide'),             # Self-Portrait, George Henry Harlow
        (435950, .50, .37, .80, 'painting', 1.5),    # Portrait of a Man, Corneille de Lyon (tondo, diperbesar)
        (436985, .50, .25, .80, 'wide')]             # Portrait of a Man, Quinten Massys
for n, (i, fx, fy, pw, konsep, *zz) in enumerate(IMGS, 1):
    for st, lines in T.items():
        spec = {'mode': konsep, 'lines': lines, 'maxsize': MAX[st], 'bw': 0.42}
        if konsep == 'wide':
            spec.update({'focus': [fx, fy], 'pw': max(pw, min(0.95, 0.62 / fx - 0.05)),
                         'edgefade': 0.2, 'fxpos': 0.62, 'shade': 0.68, 's1': 0.56})
        else:
            spec.update({'focus': [fx, fy + 0.05], 'zoom': zz[0] if zz else 1.1})
        json.dump(spec, open(SPEC, 'w'))
        subprocess.run([V, 'pipeline/thumb_statue.py', f'/home/user/work/hires/trim/{i}.jpg',
                        f'{D}/thumb-{st}{n}.jpg', SPEC], check=True, stdout=subprocess.DEVNULL)
s = Image.new('RGB', (1280, 360 * 5))
for n in range(1, 6):
    for k, st in enumerate(T):
        s.paste(Image.open(f'{D}/thumb-{st}{n}.jpg').resize((640, 360)), (640 * k, (n - 1) * 360))
s.save(f'/home/user/work/bust/sheet-{D}.jpg', quality=82)
print('ok')
