// Builds a set of experiments: boards (out/<pre><id>_draft.jpg), overview (out/<pre>_overview.jpg) and print-at-home
// mock-ups with cut and fold lines (out/<pre><id>_mockup.pdf, A4 or A3 to fit).
// Run: node make_x.js [ids|all] [x|gate]    e.g. node make_x.js all gate
const {chromium} = require('playwright'); const path = require('path');
const SETS = {x: {ids: '12,13,14', pre: 'avitor_x'}, gate: {ids: '15,16,17', pre: 'avitor_gate'}, sales: {ids: '18,19,20', pre: 'avitor_sales'}};
const S = SETS[process.argv[3] || 'x'];
const url = q => 'file://' + path.resolve(__dirname, 'avitor_x.html') + '?' + q + '&set=' + (process.argv[3] || 'x');
(async () => {
 const b = await chromium.launch(); const p = await b.newPage();
 const load = async q => {await p.goto(url(q)); await p.waitForFunction(() => document.title == 'ready', null, {timeout: 60000})};
 const shot = async (q, out) => {
  // 3D layers drop out of very tall viewports, so render with a modest viewport and capture the full page
  await p.setViewportSize({width: 1400, height: 1200}); await load(q);
  const [w, h] = await p.evaluate(() => [document.body.offsetWidth, document.body.offsetHeight]);
  await p.setViewportSize({width: w, height: 1200}); await load(q);
  await p.screenshot({path: path.resolve(__dirname, 'out', out), type: 'jpeg', quality: 88, fullPage: true, clip: {x: 0, y: 0, width: w, height: h}})};
 if (process.argv[4] == 'press') {      // printer file only: node make_x.js 16 gate press
  await load('x=' + process.argv[2] + '&v=press');
  await p.pdf({path: path.resolve(__dirname, 'out', `${S.pre}${process.argv[2]}_PRINT.pdf`), printBackground: true, preferCSSPageSize: true});
  return b.close()}
 for (const id of (process.argv[2] && process.argv[2] != 'all' ? process.argv[2] : S.ids).split(',')) {
  await shot('x=' + id, `${S.pre}${id}_draft.jpg`);
  await load('x=' + id + '&v=print');
  await p.pdf({path: path.resolve(__dirname, 'out', `${S.pre}${id}_mockup.pdf`), printBackground: true, preferCSSPageSize: true});
 }
 if (!process.argv[2] || process.argv[2] == 'all') await shot('v=overview', `${S.pre}_overview.jpg`);
 await b.close();
})();
