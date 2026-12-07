# Build plan: marsinah-1993 (Stage 7)
Voice: vo/voiceover-trimmed.wav 585.2 s (from 647.7 s) -> video 586.2 s, 17,586 frames.
Alignment: Indonesian narration -> faster-whisper "small" (language id) + sequence match to script_spoken.txt
(00-setup/tools/voice/align_whisper.py); 84 % of words matched directly, numbers interpolated between anchors; word starts snapped out of silences.
Engine: data-driven (plan.py -> scenes.json + timeline.json); renderer Engine.tsx/Video.tsx. Desk seed 1993.
Maps: Natural Earth 10m provinces (public domain); map_jatim (lon 110.4-114.0) and map_sda (Sidoarjo close-up).

Chapters = worlds (start s): 0 Pembuka 0.0 · 1 Nganjuk 35.0 · 2 Rp550 111.1 · 3 Kodim 202.1 · 4 Wilangan 275.4 · 5 Tersangka 352.3 · 6 Bebas 434.6 · 7 Pahlawan 508.3
Signature per chapter (grammar #): 0 date card -> hut print -> portrait w/ stacked labels -> Rp550 number -> clipping w/ red circle (1,2,10,14)
1 date -> village print -> name slips -> map route Nglundo>Surabaya>Porong -> factory print -> portrait 2 -> Soeharto -> timeline strip on string -> stamp (1,2,13,4,11,12)
2 circular document w/ underline -> envelope + rolling wage 1.700>2.250, +550 -> strikethrough GAJI POKOK>TUNJANGAN -> date -> stopped line + MOGOK -> tally 150/200 -> tally 15 + string to portrait (9,10,15,1,12,7)
3 date -> summons -> Kodim print -> struck PENGACARA/SERIKAT -> tally 13 + DIPECAT -> portrait -> protest letter -> close map Porong>Kodim -> HILANG stamp -> night road -> empty bench (1,2,15,12,9,13)
4 date -> map 100 km route with "?" + hut pinned by string + red circle -> corridor print -> autopsy document -> grave -> protest -> HRW/Amnesty slips (1,13,8,14,9,2)
5 date -> DITANGKAP stack -> board PT CPS w/ name cards + strings -> courtroom + trial print + BERSALAH -> roll 17 -> struck confession -> Adi Andojo -> circled 5 MEI (1,12,7,3,10,15,14)
6 BEBAS stamp -> MA print -> date 1995 -> verdict document -> struck DITANGKAP/DIADILI/DIHUKUM -> portrait string to "?" -> archive + KASUS DITUTUP (12,2,1,9,15,7)
7 date 1998 -> Reformasi -> poster -> slips -> timeline strip -> date 2025 -> ceremony -> family -> final portrait, Rp550 circled, BELUM TERPECAHKAN (1,2,4,11,12)
Camera: glide 0.65 s (0.9 s with mid pull-back z x0.62-0.75 and ±1.4° roll for long moves), slow push while holding; pull-back reveal at each chapter end; light-burn between chapters.
