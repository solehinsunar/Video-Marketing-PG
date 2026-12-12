// DESIGN 3: render fail konten jadi PNG / MP4 (1080×1920)
// Guna:
//   node templates/design-3/render.js <video.html> stills [folder]      gambar akhir setiap babak (lalai: <konten>/babak)
//   node templates/design-3/render.js <video.html> video  [fail.mp4]    video penuh + suara (lalai: <konten>/video-60s.mp4)
//   node templates/design-3/render.js <cover.html> shot   [fail.png]    satu gambar (lalai: <konten>/cover-9x16.png)
// Tambah --safe untuk lapisan semakan kawasan selamat (untuk semak sahaja, jangan upload).
// Perlu: Node.js, Playwright (Chromium), ffmpeg
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");
const os = require("os");
const { spawnSync } = require("child_process");

(async () => {
  const args = process.argv.slice(2).filter((a) => !a.startsWith("--"));
  const safe = process.argv.includes("--safe");
  const fpsArg = process.argv.find((a) => a.startsWith("--fps="));
  const fps = fpsArg ? +fpsArg.split("=")[1] : 30;
  const [html, mode = "stills", outArg] = args;
  if (!html) { console.log("Guna: node render.js <fail.html> stills|video|shot [output] [--safe]"); process.exit(1); }
  const file = path.resolve(html), dir = path.dirname(file);

  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  page.on("console", (m) => console.log("[page]", m.text()));
  await page.goto("file://" + file + "?render=1" + (safe ? "&safe=1" : ""));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForFunction(() => [...document.images].every((i) => i.complete));

  if (mode === "shot") {
    const out = path.resolve(outArg || path.join(dir, "cover-9x16.png"));
    await page.screenshot({ path: out });
    console.log("siap:", out);
  } else if (mode === "stills") {
    const outDir = path.resolve(outArg || path.join(dir, "babak"));
    fs.mkdirSync(outDir, { recursive: true });
    for (const [name, t] of await page.evaluate(() => window.STILLS)) {
      await page.evaluate((t) => window.renderAt(t), t);
      await page.screenshot({ path: path.join(outDir, name + ".png") });
      console.log(name, t.toFixed(2));
    }
  } else if (mode === "video") {
    const out = path.resolve(outArg || path.join(dir, "video-60s.mp4"));
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "d3-"));
    const total = await page.evaluate(() => window.TOTAL);
    const audio = path.resolve(dir, await page.evaluate(() => window.CFG.audio));
    const n = Math.ceil(total * fps);
    for (let i = 0; i < n; i++) {
      await page.evaluate((t) => window.renderAt(t), i / fps);
      await page.screenshot({ path: path.join(tmp, String(i).padStart(5, "0") + ".jpg"), type: "jpeg", quality: 92 });
      if (i % 300 === 0) console.log(`frame ${i}/${n}`);
    }
    const r = spawnSync("ffmpeg", ["-v", "error", "-y", "-framerate", String(fps), "-i", path.join(tmp, "%05d.jpg"), "-i", audio,
      "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
      "-shortest", "-movflags", "+faststart", out], { stdio: "inherit" });
    fs.rmSync(tmp, { recursive: true, force: true });
    if (r.status !== 0) process.exit(r.status || 1);
    console.log("siap:", out);
  }
  await browser.close();
})();
