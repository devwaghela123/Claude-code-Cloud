// Builds experiments 12 / 13 / 14: boards (out/avitor_x<id>_draft.jpg), overview (out/avitor_x_overview.jpg),
// and print-at-home A4 mock-ups with cut and fold lines (out/avitor_x<id>_A4_mockup.pdf). Run: node make_x.js
const {chromium} = require('playwright'); const path = require('path');
const url = q => 'file://' + path.resolve(__dirname, 'avitor_x.html') + '?' + q;
(async () => {
 const b = await chromium.launch(); const p = await b.newPage();
 const load = async q => {await p.goto(url(q)); await p.waitForFunction(() => document.title == 'ready', null, {timeout: 60000})};
 const shot = async (q, out) => {
  // 3D layers drop out of very tall viewports, so render with a modest viewport and capture the full page
  await p.setViewportSize({width: 1400, height: 1200}); await load(q);
  const [w, h] = await p.evaluate(() => [document.body.offsetWidth, document.body.offsetHeight]);
  await p.setViewportSize({width: w, height: 1200}); await load(q);
  await p.screenshot({path: path.resolve(__dirname, 'out', out), type: 'jpeg', quality: 88, fullPage: true, clip: {x: 0, y: 0, width: w, height: h}})};
 for (const id of (process.argv[2] || '12,13,14').split(',')) {
  await shot('x=' + id, `avitor_x${id}_draft.jpg`);
  await load('x=' + id + '&v=print');
  await p.pdf({path: path.resolve(__dirname, 'out', `avitor_x${id}_A4_mockup.pdf`), printBackground: true, preferCSSPageSize: true});
 }
 if (!process.argv[2]) await shot('v=overview', 'avitor_x_overview.jpg');
 await b.close();
})();
