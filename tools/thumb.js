// Downscale a PNG to a small online-store thumbnail: node tools/thumb.js in.png out.png width_px
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const [src, out, w] = process.argv.slice(2);
  const width = Number(w);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width, height: Math.round(width * 1.35) } });
  const tmp = path.resolve(out) + '.html';
  fs.writeFileSync(tmp, `<html><body style="margin:0"><img id="i" src="file://${path.resolve(src)}" style="width:${width}px;display:block"></body></html>`);
  await page.goto('file://' + tmp);
  const box = await page.locator('#i').boundingBox();
  await page.screenshot({ path: out, clip: { x: 0, y: 0, width, height: Math.round(box.height) } });
  fs.unlinkSync(tmp);
  await browser.close();
})();
