# Gaya Pembicara "Stoic Core" untuk Google AI Studio (Gemini TTS)

**Mode:** Single-speaker audio.
**Cara pakai:**
- Tempel **Style instructions** ke kolom gaya.
- Tempel satu file teks dari `naskah/videoNN-aistudio/` ke kolom teks.
- Generate.

## Style instructions: versi konsisten (pakai ini)

Tempel apa adanya. Jangan diubah antarbagian, satu huruf pun.

```
AUDIO PROFILE
One single narrator for a Stoic philosophy channel, speaking Bahasa Indonesia with standard Jakarta pronunciation (not Malaysian). A calm man around 50 years old with a low, warm, steady voice. He sounds like a patient mentor talking quietly to one person.

DIRECTOR'S NOTES
Style: calm, sincere, and even. Keep one fixed emotional level for the whole text: gentle warmth with quiet confidence. Do not act out the content. Questions, quotations, stories, and closing lines are read in the same voice and the same energy, only with a natural rise for questions.
Pacing: slow and constant, about 125 words per minute from the first sentence to the last. Never speed up or slow down across the text. Short pause at commas, a one-second pause between paragraphs, and a short pause before and after a quotation.
Pitch and volume: the same low pitch and the same moderate volume in every sentence. No whispering, no shouting, no dramatic drops at the end of sentences.
Consistency: this text is one part of a longer recording made in many takes. Every take must sound like the same man, in the same room, on the same day, at the same distance from the microphone.
Avoid: theatrical or movie-trailer delivery, news-anchor or advertisement tone, sing-song intonation, emotional swings, laughter, sighs, and breathy effects.
```

## Pengaturan wajib, sama untuk semua bagian

1. **Satu suara saja untuk seluruh video.** Rekomendasi: **Charon**. Jangan ganti suara di tengah video.
2. **Temperature tetap**, misalnya **0,6**.
   - Makin rendah, makin seragam, tetapi bisa terdengar lebih datar.
   - Kalau terlalu datar, naikkan sedikit, lalu pakai angka itu untuk semua bagian.
3. **Panjang teks per generate mirip**, sekitar 1.500–3.000 karakter, yaitu satu bagian naskah.
   - Teks yang sangat panjang cenderung berubah gaya di tengah atau terpotong.
   - Pakai file per bagian di `naskah/videoNN-aistudio/`.
4. **Jangan memotong di tengah bagian.** Batas file sudah di akhir paragraf.
5. **Bandingkan setiap take dengan take pertama.** Dengarkan 10 detik awal hasil `01` dan hasil yang baru.
   - Kalau warna suara, kecepatan, atau jarak mikrofon terasa beda, **generate ulang** bagian itu. Jangan disimpan.
   - Biasanya 1–2 kali ulang sudah cukup.
6. **Unduh dengan nama urut**: `01.wav`, `02.wav`, dan seterusnya.

## Yang saya rapikan saat menggabungkan

- **Volume:** setiap bagian dinormalkan dulu ke level yang sama, baru digabung. Bagian yang sedikit lebih keras atau pelan akan disamakan.
- **Kecepatan:** saya ukur kecepatan bicara per bagian dari hasil transkripsi.
  - Bagian yang meleset lebih dari ±8% dari rata-rata saya sesuaikan sedikit, tanpa mengubah nada suara.
  - Kalau melesetnya jauh, saya kabari supaya bagian itu di-generate ulang.
- **Jeda antarbagian:** dibuat seragam, 0,9 detik seperti biasa.

## Pelafalan nama (tambahkan di akhir style instructions bila meleset)

```
Pronounce names the Indonesian way: Seneka (SE-ne-ka), Epiktetus (e-PIK-te-tus), Markus Aurelius (MAR-kus au-RE-li-us), Stoa (STO-a), Lusilius (lu-SI-li-us), Avidius Kasius (a-VI-di-us KA-si-us), Rustikus (RUS-ti-kus), Zeus (ZE-us), Danube (DA-nu-be).
```

Kalau dipakai, tambahkan di **semua** bagian, bukan hanya bagian yang meleset. Tujuannya supaya semua take memakai instruksi yang sama persis.

## Suara alternatif (uji dengan satu paragraf yang sama)

- **Charon:** dalam dan informatif. Pilihan utama.
- **Gacrux:** terdengar matang, kesan mentor.
- **Algenib:** sedikit serak, lebih dramatis, dan kurang stabil untuk naskah panjang.
