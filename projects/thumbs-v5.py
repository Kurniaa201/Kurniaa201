"""Thumbnail video 5 "KENDALIKAN EMOSI ANDA Sebelum Emosi Mengendalikan Anda": gaya teks tebal, dua konsep per gambar.

  wide     : lukisan berlanjut di belakang teks dengan bayangan gelap lembut
  painting : latar hitam pekat, lukisan di kanan memudar ke hitam

Pakai: python projects/thumbs-v5.py <python-venv>   (dari root repo)
Gambar sumber: /home/user/work/hires/trim/<id>.jpg (resolusi tinggi Met Open Access, dipangkas prep_images.trim)
"""
import json, subprocess, sys
from PIL import Image

V = sys.argv[1]
SPEC = '/home/user/work/bust/spec.json'
D = 'out-v5'
T = {'ke': [['KENDALIKAN', 'w'], ['EMOSI ANDA', 'g'], ['SEBELUM EMOSI', 'w'], ['MENGENDALIKAN ANDA', 'g']],
     'eb': [['EMOSI', 'g'], ['BUKAN', 'w'], ['TUAN ANDA', 'g']]}
MAX = {'ke': 110, 'eb': 132}
# (id Met, fokus x, fokus y, lebar lukisan, konsep)
IMGS = [(436532, .45, .42, .80, 'wide'),      # Self-Portrait with a Straw Hat, Vincent van Gogh
        (436019, .55, .40, .80, 'painting'),  # Portrait of a Man, Gustave Courbet
        (436309, .48, .27, .80, 'wide'),      # Bearded Man with a Velvet Cap, Govert Flinck
        (436260, .50, .30, .80, 'painting'),  # Study Head of an Old Man with a White Beard, van Dyck
        (436472, .40, .33, .80, 'painting')]  # Portrait of a Man in Profile, Italian Painter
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
