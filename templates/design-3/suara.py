#!/usr/bin/env python3
"""Jana voiceover AI (Google TTS, Bahasa Melayu) untuk satu folder konten Design 3.

Guna:  python3 templates/design-3/suara.py konten/<folder> [--sasaran 60] [--tempo auto]

Baca   <folder>/suara.txt   (satu babak satu baris:  id | teks)
Tulis  <folder>/voiceover.mp3, timing.js (untuk video.html), timing.txt
Perlu: pip install gTTS, ffmpeg
"""
import argparse, os, subprocess, tempfile
from gtts import gTTS

LEAD, GAP, TAIL = 0.3, 0.4, 0.6


def run(*a):
    subprocess.run(a, check=True)


def dur(f):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--sasaran", type=float, default=60, help="panjang video (saat)")
    ap.add_argument("--tempo", default="auto", help="auto, atau nombor cth 1.3")
    a = ap.parse_args()

    babak = []
    for line in open(os.path.join(a.folder, "suara.txt"), encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#"):
            k, t = line.split("|", 1)
            babak.append((k.strip(), t.strip()))

    tmp = tempfile.mkdtemp()
    raw = []
    for i, (k, t) in enumerate(babak):
        mp3, wav = f"{tmp}/{i:02d}.mp3", f"{tmp}/{i:02d}.wav"
        gTTS(t, lang="ms").save(mp3)
        trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse," \
               "silenceremove=start_periods=1:start_threshold=-45dB,areverse"
        run("ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", trim, "-ar", "44100", "-ac", "1", wav)
        raw.append(wav)
    jumlah = sum(dur(w) for w in raw)
    ruang = a.sasaran - LEAD - TAIL - GAP * (len(raw) - 1)
    tempo = jumlah / ruang if a.tempo == "auto" else float(a.tempo)
    tempo = max(1.0, tempo)
    print(f"suara mentah {jumlah:.1f}s, tempo {tempo:.2f}x")
    if tempo > 1.45:
        print("AMARAN: skrip terlalu panjang, suara akan jadi terlalu laju. Pendekkan skrip.")

    t, timing, parts = LEAD, {}, []
    for (k, _), w in zip(babak, raw):
        f = w.replace(".wav", "-t.wav")
        run("ffmpeg", "-v", "error", "-y", "-i", w, "-af", f"atempo={tempo}", f)
        L = dur(f)
        timing[k] = [round(t, 2), round(t + L, 2)]
        parts.append(f)
        t += L + GAP

    def senyap(s, f):
        run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(s), f)
    senyap(LEAD, f"{tmp}/lead.wav")
    senyap(GAP, f"{tmp}/gap.wav")
    seq = [f"{tmp}/lead.wav"]
    for i, p in enumerate(parts):
        seq += [p] + ([f"{tmp}/gap.wav"] if i < len(parts) - 1 else [])
    with open(f"{tmp}/list.txt", "w") as fh:
        fh.writelines(f"file '{p}'\n" for p in seq)
    out = os.path.join(a.folder, "voiceover.mp3")
    run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt",
        "-af", f"apad=pad_dur={TAIL},loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-b:a", "160k", out)
    total = round(dur(out), 2)

    with open(os.path.join(a.folder, "timing.js"), "w", encoding="utf-8") as fh:
        fh.write("// Dijana oleh templates/design-3/suara.py: masa suara setiap babak (saat)\n")
        fh.write("window.TIMING = {\n  \"total\": %s,\n" % total)
        fh.write(",\n".join(f'  "{k}": [{s:.2f}, {e:.2f}]' for k, (s, e) in timing.items()))
        fh.write("\n};\n")
    fmt = lambda s: f"{int(s // 60)}:{s % 60:05.2f}"
    with open(os.path.join(a.folder, "timing.txt"), "w", encoding="utf-8") as fh:
        fh.write("Timing voiceover\n\n" + "\n".join(f"{fmt(s)} – {fmt(e)}  {k}" for k, (s, e) in timing.items()) + "\n")
    print(f"siap: {out} ({total}s)")
    for k, (s, e) in timing.items():
        print(f"  {fmt(s)} – {fmt(e)}  {k}")


if __name__ == "__main__":
    main()
