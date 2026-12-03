"""Thumbnail v7–v9: dua konsep, dipilih per gambar sesuai visualnya.

  wide   : lukisan berlanjut di belakang teks dengan bayangan gelap lembut
  hitam  : latar hitam pekat, lukisan di kanan memudar ke hitam (mode "painting");
           file-file ini dibuat sebelumnya dan tidak dirender ulang di sini.

Pakai: python projects/thumbs-v7-v9.py <python-venv>   (dari root repo)
Gambar sumber: /home/user/work/hires/trim/<id>.jpg (resolusi tinggi Met Open Access)
"""
import json, subprocess, sys
from PIL import Image

V = sys.argv[1]
SPEC = '/home/user/work/bust/spec.json'
T = {'pk': [['MENGAPA', 'w'], ['ORANG PENDIAM', 'g'], ['PALING', 'w'], ['DITAKUTI', 'g']],
     'dk': [['DIAM', 'g'], ['ADALAH', 'w'], ['KEKUATAN', 'g']],
     'cb': [['5 CARA', 'g', 150], ['BERSIKAP SAAT ANDA', 'w'], ['DIREMEHKAN', 'g']],
     'tj': [['TENANG', 'g'], ['ITU', 'w'], ['JAWABAN', 'g']],
     'bp': [['BERHENTI', 'g', 150], ['MEMIKIRKAN PENDAPAT', 'w'], ['ORANG LAIN', 'g']],
     'bb': [['BIARKAN', 'g'], ['MEREKA', 'w'], ['BICARA', 'g']]}
# (id Met, fokus x, fokus y, lebar lukisan, konsep)
SETS = {
 'out-v9': (['pk', 'dk'], [(437836, .45, .25, .80, 'wide'),    # Albert Grenier, Toulouse-Lautrec
                           (436490, .55, .34, .80, 'hitam'),   # Portrait of a Man, Ghirlandaio
                           (436955, .45, .30, .80, 'wide'),    # Jean-Baptiste Faure, Manet
                           (437510, .50, .24, .80, 'hitam'),   # Portrait of a Man, Rosselli
                           (436033, .50, .24, .80, 'wide')]),  # Lukas Spielhausen, Cranach
 'out-v8': (['cb', 'tj'], [(437887, .50, .25, .80, 'wide'),    # Thorvaldsen
                           (438011, .50, .30, .80, 'hitam'),   # Renoir
                           (435615, .42, .30, .80, 'wide'),    # Fra Bartolomeo
                           (437990, .44, .17, 1.45, 'wide'),   # Seated Peasant, Cézanne
                           (436704, .40, .26, .80, 'hitam')]), # Ingres
 'out-v7': (['bp', 'bb'], [(436969, .42, .36, .80, 'hitam'),   # Mantegna
                           (435870, .50, .25, .80, 'wide'),    # Cézanne
                           (436489, .42, .30, .85, 'wide'),    # Sassetti
                           (436322, .50, .33, .80, 'wide'),    # Fragonard
                           (435708, .50, .28, .95, 'wide')]),  # Roman Girl
}
for d, (sets, imgs) in SETS.items():
    for n, (i, fx, fy, pw, konsep) in enumerate(imgs, 1):
        if konsep != 'wide':
            continue
        for st in sets:
            spec = {'mode': 'wide', 'lines': T[st], 'maxsize': 110 if st == 'pk' else 132, 'bw': 0.42,
                    'focus': [fx, fy], 'pw': max(pw, min(0.95, 0.62 / fx - 0.05)),
                    'edgefade': 0.2, 'fxpos': 0.62, 'shade': 0.68, 's1': 0.56}
            json.dump(spec, open(SPEC, 'w'))
            subprocess.run([V, 'pipeline/thumb_statue.py', f'/home/user/work/hires/trim/{i}.jpg',
                            f'{d}/thumb-{st}{n}.jpg', SPEC], check=True, stdout=subprocess.DEVNULL)
    s = Image.new('RGB', (1280, 360 * 5))
    for n in range(1, 6):
        for k, st in enumerate(sets):
            s.paste(Image.open(f'{d}/thumb-{st}{n}.jpg').resize((640, 360)), (640 * k, (n - 1) * 360))
    s.save(f'/home/user/work/bust/sheet-{d}.jpg', quality=82)
print('ok')
