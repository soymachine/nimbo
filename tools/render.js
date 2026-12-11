// Render SVG files to PNG with the pre-installed Chromium.
// usage: node tools/render.js out_dir scale file1.svg [file2.svg ...]
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const [outDir, scale, ...files] = process.argv.slice(2);
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: Number(scale) || 1 });
  for (const f of files) {
    const abs = path.resolve(f);
    const svg = fs.readFileSync(abs, 'utf8');
    const m = svg.match(/width="([\d.]+)" height="([\d.]+)"/);
    const w = Math.round(parseFloat(m[1])), h = Math.round(parseFloat(m[2]));
    await page.setViewportSize({ width: w, height: h });
    await page.goto('file://' + abs);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(50);
    const out = path.join(outDir, path.basename(f).replace(/\.svg$/, '.png'));
    await page.screenshot({ path: out, clip: { x: 0, y: 0, width: w, height: h } });
  }
  await browser.close();
})();
