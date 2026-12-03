"""Thumbnail video 1 "Mengapa Orang Baik Sering DIMANFAATKAN, dan Cara Menghentikannya": gaya teks tebal, dua konsep per gambar.

  wide     : lukisan berlanjut di belakang teks dengan bayangan gelap lembut
  painting : latar hitam pekat, lukisan di kanan memudar ke hitam

Pakai: python projects/thumbs-v1.py <python-venv>   (dari root repo)
Gambar sumber: /home/user/work/hires/trim/<id>.jpg (resolusi tinggi Met Open Access, dipangkas prep_images.trim)
"""
import json, subprocess, sys
from PIL import Image

V = sys.argv[1]
SPEC = '/home/user/work/bust/spec.json'
D = 'out-v1'
T = {'ob': [['MENGAPA', 'w'], ['ORANG BAIK', 'g'], ['SERING', 'w'], ['DIMANFAATKAN', 'g']],
     'bl': [['BAIK', 'g'], ['BUKAN BERARTI', 'w'], ['LEMAH', 'g']]}
MAX = {'ob': 110, 'bl': 132}
# (id Met, fokus x, fokus y, lebar lukisan, konsep[, zoom khusus mode hitam])
IMGS = [(436431, .45, .25, .80, 'wide'),             # Charles Rousseau Burney, Thomas Gainsborough
        (437067, .45, .25, .80, 'wide'),             # Johann Joachim Winckelmann, Anton Raphael Mengs
        (438033, .50, .30, .80, 'painting'),         # Théodore Géricault, Horace Vernet
        (437899, .50, .25, .80, 'painting'),         # Crussol-Florensac, Élisabeth Vigée Le Brun
        (436926, .50, .25, .80, 'wide')]             # Samuel P. Avery, Raimundo de Madrazo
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
