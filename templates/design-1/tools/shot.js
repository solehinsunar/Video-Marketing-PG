const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto('file://' + process.argv[2]); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  console.log('font ok:', await p.evaluate(() => document.fonts.check('900 40px Montserrat')));
  await p.screenshot({ path: process.argv[3] }); await b.close();
})();
