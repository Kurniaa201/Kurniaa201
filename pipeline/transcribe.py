"""Transkripsi voiceover -> JSON timestamp per kata (faster-whisper).
Pakai: python transcribe.py voice.wav words.json [model]"""
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
model = WhisperModel(sys.argv[3] if len(sys.argv) > 3 else "medium", device="cpu", compute_type="int8")
pcm = subprocess.run(["ffmpeg","-v","error","-i",src,"-f","f32le","-ac","1","-ar","16000","-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.float32)
segs, info = model.transcribe(audio, language="id", word_timestamps=True, beam_size=5,
                              vad_filter=False, condition_on_previous_text=False)
words = []
for s in segs:
    for w in s.words:
        words.append({"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)})
    print(f"{s.end:7.1f}s {s.text[:70]}", flush=True)
json.dump(words, open(out, "w"), ensure_ascii=False)
print("kata:", len(words))
