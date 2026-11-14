// Build the AVITOR UK market entry PDF.
// Usage (from the repo root, where playwright resolves):
//   python3 reports/pdf_build/make_charts.py && node reports/pdf_build/build.js [--png outdir]
const path = require('path');
const { chromium } = require('playwright');

const here = __dirname;
const html = 'file://' + path.join(here, 'report.html');
const out = path.join(here, '..', 'AVITOR UK market entry.pdf');

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto(html, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({
    path: out,
    format: 'A4',
    printBackground: true,
    preferCSSPageSize: true,
  });
  await browser.close();
  console.log('PDF written:', out);
})();
