# Catatan Proyek — Channel YouTube Stoikisme (faceless)

## 1. Tujuan
Channel YouTube faceless berbahasa Indonesia tentang filsafat Stoa. Gaya: narasi tenang, lukisan klasik, subtitle elegan (referensi @BygonePhilosophy). Durasi 15–30 menit.

**Alur kerja setiap video:**
1. Claude menulis naskah, dibagi per file ✂️ untuk ElevenLabs.
2. Pemilik channel merekam voiceover di ElevenLabs (2–3 file mp3) lalu mengunggahnya.
3. Claude: gabung voiceover → transkripsi & koreksi subtitle → susun visual → musik → render MP4 1080p.
4. Claude membuat thumbnail (5 varian), deskripsi dengan bab, dan tag.
5. Jika diminta, varian thumbnail dengan teks lain.

## 2. Aturan dan preferensi tetap
- **Bahasa:** semua dalam bahasa Indonesia. Nama tokoh ejaan Indonesia (Aleksander, Plutarkhos, Pirrus, Athenodoros, dll.).
- **Visual:** lukisan/patung The Met (Open Access). Ken Burns pelan. Tidak terlalu gelap. Dilarang: telanjang, adegan religius, foto hitam-putih.
- **Keterbacaan subtitle:** hindari gambar berlatar putih/terang (koin, terakota, patung latar putih). Patung kepala latar gelap aman.
- **Musik:** orisinal dari kode, tenang (piano/ambient), seed berbeda tiap video.
- **Subtitle:** satu baris, kata aktif emas, mengikuti audio, koreksi salah dengar (nama, ejaan baku, angka ditulis huruf), kapital di awal kalimat.
- **Kartu bab:** angka Romawi emas, garis emas, judul putih.
- **Thumbnail "bar hitam":** bar hitam di atas dengan teks putih serif tebal (2–4 kata); di bawahnya lukisan terang berwarna yang muncul di video. 1280×720 JPG.
- **Deskripsi:** hook kisah pembuka, ringkasan, ⏱️ BAB, 📚 SUMBER, kredit The Met & musik orisinal, ajakan komentar dengan satu kalimat khas, ajakan subscribe, hashtag. TAG < 500 karakter.
- **Thumbnail gaya "teks tebal" (mulai video 9, sesuai video populer channel):** latar hitam; teks Montserrat Black bertumpuk di kiri (emas/putih), garis oranye, "S T O I K I S M E"; di kanan **lukisan yang muncul di video** (biasanya potret wajah), memudar ke hitam di sisi kiri. Script: `pipeline/thumb_statue.py lukisan.jpg out.jpg spec.json` dengan `"mode": "painting"`. (Varian patung marmer The Met juga tersedia, tetapi pemilik channel memilih lukisan dari video.)
  - **Dua konsep, dipilih per gambar** (keduanya untuk set A dan B dari gambar yang sama):
    - `"mode": "wide"`: lukisan berlanjut di belakang teks, area kiri gelap dengan bayangan lembut (bukan blur, bukan cermin). Cocok untuk lukisan yang latarnya tenang atau gelap dan beresolusi tinggi.
    - `"mode": "painting"` (hitam pekat): latar hitam pekat, lukisan di kanan memudar ke hitam. Cocok untuk wajah yang terpotong atau terlalu besar jika dilebarkan, topi yang perlu utuh, gambar beresolusi rendah, atau latar yang terlalu ramai di belakang teks.
    - Daftar pilihan per gambar untuk video 7–9: `projects/thumbs-v7-v9.py`.
- **Batas file kirim:** ±400 MiB → kompres CRF 28 / AAC 160k.
- **Privasi:** jangan kirim data pribadi ke layanan luar.

## 3. Video yang sudah selesai

| # | Judul | Catatan |
|---|---|---|
| 1 | Mengapa Orang Baik Sering DIMANFAATKAN, dan Cara Menghentikannya \| Filosofi Stoikisme | |
| 2 | Cara MEMBALAS Orang yang Menyakiti Anda dengan Elegan \| Stoikisme | Thumbnail bar hitam pertama |
| 3 | Semakin Anda TIDAK PEDULI, Semakin Anda Dihargai \| Stoikisme | |
| 4 | Seni BERHENTI BERUSAHA Menyenangkan Semua Orang \| Stoikisme | Thumb "Berhenti Menyenangkan", "Jangan Menyenangkan Semua" |
| 5 | KENDALIKAN EMOSI ANDA Sebelum Emosi Mengendalikan Anda \| Stoikisme (18:13) | CTA "Saya yang memegang kendali." |
| 6 | 9 Kebiasaan Orang yang TIDAK BISA Dimanipulasi \| Stoikisme (21:30) | CTA "Pikiran saya milik saya." |

### Detail video 1
- Thumbnail gaya teks tebal (`out-v1/`, script `projects/thumbs-v1.py`):
  - Set A "MENGAPA / ORANG BAIK / SERING / DIMANFAATKAN" (ob1–ob5) dan set B "BAIK / BUKAN BERARTI / LEMAH" (bl1–bl5).
  - Gambar: 1 Charles Burney (Gainsborough), 2 Winckelmann (Mengs), 3 Géricault (Horace Vernet), 4 Crussol-Florensac (Vigée Le Brun), 5 Samuel P. Avery (Madrazo).
  - Konsep: lukisan melebar untuk 1, 2, 5; hitam pekat untuk 3 dan 4.
  - Daftar gambar video 1 tidak tersimpan, jadi dipilih potret Met yang sesuai tema.
  - Rekomendasi A/B: ob2 vs bl2.

### Detail video 2
- Thumbnail gaya teks tebal (`out-v2/`, script `projects/thumbs-v2.py`):
  - Set A "CARA / MEMBALAS / ORANG YANG MENYAKITI / DENGAN ELEGAN" (cm1–cm5) dan set B "JANGAN / MENJADI / SEPERTI MEREKA" (js1–js5; Meditasi 6.6).
  - Gambar: 1 Portrait of a Man (Boilly), 2 Portrait of a Woman (Piero del Pollaiuolo), 3 Noblewoman / Isabella dari Portugal (pelukis Belanda Selatan), 4 Young Man Holding a Book (Master of the View of Saint Gudule), 5 Young Woman (Lorenzo di Credi).
  - Konsep: lukisan melebar untuk 1, 4, 5; hitam pekat untuk 2 dan 3.
  - Daftar gambar video 2 tidak tersimpan, jadi dipilih potret Met yang sesuai tema.
  - Rekomendasi A/B: cm1 vs js1.

### Detail video 3
- Thumbnail gaya teks tebal (`out-v3/`, script `projects/thumbs-v3.py`):
  - Set A "SEMAKIN ANDA / TIDAK PEDULI / SEMAKIN ANDA / DIHARGAI" (tp1–tp5) dan set B "BERHENTI / MENGEJAR / PENGAKUAN" (mp1–mp5).
  - Gambar: 1 Young Man (Bronzino), 2 Young Man (Cosmè Tura, profil), 3 Self-Portrait (G. H. Harlow), 4 Portrait of a Man (Corneille de Lyon), 5 Portrait of a Man (Quinten Massys).
  - Konsep: lukisan melebar untuk 1, 3, 5; hitam pekat untuk 2 dan 4.
  - Daftar gambar video 3 tidak tersimpan, jadi dipilih potret Met yang sesuai tema.
  - Rekomendasi A/B: tp1 vs mp1.

### Detail video 4
- Thumbnail gaya teks tebal (`out-v4/`, script `projects/thumbs-v4.py`):
  - Set A "SENI / BERHENTI BERUSAHA / MENYENANGKAN / SEMUA ORANG" (sb1–sb5) dan set B "ANDA / TIDAK HARUS / DISUKAI" (td1–td5).
  - Gambar: 1 Ingres as a Young Man (Madame Héquet), 2 Man Holding Gloves (Rembrandt), 3 Man in Moorish Costume (W. J. Müller), 4 Young Woman with a Red Necklace (Rembrandt), 5 Portrait of a Man (pelukis Nuremberg).
  - Konsep: lukisan melebar untuk 1 dan 3; hitam pekat untuk 2, 4, 5.
  - Daftar gambar video 4 tidak tersimpan, jadi dipilih potret Met yang sesuai tema.
  - Rekomendasi A/B: sb1 vs td1.

### Detail video 5
- Thumbnail gaya teks tebal (`out-v5/`, script `projects/thumbs-v5.py`):
  - Set A "KENDALIKAN / EMOSI ANDA / SEBELUM EMOSI / MENGENDALIKAN ANDA" (ke1–ke5) dan set B "EMOSI / BUKAN / TUAN ANDA" (eb1–eb5).
  - Gambar: 1 Self-Portrait with a Straw Hat (van Gogh), 2 Portrait of a Man (Courbet; tepi kanan dipotong 6% karena bingkai), 3 Bearded Man with a Velvet Cap (Flinck), 4 Study Head of an Old Man (van Dyck), 5 Man in Profile (pelukis Italia).
  - Konsep: lukisan melebar untuk 1 dan 3; hitam pekat untuk 2, 4, 5.
  - Daftar gambar video 5 tidak tersimpan, jadi dipilih potret Met yang sesuai tema.
  - Rekomendasi A/B: ke1 vs eb1.

### Detail video 11
- Judul: 7 Tanda Anda Lebih KUAT dari yang Anda Kira | Stoikisme (durasi tidak disebut; diasumsikan 30 menit seperti video 10).
- Naskah `naskah/video11-lebih-kuat-dari-yang-anda-kira.md`: ±3.817 kata, tujuh tanda kekuatan, 3 file ElevenLabs (9.692 / 8.435 / 8.287 karakter).
- Kisah: Epictetus (budak, pincang, diusir dari Roma), Marcus dan pemberontakan Avidius Kasius, Rustikus (Meditasi 1.7), buku Meditasi ditulis di tepi Danube.
- CTA "Saya lebih kuat dari yang saya kira."
- Status: naskah terkirim, menunggu mp3. Rencana seed musik 509.

### Detail video 10
- Judul: Mengapa Menjauh dari Orang Toxic itu Tanda KEDEWASAAN | Stoikisme (target 30 menit, awalnya 25 menit).
- Naskah `naskah/video10-menjauh-dari-orang-toxic.md`: ±3.847 kata, delapan tanda kedewasaan, 3 file ElevenLabs.
- CTA "Saya menjaga ketenangan saya."
- Selesai dan terkirim (30:37, 337 MiB, −17,0 LUFS).
- Audio: 3 mp3 (urutan file 02:14 → 02:46 → 03:47), jeda 0,9 dtk, total 30:37. Transkripsi faster-whisper small, 3.678/3.847 kata selaras.
- `projects/parts-v10.json`: seed 410 (musik & timeline), sceneLen 7.6, 59 jangkar tematik, 10 kartu bab, pool v9 + 6 potret baru (436619, 436657, 436942, 436986, 437164, 437487; 437487 bingkai emas dipotong).
- 244 adegan, 882 baris subtitle. Master −17,0 LUFS.
- Thumbnail `out-v10/` (mt/lm, script `projects/thumbs-v10.py`), deskripsi `naskah/video10-deskripsi.md`.

### Detail video 6
- Naskah ±2.620 kata. Hook: Helvidius Priskus vs Vespasianus. Bagian 1: "dua tali" manipulasi (Epictetus). Bagian 2: Fabricius dan Pirrus. 9 kebiasaan, Penutup.
- Bab: 00:00 Hook · 02:03 Bagian 1 · 03:56 Bagian 2 · 05:47 I · 07:39 II · 09:28 III · 10:53 IV · 12:47 V · 13:53 VI · 15:28 VII · 16:50 VIII · 18:05 IX · 19:50 Penutup
- 196 adegan, musik calm seed 83.
- Thumbnail "Tidak Bisa Dimanipulasi" (dm1–dm5) dan "Jangan Mau Dikendalikan" (jd1–jd5). Gambar Met: 436838, 436178, 436581, 436105, 441768. Rekomendasi A/B: dm1 vs jd1.
- Teks thumbnail cadangan belum dibuat: "Mereka Tak Bisa Mengendalikanmu".
- Thumbnail gaya teks tebal (`out-v6/`, script `projects/thumbs-v6.py`):
  - Set A "9 KEBIASAAN / ORANG YANG TIDAK BISA / DIMANIPULASI" (dm1–dm5) dan set B "JANGAN / MAU / DIKENDALIKAN" (jd1–jd5).
  - Gambar: 1 The Fortune-Teller (La Tour), 2 Comte d'Angiviller (Greuze), 3 Portrait of a Man (Frans Hals), 4 Portrait of an Old Man (El Greco), 5 Venetian Senator (Catena).
  - Konsep: lukisan melebar untuk 1, 2, 3, 5; hitam pekat untuk 4.
  - Daftar gambar lengkap video 6 tidak tersimpan; hanya 1 dan 2 yang pasti muncul di video.
  - Rekomendasi A/B: dm1 vs jd1.

### Seed musik terpakai
- Video 6: 83 · video 7: 107 · video 8: 211 · video 9: 307 · video 10: 410 (pakai seed baru tiap video).

## 4. Konteks teknis
- Remotion 4.0.290 + React 18.3.1. Komposisi 1920×1080, 30 fps, membaca `src/timeline.json`.
- `src/Thumbnail.tsx`: record `BAR` berisi varian `{img, text, pos, scale, origin, size, filter}`, render dengan `--props='{"variant":"dm1"}'`, lalu ffmpeg scale ke 1280×720.
- Pipeline:
  1. ffmpeg concat voiceover dengan jeda 0,9 detik.
  2. Whisper medium (`transcribe.py`) → timestamp per kata.
  3. `parts-vN.json`: peta koreksi kata, adegan tematik `(waktu, id gambar, c = contain)`, kartu bab, file musik.
  4. `build_timeline.py parts-vN.json src/timeline-vN.json`.
  5. Render Remotion CRF 20, lalu kompres versi kirim (≤400 MiB).
- Musik: `make_music_calm.py <detik> <out.wav> <seed>` (butuh scipy).
- Pool gambar Met: lukisan Eropa & Yunani-Romawi; filter kecerahan ≥45, saturasi ≥25, rasio aspek ≥0,55; tinjau lewat contact sheet.
- Loudness akhir ±−17 LUFS.

> Kode pipeline hilang saat container lama direset (1 Des 2026) dan akan dibangun ulang lalu di-commit ke repo ini. File besar (mp3, mp4, gambar) tidak di-commit.

## 5. Hal yang masih terbuka
- Pecah video2-full / video3-full (±2,2 GB) untuk diunduh — belum diminta (file sudah hilang bersama container lama).
- Video 9: "Mengapa Orang yang PENDIAM Justru Paling Ditakuti | Stoikisme" — naskah selesai (6 alasan, CTA "Saya memilih kata-kata saya."), selesai dan terkirim (22:08, 252 MiB, −17,0 LUFS). Musik seed 307, timeline seed 307, 181 adegan.

## 6. Konsep naskah (mulai video 8)
Naskah mengikuti gaya lima video referensi channel. Kerangka lengkapnya ada di `naskah/KONSEP-NASKAH.md`:
- hook "Pernahkah Anda…" berisi kejadian sehari-hari;
- CTA subscribe di awal;
- bagian dasar "Mengapa…";
- poin bernomor, masing-masing berisi pertanyaan pembuka, prinsip Stoa, kutipan atau kisah singkat, contoh sehari-hari, analogi, manfaat, latihan, dan kalimat penutup "Jadi, saat…";
- penutup berisi rangkuman, pergeseran pertanyaan, CTA komentar, dan terima kasih.

Target panjang: ±125 kata per menit.
