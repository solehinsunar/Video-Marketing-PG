#!/usr/bin/env python3
"""Generate the HyperFrames composition files for the Zulkifli gold video."""
import json, os, html

P = "/home/user/Video-Marketing-PG/zulkifli-video"
os.makedirs(f"{P}/compositions", exist_ok=True)
OLD_DUR = 84.99
# Graphics were timed on the first cut; R() maps a time on that cut to the current cut
# through the source timeline, so every card stays on the word it was placed on.
_OLD = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "keep_old.json")))
_NEW = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "keep.json")))
def _offs(k):
    o, c = [], 0.0
    for a, b in k: o.append(c); c += b - a
    return o, c
_OO, _ = _offs(_OLD); _NO, DUR = _offs(_NEW); DUR = round(DUR, 2)
CUTS = [round(o, 2) for o in _NO[1:]]
def R(t, end=False):
    idx = 0
    for i, o in enumerate(_OO):
        if (t > o if end else t >= o): idx = i
    src = _OLD[idx][0] + (t - _OO[idx])
    for (a, b), o in zip(_NEW, _NO):
        if a - 1e-6 <= src <= b + 1e-6: return round(o + src - a, 3)
    best = min(range(len(_NEW)), key=lambda i: min(abs(src - _NEW[i][0]), abs(src - _NEW[i][1])))
    a, b = _NEW[best]; return round(_NO[best] + min(max(src, a), b) - a, 3)
W, H = 1080, 1920

FONTS = """
      :root { --gold:#F7BE2F; --gold-deep:#C98A12; --red:#E3262D; --ink:#ffffff; --panel:rgba(10,16,18,.84); }
"""

# ----------------------------------------------------------------------------
# Chapters (graphics overlays). Each one: id, start, dur, body html, js tweens.
# Times inside a chapter are local (0 = chapter start).
# ----------------------------------------------------------------------------
CH = []

def ch(cid, start, end, css, body, js):
    start, end = (0.0 if start == 0 else R(start)), min(R(end, True), DUR)
    CH.append(dict(id=cid, start=round(start, 2), dur=round(end - start, 2), css=css, body=body, js=js))

COMMON_CSS = """
    #root { position:absolute; inset:0; font-family:'Montserrat', sans-serif; color:var(--ink); }
    .zone { position:absolute; left:130px; right:170px; top:300px; height:250px; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; }
    .pill { display:inline-block; background:var(--panel); border-radius:22px; padding:14px 30px; box-shadow:0 10px 40px rgba(0,0,0,.45); }
    .kicker { font-weight:700; font-size:34px; letter-spacing:.14em; text-transform:uppercase; color:var(--gold); }
    .big { font-weight:900; font-size:96px; line-height:1; text-transform:uppercase; letter-spacing:-.01em; text-shadow:0 6px 30px rgba(0,0,0,.55); }
    .gold { color:var(--gold); }
    .red { color:var(--red); }
"""

def enter_exit(sel, dur, t_in=0.0, kind="up", exit_pad=0.3):
    """Return JS for a standard enter + clean exit."""
    frm = {"up": "{opacity:0, y:40, filter:'blur(8px)'}",
           "pop": "{opacity:0, scale:0.6, filter:'blur(6px)'}",
           "left": "{opacity:0, x:-80, filter:'blur(8px)'}",
           "blur": "{opacity:0, filter:'blur(12px)'}"}[kind]
    to = "{opacity:1, y:0, x:0, scale:1, filter:'blur(0px)', duration:0.45, ease:'expo.out'}" if kind != "pop" else \
         "{opacity:1, scale:1, filter:'blur(0px)', duration:0.5, ease:'back.out(1.6)'}"
    return (f"tl.fromTo('{sel}', {frm}, {to}, {t_in});\n"
            f"    tl.to('{sel}', {{opacity:0, y:-20, filter:'blur(8px)', duration:0.25, ease:'power3.in'}}, {round(dur - exit_pad, 2)});\n")

# 1. Hook headline (0 -> 5.1) then RM150,000 counter (5.1 -> 9.6)
ch("hook", 0, 5.1, "",
   """<div class="zone"><div id="hook-k" class="kicker pill">Kisah Seorang Pesara</div>
      <div id="hook-t" class="big" style="margin-top:22px;font-size:68px">Tukar Simpanan<br/>ke <span class="gold">Emas?</span></div></div>""",
   "tl.set('#hook-k', {opacity:1}, 0);\n"
   "    tl.set('#hook-t', {opacity:1}, 0);  // on screen from frame 0: it is the thumbnail\n"
   "    tl.to(['#hook-k','#hook-t'], {opacity:0, filter:'blur(8px)', duration:0.2, ease:'power3.in'}, 4.85);\n")

ch("money", 5.1, 9.6, "",
   """<div class="zone"><div id="money-k" class="kicker">Simpanan selepas bersara</div>
      <div id="money-n" class="big gold" style="font-size:150px;margin-top:6px">RM0</div></div>""",
   enter_exit('#money-k', 4.5, 0.0, "up") +
   "    tl.fromTo('#money-n', {opacity:0, scale:0.7}, {opacity:1, scale:1, duration:0.45, ease:'back.out(1.7)'}, 0.08);\n"
   "    const m = {v:0};\n"
   "    tl.fromTo(m, {v:0}, {v:150000, duration:0.85, ease:'power2.out', onUpdate(){ document.querySelector('#money-n').textContent = 'RM' + (Math.round(m.v/1000)*1000).toLocaleString('en-US'); }}, 0.12);\n"
   "    tl.to('#money-n', {opacity:0, scale:0.9, filter:'blur(8px)', duration:0.25, ease:'power3.in'}, 4.2);\n")

# 2. Savings -> gold bar (9.6 -> 12.95)
ch("split", 9.6, 12.95,
   """    .bar { width:820px; height:84px; border-radius:42px; background:rgba(255,255,255,.18); overflow:hidden; position:relative; margin-top:26px; box-shadow:0 10px 40px rgba(0,0,0,.4);}
    #split-fill { position:absolute; left:0; top:0; bottom:0; width:100%; background:linear-gradient(90deg,#FFE08A,#F7BE2F 40%,#C98A12); transform-origin:left center; }
    .lbls { width:820px; display:flex; justify-content:space-between; margin-top:14px; font-weight:800; font-size:34px; }""",
   """<div class="zone"><div id="split-t" class="big" style="font-size:64px">Sebahagian Besar <span class="gold">→ Emas</span></div>
      <div id="split-b" class="bar"><div id="split-fill"></div></div>
      <div id="split-l" class="lbls"><span class="gold">EMAS 70%</span><span>TUNAI</span></div></div>""",
   enter_exit('#split-t', 3.35, 0.0, "up") +
   "    tl.fromTo('#split-b', {opacity:0}, {opacity:1, duration:0.3}, 0.15);\n"
   "    tl.fromTo('#split-fill', {scaleX:0}, {scaleX:0.7, duration:1.1, ease:'power3.out'}, 0.35);\n"
   "    tl.fromTo('#split-l', {opacity:0}, {opacity:1, duration:0.3}, 0.9);\n"
   "    tl.to(['#split-b','#split-l'], {opacity:0, duration:0.2, ease:'power3.in'}, 3.05);\n")

# 3. KENAPA? (12.95 -> 13.9)
ch("why", 12.95, 13.9, "",
   """<div class="zone"><div id="why-t" class="big gold" style="font-size:170px">KENAPA?</div></div>""",
   "tl.fromTo('#why-t', {opacity:0, scale:1.6, filter:'blur(14px)'}, {opacity:1, scale:1, filter:'blur(0px)', duration:0.28, ease:'expo.out'}, 0.02);\n"
   "    tl.to('#why-t', {opacity:0, scale:0.9, duration:0.15, ease:'power3.in'}, 0.78);\n")

# 4. Store wealth long term (14.0 -> 19.3)
ch("wealth", 14.0, 19.3, "",
   """<div class="zone"><div id="wealth-k" class="kicker pill">Tujuan dia</div>
      <div id="wealth-t" class="big" style="font-size:78px;margin-top:20px">Simpan Kekayaan</div>
      <div id="wealth-s" class="big gold" style="font-size:78px">Jangka Panjang</div></div>""",
   enter_exit('#wealth-k', 5.3, 0.05, "up") + "    " +
   enter_exit('#wealth-t', 5.3, 3.0, "blur") + "    " +
   enter_exit('#wealth-s', 5.3, 4.1, "pop"))

# 5. ILMU (19.32 -> 21.48)
ch("ilmu", 19.32, 21.48, "",
   """<div class="zone"><div id="ilmu-k" class="kicker">Di sinilah pentingnya</div>
      <div id="ilmu-t" class="big gold" style="font-size:190px;letter-spacing:.04em">ILMU</div></div>""",
   enter_exit('#ilmu-k', 2.16, 0.2, "up", 0.2) +
   "    tl.fromTo('#ilmu-t', {opacity:0, scale:2.2, filter:'blur(18px)'}, {opacity:1, scale:1, filter:'blur(0px)', duration:0.35, ease:'expo.out'}, 1.5);\n"
   "    tl.to('#ilmu-t', {opacity:0, filter:'blur(8px)', duration:0.15, ease:'power3.in'}, 1.98);\n")

# 6. Price chart up/down (21.6 -> 24.9)
ch("chart", 21.6, 24.9,
   """    #chart-svg { width:860px; height:200px; overflow:visible; }""",
   """<div class="zone"><div id="chart-t" class="kicker" style="font-size:30px">Harga emas naik &amp; turun</div>
      <svg id="chart-svg" viewBox="0 0 860 200"><path id="chart-p" d="M10 150 L120 90 L210 130 L320 60 L410 120 L520 40 L610 110 L720 70 L850 20" fill="none" stroke="#F7BE2F" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/></svg></div>""",
   enter_exit('#chart-t', 3.3, 0.0, "up") +
   "    tl.fromTo('#chart-p', {strokeDashoffset:1.1}, {strokeDashoffset:0, duration:2.1, ease:'power1.inOut'}, 0.2);\n"
   "    tl.to('#chart-svg', {opacity:0, duration:0.2, ease:'power3.in'}, 3.0);\n")

# 7. Down: no panic / Up: no rush (24.9 -> 30.6)
ROW = """    .row { display:flex; align-items:center; gap:22px; background:var(--panel); border-radius:24px; padding:18px 34px; margin:10px 0; font-weight:800; font-size:40px; box-shadow:0 10px 40px rgba(0,0,0,.45); }
    .ico { font-size:46px; width:56px; text-align:center; }"""
ch("calm", 24.9, 30.6, ROW,
   """<div class="zone"><div id="calm-a" class="row"><span class="ico red">▼</span><span>Harga turun → <span class="gold">Tak panik</span></span></div>
      <div id="calm-b" class="row"><span class="ico" style="color:#3DDC84">▲</span><span>Harga naik → <span class="gold">Tak gopoh jual</span></span></div></div>""",
   enter_exit('#calm-a', 5.7, 0.08, "left") + "    " + enter_exit('#calm-b', 5.7, 2.6, "left"))

# 8. Original purpose (30.6 -> 33.3)
ch("purpose", 30.6, 33.3, "",
   """<div class="zone"><div id="purpose-t" class="big" style="font-size:64px">Faham <span class="gold">Tujuan</span><br/>Beli Emas</div></div>""",
   enter_exit('#purpose-t', 2.7, 0.1, "blur", 0.25))

# 9. Not quick profit / diversify / preserve (33.4 -> 42.55)
ch("goal", 33.4, 42.55, ROW,
   """<div class="zone" style="top:300px;height:270px"><div id="goal-a" class="row"><span class="ico" style="color:#FF5A5A">✕</span><span style="text-decoration:line-through;text-decoration-color:#E3262D;text-decoration-thickness:6px">Untung cepat</span></div>
      <div id="goal-b" class="row"><span class="ico gold">✓</span><span>Pelbagaikan simpanan</span></div>
      <div id="goal-c" class="row"><span class="ico gold">✓</span><span>Jaga nilai kekayaan</span></div></div>""",
   enter_exit('#goal-a', 9.15, 0.15, "pop") + "    " + enter_exit('#goal-b', 9.15, 3.75, "left") + "    " + enter_exit('#goal-c', 9.15, 5.5, "left"))

# 10. Warning (42.62 -> 45.6)
ch("warn", 42.62, 45.6,
   """    .warn { background:var(--red); border-radius:26px; padding:22px 40px; box-shadow:0 14px 50px rgba(0,0,0,.5); }""",
   """<div class="zone"><div id="warn-t" class="warn"><div class="big" style="font-size:66px">⚠ Jangan Ikut<br/>Bulat-Bulat</div></div></div>""",
   "tl.fromTo('#warn-t', {opacity:0, scale:0.5, rotation:-6}, {opacity:1, scale:1, rotation:0, duration:0.45, ease:'back.out(1.8)'}, 0.08);\n"
   "    tl.to('#warn-t', {opacity:0, scale:0.92, duration:0.2, ease:'power3.in'}, 2.7);\n")

# 11. Checklist (45.7 -> 52.3)
ch("check", 45.7, 52.3, ROW.replace("font-size:46px; box", "font-size:42px; box").replace("padding:18px 34px; margin:10px 0", "padding:12px 30px; margin:6px 0"),
   """<div class="zone" style="top:296px;height:270px"><div id="check-k" class="kicker" style="margin-bottom:6px;font-size:28px">Wang pesara perlu ambil kira</div>
      <div id="check-a" class="row"><span class="ico gold">✓</span><span>Perbelanjaan harian</span></div>
      <div id="check-b" class="row"><span class="ico gold">✓</span><span>Kos kesihatan</span></div>
      <div id="check-c" class="row"><span class="ico gold">✓</span><span>Dana kecemasan</span></div></div>""",
   enter_exit('#check-k', 6.6, 0.1, "up") + "    " + enter_exit('#check-a', 6.6, 2.55, "pop") + "    " +
   enter_exit('#check-b', 6.6, 3.8, "pop") + "    " + enter_exit('#check-c', 6.6, 5.2, "pop"))

# 12. Not all savings (52.4 -> 55.45)
ch("notall", 52.4, 55.45, "",
   """<div class="zone"><div id="notall-t" class="big" style="font-size:72px"><span class="red">Bukan Semua</span> Simpanan<br/>Sesuai Jadi Emas</div></div>""",
   enter_exit('#notall-t', 3.05, 0.05, "blur", 0.25))

# 13. Knowledge not trend (55.5 -> 58.95)
ch("trend", 55.5, 58.95, "",
   """<div class="zone"><div id="trend-a" class="big" style="font-size:80px">Dengan <span class="gold">ILMU</span></div>
      <div id="trend-b" class="big" style="font-size:60px;margin-top:10px;opacity:.95">bukan sekadar ikut <span style="text-decoration:line-through;text-decoration-color:#E3262D;text-decoration-thickness:7px">TREND</span></div></div>""",
   enter_exit('#trend-a', 3.45, 1.2, "pop") + "    " + enter_exit('#trend-b', 3.45, 1.95, "up"))

# 14. Books (59.01 -> 68.79) - lower panel; video wrapper is reframed upward by the root timeline.
ch("books", 59.01, 68.79,
   """    #books-panel { position:absolute; left:0; right:0; top:840px; bottom:0; background:linear-gradient(180deg, rgba(8,12,14,0) 0, rgba(8,12,14,.92) 80px, #0b1113 100%); }
    #books-k { position:absolute; left:120px; right:160px; top:930px; text-align:center; }
    #books-img { position:absolute; left:200px; top:900px; width:640px; height:640px; object-fit:contain; filter:drop-shadow(0 24px 40px rgba(0,0,0,.6)); }
    #books-tags { position:absolute; left:120px; right:160px; top:1470px; display:flex; justify-content:center; gap:18px; }
    .tag { font-weight:900; font-size:30px; padding:10px 20px; border-radius:14px; background:var(--gold); color:#111; text-transform:uppercase; }
    #books-name { position:absolute; left:130px; right:170px; top:1555px; text-align:center; background:var(--panel); border:2px solid rgba(247,190,47,.6); border-radius:24px; padding:18px 20px; }
    #books-name .n { font-weight:900; font-size:46px; }
    #books-name .r { font-weight:700; font-size:28px; letter-spacing:.16em; color:var(--gold); text-transform:uppercase; margin-top:4px; }""",
   """<div id="books-panel"></div>
      <div id="books-k" class="kicker" style="top:930px">Buku Cadangan</div>
      <img id="books-img" src="assets/books.png" alt="Buku Wang Emas dan Misi Bebas Hutang" />
      <div id="books-tags"><div id="books-t1" class="tag">Wang Emas</div><div id="books-t2" class="tag">Misi Bebas Hutang</div></div>
      <div id="books-name"><div class="n">Tn Mohd Zulkifli Shafie</div><div class="r">Mentor Emas</div></div>""",
   "tl.fromTo('#books-panel', {opacity:0, y:300}, {opacity:1, y:0, duration:0.55, ease:'expo.out'}, 0.0);\n"
   "    tl.fromTo('#books-k', {opacity:0, y:20}, {opacity:1, y:0, duration:0.4, ease:'expo.out'}, 0.2);\n"
   "    tl.fromTo('#books-img', {opacity:0, y:220, scale:0.85, rotation:-4}, {opacity:1, y:0, scale:1, rotation:0, duration:0.8, ease:'expo.out'}, 0.3);\n"
   "    tl.fromTo('#books-t1', {opacity:0, scale:0.5}, {opacity:1, scale:1, duration:0.4, ease:'back.out(1.8)'}, 4.2);\n"
   "    tl.fromTo('#books-t2', {opacity:0, scale:0.5}, {opacity:1, scale:1, duration:0.4, ease:'back.out(1.8)'}, 5.4);\n"
   "    tl.fromTo('#books-name', {opacity:0, y:60}, {opacity:1, y:0, duration:0.5, ease:'expo.out'}, 7.0);\n"
   "    tl.to(['#books-panel','#books-k','#books-img','#books-tags','#books-name'], {opacity:0, y:80, duration:0.3, ease:'power3.in'}, 9.4);\n")

# 15. Understand first (68.85 -> 74.3)
ch("first", 68.85, 74.3, "",
   """<div class="zone"><div id="first-k" class="kicker pill">Ingat!</div>
      <div id="first-t" class="big" style="font-size:60px;margin-top:20px">Faham Dulu<br/><span class="gold">Apa &amp; Kenapa</span><br/>Kita Beli</div></div>""",
   enter_exit('#first-k', 5.45, 0.05, "pop") + "    " + enter_exit('#first-t', 5.45, 1.9, "blur"))

# 16. Payoff quote (74.35 -> 78.15)
ch("quote", 74.35, 78.15, "",
   """<div class="zone"><div id="quote-a" class="big" style="font-size:58px">Jangan sekadar miliki emas,</div>
      <div id="quote-b" class="big gold" style="font-size:92px;margin-top:12px">Milikilah Ilmu</div></div>""",
   enter_exit('#quote-a', 3.8, 0.05, "up") +
   "    tl.fromTo('#quote-b', {opacity:0, scale:1.8, filter:'blur(16px)'}, {opacity:1, scale:1, filter:'blur(0px)', duration:0.4, ease:'expo.out'}, 2.2);\n"
   "    tl.to('#quote-b', {opacity:0, filter:'blur(8px)', duration:0.2, ease:'power3.in'}, 3.55);\n")

# 17. CTA (78.2 -> 84.99)
ch("cta", 78.2, OLD_DUR,
   """    #cta-box { background:var(--panel); border:3px solid var(--gold); border-radius:30px; padding:22px 40px; box-shadow:0 14px 50px rgba(0,0,0,.5); }
    #cta-free { display:inline-block; background:var(--red); color:#fff; font-weight:900; font-size:40px; padding:6px 22px; border-radius:12px; margin-top:12px; }
    #cta-link { font-weight:800; font-size:36px; margin-top:14px; }""",
   """<div class="zone" style="top:290px;height:280px"><div id="cta-box"><div class="kicker">Daftar Akaun</div>
      <div class="big" style="font-size:80px">Public <span class="gold">Gold</span></div>
      <div id="cta-free">PERCUMA</div>
      <div id="cta-link">Link di bio / komen <span id="cta-arrow" style="display:inline-block">👇</span></div></div></div>""",
   "tl.fromTo('#cta-box', {opacity:0, y:-60, scale:0.9}, {opacity:1, y:0, scale:1, duration:0.55, ease:'expo.out'}, 0.0);\n"
   "    tl.fromTo('#cta-free', {opacity:0, scale:0.3}, {opacity:1, scale:1, duration:0.4, ease:'back.out(2)'}, 1.7);\n"
   "    tl.fromTo('#cta-arrow', {y:-12}, {y:6, duration:0.35, ease:'power2.inOut', yoyo:true, repeat:9}, 2.6);\n")

# ----------------------------------------------------------------------------
# Write chapter files
# ----------------------------------------------------------------------------
for c in CH:
    doc = f"""<template>
  <style>{COMMON_CSS}{c['css']}
  </style>
  <div id="root" data-composition-id="{c['id']}" data-width="{W}" data-height="{H}" data-layout-allow-caption-zone>
    {c['body']}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {c['js']}
    window.__timelines["{c['id']}"] = tl;
  </script>
</template>
"""
    open(f"{P}/compositions/{c['id']}.html", "w").write(doc)

# ----------------------------------------------------------------------------
# Captions
# ----------------------------------------------------------------------------
words = json.load(open(f"{P}/transcript.json"))
SKIP = (R(59.01), R(68.79, True))  # book card carries the names on screen
groups, cur = [], []
for i, w in enumerate(words):
    if SKIP[0] <= w["start"] < SKIP[1]:
        continue
    if cur:
        prev = cur[-1]
        gap = w["start"] - prev["end"]
        if len(cur) >= 4 or gap >= 0.25 or prev["text"][-1] in ".,?!":
            groups.append(cur); cur = []
    cur.append(w)
if cur: groups.append(cur)

cap_html = []
for gi, g in enumerate(groups):
    start = max(0.05, g[0]["start"] - 0.05)
    nxt = groups[gi + 1][0]["start"] - 0.05 if gi + 1 < len(groups) else DUR
    end = min(g[-1]["end"] + 0.35, nxt, DUR - 0.02)
    spans = " ".join(f'<span id="cw-{w["id"]}" class="cw" data-s="{w["start"]:.2f}" data-e="{max(w["end"], w["start"] + 0.15):.2f}">{html.escape(w["text"].strip(".,?!") or w["text"])}</span>' for w in g)
    cap_html.append(f'<div id="cg-{gi}" class="cg" data-s="{start:.2f}" data-e="{end:.2f}">{spans}</div>')

cap_doc = f"""<template>
  <style>
    #root {{ position:absolute; inset:0; }}
    .cg {{ position:absolute; left:110px; right:150px; top:1290px; text-align:center; opacity:0;
          font-family:'Montserrat', sans-serif; font-weight:900; font-size:58px; line-height:1.12; text-transform:uppercase; color:#fff;
          -webkit-text-stroke:3px rgba(0,0,0,.85); paint-order:stroke fill; text-shadow:0 6px 18px rgba(0,0,0,.6); overflow:visible; }}
    .cw {{ display:inline-block; margin:0 .14em; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{chr(10).join('    ' + h for h in cap_html)}
  </div>
  <script>
    // Each caption group and word carries its own times (data-s / data-e, seconds).
    const tl = gsap.timeline({{ paused: true }});
    document.querySelectorAll('#root .cg').forEach((g) => {{
      const s = +g.dataset.s, e = +g.dataset.e;
      tl.fromTo(g, {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.12, ease: 'power2.out' }}, s);
      g.querySelectorAll('.cw').forEach((w) => {{
        tl.fromTo(w, {{ color: '#ffffff', scale: 1 }}, {{ color: '#F7BE2F', scale: 1.1, duration: 0.08, ease: 'power2.out' }}, +w.dataset.s);
        tl.to(w, {{ color: '#ffffff', scale: 1, duration: 0.1 }}, +w.dataset.e);
      }});
      tl.to(g, {{ opacity: 0, duration: 0.1, ease: 'power2.in' }}, e - 0.1);
      tl.set(g, {{ opacity: 0, visibility: 'hidden' }}, e);
    }});
    window.__timelines["captions"] = tl;
  </script>
</template>
"""
open(f"{P}/compositions/captions.html", "w").write(cap_doc)

# ----------------------------------------------------------------------------
# Sound effects: (picture time, file, volume). Start = t + 1 frame - onset.
# ----------------------------------------------------------------------------
DURS = {"whoosh.mp3": .575, "whoosh-short.mp3": .575, "pop.mp3": .72, "impact-bass-1.mp3": 2.116,
        "sparkle.mp3": 1.802, "ping.mp3": 1.32, "click-soft.mp3": .366, "riser.mp3": 10.0}
ONSET = {"whoosh.mp3": .065, "whoosh-short.mp3": .065, "pop.mp3": .11, "impact-bass-1.mp3": .045,
         "sparkle.mp3": .02, "ping.mp3": .32, "click-soft.mp3": .045, "riser.mp3": 3.472}
SFX = [
    (0.15, "whoosh-short.mp3", .35), (5.2, "pop.mp3", .9), (6.0, "sparkle.mp3", .25),
    (9.75, "whoosh.mp3", .35), (12.97, "impact-bass-1.mp3", .16), (14.05, "whoosh-short.mp3", .3),
    (20.82, "impact-bass-1.mp3", .14), (21.6, "whoosh.mp3", .3), (24.98, "pop.mp3", .8), (27.5, "pop.mp3", .8),
    (31.0, "whoosh-short.mp3", .28), (33.55, "click-soft.mp3", 1.0), (37.15, "ping.mp3", .7), (38.9, "ping.mp3", .7),
    (42.7, "impact-bass-1.mp3", .13), (45.8, "whoosh-short.mp3", .3), (48.27, "pop.mp3", .8), (49.5, "pop.mp3", .8),
    (50.9, "pop.mp3", .8), (52.45, "whoosh.mp3", .3), (56.7, "ping.mp3", .7),
    (59.01, "whoosh.mp3", .4), (62.6, "whoosh-short.mp3", .3), (63.21, "pop.mp3", .8), (64.41, "pop.mp3", .8),
    (66.01, "sparkle.mp3", .25), (68.8, "whoosh.mp3", .35), (76.55, "impact-bass-1.mp3", .16),
    (78.2, "whoosh.mp3", .4), (79.9, "pop.mp3", .9),
]
sfx_html = []
for i, (t, f, v) in enumerate(SFX):
    st = round(R(t) + 1 / 30 - ONSET[f], 3)
    med = 0
    if st < 0: med, st = -st, 0
    sfx_html.append(f'      <audio id="sfx-{i}" class="clip" src="assets/sfx/{f}" data-start="{st}"' +
                    (f' data-media-start="{med:.3f}"' if med else "") +
                    f' data-duration="{DURS[f]-med:.3f}" data-track-index="{6 + (i % 2)}" data-volume="{v}"></audio>')
# riser into the payoff (Milikilah ILMU at 76.55)
sfx_html.append(f'      <audio id="sfx-riser" class="clip" src="assets/sfx/riser.mp3" data-start="{R(76.55)-3.472:.3f}" data-duration="3.5" data-track-index="8" data-volume="0.12" data-fade-in="1.5"></audio>')

# ----------------------------------------------------------------------------
# Root
# ----------------------------------------------------------------------------
# Warm "Natural Portrait" grade (skin-soft), chosen with grade-compare; applied by the HyperFrames runtime.
GRADE = {"preset": "skin-soft", "intensity": 0.68, "adjust": {"exposure": 0.04, "contrast": 0.05, "highlights": -0.08,
         "shadows": 0.08, "temperature": 0.16, "tint": 0.02, "vibrance": 0.05}, "details": {"vignette": 0.04}}
GRADE_ATTR = html.escape(json.dumps(GRADE, separators=(",", ":")), quote=True)

hosts = "\n".join(
    f'      <div id="{c["id"]}" data-composition-id="{c["id"]}" data-composition-src="compositions/{c["id"]}.html" '
    f'data-start="{c["start"]}" data-duration="{c["dur"]}" data-track-index="2" data-track-kind="graphics" '
    f'data-width="{W}" data-height="{H}" style="z-index:3"></div>' for c in CH)

# camera states: (time, scale, y, instant?)  instant at hidden jump cuts, eased for emphasis
CAM = [
    (0.0, 1.0, 0, True), (12.95, 1.18, 0, True), (13.9, 1.0, 0, True), (19.32, 1.08, 0, True),
    (20.75, 1.16, 0, False), (21.48, 1.0, 0, True), (33.33, 1.07, 0, True), (42.58, 1.15, 0, True),
    (45.62, 1.0, 0, True), (55.43, 1.08, 0, True), (59.01, 1.0, -420, False), (68.79, 1.0, 0, True),
    (76.5, 1.14, 0, False), (78.2, 1.05, 0, True),
]
cam_js = []
for t, s, y, inst in CAM:
    t = 0.0 if t == 0 else R(t)
    near = [c for c in [0.0] + CUTS if abs(t - c) < 0.4]
    if inst and near: t = near[0]          # jump cut: switch framing on the cut itself
    else: inst = False                     # no cut here any more: ease the move
    if inst:
        cam_js.append(f"      tl.set('#cam', {{scale:{s}, y:{y}}}, {t});")
    else:
        cam_js.append(f"      tl.to('#cam', {{scale:{s}, y:{y}, duration:0.45, ease:'power3.inOut'}}, {t});")

index = f"""<!doctype html>
<html lang="ms">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>{FONTS}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ margin:0; width:{W}px; height:{H}px; overflow:hidden; background:#0b1113; }}
      #root {{ position:relative; width:100%; height:100%; overflow:hidden; }}
      #cam {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; transform-origin:540px 880px; z-index:1; }}
      #talk {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; object-fit:cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
      <div id="cam">
        <video id="talk" class="clip" src="assets/talk.mp4" data-color-grading="{GRADE_ATTR}" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline></video>
      </div>
      <audio id="voice" class="clip" src="assets/voice.wav" data-start="0" data-duration="{DUR}" data-track-index="5" data-volume="1"></audio>
{chr(10).join(sfx_html)}
{hosts}
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{DUR}" data-track-index="3" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:4"></div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cam_js)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(f"{P}/index.html", "w").write(index)
print("chapters", len(CH), "caption groups", len(groups), "sfx", len(SFX))
