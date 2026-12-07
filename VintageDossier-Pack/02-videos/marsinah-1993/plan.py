#!/usr/bin/env python3
"""Planner for marsinah-1993: resolves cue phrases against vo/words.json and writes
engine/src/videos/marsinah/scenes.json (chapters, elements, camera) + timeline.json (events + SFX for mix.py).
Run from the pack root: python3 02-videos/marsinah-1993/plan.py"""
import json, re, math, os
ROOT = os.path.dirname(os.path.abspath(__file__)); PACK = os.path.dirname(os.path.dirname(ROOT))
SRC = f'{PACK}/00-setup/engine/src/videos/marsinah'; PUB = f'{PACK}/00-setup/engine/public/marsinah'
W = json.load(open(f'{ROOT}/vo/words.json'))
norm = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
NW = [norm(x['word']) for x in W]
VOICE = 585.2; DUR = round(VOICE + 1.0, 3)
ASP = {}  # print aspects from the prepared files
from PIL import Image
for f in os.listdir(PUB):
    if f.endswith('.jpg'): im = Image.open(f'{PUB}/{f}'); ASP[f] = im.width / im.height
MAPS = {k: json.load(open(f'{PUB}/map_{k}.json')) for k in ('jatim', 'sda')}

class Cue:
    def __init__(s, i, n): s.i = i; s.n = n; s.t = W[i]['start']; s.e = W[i + n - 1]['end']; s.ts = [W[i + k]['start'] for k in range(n)]
RANGE = [0, len(W)]
def cue(phrase, n=None):
    toks = [norm(x) for x in phrase.split() if norm(x)]
    hits = [i for i in range(RANGE[0], RANGE[1] - len(toks) + 1) if NW[i:i + len(toks)] == toks]
    if not hits: raise SystemExit(f'cue not found: {phrase!r}')
    if len(hits) > 1 and n is None: raise SystemExit(f'cue ambiguous ({len(hits)}x): {phrase!r}')
    return Cue(hits[(n or 1) - 1], len(toks))

# ---------- helpers ----------
def tw(text, size, bar=True): return len(text) * size * 0.68 * 1.08 + (size * 0.9 if bar else 0)
def cps(text, room=1.2): return round(max(14, min(34, len(text) / room)), 1)
def lab(text, t, x, y, size=26, red=False, bare=False, center=False, color=None, room=1.2):
    if center: x = x - tw(text, size, not bare) / 2
    d = {'text': text, 't': round(t, 3), 'cps': cps(text, room), 'size': size, 'x': round(x), 'y': round(y)}
    if red: d['red'] = True
    if bare: d['bare'] = True
    if color: d['color'] = color
    return d
TITLE = '#efe6d2'
def box(w, a): b = w * 0.045; return b, w + 2 * b, w / a + 2.3 * b
class Ch:
    def __init__(s, cid, first):
        s.id = cid; s.els = []; s.shots = []; s.shakes = []; s.first = first
    def add(s, e): s.els.append(e); return e
    def shot(s, t, x, y, z=1.0, far=None): s.shots.append((t, x, y, z))
    # elements
    def date(s, x, y, day, dayT, yc, frm):
        return s.add({'k': 'date', 'x': x, 'y': y, 'day': day, 'dayT': dayT, 't': yc.t, 't2': max(yc.e, yc.t + 0.5), 'from': frm, 'to': int(norm_year(yc)), 'size': 180})
    def print(s, src, x, y, w, t0, r=0.0, labels=(), circles=(), keys=None, frm=None, below=()):
        a = ASP[src]; b, BW, BH = box(w, a); L = []
        for i, (text, t, *o) in enumerate(labels):
            L.append(lab(text, t, -24, -54 + i * 50, 30, red=('red' in o)))
        for i, (text, t, *o) in enumerate(below):
            L.append(lab(text, t, 10, BH + 16 + i * 50, 30, red=('red' in o)))
        e = {'k': 'print', 'src': f'marsinah/{src}', 'aspect': round(a, 4), 'w': w, 't0': round(t0, 3), 'keys': keys or [{'t': round(t0, 3), 'x': x, 'y': y, 's': 1, 'r': r}], 'labels': L,
             'circles': [{'cx': round(c[0] * w), 'cy': round(c[1] * w / a), 'rx': round(c[2] * w), 'ry': round(c[3] * w / a), 't': round(c[4], 3), 'dur': 0.5} for c in circles]}
        if frm: e['from'] = frm
        e['_pin'] = (x, y - BH / 2 + b * 0.5); e['_box'] = (BW, BH)
        return s.add(e)
    def card(s, x, y, w, h, t0, lines, rot=0.0, dark=False, pin=False, marks=(), circles=()):
        L = []
        for ln in lines:
            text, t, lx, ly, *o = ln; size = next((v for v in o if isinstance(v, int)), 30)
            L.append(lab(text, t, lx, ly, size, red=('red' in o), bare=('red' not in o and not dark) or ('bare' in o), color=TITLE if dark else None))
        return s.add({'k': 'card', 'x': x, 'y': y, 'w': w, 'h': h, 'rot': rot, 't0': round(t0, 3), 'lines': L, 'dark': dark, 'pin': pin,
                      'marks': [{'kind': m[0], 'x': m[1], 'y': m[2], 'w': m[3], 't': round(m[4], 3), 'dur': 0.3 if m[0] == 'strike' else 0.4} for m in marks],
                      'circles': [{'cx': c[0], 'cy': c[1], 'rx': c[2], 'ry': c[3], 't': round(c[4], 3), 'dur': 0.5} for c in circles]})
    def tape(s, x, y, text, t, red=False, size=28):  # dark slip with one typed line, centered at x,y
        w = tw(text, size, False) + 60; h = size * 2.1
        return s.card(x, y, round(w), round(h), t - 0.12, [(text, t, 30, round(h / 2 - size * 0.62), size, 'red' if red else 'bare')], rot=((len(text) * 7) % 5 - 2) * 0.6, dark=True)
    def title(s, x, y, text, t, size=44, red=False, bar=False):
        return s.add({'k': 'label', 'lab': lab(text, t, x, y, size, red=red, bare=not (bar or red), center=True, color=None if (bar or red) else TITLE)})
    def num(s, x, y, pts, prefix='', suffix='', size=160, red=False):
        return s.add({'k': 'num', 'x': x, 'y': y, 'pts': [[round(t, 3), v] for t, v in pts], 'prefix': prefix, 'suffix': suffix, 'size': size, 'red': red})
    def tally(s, x, y, n, hi, t, dur, cols, cell=34): return s.add({'k': 'tally', 'x': x, 'y': y, 'n': n, 'hi': hi, 't': round(t, 3), 'dur': dur, 'cols': cols, 'cell': cell})
    def stamp(s, text, t, x, y, rot=-8, size=64): s.shakes.append(round(t, 3)); return s.add({'k': 'stamp', 'text': text, 't': round(t, 3), 'x': x, 'y': y, 'rot': rot, 'size': size})
    def string(s, a, b, t, dur=0.4, sag=60): return s.add({'k': 'string', 'a': [round(a[0]), round(a[1])], 'b': [round(b[0]), round(b[1])], 't': round(t, 3), 'dur': dur, 'sag': sag})
    def pin(s, x, y, t): return s.add({'k': 'pin', 'x': round(x), 'y': round(y), 't': round(t, 3)})
    def ellipse(s, cx, cy, rx, ry, t, dur=0.5): return s.add({'k': 'pen', 'circle': {'cx': cx, 'cy': cy, 'rx': rx, 'ry': ry, 't': round(t, 3), 'dur': dur, 'seed': 3}})
    def map(s, mid, x, y, sc, **kw):
        e = {'k': 'map', 'map': mid, 'x': x, 'y': y, 's': sc}; e.update(kw); s.add(e)
        m = MAPS[mid]; P = lambda lon, lat: (x + (lon - m['proj']['lon0']) * m['proj']['c'] * m['proj']['k'] * sc, y + (m['proj']['latTop'] - lat) * m['proj']['k'] * sc)
        return e, P
def norm_year(c):
    words = ' '.join(W[c.i + k]['word'] for k in range(c.n)).lower()
    ones = {'nol': 0, 'satu': 1, 'dua': 2, 'tiga': 3, 'empat': 4, 'lima': 5, 'enam': 6, 'tujuh': 7, 'delapan': 8, 'sembilan': 9}
    tok = re.findall(r'[a-z]+', words); v = 0; cur = 0; i = 0
    while i < len(tok):
        t = tok[i]
        if t == 'seribu': v += 1000
        elif t == 'ribu': v += cur * 1000; cur = 0
        elif t == 'ratus': v += cur * 100; cur = 0
        elif t == 'seratus': v += 100
        elif t == 'puluh': cur *= 10; v += cur; cur = 0
        elif t == 'belas': cur += 10; v += cur; cur = 0
        elif t == 'sepuluh': v += 10
        elif t == 'sebelas': v += 11
        elif t in ones: cur = ones[t]
        i += 1
    return v + cur

def chapter_bounds(firsts):
    idx = []
    for ph in firsts:
        RANGE[0], RANGE[1] = 0, len(W); idx.append(cue(ph, 1).i)
    return idx

FIRSTS = ['Delapan Mei', 'Marsinah lahir pada', 'Awal tahun seribu', 'Rabu, lima Mei', 'Sabtu, delapan Mei', 'tiga puluh September', 'Yudi Susanto mengajukan banding', 'Tahun seribu sembilan ratus sembilan puluh delapan, Orde Baru']
IDX = chapter_bounds(FIRSTS) + [len(W)]
STARTS = [0.0] + [round(W[i]['start'] - 0.35, 3) for i in IDX[1:-1]]
ENDS = STARTS[1:] + [DUR]
CHS = []
def chapter(k):
    RANGE[0], RANGE[1] = IDX[k], IDX[k + 1]; c = Ch(f'ch{k}', STARTS[k]); CHS.append(c); return c

# =====================================================================================
# CH0  Pembuka
c = chapter(0)
d = cue('Delapan Mei seribu sembilan ratus sembilan puluh tiga'); yc = Cue(d.i + 2, 6)
c.date(960, 540, '8 MEI', d.t, yc, 1990); c.shot(0, 960, 560, 1.0)
g = cue('Sebuah gubuk'); wl = cue('di Wilangan, Nganjuk'); jt = cue('Jawa Timur'); js = cue('ditemukan jasad')
hut = c.print('C07_gubuk_sawah.jpg', 2500, 650, 880, g.t - 0.1, r=-2, labels=[('WILANGAN, NGANJUK', wl.ts[1]), ('JAWA TIMUR', jt.t)], circles=[(0.64, 0.55, 0.22, 0.24, js.ts[1])])
c.shot(g.t, 2500, 680, 1.02)
nm = cue('Namanya Marsinah'); us = cue('dua puluh empat'); mg = cue('ikut memimpin mogok kerja')
por = c.print('01_marsinah.jpg', 3900, 760, 560, nm.t - 0.1, r=2, labels=[('MARSINAH', nm.ts[1]), ('USIA 24 TAHUN', us.t), ('MOGOK KERJA, 3 MEI 1993', mg.ts[2], 'red')])
c.shot(nm.t, 3900, 800, 1.05)
tk = cue('beberapa ratus rupiah sehari')
c.num(2500, 1800, [(tk.t, 0), (tk.t + 0.9, 550)], prefix='Rp'); c.title(2500, 1930, 'PER HARI', tk.ts[3], 40)
c.shot(tk.t - 0.3, 2500, 1860, 1.0)
mn = cue('mengguncang seluruh negeri')
c.print('05_kliping_1993.jpg', 1200, 1850, 680, mn.t - 0.1, r=-3, labels=[('KLIPING KORAN, 1993', mn.t + 0.2)], circles=[(0.55, 0.16, 0.36, 0.08, mn.ts[2])])
c.shot(mn.t, 1200, 1880, 1.0)
tp = cue('tiga puluh tahun telah berlalu')
c.title(2500, 1230, '1993   >>>   2025', tp.t, 64)
c.shot(tp.t, 2550, 1300, 0.5)
sy = cue('Siapa yang membunuh Marsinah')
c.title(3900, 1300, 'PELAKU: ?', sy.ts[2], 40, red=True)
c.shot(sy.t, 3900, 950, 1.0)
um = cue('Untuk memahaminya')
c.shot(um.t, 2600, 1300, 0.5)

# CH1  Gadis dari Nganjuk
c = chapter(1)
lh = cue('Marsinah lahir pada sepuluh April'); yc = cue('seribu sembilan ratus enam puluh sembilan')
c.date(960, 540, '10 APRIL', lh.ts[3], yc, 1950); c.shot(c.first, 960, 560, 1.0)
dn = cue('Desa Nglundo'); kn = cue('Kabupaten Nganjuk')
c.print('C11_desa_nganjuk.jpg', 2500, 620, 900, dn.t - 0.15, r=1.5, labels=[('DESA NGLUNDO', dn.t), ('KABUPATEN NGANJUK', kn.t)])
c.shot(dn.t, 2500, 660, 1.02)
ms = cue('Marsini dan Wijiyati')
c.tape(2200, 1200, 'MARSINI', ms.t, size=30); c.tape(2800, 1200, 'WIJIYATI', ms.ts[2], size=30)
c.shot(ms.t - 0.2, 2500, 900, 0.82)
kt = cue('pergi ke kota'); sb = cue('Bata di Surabaya'); th = cue('Tahun seribu sembilan ratus delapan puluh sembilan')
pr = cue('di Porong, Sidoarjo')
mp, P = c.map('jatim', 3900, 1400, 0.5,
    focus=[{'name': 'Jawa Timur', 't': round(kt.t + 0.3, 3), 'rgb': '196,160,70'}],
    markers=[{'lon': 111.95, 'lat': -7.62, 't': round(kt.t, 3)}, {'lon': 112.75, 'lat': -7.25, 't': round(sb.ts[2], 3)}, {'lon': 112.68, 'lat': -7.54, 't': round(pr.ts[1], 3)}],
    routes=[{'pts': [[111.95, -7.62], [112.75, -7.25]], 't': round(sb.ts[2] - 0.8, 3), 'dur': 0.9, 'curve': -0.18}, {'pts': [[112.75, -7.25], [112.68, -7.54]], 't': round(pr.ts[1] - 0.7, 3), 'dur': 0.7, 'curve': 0.3}],
    texts=[{'lon': 111.4, 'lat': -7.95, 'text': 'JAWA  TIMUR', 'size': 64}, {'lon': 113.3, 'lat': -6.95, 'text': 'MADURA', 'size': 44}, {'lon': 113.0, 'lat': -7.45, 'text': 'SELAT MADURA', 'size': 36}],
    labels=[dict(lab('NGLUNDO', kt.t + 0.1, -40, 30, 44), lon=111.95, lat=-7.62), dict(lab('SURABAYA 1989: PABRIK SEPATU BATA', th.t + 0.2, -380, -110, 44), lon=112.75, lat=-7.25),
            dict(lab('PORONG, SIDOARJO 1990', pr.ts[1], 40, 20, 44, red=True), lon=112.68, lat=-7.54)])
cx, cy = P(112.35, -7.45)
c.shot(kt.t - 0.2, 3900 + 960, 1400 + 540, 1.0); c.shot(sb.t - 0.4, cx, cy, 1.55)
np_ = cue('Nama pabrik itu'); cp = cue('Catur Putra Surya'); mj = cue('merakit jam tangan'); dr = cue('dua ratus buruh'); up = cue('Upahnya pas-pasan')
c.print('C01_pabrik.jpg', 6700, 700, 900, np_.t - 0.1, r=-1.5, labels=[('PT CATUR PUTRA SURYA (CPS)', cp.t), ('PABRIK JAM TANGAN', mj.ts[1]), ('± 200 BURUH', dr.t)],
        below=[('UPAH PAS-PASAN', up.t, 'red')], circles=[(0.22, 0.83, 0.2, 0.1, mj.ts[1] + 0.3)])
c.shot(np_.t, 6700, 760, 1.0)
tm = cue('Teman-temannya mengenal Marsinah'); bb = cue('berani bicara')
c.print('02_marsinah_2.jpg', 8300, 850, 500, tm.t - 0.1, r=3, labels=[('MARSINAH', tm.ts[2]), ('BERANI BICARA', bb.t, 'red')])
c.shot(tm.t, 8300, 900, 1.05)
ob = cue('pemerintahan Orde Baru')
c.print('03_soeharto.jpg', 6750, 2350, 460, ob.ts[1] - 0.1, r=-2, labels=[('PRESIDEN SOEHARTO', ob.ts[1] + 0.2), ('ORDE BARU', ob.ts[2])])
c.shot(ob.t, 6900, 2350, 1.0)
items = [('SATU SERIKAT RESMI', cue('satu serikat buruh resmi')), ('UPAH MURAH UNTUK INVESTOR', cue('Upah murah dipromosikan')),
         ('MOGOK = ANCAMAN', cue('Mogok kerja dianggap ancaman')), ('MILITER IKUT CAMPUR', cue('militer ikut campur'))]
xs = [7800, 8460, 9120, 9780]
for (text, q), x in zip(items, xs):
    c.pin(x, 2160, q.t - 0.15); c.tape(x, 2300, text, q.t, red=(text.startswith('MILITER')), size=27)
for k in range(3): c.string((xs[k], 2160), (xs[k + 1], 2160), items[k + 1][1].t - 0.15, 0.4, 40)
c.shot(items[0][1].t - 0.2, 8000, 2320, 1.15); c.shot(items[2][1].t - 0.2, 9300, 2320, 1.15)
ph = cue('dicap sebagai penghasut')
c.stamp('PENGHASUT', ph.ts[2], 8800, 2640, -7, 70); c.shot(ph.t, 8900, 2450, 1.0)
idn = cue('Inilah dunia')
c.shot(idn.t, 6000, 1550, 0.36)

# CH2  Lima Ratus Lima Puluh Rupiah
c = chapter(2)
aw = cue('Awal tahun'); gb = cue('Gubernur Jawa Timur'); se = cue('sebuah surat edaran'); nr = cue('Nomornya lima puluh'); mgp = cue('diimbau menaikkan gaji pokok'); dp = cue('dua puluh persen'); im = cue('imbauan, bukan perintah')
c.card(1000, 650, 1000, 600, aw.t, [
    ('SURAT EDARAN', se.ts[1], 60, 50, 40), ('GUBERNUR JAWA TIMUR', gb.t, 60, 120, 32), ('NO. 50 / 1992', nr.t, 60, 200, 32),
    ('NAIKKAN GAJI POKOK', mgp.t, 60, 290, 34), ('SEBESAR 20 %', dp.t, 60, 350, 34), ('IMBAUAN, BUKAN PERINTAH', im.t, 360, 470, 28, 'red')],
    rot=-1.2, marks=[('under', 60 + round(tw('SEBESAR ', 34, False)), 392, 150, dp.e)])
c.shot(aw.t, 1000, 680, 1.0)
uc = cue('upah buruh saat itu seribu tujuh ratus'); c22 = cue('naik menjadi dua ribu dua ratus lima puluh'); sl = cue('Selisihnya hanya lima ratus lima puluh')
c.print('C04_amplop_gaji.jpg', 2700, 650, 800, uc.t - 0.6, r=2, labels=[('UPAH BURUH PT CPS', uc.t)])
c.shot(uc.t - 0.6, 2700, 700, 1.05)
c.num(2700, 1450, [(uc.ts[4], 0), (uc.ts[4] + 0.8, 1700), (c22.ts[2], 1700), (c22.ts[2] + 1.0, 2250)], prefix='Rp'); c.title(2700, 1580, 'PER HARI', uc.ts[4] + 0.6, 36)
c.num(2700, 1850, [(sl.ts[2], 0), (sl.ts[2] + 0.8, 550)], prefix='+Rp', red=True, size=120)
c.shot(uc.ts[4] - 0.3, 2700, 1600, 0.95)
mo = cue('perusahaan menolak menaikkan gaji pokok'); tj = cue('bentuk tunjangan'); dl = cue('dasar lembur dan pesangon'); hk = cue('Tunjangan bisa hilang kapan saja')
c.card(4400, 800, 840, 420, mo.t, [
    ('GAJI POKOK + 20 %', mo.t + 0.1, 50, 50, 40), ('TUNJANGAN', tj.ts[1], 50, 130, 34, 'red'),
    ('GAJI POKOK = DASAR LEMBUR & PESANGON', dl.t, 50, 240, 24), ('TUNJANGAN = BISA HILANG', hk.t, 50, 300, 24)],
    rot=1.0, marks=[('strike', 50, 76, round(tw('GAJI POKOK + 20 %', 40, False)), mo.e)])
c.shot(mo.t - 0.2, 4400, 850, 1.05)
dm = cue('Tanggal dua Mei'); mh = cue('Marsinah hadir')
c.card(4400, 1550, 620, 170, dm.t - 0.1, [('2 MEI: RAPAT BURUH', dm.t, 30, 30, 30, 'bare'), ('MARSINAH HADIR', mh.t, 30, 95, 30, 'red')], rot=-1.5, dark=True)
c.shot(dm.t - 0.3, 4400, 1300, 0.85)
sn = cue('Senin, tiga Mei'); yc = cue('seribu sembilan ratus sembilan puluh tiga. Mogok'); yc = Cue(yc.i, 6); md = cue('Mogok kerja dimulai')
c.date(6200, 600, 'SENIN, 3 MEI', sn.t, yc, 1990); c.shot(sn.t - 0.2, 6200, 640, 1.0)
c.print('C02_mesin_berhenti.jpg', 6200, 1700, 900, md.t - 0.1, r=-2, labels=[('PT CPS, PORONG', md.t + 0.1)], below=[('JALUR PERAKITAN BERHENTI', cue('Jalur perakitan jam berhenti').t)])
c.stamp('MOGOK', md.ts[2] + 0.1, 6450, 1850, -10, 90); c.shot(md.t - 0.2, 6200, 1760, 1.0)
sl1 = cue('seratus lima puluh dari dua ratus')
c.tally(8000, 950, 200, 150, sl1.t, 1.5, 20, 30); c.title(8000, 1260, '150 DARI 200 BURUH', sl1.ts[3], 42)
c.shot(sl1.t - 0.3, 8000, 1100, 1.0)
em = cue('empat Mei, mogok berlanjut')
c.tape(8000, 1650, '4 MEI: MOGOK BERLANJUT', em.t, size=30)
pd = cue('menyampaikan tuntutan mereka'); pg = cue('Perundingan digelar')
c.tape(8000, 1800, 'PERUNDINGAN DENGAN MANAJEMEN', pg.t, size=26)
c.shot(em.t - 0.2, 8000, 1500, 0.9)
lb = cue('lima belas wakil buruh'); ss = cue('Salah satunya Marsinah')
c.tally(9900, 900, 15, 1, lb.t, 0.8, 15, 40); c.title(9900, 1020, '15 WAKIL BURUH', lb.ts[2], 40)
pm = c.print('01_marsinah.jpg', 9900, 1650, 360, ss.t - 0.1, r=-3, labels=[('MARSINAH', ss.ts[2])])
c.string((9900 - 300 + 20, 905), pm['_pin'], ss.ts[2] + 0.2, 0.45, 50)
c.shot(lb.t - 0.3, 9900, 1150, 0.95); c.shot(ss.t, 9900, 1500, 1.0)
tu = cue('mogok ini tentang upah'); tk2 = cue('mogok ini tentang kendali')
c.title(9500, 2350, 'UPAH', tu.ts[3], 70); c.title(10300, 2350, 'KENDALI', tk2.ts[3], 46, red=True)
c.shot(tu.ts[3] - 0.55, 9900, 2350, 1.0)
dc = cue('Dan cerita ini')
c.shot(dc.t, 5600, 1500, 0.36)

# CH3  Panggilan ke Kodim
c = chapter(3)
rb = cue('Rabu, lima Mei'); yc = Cue(cue('Rabu, lima Mei').i + 3, 6)
c.date(960, 540, 'RABU, 5 MEI', rb.t, yc, 1990); c.shot(c.first, 960, 560, 1.0)
tb = cue('tiga belas buruh menerima'); sp = cue('surat panggilan')
c.print('C05_surat_panggilan.jpg', 2500, 650, 880, tb.t - 0.1, r=-1.5, labels=[('13 BURUH', tb.t, 'red'), ('SURAT PANGGILAN', sp.t)])
c.shot(tb.t, 2500, 700, 1.02)
kd = cue('Kodim nol delapan satu enam'); mk = cue('markas komando militer'); dt = cue('dituduh sebagai penghasut')
c.print('04_kodim_sidoarjo.jpg', 4100, 700, 820, kd.t - 0.15, r=2, labels=[('KODIM 0816 SIDOARJO', kd.t), ('MARKAS MILITER', mk.t)], below=[('TUDUHAN: PENGHASUT MOGOK', dt.t, 'red')])
c.shot(kd.t - 0.2, 4100, 760, 1.02)
pc = cue('Tidak ada pengacara'); sk = cue('Tidak ada serikat')
c.card(4100, 1650, 620, 260, pc.t - 0.2, [('PENGACARA', pc.ts[2], 60, 50, 40), ('SERIKAT', sk.ts[2], 60, 140, 40)], rot=-1.5,
       marks=[('strike', 60, 76, round(tw('PENGACARA', 40, False)), pc.e + 0.1), ('strike', 60, 166, round(tw('SERIKAT', 40, False)), sk.e + 0.1)])
c.shot(pc.t - 0.3, 4100, 1450, 0.95)
pd2 = cue('surat pengunduran diri'); pe = cue('Pemecatan itu'); ps = cue('urusan pesangon')
c.tally(2500, 1650, 13, 0, pd2.t, 0.8, 13, 44); c.title(2500, 1800, 'SURAT PENGUNDURAN DIRI', pd2.t + 0.3, 36)
c.stamp('DIPECAT', pe.t + 0.2, 2500, 1700, -9, 80)
c.title(2500, 1960, 'PESANGON DISELESAIKAN DI KODIM', ps.ts[1], 34)
c.shot(pd2.t - 0.3, 2500, 1780, 1.0)
tt = cue('Marsinah tidak termasuk'); pt = cue('surat protes'); dk = cue('ia mendatangi Kodim')
pm = c.print('01_marsinah.jpg', 1000, 1800, 520, tt.t - 0.1, r=-2, labels=[('MARSINAH', tt.t + 0.1), ('BUKAN SALAH SATU DARI 13', tt.ts[2])])
c.shot(tt.t - 0.2, 1000, 1850, 1.0)
c.card(1000, 2850, 700, 260, pt.t - 0.1, [('SURAT PROTES', pt.t, 50, 50, 44), ('KEPADA: PT CPS', pt.t + 0.6, 50, 140, 30)], rot=2, marks=[('under', 50, 98, round(tw('SURAT PROTES', 44, False)), pt.e + 0.3)])
c.shot(pt.t - 0.2, 1000, 2750, 1.0)
mp, P = c.map('sda', 5600, 2300, 0.5,
    markers=[{'lon': 112.68, 'lat': -7.54, 't': round(dk.t - 0.2, 3)}, {'lon': 112.72, 'lat': -7.45, 't': round(dk.ts[2] + 0.6, 3)}],
    routes=[{'pts': [[112.68, -7.54], [112.72, -7.45]], 't': round(dk.t, 3), 'dur': 0.9, 'curve': 0.25}],
    texts=[{'lon': 112.95, 'lat': -7.33, 'text': 'SELAT  MADURA', 'size': 70}, {'lon': 112.73, 'lat': -7.27, 'text': 'Surabaya', 'size': 56}],
    labels=[dict(lab('PABRIK PT CPS, PORONG', dk.t, 40, 20, 52), lon=112.68, lat=-7.54), dict(lab('KODIM SIDOARJO', dk.ts[2] + 0.6, 40, -80, 52, red=True), lon=112.72, lat=-7.45)])
mx, my = P(112.70, -7.49)
c.shot(dk.t - 0.4, mx, my, 1.25)
pk = cue('sekitar pukul sepuluh, Marsinah menghilang')
c.title(1000, 2280, '± PUKUL 22.00', pk.ts[1], 44, red=True)
c.stamp('HILANG', pk.ts[4], 1000, 1900, -12, 90)
c.shot(pk.t - 0.5, 1000, 1950, 1.0)
ts_ = cue('Tidak ada saksi')
c.print('C06_jalan_malam.jpg', 2600, 3000, 900, ts_.t - 0.1, r=1.5, labels=[('TANPA SAKSI', ts_.ts[2])])
c.shot(ts_.t - 0.2, 2600, 3050, 1.0)
en = cue('enam Mei adalah hari libur'); tj = cue('tujuh Mei, buruh kembali')
c.tape(4300, 2750, '6 MEI: LIBUR WAISAK', en.t, size=30); c.tape(4300, 2930, '7 MEI: BURUH KEMBALI BEKERJA', tj.t, size=30)
c.shot(en.t - 0.2, 4100, 2900, 1.0)
kk = cue('Tempat kerja Marsinah kosong')
c.print('C03_meja_kosong.jpg', 4300, 3900, 860, kk.t - 0.15, r=-2, labels=[('MEJA KERJA MARSINAH', kk.t + 0.1), ('KOSONG', kk.ts[3], 'red')])
c.shot(kk.t - 0.2, 4300, 3950, 1.0)
ty = cue('Tidak ada yang tahu')
c.shot(ty.t, 3600, 2300, 0.33)

# CH4  Gubuk di Wilangan
c = chapter(4)
sb4 = cue('Sabtu, delapan Mei'); yc = Cue(sb4.i + 3, 6)
c.date(960, 540, 'SABTU, 8 MEI', sb4.t, yc, 1990); c.shot(c.first, 960, 560, 1.0)
sk = cue('Sekitar seratus kilometer dari Porong'); dj = cue('Dusun Jegong, Desa Wilangan'); gb4 = cue('Di sebuah gubuk'); kh = cue('kampung halamannya sendiri')
bj = cue('memakan waktu beberapa jam'); th = cue('ditemukan tiga hari kemudian'); bg = cue('Bagaimana ia bisa sampai')
MX, MY, MS = 2300, 900, 0.55
mp, P = c.map('jatim', MX, MY, MS,
    focus=[{'name': 'Jawa Timur', 't': round(sk.t, 3), 'rgb': '196,160,70'}],
    markers=[{'lon': 112.68, 'lat': -7.54, 't': round(sk.ts[4], 3)}, {'lon': 111.73, 'lat': -7.55, 't': round(dj.ts[3], 3)}, {'lon': 111.95, 'lat': -7.62, 't': round(kh.t, 3)}],
    routes=[{'pts': [[112.68, -7.54], [112.2, -7.45], [111.73, -7.55]], 't': round(sk.ts[1], 3), 'dur': 1.8, 'curve': -0.12}],
    texts=[{'lon': 111.4, 'lat': -7.95, 'text': 'JAWA  TIMUR', 'size': 64}, {'lon': 113.3, 'lat': -6.95, 'text': 'MADURA', 'size': 44}],
    labels=[dict(lab('PORONG', sk.ts[4], 30, 20, 44), lon=112.68, lat=-7.54), dict(lab('DUSUN JEGONG, DESA WILANGAN', dj.t, -700, 40, 44, red=True), lon=111.73, lat=-7.55),
            dict(lab('± 100 KM', sk.ts[1] + 0.4, -110, -150, 50), lon=112.2, lat=-7.45), dict(lab('?', sk.ts[1] + 1.2, -30, -150, 90, red=True), lon=112.5, lat=-7.40),
            dict(lab('NGLUNDO (KAMPUNG HALAMAN)', kh.t, 40, 40, 40), lon=111.95, lat=-7.62),
            dict(lab('BEBERAPA JAM PERJALANAN', bj.t, -250, 50, 40), lon=112.3, lat=-7.45), dict(lab('HILANG 5 MEI > DITEMUKAN 8 MEI', th.t, -780, 130, 40, red=True), lon=111.73, lat=-7.55)])
c.shot(sk.t - 0.3, MX + 1056, MY + 594, 1.0)
wx, wy = P(111.73, -7.55)
hut = c.print('C07_gubuk_sawah.jpg', 1300, 2450, 700, gb4.t - 0.1, r=-3, labels=[('GUBUK DI PINGGIR SAWAH', gb4.t + 0.2)])
c.string(hut['_pin'], (wx, wy), gb4.t + 0.5, 0.5, 80)
c.shot(gb4.t - 0.3, (1300 + wx) / 2, (2350 + wy) / 2, 0.75)
c.shot(kh.t - 0.3, (wx + P(111.95, -7.62)[0]) / 2, wy + 20, 1.6)
c.shot(bj.t - 0.3, P(112.2, -7.45)[0], P(112.2, -7.45)[1], 1.1)
rx_, ry_ = P(112.2, -7.50)
c.ellipse(rx_, ry_, 330, 120, bg.t + 0.2)
au = cue('Jasadnya diautopsi dua kali'); p1 = cue('Pertama di'); k2 = cue('Kedua di')
c.print('C08_lorong_rs.jpg', 5500, 650, 860, au.t - 0.1, r=1.5, labels=[('AUTOPSI: 2 KALI', au.ts[2]), ('1. RSUD NGANJUK', p1.t), ('2. RSUD DR. SOETOMO, SURABAYA', k2.t)])
c.shot(au.t - 0.3, 5500, 700, 1.0)
hj = cue('Hasilnya jelas'); tw_ = cue('tidak meninggal secara wajar'); pb = cue('penyiksaan berat'); lp = cue('luka parah'); ks = cue('tanda-tanda kekerasan seksual')
c.card(5500, 1750, 900, 440, hj.t - 0.1, [('HASIL AUTOPSI', hj.t, 50, 40, 40), ('TIDAK WAJAR', tw_.ts[3], 50, 130, 34), ('PENYIKSAAN BERAT', pb.t, 50, 200, 34),
       ('LUKA PARAH', lp.t, 50, 270, 34), ('TANDA KEKERASAN SEKSUAL', ks.ts[1], 50, 340, 34)], rot=-1, marks=[('under', 50, 170, round(tw('TIDAK WAJAR', 34, False)), tw_.e)])
c.shot(hj.t - 0.3, 5500, 1750, 1.05)
dmk = cue('Ia dimakamkan')
c.print('15_makam.jpg', 7300, 750, 820, dmk.t - 0.1, r=-2, labels=[('MAKAM MARSINAH', dmk.ts[1]), ('NGLUNDO, NGANJUK', dmk.ts[1] + 0.8)])
c.shot(dmk.t - 0.3, 7300, 800, 1.02)
tj4 = cue('turun ke jalan')
c.print('06_demo_marsinah.jpg', 7300, 1900, 820, tj4.t - 0.6, r=2, labels=[('BURUH, MAHASISWA, AKTIVIS', tj4.t)])
c.shot(tj4.t - 0.6, 7300, 1950, 1.02)
hr = cue('Human Rights Watch'); am = cue('Amnesty International'); ln = cue('menekan pemerintah Indonesia'); sm = cue('menjadi simbol'); pl = cue('menemukan pelakunya')
c.tape(9000, 900, 'HUMAN RIGHTS WATCH', hr.t, size=34); c.tape(9000, 1060, 'AMNESTY INTERNATIONAL', am.t, size=34)
c.title(9000, 1260, 'TEKANAN INTERNASIONAL', ln.t, 40, red=True)
c.title(9000, 1500, 'SIMBOL', sm.ts[1], 90)
c.title(9000, 1750, 'PELAKU: ?', pl.ts[1], 44, red=True)
c.shot(hr.t - 0.3, 9000, 1050, 1.05); c.shot(sm.t - 0.3, 9000, 1500, 1.0)
c.shot(pl.t + 0.2, 6500, 1600, 0.4)

# CH5  Para Tersangka
c = chapter(5)
tg = cue('tiga puluh September'); yc = Cue(tg.i + 3, 6); tt5 = cue('tim terpadu')
c.date(960, 540, '30 SEPTEMBER', tg.t, yc, 1990); c.tape(960, 900, 'TIM TERPADU JAWA TIMUR', tt5.t, size=30); c.shot(c.first, 960, 600, 1.0)
dd = cue('ditangkap secara diam-diam'); ps5 = cue('pemilik dan staf'); im5 = cue('intel militer'); ph5 = cue('Prosedur hukumnya'); dkr = cue('dikritik oleh lembaga')
c.stamp('DITANGKAP', dd.t + 0.1, 2700, 560, -6, 90)
c.title(2700, 760, 'PEMILIK & STAF PT CPS', ps5.t, 46)
c.title(2700, 900, 'OLEH INTEL MILITER, BUKAN POLISI', im5.t, 34, red=True)
c.title(2700, 1040, 'PROSEDUR HUKUM: TIDAK JELAS', ph5.t, 38)
c.title(2700, 1180, 'DIKRITIK LEMBAGA HAM', dkr.t, 36)
c.shot(dd.t - 0.3, 2700, 850, 1.0)
sy5 = cue('Salah satu yang ditangkap'); yd = cue('Yudi Susanto, pemilik'); mu = cue('Mutiari'); vp = cue('versi penyidik')
BX, BY = 4800, 1150
c.card(BX, BY, 360, 130, sy5.t, [('PT CPS', sy5.t + 0.1, 70, 34, 50)], dark=True, rot=1)
c.card(BX - 650, BY - 520, 560, 200, yd.t - 0.1, [('YUDI SUSANTO', yd.t, 40, 50, 40), ('PEMILIK PT CPS', yd.ts[2], 40, 120, 28)], rot=-2, pin=True)
c.card(BX + 650, BY - 520, 480, 200, mu.t - 0.1, [('MUTIARI', mu.t, 40, 50, 40), ('STAF PABRIK', mu.t + 0.5, 40, 120, 28)], rot=2.5, pin=True)
c.string((BX - 650, BY - 610), (BX - 60, BY - 60), yd.t + 0.6, 0.4, 50); c.string((BX + 650, BY - 610), (BX + 60, BY - 60), mu.t + 0.6, 0.4, 50)
c.title(BX, BY + 170, 'VERSI PENYIDIK: DIRENCANAKAN PERUSAHAAN', vp.t, 34, red=True)
c.shot(sy5.t - 0.3, BX, BY - 200, 0.9)
pg5 = cue('kasus ini dibawa ke pengadilan'); vb = cue('Para terdakwa divonis bersalah'); tb5 = cue('dihukum tujuh belas tahun'); eh = cue('antara empat hingga dua belas'); ks5 = cue('Kasus seolah selesai')
c.print('C09_ruang_sidang.jpg', 6900, 700, 860, pg5.t - 0.1, r=-1.5, labels=[('PENGADILAN, 1994', pg5.ts[4])])
s08 = c.print('08_sidang_1994.jpg', 7700, 1250, 560, vb.t - 0.1, r=4, labels=[('SIDANG KASUS MARSINAH', vb.t + 0.2)])
c.stamp('BERSALAH', vb.ts[2] + 0.2, 7700, 1350, -8, 70)
c.shot(pg5.t - 0.3, 6900, 750, 1.0); c.shot(vb.t - 0.3, 7400, 1050, 0.9)
c.title(6700, 1830, 'YUDI SUSANTO', tb5.t - 0.3, 36)
c.num(6700, 2020, [(tb5.ts[1], 0), (tb5.ts[1] + 0.8, 17)], suffix=' TAHUN', size=150)
c.title(6700, 2250, 'STAF: 4 - 12 TAHUN', eh.t, 40)
c.title(6700, 2400, 'KASUS SELESAI?', ks5.t, 44, red=True)
c.shot(tb5.t - 0.4, 6800, 2100, 1.0)
mp5 = cue('mencabut pengakuan'); dp5 = cue('dipaksa, bahkan disiksa'); rk = cue('rekayasa'); sm5 = cue('saksi mahkota'); yt = cue('yaitu terdakwa')
c.card(9000, 850, 760, 330, mp5.t - 0.1, [('PENGAKUAN TERDAKWA', mp5.t, 50, 50, 36), ('DIPAKSA, DISIKSA?', dp5.t, 50, 140, 34, 'red'), ('(MENURUT TERDAKWA)', dp5.e + 0.2, 50, 220, 26)],
       rot=1.2, marks=[('strike', 50, 74, round(tw('PENGAKUAN TERDAKWA', 36, False)), mp5.e)])
c.title(9000, 1150, 'REKAYASA? (KATA PENGACARA)', rk.t, 34, red=True)
c.shot(mp5.t - 0.3, 9000, 950, 1.0)
c.card(9000, 1700, 900, 220, sm5.t - 0.1, [('SAKSI MAHKOTA', sm5.t, 50, 40, 40), ('TERDAKWA BERSAKSI MELAWAN TERDAKWA LAIN', yt.t, 50, 120, 22)], rot=-1)
c.shot(sm5.t - 0.3, 9000, 1650, 1.0)
ad = cue('hakim agung Adi Andojo')
c.print('10_adi_andojo.jpg', 10600, 1000, 520, ad.t - 0.1, r=2.5, labels=[('ADI ANDOJO', ad.ts[2]), ('HAKIM AGUNG', ad.t + 0.1)])
c.shot(ad.t - 0.3, 10600, 1050, 1.02)
ml = cue('malam lima Mei')
c.card(10600, 2000, 560, 140, ml.t - 0.1, [('5 MEI 1993, MALAM', ml.ts[1], 40, 40, 40, 'bare')], dark=True, rot=-2)
c.ellipse(10600, 2000, 340, 110, ml.e + 0.2)
c.shot(ml.t - 0.4, 10600, 1900, 1.1)

# CH6  Bebas
c = chapter(6)
bd = cue('mengajukan banding'); db = cue('dinyatakan bebas')
c.tape(960, 430, 'PENGADILAN TINGGI', bd.t, size=36); c.stamp('BEBAS', db.ts[1], 960, 640, -9, 110); c.shot(c.first, 960, 540, 1.0)
ma = cue('lalu sampai ke Mahkamah Agung'); tm6 = cue('tiga Mei seribu sembilan ratus sembilan puluh lima'); yc = Cue(tm6.i + 2, 6); tp6 = cue('Tepat dua tahun')
c.print('09_mahkamah_agung.jpg', 2700, 650, 860, ma.t + 0.35, r=1.5, labels=[('MAHKAMAH AGUNG, JAKARTA', ma.ts[4])])
c.shot(ma.t, 2700, 700, 1.02)
c.date(2700, 1650, '3 MEI', tm6.t, yc, 1993); c.title(2700, 1980, 'TEPAT 2 TAHUN SETELAH MOGOK', tp6.t, 40)
c.shot(tm6.t - 0.3, 2700, 1750, 1.0)
mm = cue('Mahkamah Agung memutuskan'); tb6 = cue('tidak terbukti merencanakan'); dd6 = cue('dibebaskan dari segala dakwaan')
c.card(4600, 850, 940, 460, mm.t - 0.1, [('PUTUSAN MAHKAMAH AGUNG', mm.t, 50, 40, 38), ('3 MEI 1995', mm.t + 0.6, 50, 110, 30), ('TIDAK TERBUKTI', tb6.t, 50, 200, 40),
       ('BEBAS DARI SEGALA DAKWAAN', dd6.t, 50, 300, 40, 'red')], rot=-1.2, marks=[('under', 50, 244, round(tw('TIDAK TERBUKTI', 40, False)), tb6.e)])
c.shot(mm.t - 0.3, 4600, 880, 1.0)
mb = cue('akhir dari mimpi buruk'); pp = cue('penantian yang panjang')
c.title(4600, 1300, 'TERDAKWA: AKHIR MIMPI BURUK', mb.t, 36); c.title(4600, 1430, 'KELUARGA: PENANTIAN PANJANG', pp.t, 36, red=True)
c.shot(mb.t - 0.3, 4600, 1150, 0.9)
mng = cue('menangkap, mengadili, dan menghukum'); tbb = cue('tidak terbukti bersalah'); mb6 = cue('masih bebas')
c.card(6500, 850, 640, 340, mng.t - 0.1, [('DITANGKAP', mng.t, 60, 40, 40), ('DIADILI', mng.ts[1], 60, 130, 40), ('DIHUKUM', mng.ts[3], 60, 220, 40)], rot=1.5,
       marks=[('strike', 60, 66, round(tw('DITANGKAP', 40, False)), tbb.t), ('strike', 60, 156, round(tw('DIADILI', 40, False)), tbb.t + 0.25), ('strike', 60, 246, round(tw('DIHUKUM', 40, False)), tbb.t + 0.5)])
c.title(6500, 1200, 'PEMBUNUH SEBENARNYA: MASIH BEBAS', mb6.t, 36, red=True)
c.shot(mng.t - 0.3, 6500, 950, 1.0)
jb = cue('Jika bukan mereka'); km = cue('Ke malam lima Mei di Sidoarjo')
pm = c.print('01_marsinah.jpg', 5900, 2100, 380, jb.t - 0.1, r=-3, labels=[('MARSINAH', jb.t + 0.2)])
c.card(7000, 2050, 300, 300, jb.t + 0.3, [('?', jb.t + 0.5, 95, 40, 200, 'bare')], dark=True, rot=3, pin=True)
c.string(pm['_pin'], (7000, 1910), jb.t + 0.8, 0.45, 70)
c.title(6450, 2480, 'MALAM 5 MEI, SIDOARJO', km.ts[2], 40)
c.shot(jb.t - 0.3, 6450, 2150, 0.95)
ka = cue('keterlibatan aparat keamanan'); tpd = cue('tidak pernah dibuktikan'); ta = cue('Tidak ada satu pun aparat')
c.title(8600, 850, 'DUGAAN: KETERLIBATAN APARAT', ka.t - 0.35, 40, red=True)
c.title(8600, 1000, 'TIDAK PERNAH DIBUKTIKAN', tpd.t, 44)
c.tape(8600, 1200, 'APARAT YANG DIADILI: 0', ta.t, size=36)
c.shot(ka.t - 0.4, 8600, 1000, 1.0)
pj = cue('Penyelidikan berjalan di tempat'); y97 = cue('seribu sembilan ratus sembilan puluh tujuh'); dt6 = cue('dilaporkan ditutup'); tpd2 = cue('tidak pernah ditemukan')
c.print('C10_berkas.jpg', 8600, 2200, 860, pj.t - 0.1, r=-1.5, labels=[('BERKAS KASUS MARSINAH', pj.t + 0.2), ('1997', y97.t)])
c.stamp('KASUS DITUTUP', dt6.ts[1], 8650, 2300, -8, 72)
c.title(8600, 2750, 'PELAKU: TIDAK PERNAH DITEMUKAN', tpd2.t, 38, red=True)
c.shot(pj.t - 0.3, 8600, 2250, 1.0); c.shot(tpd2.t - 0.2, 8600, 2450, 0.85)

# CH7  Pahlawan Tanpa Jawaban
c = chapter(7)
t98 = cue('Tahun seribu sembilan ratus sembilan puluh delapan'); yc = Cue(t98.i + 1, 6); obr = cue('Orde Baru runtuh'); rf = cue('Reformasi membuka'); tg7 = cue('tetap gelap')
c.date(960, 540, 'REFORMASI', t98.t, yc, 1995); c.shot(c.first, 960, 560, 1.0)
c.print('11_reformasi_1998.jpg', 2700, 650, 920, obr.t - 0.1, r=-1.5, labels=[('MEI 1998', obr.t + 0.1), ('ORDE BARU RUNTUH', obr.ts[2])], below=[('KASUS MARSINAH: TETAP GELAP', tg7.t, 'red')])
c.shot(obr.t - 0.3, 2700, 720, 1.0)
sbm = cue('Setiap bulan Mei'); hb = cue('Hari Buruh'); pu = cue('puisi, lagu, dan pentas teater')
c.print('12_poster_mayday.jpg', 4500, 650, 860, sbm.t - 0.1, r=2, labels=[('SETIAP MEI', sbm.ts[2]), ('HARI BURUH', hb.t)])
c.shot(sbm.t - 0.3, 4500, 700, 1.0)
c.tape(4100, 1500, 'PUISI', pu.t, size=34); c.tape(4500, 1560, 'LAGU', pu.ts[1], size=34); c.tape(4950, 1500, 'PENTAS TEATER', pu.ts[4], size=34)
c.shot(pu.t - 0.3, 4500, 1250, 0.9)
items = [('DESAKAN KE KOMNAS HAM', cue('Komnas ham berkali-kali didesak')), ('PEMERINTAH BERGANTI', cue('Pemerintah demi pemerintah berganti')),
         ('JANJI DEMI JANJI', cue('Janji demi janji diucapkan')), ('TERSANGKA BARU: TIDAK ADA', cue('tidak ada tersangka baru'))]
xs = [2000, 2680, 3360, 4040]
for (text, q), x in zip(items, xs):
    c.pin(x, 2260, q.t - 0.15); c.tape(x, 2400, text, q.t, red=text.startswith('TERSANGKA'), size=26)
for k in range(3): c.string((xs[k], 2260), (xs[k + 1], 2260), items[k + 1][1].t - 0.15, 0.4, 40)
c.shot(items[0][1].t - 0.3, 2350, 2400, 1.15); c.shot(items[2][1].t - 0.3, 3700, 2400, 1.15)
y25 = cue('sepuluh November dua ribu dua puluh lima'); yc = Cue(y25.i + 2, 5); isn = cue('Di Istana Negara'); pn = cue('gelar Pahlawan Nasional'); bp = cue('buruh pertama')
c.date(6500, 540, '10 NOVEMBER', y25.t, yc, 1998); c.shot(y25.t - 0.3, 6500, 600, 1.0)
c.print('13_pahlawan_2025.jpg', 6500, 1600, 880, isn.t - 0.1, r=-1.5, labels=[('ISTANA NEGARA', isn.ts[2]), ('PAHLAWAN NASIONAL', pn.ts[1], 'red')], below=[('BURUH PERTAMA PENERIMA GELAR', bp.t)])
c.shot(isn.t - 0.3, 6500, 1650, 1.0)
mw = cue('Marsini dan Wijiyati'); bs = cue('belum selesai')
c.print('14_keluarga.jpg', 8300, 1550, 860, mw.t - 0.1, r=2, labels=[('MARSINI & WIJIYATI', mw.t + 0.1), ('ATAS NAMA KELUARGA', mw.e + 0.3)], below=[('KEADILAN: BELUM SELESAI', cue('perjuangan mencari keadilan').t, 'red')])
c.shot(mw.t - 0.3, 8300, 1600, 1.0)
nk = cue('Negara kini menyebutnya pahlawan'); sy7 = cue('Siapa yang membunuhnya'); r55 = cue('lima ratus lima puluh rupiah sehari'); ny = cue('dengan nyawanya'); bt = cue('berkasnya masih terbuka')
fin = c.print('01_marsinah.jpg', 10300, 900, 600, nk.t - 0.1, r=1.5, labels=[('MARSINAH', nk.t + 0.1), ('1969 - 1993', nk.t + 0.5), ('PAHLAWAN NASIONAL', nk.ts[3], 'red')])
c.title(10300, 1500, 'PELAKU: ?', sy7.ts[2], 48, red=True)
c.shot(nk.t + 0.1, 10300, 960, 0.9)
c.num(10300, 1800, [(r55.t, 0), (r55.t + 0.9, 550)], prefix='Rp', suffix=' / HARI', size=120)
c.ellipse(10300, 1800, 520, 110, ny.t)
c.shot(r55.t - 0.4, 10300, 1450, 0.85)
c.stamp('BELUM TERPECAHKAN', bt.t + 0.2, 10300, 1150, -8, 70)
c.shot(bt.t, 10300, 1300, 0.78)

# =====================================================================================
def camera(ch, start, end):
    sh = sorted(ch.shots); keys = [{'t': start, 'x': sh[0][1], 'y': sh[0][2], 'z': sh[0][3]}]; land = start; px, py, pz = sh[0][1:]; flip = 1; whips = []
    for (t, x, y, z) in sh[1:]:
        dist = math.hypot(x - px, y - py); far = dist > 1100 or abs(z - pz) > 0.35
        glide = 0.9 if far else 0.65
        g0 = max(land + 0.3, t - glide + 0.15); g1 = max(t + 0.15, g0 + 0.5)
        hold = g0 - land; zp = pz * (1 + min(0.06, 0.012 * hold)) if pz >= 0.7 else pz * (1 + min(0.04, 0.008 * hold))
        keys.append({'t': round(g0, 3), 'x': round(px), 'y': round(py), 'z': round(zp, 4)})
        if far:
            keys.append({'t': round((g0 + g1) / 2, 3), 'x': round((px + x) / 2), 'y': round((py + y) / 2), 'z': round(max(0.3, min(zp, z) * (0.62 if dist > 2500 else 0.75)), 4), 'r': 1.4 * flip}); flip = -flip
        keys.append({'t': round(g1, 3), 'x': round(x), 'y': round(y), 'z': z})
        if dist > 250: whips.append((g0 + 0.05, -16 if far else -19))
        land, px, py, pz = g1, x, y, z
    keys.append({'t': round(end, 3), 'x': round(px), 'y': round(py), 'z': round(pz * (1 + min(0.06, 0.012 * (end - land))), 4)})
    # keep strictly increasing
    out = []
    for k in keys:
        if out and k['t'] <= out[-1]['t'] + 0.02: k['t'] = round(out[-1]['t'] + 0.05, 3)
        out.append(k)
    return out, whips

def shift(o, off):
    if isinstance(o, dict): return {k: (round(v - off, 3) if k in ('t', 't0', 't2', 'dayT') and isinstance(v, (int, float)) else shift(v, off)) for k, v in o.items() if not k.startswith('_') and v is not None}
    if isinstance(o, list):
        return [shift(v, off) for v in o]
    return o

chapters = []; ev = {}; sfx = []; n = 0  # projector bed removed at the viewer's request (heard as background music)
def addtype(l, base):
    global n; n += 1; ev[f'ty{n}'] = {'kind': 'type', 't': round(base + l['t'], 3), 'text': l['text'], 'cps': l['cps'], 'ding': len(l['text']) > 14}
for k, ch in enumerate(CHS):
    st, en = STARTS[k], ENDS[k]
    cam, whips = camera(ch, st, en)
    # a year roll must land before the camera leaves its card
    for e in ch.els:
        if e['k'] != 'date': continue
        prev = None
        for kk in cam:
            if kk['t'] > e['t'] + 0.3 and prev and (abs(kk['x'] - prev['x']) > 40 or abs(kk['y'] - prev['y']) > 40):
                lim = prev['t'] - 0.8
                if e['t2'] > lim: print(f"clamp roll {ch.id} {e['from']}->{e['to']}: t2 {e['t2']:.2f} -> {max(e['t'] + 0.6, lim):.2f}"); e['t2'] = round(max(e['t'] + 0.6, lim), 3)
                break
            prev = kk
    els = []
    for e in ch.els:
        e2 = shift(e, st)
        if e['k'] == 'num': e2['pts'] = [[round(t - st, 3), v] for t, v in e['pts']]
        els.append(e2)
    chapters.append({'id': ch.id, 'start': st, 'dur': round(en - st, 3), 'desk': [12000, 5000], 'cam': shift(cam, st), 'shakes': [round(s - st, 3) for s in ch.shakes], 'els': els})
    if k > 0: sfx.append({'t': round(st, 3), 'name': 'flash', 'gain': -14})
    for t, gdb in whips: sfx.append({'t': round(t, 3), 'name': 'whip', 'gain': gdb})
    for e in ch.els:
        K = e['k']
        if K == 'print':
            sfx.append({'t': round(e['t0'] - 0.04, 3), 'name': 'paper', 'gain': -15})
            for l in e['labels']: addtype(l, 0)
            for ci in e['circles']: sfx.append({'t': ci['t'], 'name': 'pen', 'gain': -15})
        elif K == 'card':
            sfx.append({'t': round(e['t0'] - 0.03, 3), 'name': 'paper', 'gain': -17})
            for l in e['lines']: addtype(l, 0)
            for m in e['marks'] + e['circles']: sfx.append({'t': m['t'], 'name': 'pen', 'gain': -15})
        elif K == 'label': addtype(e['lab'], 0)
        elif K == 'date':
            addtype({'text': e['day'], 't': e['dayT'], 'cps': 16}, 0)
            steps = e['to'] - e['from']
            if steps <= 40: n += 1; ev[f'ro{n}'] = {'kind': 'roll', 't': e['t'], 't2': e['t2'], 'from': e['from'], 'to': e['to']}
            else:
                for i in range(14): sfx.append({'t': round(e['t'] + (e['t2'] - e['t']) * (1 - math.sqrt(1 - i / 13)), 3), 'name': 'tick', 'gain': -20})
                sfx.append({'t': e['t2'], 'name': 'beep', 'gain': -24})
            sfx.append({'t': round(e['t2'] + 0.02, 3), 'name': 'stamp', 'gain': -16})
        elif K == 'num':
            for (a, va), (b, vb) in zip(e['pts'], e['pts'][1:]):
                if va == vb: continue
                for i in range(12): sfx.append({'t': round(a + (b - a) * (1 - math.sqrt(1 - i / 11)), 3), 'name': 'tick', 'gain': -21})
                sfx.append({'t': round(b, 3), 'name': 'beep', 'gain': -24})
        elif K == 'tally':
            for i in range(10): sfx.append({'t': round(e['t'] + e['dur'] * i / 10, 3), 'name': 'pen', 'gain': -22})
        elif K == 'stamp': sfx.append({'t': round(e['t'] - 0.02, 3), 'name': 'stamp', 'gain': -11})
        elif K == 'string': sfx.append({'t': e['t'], 'name': 'string', 'gain': -15})
        elif K == 'pin': sfx.append({'t': e['t'], 'name': 'pin', 'gain': -18})
        elif K == 'pen': sfx.append({'t': e['circle']['t'], 'name': 'pen', 'gain': -15})
        elif K == 'map':
            for mk in e.get('markers', []): sfx.append({'t': mk['t'], 'name': 'beep', 'gain': -24})
            for r in e.get('routes', []): sfx.append({'t': r['t'], 'name': 'pen', 'gain': -18})
            for l in e.get('labels', []): addtype(l, 0)
sfx.sort(key=lambda s: s['t'])
json.dump({'fps': 30, 'duration': DUR, 'chapters': chapters}, open(f'{SRC}/scenes.json', 'w'))
json.dump({'fps': 30, 'duration': DUR, 'ev': ev, 'sfx': sfx}, open(f'{SRC}/timeline.json', 'w'), indent=0)
print('chapters', [(c['id'], c['start'], c['dur'], len(c['els'])) for c in chapters]); print('ev', len(ev), 'sfx', len(sfx), 'duration', DUR)
