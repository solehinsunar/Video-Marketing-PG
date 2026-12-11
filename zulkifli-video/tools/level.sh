#!/bin/bash
# voice chain: hum cut, light denoise, expander on room noise, two-stage compression,
# then a fixed gain to -14 LUFS and a peak limiter (no dynamic loudnorm, which re-flattens the pauses)
set -e
IN=$1; OUT=$2; T=$(mktemp -d)
ffmpeg -v error -y -i "$IN" -vn -af "highpass=f=75,afftdn=nr=12:nf=-50,agate=threshold=0.008:ratio=6:range=0.05:attack=2:release=350:detection=rms,acompressor=threshold=-32dB:ratio=4:attack=5:release=180:knee=8:makeup=6,acompressor=threshold=-18dB:ratio=2.5:attack=3:release=120:makeup=1" -ar 48000 $T/lev.wav
I=$(ffmpeg -i $T/lev.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(-14.0-($I))")
ffmpeg -v error -y -i $T/lev.wav -af "volume=${G}dB,alimiter=limit=0.84:attack=3:release=60:level=false" -ar 48000 "$OUT"
rm -rf $T
