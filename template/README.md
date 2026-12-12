# Template Visual: "RM1,000 Dalam Bank"

Template infografik 9:16 (1080×1920) untuk skrip `skrip/skrip-60s-inflasi-emas.md`.
Animasinya diselaraskan dengan `sampel-suara/voiceover-60s-inflasi-emas.mp3`.

## Fail
| Fail | Guna |
|---|---|
| `index.html` | Template utama. Buka dalam Chrome untuk pratonton bersama suara (butang ▶, slider, lompat babak 1–6) |
| `babak/01-hook.png` … `06-cta.png` | Gambar akhir setiap babak, sedia untuk CapCut |
| `render.js` | Jana semula gambar atau frame video selepas edit |
| `../video/draf-60s-inflasi-emas.mp4` | Video draf penuh: visual + suara |

## Cara edit
Semua tetapan ada di bahagian **TETAPAN** dalam `index.html`:
- `nama`: nama anda di penjuru kanan atas (sekarang "Solehin Sunar")
- `foto`: letak fail PNG tanpa latar dalam folder `template/`, sekarang `"foto-solehin.png"`
- `scenes[].vo`: teks tajuk. `|` memisahkan frasa, `*perkataan*` diberi highlight kuning
- `scenes[].start/end`: masa suara setiap babak (dari `sampel-suara/voiceover-60s-timing.txt`)

Kalau voiceover ditukar (contohnya rakam suara sendiri), kemas kini `total` dan `start/end` setiap babak.

## Jana semula (perlu Node.js + Playwright + ffmpeg)
```bash
node template/render.js stills template/babak          # gambar setiap babak
node template/render.js frames /tmp/frames 30          # frame video
ffmpeg -framerate 30 -i /tmp/frames/%05d.jpg -i sampel-suara/voiceover-60s-inflasi-emas.mp3 \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -shortest video/draf-60s-inflasi-emas.mp4
```

## Nota
- Kandungan penting diletak di bahagian atas dan tengah skrin, supaya tak tertutup oleh butang dan kapsyen Reels di bawah.
- Masa kemunculan setiap perkataan dianggarkan ikut panjang ayat, bukan dikesan daripada audio. Jadi mungkin ada beza ±0.5 saat.
- Font yang digunakan ialah Inter Display dan JetBrains Mono. Kalau komputer anda tiada font ni, pelayar akan guna font lain.
