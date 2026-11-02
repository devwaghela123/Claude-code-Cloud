// Builds the tri-fold drafts: review boards (out/avitor_trifold_<id>_draft.jpg), the overview
// (out/avitor_trifold_overview.jpg) and print-at-home A4 mock-ups (out/avitor_trifold_<id>_A4_mockup.pdf).
// Run: node make_trifold.js
const {chromium} = require('playwright'); const path = require('path');
const url = q => 'file://' + path.resolve(__dirname, 'avitor_trifold.html') + '?' + q;
(async () => {
 const b = await chromium.launch(); const p = await b.newPage({deviceScaleFactor: 1});
 const load = async q => {await p.goto(url(q)); await p.waitForFunction(() => document.title == 'ready'); await p.waitForTimeout(300)};
 for (const id of ['09', '10', '11']) {
  await load('d=' + id);
  const [w, h] = await p.evaluate(() => [document.body.scrollWidth, document.body.scrollHeight]);
  await p.setViewportSize({width: w, height: h});
  await p.screenshot({path: path.resolve(__dirname, 'out', `avitor_trifold_${id}_draft.jpg`), type: 'jpeg', quality: 88});
  await load('d=' + id + '&v=print');
  await p.pdf({path: path.resolve(__dirname, 'out', `avitor_trifold_${id}_A4_mockup.pdf`), width: '297mm', height: '210mm', printBackground: true, preferCSSPageSize: true, margin: {top: 0, right: 0, bottom: 0, left: 0}});
 }
 await load('v=overview');
 const [w, h] = await p.evaluate(() => [document.body.scrollWidth, document.body.scrollHeight]);
 await p.setViewportSize({width: w, height: h});
 await p.screenshot({path: path.resolve(__dirname, 'out', 'avitor_trifold_overview.jpg'), type: 'jpeg', quality: 88});
 await b.close();
})();
