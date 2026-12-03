"""Thumbnail video 4 "Seni BERHENTI BERUSAHA Menyenangkan Semua Orang": gaya teks tebal, dua konsep per gambar.

  wide     : lukisan berlanjut di belakang teks dengan bayangan gelap lembut
  painting : latar hitam pekat, lukisan di kanan memudar ke hitam

Pakai: python projects/thumbs-v4.py <python-venv>   (dari root repo)
Gambar sumber: /home/user/work/hires/trim/<id>.jpg (resolusi tinggi Met Open Access, dipangkas prep_images.trim)
"""
import json, subprocess, sys
from PIL import Image

V = sys.argv[1]
SPEC = '/home/user/work/bust/spec.json'
D = 'out-v4'
T = {'sb': [['SENI', 'w'], ['BERHENTI BERUSAHA', 'g'], ['MENYENANGKAN', 'w'], ['SEMUA ORANG', 'g']],
     'td': [['ANDA', 'w'], ['TIDAK HARUS', 'g'], ['DISUKAI', 'w']]}
MAX = {'sb': 110, 'td': 132}
# (id Met, fokus x, fokus y, lebar lukisan, konsep)
IMGS = [(436709, .42, .20, .80, 'wide'),      # Ingres as a Young Man, Madame Héquet
        (437401, .50, .25, .80, 'painting'),  # Portrait of a Man Holding Gloves, Rembrandt (resolusi rendah)
        (441371, .50, .30, .80, 'wide'),      # Study of a Man in Moorish Costume, William James Müller
        (438379, .50, .33, .80, 'painting'),  # Young Woman with a Red Necklace, Rembrandt
        (436480, .50, .30, .80, 'painting')]  # Portrait of a Man, German (Nuremberg) Painter
for n, (i, fx, fy, pw, konsep) in enumerate(IMGS, 1):
    for st, lines in T.items():
        spec = {'mode': konsep, 'lines': lines, 'maxsize': MAX[st], 'bw': 0.42}
        if konsep == 'wide':
            spec.update({'focus': [fx, fy], 'pw': max(pw, min(0.95, 0.62 / fx - 0.05)),
                         'edgefade': 0.2, 'fxpos': 0.62, 'shade': 0.68, 's1': 0.56})
        else:
            spec.update({'focus': [fx, fy + 0.05], 'zoom': 1.1})
        json.dump(spec, open(SPEC, 'w'))
        subprocess.run([V, 'pipeline/thumb_statue.py', f'/home/user/work/hires/trim/{i}.jpg',
                        f'{D}/thumb-{st}{n}.jpg', SPEC], check=True, stdout=subprocess.DEVNULL)
s = Image.new('RGB', (1280, 360 * 5))
for n in range(1, 6):
    for k, st in enumerate(T):
        s.paste(Image.open(f'{D}/thumb-{st}{n}.jpg').resize((640, 360)), (640 * k, (n - 1) * 360))
s.save(f'/home/user/work/bust/sheet-{D}.jpg', quality=82)
print('ok')
