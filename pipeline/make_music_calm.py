"""Musik latar orisinal (piano + pad ambient), tenang, bebas hak cipta.
Pakai: python make_music_calm.py <detik> <out.wav> <seed>"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
dur, out, seed = float(sys.argv[1]), sys.argv[2], int(sys.argv[3])
rng = np.random.default_rng(seed); SR = 44100; N = int(dur * SR) + SR * 4
mix = np.zeros((N, 2))
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
# progresi akor (minor/mayor lembut), dipilih acak oleh seed
keys = [57, 55, 52, 60, 50]; root = keys[seed % len(keys)]
progs = [[0, 8, 3, 10], [0, 5, 8, 7], [0, 3, 8, 5], [0, 10, 8, 7], [0, 8, 5, 10]]
prog = progs[rng.integers(len(progs))]
qual = lambda d: [0, 3, 7, 10] if d in (0, 5) else [0, 4, 7, 11]
bar = 60 / float(rng.uniform(54, 64)) * 4  # detik per birama
pad_t = np.arange(int(bar * 2 * SR)) / SR
def pad(freqs, length):
    t = np.arange(length) / SR; s = np.zeros(length)
    for f in freqs:
        for det in (-0.12, 0.0, 0.11):
            s += np.sin(2 * np.pi * f * (1 + det / 100) * t + rng.uniform(0, 6.28))
            s += 0.3 * np.sin(2 * np.pi * 2 * f * t)
    env = np.minimum(1, np.minimum(t / 1.8, (t[-1] - t) / 1.8 + 1e-3))
    return s * env / (len(freqs) * 3)
def piano(f, length=int(4.5 * SR)):
    t = np.arange(length) / SR; s = np.zeros(length)
    for h, a in [(1, 1), (2, 0.45), (3, 0.22), (4, 0.1), (5, 0.05)]:
        s += a * np.exp(-t * (0.9 + 0.6 * h)) * np.sin(2 * np.pi * f * h * (1 + 0.0004 * h * h) * t)
    return s * np.minimum(1, t / 0.006)
pos = 0.0; i = 0
while pos < dur + 2:
    deg = prog[i % len(prog)]; base = root + deg - 12
    chord = [mtof(base + q) for q in qual(deg)]
    L = int(bar * 2 * SR); a = int(pos * SR)
    if a >= N: break
    p = pad(chord, L + int(2 * SR)); e = min(N, a + len(p)); mix[a:e, 0] += 0.5 * p[:e - a]; mix[a:e, 1] += 0.5 * p[:e - a][::-1][::-1]
    scale = [root + 12 + x for x in (0, 2, 3, 5, 7, 8, 10, 12, 14, 15)]
    for b in range(8):  # melodi piano jarang
        if rng.random() < 0.55:
            n = rng.choice(scale + [root + 12 + q + deg for q in qual(deg)])
            st = int((pos + b * bar / 4 + rng.uniform(-0.03, 0.03)) * SR); st = max(0, st)
            nt = piano(mtof(n)) * rng.uniform(0.18, 0.3); e2 = min(N, st + len(nt))
            if st >= N: continue
            pan = rng.uniform(0.3, 0.7)
            mix[st:e2, 0] += nt[:e2 - st] * (1 - pan); mix[st:e2, 1] += nt[:e2 - st] * pan
    bn = piano(mtof(base - 12), int(6 * SR)) * 0.25; e3 = min(N, a + len(bn))
    mix[a:e3] += bn[:e3 - a, None]
    pos += bar * 2; i += 1
# reverb sederhana (multi-tap feedback)
rev = np.zeros_like(mix)
for d, g in [(0.031, .5), (0.047, .45), (0.071, .4), (0.113, .35), (0.167, .3), (0.241, .25)]:
    k = int(d * SR); rev[k:] += g * mix[:-k]
rev = sosfilt(butter(2, 3500, fs=SR, output="sos"), rev, axis=0)
mix = mix + 0.6 * rev
mix = sosfilt(butter(2, 40, "hp", fs=SR, output="sos"), mix, axis=0)
mix = mix[: int(dur * SR)]
fade = int(4 * SR); mix[:fade] *= np.linspace(0, 1, fade)[:, None]; mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix /= np.max(np.abs(mix)) + 1e-9; mix *= 0.7
wavfile.write(out, SR, (mix * 32767).astype(np.int16))
print("ok", out, dur, "s seed", seed)
