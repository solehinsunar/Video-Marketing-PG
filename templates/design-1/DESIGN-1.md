# Design 1: talking head + motion graphics (vertical 9:16)

First used for `zulkifli-video/` (pesara & emas, Dec 2026). When the user says "guna Design 1",
edit the new talking-head video exactly this way.

## Workflow (in order)

1. **Download & probe.** Check `ffprobe` stream `start_time`: iPhone files can have audio start later than
   video (0.736 s in the first video). Cut points computed in audio time must be shifted by that offset.
2. **Transcribe.** `tools/transcribe.py` (faster-whisper `medium`, `language="ms"`, word timestamps).
   Fix Whisper's Malay misspellings by hand (names, brands such as Public Gold, book titles).
3. **Cut.** Speech regions from RMS > -48 dB (20 ms frames). Pad **0.2 s before** and **0.3 s after** each
   phrase; keep gaps under 0.5 s whole. Remove false starts / repeated takes (keep the later, complete take).
   Snap every cut to the 30 fps grid so audio and video stay in sync. Then check that every transcript
   word still has voice in the cut (none missing) before showing anything.
4. **Voice.** `tools/level.sh` (highpass 75 Hz, light denoise, two-stage compression, fixed gain to
   -14 LUFS, limiter at about -1.5 dBTP), then `tools/duck_pauses.py` (-15 dB in pauses only). Target: LRA under 3 LU, and
   soft sentence endings within about 1 dB of the sentence body.
5. **Colour: Warm Natural** (the user's chosen look). Apply `grade-warm-natural.json` to the footage `<video>`:
   `npx hyperframes media-treatment --project . --file index.html --selector '#talk' --grading "$(cat grade-warm-natural.json)" --apply`
   (or `data-color-grading` from `tools/build.py`, which writes it on every rebuild). Check with `grade-compare`
   on one frame: skin warm but natural, nothing clipped. Different lighting can need a small temperature change (0.10 to 0.18).
6. **Compose in HyperFrames** (1080x1920, 30 fps): `index.html` = footage in a `#cam` wrapper + voice +
   SFX + one sub-composition per beat + one captions composition.
7. **Draft preview first** (`render -q draft`), never the final until the user approves. Final:
   `render -q delivery`.
8. **Cover** (`cover.html` + `tools/shot.js`): a smiling frame taken from the graded render (so the cover is warm too), title above the head.

## Look

| Item | Value |
| --- | --- |
| Colour grade | **Warm Natural**: `skin-soft` 0.68, temperature +0.16, shadows +0.08, highlights -0.08, vibrance +0.05, vignette 0.04 (`grade-warm-natural.json`, before/after in `warm-natural-before-after.png`) |
| Font | Montserrat 700/800/900, uppercase for titles and captions |
| Colours | gold `#F7BE2F` (accent word), red `#E3262D` (warnings, "PERCUMA"), white text, panel `rgba(10,16,18,.84)` |
| Graphics zone | top band y 300 to 550 px (the wall above the head); the face is never covered |
| Captions | y 1290 px (chest), 58 px Montserrat 900, black stroke, 2 to 4 words a group, the spoken word turns gold and scales to 1.1 |
| Camera | instant punch-ins (1.07 to 1.18x, origin on the face) on jump cuts and emphasis words |
| Book or product card | footage moves up 420 px, a dark panel slides up from below, the image pops in, title chips, a name plate with a gold border |

## Beats used (copy and adapt)

Hook title on screen from frame 0 · number counter (RM0 → amount) · progress bar · one-word
punch ("KENAPA?", "ILMU") · line chart draw · ▲/▼ rows · ✕/✓ lists · red warning card · checklist
popping on each spoken item · quote with the key word struck through or in gold · book card + mentor
name · payoff line with a riser into an impact · CTA box (Daftar / PERCUMA / link di bio).
Examples: `example/*.html`. Full generator for the first video: `tools/build.py`.

## Sound

Bundled SFX in `sfx/` (Pixabay licence). whoosh on cards, pop on chips/items, ping on ✓, impact
(volume 0.13 to 0.16) on punch words, sparkle on the money and the name, a riser once into the payoff. Each
transient lands one frame after its picture. No music unless the user supplies a track.

## Deliverables

Draft preview MP4 → final MP4 (`renders/`, gitignored) → cover PNG → caption and hashtags in Malay.
