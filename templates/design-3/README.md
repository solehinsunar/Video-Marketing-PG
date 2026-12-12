# Design 3: Infografik "Nota Kertas"

Gaya video reel 9:16 (1080×1920) yang menggabungkan suara AI dengan tajuk yang keluar perkataan demi perkataan, kad bergaris hitam tebal, highlight kuning emas, cop merah/hijau, dan latar krim bercorak grid.
Contoh penuh: `konten/01-rm1000-dalam-bank/`

## Kawasan selamat (TikTok · IG Reels · FB Reels)
Semua teks dan elemen penting diletak dalam kotak ini, supaya tak terlindung oleh butang dan teks aplikasi:

| Sisi | Ruang kosong (px sebenar) | Sebab |
|---|---|---|
| Atas | 272px (14%) | tab "Following / For You", nama akaun, butang kamera |
| Bawah | 400px (21%) | kapsyen, nama akaun, muzik |
| Kanan | 152px | butang like / komen / share |
| Kiri | 64px | ruang tepi |

Nilai ni ditetapkan sebagai pemboleh ubah `--st --sb --sr --sl` dalam `design3.css`. Ubah di situ, dan semua konten akan ikut.
Untuk semak: buka `video.html`, tekan butang **Kawasan selamat**, atau render dengan `--safe`. Kawasan merah ialah bahagian yang mungkin terlindung.
Gambar latar seperti muka atau bulatan emas boleh melepasi kawasan ni. Yang perlu kekal di dalam ialah teks.

## Fail
| Fail | Fungsi |
|---|---|
| `design3.css` | Warna, font, komponen (kad, chip, cop, langkah, butang, foto) dan kawasan selamat |
| `engine.js` | Enjin animasi: tajuk ikut suara, elemen muncul ikut perkataan, bar kemajuan, pratonton |
| `render.js` | Jana PNG setiap babak, MP4 penuh, atau satu gambar (cover) |
| `suara.py` | Jana voiceover AI Bahasa Melayu dan `timing.js` daripada `suara.txt` |

## Buat konten baru (langkah demi langkah)
1. Salin folder contoh: `cp -r konten/01-rm1000-dalam-bank konten/02-tajuk-baru`
2. Tulis skrip dalam `skrip.md`, kemudian teks sebutan dalam `suara.txt` (satu babak satu baris: `id | teks`; tulis angka dalam perkataan)
3. Jana suara: `python3 templates/design-3/suara.py konten/02-tajuk-baru` (hasilkan `voiceover.mp3` dan `timing.js`)
   Kalau guna suara sendiri, tukar `voiceover.mp3` dan kemas kini masa dalam `timing.js`.
4. Edit `video.html`:
   - `CFG.scenes`: `id` mesti sama dengan `suara.txt`, `vo` = teks tajuk (`|` pecah frasa, `*perkataan*` = highlight)
   - Isi setiap `<div class="scene" data-id="...">` guna komponen sedia ada
   - Elemen: `class="a"` (muncul) atau `class="s"` (cop), `data-cue="perkataan"` (muncul bila disebut) atau `data-in="0.5"` (saat)
   - `CFG.spoken`: panjang sebutan untuk token angka, contohnya `"rm744":44`
5. Edit `cover.html` (headline, statistik, teaser)
6. Render:
   ```bash
   node templates/design-3/render.js konten/02-tajuk-baru/video.html stills   # babak/*.png
   node templates/design-3/render.js konten/02-tajuk-baru/video.html video    # video-60s.mp4
   node templates/design-3/render.js konten/02-tajuk-baru/cover.html shot     # cover-9x16.png
   ```

Perlu dipasang: Node.js + Playwright (Chromium), ffmpeg, Python + `pip install gTTS`.
Font: Inter Display dan JetBrains Mono. Kalau tiada, pelayar akan guna font lain.

## Nota
- Masa kemunculan perkataan dianggar ikut panjang ayat, bukan dikesan daripada audio. Ketepatannya lebih kurang ±0.5 saat.
- Foto dikongsi dari `aset/`. Guna PNG tanpa latar.
