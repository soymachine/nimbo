// Print an HTML file of SVG pages to a vector PDF: node tools/proof.js in.html out.pdf width_in height_in
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [html, out, w, h] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + path.resolve(html));
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: out, width: w + 'in', height: h + 'in', printBackground: true, preferCSSPageSize: true });
  await browser.close();
})();
