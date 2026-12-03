"""Thumbnail video 6 "9 Kebiasaan Orang yang TIDAK BISA Dimanipulasi": gaya teks tebal, dua konsep per gambar.

  wide     : lukisan berlanjut di belakang teks dengan bayangan gelap lembut
  painting : latar hitam pekat, lukisan di kanan memudar ke hitam

Pakai: python projects/thumbs-v6.py <python-venv>   (dari root repo)
Gambar sumber: /home/user/work/hires/trim/<id>.jpg (resolusi tinggi Met Open Access, dipangkas prep_images.trim)
"""
import json, subprocess, sys
from PIL import Image

V = sys.argv[1]
SPEC = '/home/user/work/bust/spec.json'
D = 'out-v6'
T = {'dm': [['9 KEBIASAAN', 'g', 150], ['ORANG YANG TIDAK BISA', 'w'], ['DIMANIPULASI', 'g']],
     'jd': [['JANGAN', 'g'], ['MAU', 'w'], ['DIKENDALIKAN', 'g']]}
# (id Met, fokus x, fokus y, lebar lukisan, konsep)
IMGS = [(436838, .45, .22, .95, 'wide'),      # The Fortune-Teller, Georges de La Tour (ada di video 6)
        (436581, .48, .25, .80, 'wide'),      # Comte d'Angiviller, Greuze (ada di video 6)
        (436621, .42, .28, .80, 'wide'),      # Portrait of a Man, Frans Hals
        (436574, .50, .32, .80, 'painting'),  # Portrait of an Old Man, El Greco
        (435860, .55, .26, .80, 'wide')]      # Portrait of a Venetian Senator, Catena
for n, (i, fx, fy, pw, konsep) in enumerate(IMGS, 1):
    for st, lines in T.items():
        spec = {'mode': konsep, 'lines': lines, 'maxsize': 132, 'bw': 0.42}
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
