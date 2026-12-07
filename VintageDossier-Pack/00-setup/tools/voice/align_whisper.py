#!/usr/bin/env python3
"""Multilingual forced-ish alignment (for non-English narration, e.g. Indonesian).
usage: align_whisper.py audio.wav script.txt out.json [--lang id] [--model small]
Transcribes with faster-whisper (word timestamps), then maps every SCRIPT word onto the recognised words with a
sequence match (normalised text). Unmatched script words are interpolated between matched neighbours.
Output: [{word,start,end,matched}] in script order (same format as align.py, plus 'matched')."""
import sys, re, json, difflib, argparse
ap = argparse.ArgumentParser(); ap.add_argument('wav'); ap.add_argument('script'); ap.add_argument('out')
ap.add_argument('--lang', default='id'); ap.add_argument('--model', default='small')
a = ap.parse_args()
from faster_whisper import WhisperModel

norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
script_words = [w for w in re.findall(r"[^\s]+", open(a.script).read())]
sw = [norm(w) for w in script_words]
init = ' '.join(script_words[:120])  # vocabulary hint (names) for the decoder
m = WhisperModel(a.model, device='cpu', compute_type='int8')
# decode with ffmpeg ourselves (avoids PyAV version issues inside faster-whisper)
import subprocess, numpy as np
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.wav, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
segs, info = m.transcribe(audio,language=a.lang, word_timestamps=True, beam_size=5, vad_filter=False,
                          initial_prompt=init, condition_on_previous_text=True)
rec = []
for s in segs:
    for w in s.words or []:
        for part in re.findall(r"[^\s]+", w.word):  # whisper words may contain hyphens etc.
            rec.append((norm(part), w.start, w.end))
    print(f'{s.end:7.1f}s', end='\r', flush=True)
rw = [r[0] for r in rec]
res = [None] * len(sw)
sm = difflib.SequenceMatcher(None, sw, rw, autojunk=False)
for blk in sm.get_matching_blocks():
    for k in range(blk.size):
        r = rec[blk.b + k]; res[blk.a + k] = [r[1], r[2], True]
# fuzzy pass for replaced spans of equal length
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'replace' and (i2 - i1) == (j2 - j1):
        for k in range(i2 - i1):
            if difflib.SequenceMatcher(None, sw[i1 + k], rw[j1 + k]).ratio() >= 0.6:
                r = rec[j1 + k]; res[i1 + k] = [r[1], r[2], True]
# interpolate the rest (proportional to character count between anchors)
known = [i for i, r in enumerate(res) if r]
if not known: sys.exit('no words matched')
for i in range(len(res)):
    if res[i]: continue
    lo = max([k for k in known if k < i], default=None); hi = min([k for k in known if k > i], default=None)
    t0 = res[lo][1] if lo is not None else 0.0; t1 = res[hi][0] if hi is not None else (rec[-1][2])
    a0 = lo + 1 if lo is not None else 0; b0 = hi if hi is not None else len(res)
    span = sw[a0:b0]; tot = sum(max(1, len(x)) for x in span) or 1
    pos = sum(max(1, len(x)) for x in sw[a0:i])
    st = t0 + (t1 - t0) * pos / tot; en = t0 + (t1 - t0) * (pos + max(1, len(sw[i]))) / tot
    res[i] = [st, en, False]
out = [{'word': script_words[i], 'start': round(r[0], 3), 'end': round(r[1], 3), 'matched': r[2]} for i, r in enumerate(res)]
json.dump(out, open(a.out, 'w'), indent=1, ensure_ascii=False)
mt = sum(1 for o in out if o['matched'])
print(f'\n{len(out)} script words, {mt} matched ({100*mt/len(out):.1f}%), recognised {len(rec)}, last end {out[-1]["end"]}s')
