"""Thumbnail video 2 "Cara MEMBALAS Orang yang Menyakiti Anda dengan Elegan": gaya teks tebal, dua konsep per gambar.

  wide     : lukisan berlanjut di belakang teks dengan bayangan gelap lembut
  painting : latar hitam pekat, lukisan di kanan memudar ke hitam

Pakai: python projects/thumbs-v2.py <python-venv>   (dari root repo)
Gambar sumber: /home/user/work/hires/trim/<id>.jpg (resolusi tinggi Met Open Access, dipangkas prep_images.trim)
"""
import json, subprocess, sys
from PIL import Image

V = sys.argv[1]
SPEC = '/home/user/work/bust/spec.json'
D = 'out-v2'
T = {'cm': [['CARA', 'w'], ['MEMBALAS', 'g'], ['ORANG YANG MENYAKITI', 'w'], ['DENGAN ELEGAN', 'g']],
     'js': [['JANGAN', 'g'], ['MENJADI', 'w'], ['SEPERTI MEREKA', 'g']]}   # Marcus Aurelius, Meditasi 6.6
MAX = {'cm': 110, 'js': 132}
# (id Met, fokus x, fokus y, lebar lukisan, konsep[, zoom khusus mode hitam])
IMGS = [(435687, .50, .30, .80, 'wide'),             # Portrait of a Man, Louis Léopold Boilly
        (437322, .46, .30, .80, 'painting'),         # Portrait of a Woman, Piero del Pollaiuolo (tepi kanan 5% dan kiri 4% dipotong)
        (437203, .50, .30, .80, 'painting'),         # Portrait of a Noblewoman (Isabella dari Portugal?), Netherlandish Painter
        (437030, .50, .45, .80, 'wide'),             # Young Man Holding a Book, Master of the View of Saint Gudule
        (436910, .50, .28, .80, 'wide')]             # Portrait of a Young Woman, Lorenzo di Credi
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
