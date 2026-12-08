# Gaya Pembicara "Stoic Core" untuk Google AI Studio (Gemini TTS)

Tempel bagian **Style instructions** ke kolom gaya, lalu tempel teks naskah di kolom teks.
Mode: **Single-speaker audio**.

## Style instructions (tempel apa adanya)

```
Read aloud in Indonesian (Bahasa Indonesia, standard Jakarta pronunciation, not Malaysian) as the calm, warm narrator of a philosophy channel about Stoicism.

Voice: a mature man in his 40s or 50s, deep and steady, intimate as if speaking to one listener late at night. Wise and reassuring, like a mentor who has lived through hardship himself. Never preachy, never theatrical.

Pacing: slow and unhurried, about 125 to 130 words per minute. Take a clear breath and a pause of about one second between paragraphs. Pause briefly before and after every quotation from Seneca, Epictetus, or Marcus Aurelius, and read the quotation itself slightly slower and with more weight. After a rhetorical question, pause as if letting the listener think.

Tone by moment:
- Questions to the listener ("Pernahkah Anda..."): gentle and empathetic, as if you understand the pain.
- Stories and historical facts: storytelling, slightly lower energy, vivid but calm.
- Metaphors ("Bayangkan..."): soft, almost visual, give the image time to land.
- "Latihannya..." sections: warm and practical, like friendly advice.
- Short closing lines of each section: firm, quiet confidence, slightly slower on the final sentence.

Avoid: movie-trailer drama, shouting, whispering, sing-song intonation, sounding like an advertisement or a news anchor, rushing through commas. Keep the volume and character consistent from start to finish.
```

## Pelafalan nama (jika perlu, tambahkan di akhir style instructions)

```
Pronounce names the Indonesian way: Seneka (SE-ne-ka), Epiktetus (e-PIK-te-tus), Markus Aurelius (MAR-kus au-RE-li-us), Stoa (STO-a), Lusilius (lu-SI-li-us), Avidius Kasius (a-VI-di-us KA-si-us), Rustikus (RUS-ti-kus), Zeus (ZE-us), Danube (DA-nu-be).
```

## Pilihan suara

Uji 2–3 suara dengan satu paragraf yang sama, lalu pakai satu suara untuk seluruh video.
- **Charon**: informatif, dalam. Pilihan utama.
- **Gacrux**: matang, cocok untuk kesan mentor.
- **Algenib**: sedikit serak, lebih dramatis.
- **Iapetus** atau **Sadaltager**: jernih dan berpengetahuan, lebih ringan.

## Pengaturan dan cara generate

- **Temperature:** sekitar 0,7–1,0. Makin rendah, makin konsisten.
- **Pakai satu suara dan style instructions yang sama untuk semua bagian.** Ini menjaga karakter suara tetap sama antarpotongan.
- **Generate per bagian naskah, bukan satu file 10.000 karakter.** Contoh: Pembuka, Pengantar, I, II, dan seterusnya.
  - Audio TTS yang panjang cenderung berubah gaya di tengah, atau terpotong.
  - Bagian yang dipotong lebih pendek juga lebih mudah diulang kalau ada salah ucap.
- **Unduh hasilnya dengan nama berurutan**, misalnya `01-pembuka.wav`, `02-pengantar.wav`, dan seterusnya. Saya akan menggabungkannya sesuai urutan naskah, seperti biasa.
- **Jangan ikutkan penanda `[...]` dari naskah.** Pakai teks dari file `video11-elevenlabs-*.txt` yang sudah bersih.
