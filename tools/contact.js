// Contact sheet: node tools/contact.js out.png columns width_per_page img1.png img2.png ...
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const [out, cols, w, ...imgs] = process.argv.slice(2);
  const c = Number(cols), pw = Number(w), ph = Math.round(pw * 792 / 612);
  const rows = Math.ceil(imgs.length / c);
  const html = `<html><body style="margin:0;background:#c9c9c9;display:grid;grid-template-columns:repeat(${c},${pw}px);gap:8px;padding:8px">` +
    imgs.map(i => `<div style="position:relative"><img src="file://${path.resolve(i)}" style="width:${pw}px;height:${ph}px;display:block;background:#fff"><span style="position:absolute;left:4px;top:2px;font:11px sans-serif;color:#888">${path.basename(i, '.png')}</span></div>`).join('') + '</body></html>';
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: c * (pw + 8) + 8, height: rows * (ph + 8) + 8 } });
  const tmp = path.resolve(out) + '.html';
  fs.writeFileSync(tmp, html);
  await page.goto('file://' + tmp);
  await page.waitForTimeout(200);
  await page.screenshot({ path: out, fullPage: true });
  fs.unlinkSync(tmp);
  await browser.close();
})();
