// Render template/index.html jadi gambar PNG setiap babak, atau frame video.
// Guna:  node template/render.js stills <folder-output>
//        node template/render.js frames <folder-output> [fps]
// Kemudian gabung frame + suara dengan ffmpeg (lihat template/README.md).
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

(async () => {
  const [mode = "stills", outDir = "out", fps = "30"] = process.argv.slice(2);
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  page.on("console", (m) => console.log("[page]", m.text()));
  await page.goto("file://" + path.resolve(__dirname, "index.html") + "?render=1");
  await page.evaluate(() => document.fonts.ready);
  await page.waitForFunction(() => [...document.images].every((i) => i.complete));

  if (mode === "stills") {
    const stills = await page.evaluate(() => window.STILLS);
    for (const [name, t] of stills) {
      await page.evaluate((t) => window.renderAt(t), t);
      await page.screenshot({ path: path.join(outDir, name + ".png") });
      console.log(name, t.toFixed(2));
    }
  } else {
    const total = await page.evaluate(() => window.TOTAL);
    const n = Math.ceil(total * +fps);
    for (let i = 0; i < n; i++) {
      await page.evaluate((t) => window.renderAt(t), i / +fps);
      await page.screenshot({ path: path.join(outDir, String(i).padStart(5, "0") + ".jpg"), type: "jpeg", quality: 92 });
      if (i % 300 === 0) console.log(`frame ${i}/${n}`);
    }
  }
  await browser.close();
})();
