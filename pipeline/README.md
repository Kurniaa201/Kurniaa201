# Pipeline video Stoikisme

Siapkan di sesi baru:
```bash
python3 -m venv venv && ./venv/bin/pip install faster-whisper scipy numpy pillow
cd video && npm install
```

Langkah per video (contoh v7):
1. Gabung voiceover (jeda 0,9 dtk):
   `ffmpeg -i b1.mp3 -i b2.mp3 -filter_complex "anullsrc=r=44100:cl=mono:d=0.9[g];[0:a]aresample=44100[a0];[1:a]aresample=44100[a1];[a0][g][a1]concat=n=3:v=0:a=1[o]" -map "[o]" voice.wav`
2. Transkripsi per kata: `venv/bin/python pipeline/transcribe.py voice.wav words.json medium`
3. Musik: `venv/bin/python pipeline/make_music_calm.py <detik+6> music.wav <seed>`
4. Gambar Met: `met_catalog.py` → `met_pool.py` (filter) → `contact_sheet.py` (tinjau) → `met_fetch.py picks.txt video/public/img`
5. Isi `projects/parts-vN.json` (naskah, jangkar adegan tematik per frasa, kartu bab, pool gambar).
6. `python pipeline/build_timeline.py projects/parts-vN.json video/src/timeline.json`
   (subtitle = teks naskah yang diselaraskan ke timestamp Whisper, jadi ejaan otomatis benar)
7. Salin voice.wav & music.wav ke `video/public/`, lalu render:
   `cd video && npx remotion render src/index.ts StoicVideo out/vN.mp4 --crf=20`
8. Normalisasi audio −17 LUFS & versi kirim CRF 28 / AAC 160k (≤400 MiB).
9. Thumbnail: tambah varian di `BAR` (src/Thumbnail.tsx), `npx remotion still src/index.ts Thumbnail out/x.png --props='{"variant":"x"}'`, lalu scale 1280×720 JPG.
