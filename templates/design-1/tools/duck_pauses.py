"""Lower room noise in the pauses only: -15 dB outside detected speech, 80 ms ramps.
usage: duck_pauses.py in.wav out.wav keep.json speech48.json  (keep/speech in source-audio time)"""
import sys, json, numpy as np, soundfile as sf
x, sr = sf.read(sys.argv[1]); keep = json.load(open(sys.argv[3])); sp = json.load(open(sys.argv[4]))
offs, c = [], 0.0
for s, e in keep: offs.append(c); c += e - s
mask = np.zeros(len(x))
for (ks, ke), o in zip(keep, offs):
    for s, e in sp:
        s2, e2 = max(s - 0.08, ks), min(e + 0.12, ke)   # margin so onsets and soft tails stay untouched
        if e2 > s2: mask[int((o + s2 - ks) * sr):int((o + e2 - ks) * sr)] = 1
r = int(0.08 * sr); k = np.ones(r) / r
env = np.clip(np.convolve(mask, k, mode="same") * 2, 0, 1)   # widen then ramp
g = 10 ** (-15 / 20) + (1 - 10 ** (-15 / 20)) * env
y = x * (g[:, None] if x.ndim == 2 else g)
sf.write(sys.argv[2], y, sr, subtype="PCM_16")
