# STATUS: marsinah-1993
Current stage: **Stage 7 - Delivered** (waiting for change requests)
Language: viewer writes Indonesian. Narration: Indonesian.
## Decisions
- Topic: Kasus Marsinah (1993), chosen from Stage 1 round 2 (#10)
- Length: option 5 = 10 min. Indonesian is read slower (~130 words/min), so script targets ~1350 spoken words instead of 1500
- Stage 7 note: bundled aligner (pocketsphinx en-us) is English-only -> use a multilingual aligner (e.g. faster-whisper word timestamps, Indonesian) or the silence-map fallback
- Map: yes after all (Porong -> Kodim -> Wilangan, East Java)
## Files
- research.md
- script.md (1226 words written / 1350 spoken)
- script_spoken.txt
- vo-instructions.md
- assets.md (15 download + 11 AI = 26 images)
## Stage 3 menu (render estimate = 0.083 s/frame x 30 x seconds; heavy scenes up to ~2x)
1) 2 min ~5 min render · 2) 3 min ~8 · 3) 5 min ~13 · 4) 8 min ~20 · 5) 10 min ~25 · 6) 12 min ~30 · 7) 15 min ~38 · 8) 20 min ~50

## Stage 6 - received (in/, not committed: press photos + audio)
- Voiceover: vo.mp3 (ElevenLabs, 10:47, mono 44.1 kHz, mean -26.8 dB)
- B received 15/15: 01-15. Only 02 >= 1000 px; others 200-729 px (soft). 07 has a "datatempo" watermark.
- C (AI) received 11/11 (batch 2), all 1264x848
- 07_yudi_susanto: SKIPPED by viewer (watermark) -> typed name card instead
- Batch 2 voiceover identical to batch 1

## Stage 7 - build
- Plan: plan.md; generator plan.py (run from pack root) -> engine/public/marsinah/scenes.json + timeline.json
- VO trimmed 647.7 -> 585.2 s (vo/voiceover-trimmed.wav); alignment faster-whisper small id (84 % matched)
- Mix: engine/public/marsinah/mix.wav, loudnorm -17.2 LUFS, TP -1.4 dBTP
- Render: render_long.sh Marsinah, 60 s chunks in 99-exports/.chunks_Marsinah (resumable; delete a chunk to redo it)
- Exports: 99-exports/marsinah-1993.mp4, marsinah-1993-voiceover.mp3, marsinah-1993-credits.txt
- QA v1 -> fixes: year rolls clamped to land >=0.8 s before the camera leaves (plan.py), empty holds before UPAH / MA print / DUGAAN, VERSI PENYIDIK label lifted, final portrait framing, KEADILAN label earlier
- Delivered 2026-12-07: marsinah-1993.mp4 (586.2 s, 434 MB master) + marsinah-1993-web.mp4 (276 MB, sent to viewer; send limit 400 MB)
- Thumbnails: 99-exports/marsinah-1993-thumbnail-A.jpg (question) / -B.jpg (1993 vs 2025 contrast); source src/videos/marsinah/Thumbnail.tsx (Stills MarsinahThumbA/B)
- Typing SFX v2 (viewer asked for more natural typing): 12 modal-synth typewriter keys (strike + body + release) + 3 space-bar sounds, humanised timing within ±25 % of a character slot (stays locked to the glyphs), varied force, no bell per label. Audio remuxed into both MP4s (no video re-render)
- Typing SFX v3 (viewer request): keyboard samples cut from the viewer's uploaded clip (0-2 s 'Typing' segment of a TikTok SFX compilation by @mediawangsaofficial / Sound FX Center): 13 keys + 2 spaces in engine/public/sfx (gitignored). Synth typewriter set kept only in scratch. Third-party audio supplied by the viewer: rights are the viewer's call
- Projector bed removed (viewer heard it as background music); pauses now near-silent. Audio remuxed, no video re-render
- Intro span label changed to '1993 >>> 2026' (viewer request; present year). Hero date 10 Nov 2025 kept: Keppres 116/TK/2025 and the narration says 2025. Chunk 0 re-rendered
