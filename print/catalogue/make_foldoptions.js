// Portrait folding options for the AVITOR card, origami-style diagrams (Dev, 4 Dec: "5 origami style, non verbose images").
//   node print/catalogue/make_foldoptions.js → out/fold_options/Fold_<n>_<name>.jpg
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const HERE = __dirname, OUT = path.join(HERE, 'out', 'fold_options');
fs.mkdirSync(OUT, { recursive: true });
const font = f => 'file://' + path.join(HERE, 'fonts', f);

// a sheet state: w × h mm, fold lines, arrows (mm, in the sheet's own coordinates)
const V = (x, m) => ({ x, m }), Hz = (y, m) => ({ y, m });          // m = mountain fold, else valley
const arr = (x1, y1, cx, cy, x2, y2) => ({ d: [x1, y1, cx, cy, x2, y2] });
const OPTIONS = [
  { name: 'Cross_fold', title: 'Cross fold', spec: 'A2 · 420 × 594 → A4 portrait · opens to an A3 spread, then the A2 poster',
    states: [{ w: 420, h: 594, folds: [Hz(297)], arrows: [arr(330, 90, 520, 300, 330, 500)], label: 'A2' },
      { w: 420, h: 297, folds: [V(210)], arrows: [arr(90, 150, 210, -90, 330, 150)], label: 'A3' },
      { w: 210, h: 297, closed: true, label: 'A4 · 21 × 29.7 cm' }],
    edge: null },
  { name: 'Gatefold', title: 'Gatefold', spec: 'A3 · 420 × 297 → A4 portrait · two doors open from the middle',
    states: [{ w: 420, h: 297, folds: [V(105), V(315)], arrows: [arr(40, 150, 105, 20, 165, 150), arr(380, 150, 315, 20, 255, 150)], label: 'A3' },
      { w: 210, h: 297, closed: true, seam: 105, label: 'A4 · 21 × 29.7 cm' }],
    edge: 'gate' },
  { name: 'Roll_fold', title: 'Roll fold', spec: '630 × 297 → A4 portrait · three panels roll in; the inner one is 3 mm narrower',
    states: [{ w: 630, h: 297, folds: [V(210), V(420)], arrows: [arr(560, 150, 420, 10, 300, 150)], label: '3 panels' },
      { w: 420, h: 297, folds: [V(210)], arrows: [arr(350, 150, 210, 10, 80, 150)], label: '' },
      { w: 210, h: 297, closed: true, label: 'A4 · 21 × 29.7 cm' }],
    edge: 'roll' },
  { name: 'Accordion', title: 'Accordion (Z-fold)', spec: '840 × 297 → A4 portrait · opens into one long strip of four panels',
    states: [{ w: 840, h: 297, folds: [V(210), V(420, true), V(630)], arrows: [arr(150, 150, 210, 30, 270, 150), arr(360, 150, 420, 270, 480, 150), arr(570, 150, 630, 30, 690, 150)], label: '4 panels' },
      { w: 210, h: 297, closed: true, label: 'A4 · 21 × 29.7 cm' }],
    edge: 'zig' },
  { name: 'Pull-down_accordion', title: 'Pull-down accordion', spec: '210 × 891 → A4 portrait · opens downwards into one tall poster',
    states: [{ w: 210, h: 891, folds: [Hz(297), Hz(594, true)], arrows: [arr(150, 230, 260, 297, 150, 370), arr(60, 530, -50, 594, 60, 660)], label: '3 panels' },
      { w: 210, h: 297, closed: true, label: 'A4 · 21 × 29.7 cm' }],
    edge: 'zigv' },
  { name: 'Half_fold', title: 'Half fold', spec: 'A3 · 420 × 297 → A4 portrait · one fold, opens like a book',
    states: [{ w: 420, h: 297, folds: [V(210)], arrows: [arr(330, 150, 210, 10, 90, 150)], label: 'A3' },
      { w: 210, h: 297, closed: true, label: 'A4 · 21 × 29.7 cm' }],
    edge: 'half' },
  { name: 'Double_parallel', title: 'Double parallel fold', spec: '840 × 297 → A4 portrait · folded in half, then in half again',
    states: [{ w: 840, h: 297, folds: [V(420)], arrows: [arr(700, 150, 420, -20, 140, 150)], label: '4 panels' },
      { w: 420, h: 297, folds: [V(210)], arrows: [arr(90, 150, 210, 10, 330, 150)], label: '' },
      { w: 210, h: 297, closed: true, label: 'A4 · 21 × 29.7 cm' }],
    edge: 'dpar' },
  { name: 'Double_gatefold', title: 'Double gatefold', spec: '840 × 297 → A4 portrait · two doors, then a big four-panel inside',
    states: [{ w: 840, h: 297, folds: [V(210), V(630)], arrows: [arr(100, 150, 210, 10, 320, 150), arr(740, 150, 630, 10, 520, 150)], label: '4 panels' },
      { w: 420, h: 297, folds: [V(210)], seam: 210, arrows: [arr(330, 150, 210, 10, 90, 150)], label: '' },
      { w: 210, h: 297, closed: true, label: 'A4 · 21 × 29.7 cm' }],
    edge: 'dgate' },
  { name: 'Map_fold', title: 'Map fold', spec: '840 × 594 → A4 portrait · accordion, then in half · opens to a huge poster',
    states: [{ w: 840, h: 594, folds: [V(210), V(420, true), V(630), Hz(297)], arrows: [arr(150, 150, 210, 40, 270, 150), arr(360, 150, 420, 260, 480, 150), arr(570, 150, 630, 40, 690, 150)], label: '8 panels' },
      { w: 210, h: 594, folds: [Hz(297)], arrows: [arr(150, 90, 300, 297, 150, 500)], label: '' },
      { w: 210, h: 297, closed: true, label: 'A4 · 21 × 29.7 cm' }],
    edge: null, edgeText: 'accordion first, then one fold across' },
  { name: 'Step_fold', title: 'Step fold', spec: '210 × 554 → A4 portrait · folded off-centre so a strip of the back peeks out below',
    states: [{ w: 210, h: 554, folds: [Hz(257)], arrows: [arr(105, 120, 290, 257, 105, 420)], label: '2 panels' },
      { w: 210, h: 297, closed: true, tab: 40, label: 'A4 · 21 × 29.7 cm' }],
    edge: 'step' },
  { name: 'Pocket_folder', title: 'Pocket folder', spec: '420 × 397 → A4 portrait folder · a flap glued up as a pocket for loose cards',
    states: [{ w: 420, h: 397, folds: [Hz(297), V(210)], glue: 297, arrows: [arr(320, 370, 420, 297, 320, 220)], label: 'flat' },
      { w: 420, h: 297, folds: [V(210)], pocket: 100, arrows: [arr(330, 90, 210, -40, 90, 90)], label: 'pocket + cards' },
      { w: 210, h: 297, closed: true, label: 'A4 · 21 × 29.7 cm' }],
    edge: null, edgeText: 'a folder: cards slide into the pocket' },
];

const RED = '#e8412f', INK = '#1b2233';
function stateSVG(st, s) {
  const W = st.w * s, H = st.h * s, pad = 0;
  let g = `<rect x="0" y="0" width="${W}" height="${H}" fill="${st.closed ? '#1d2a4a' : '#fffdf8'}" stroke="${INK}" stroke-width="2"/>`;
  if (st.tab) g = `<rect x="0" y="0" width="${W}" height="${H}" fill="#3a4a72" stroke="${INK}" stroke-width="2"/><rect x="0" y="0" width="${W}" height="${H - st.tab * s}" fill="#1d2a4a" stroke="${INK}" stroke-width="2"/>`;
  if (st.glue) g += `<rect x="0" y="${st.glue * s}" width="${W}" height="${H - st.glue * s}" fill="#efe6d2"/><rect x="0" y="0" width="${W}" height="${H}" fill="none" stroke="${INK}" stroke-width="2"/>`;
  if (st.pocket) g += `<rect x="${W * .58}" y="${H - st.pocket * s - 70 * s}" width="${W * .3}" height="${(st.pocket + 60) * s}" fill="#dfe6f3" stroke="${INK}" stroke-width="1.5"/><rect x="${W * .62}" y="${H - st.pocket * s - 50 * s}" width="${W * .3}" height="${(st.pocket + 40) * s}" fill="#e9eef7" stroke="${INK}" stroke-width="1.5"/><rect x="0" y="${H - st.pocket * s}" width="${W}" height="${st.pocket * s}" fill="#efe6d2" stroke="${INK}" stroke-width="2"/>`;
  if (st.closed) g += `<text x="${W / 2}" y="${(st.tab ? H - st.tab * s : H) / 2 + 8}" text-anchor="middle" fill="#fff" font-family="IS" font-size="22" letter-spacing="2">COVER</text>`;
  if (st.seam) g += `<line x1="${st.seam * s}" y1="0" x2="${st.seam * s}" y2="${H}" stroke="#fff" stroke-width="2"/>`;
  for (const f of st.folds || []) {
    const dash = f.m ? '14 5 3 5' : '10 7', col = f.m ? '#2a6fdb' : RED;
    g += f.x !== undefined ? `<line x1="${f.x * s}" y1="-12" x2="${f.x * s}" y2="${H + 12}" stroke="${col}" stroke-width="3" stroke-dasharray="${dash}"/>`
      : `<line x1="-12" y1="${f.y * s}" x2="${W + 12}" y2="${f.y * s}" stroke="${col}" stroke-width="3" stroke-dasharray="${dash}"/>`;
  }
  for (const a of st.arrows || []) {
    const [x1, y1, cx, cy, x2, y2] = a.d.map(v => v * s);
    g += `<path d="M${x1} ${y1} Q${cx} ${cy} ${x2} ${y2}" fill="none" stroke="${INK}" stroke-width="3.2" marker-end="url(#ah)"/>`;
  }
  return { W, H, svg: `<svg width="${W + 2 * pad}" height="${H + 2 * pad}" viewBox="${-pad} ${-pad} ${W + 2 * pad} ${H + 2 * pad}" style="overflow:visible">
    <defs><marker id="ah" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="${INK}"/></marker></defs>
    <rect x="6" y="8" width="${W}" height="${H}" fill="rgba(20,25,40,.12)"/>${g}</svg>`, label: st.label };
}
// edge view: how the panels stack when closed
function edgeSVG(kind) {
  const L = 150, g = 12, st = `fill="none" stroke="${INK}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"`;
  const p = {
    half: `<path ${st} d="M${L} 0 H0 Q-${g} ${g / 2} 0 ${g} H${L}"/>`,
    dpar: `<path ${st} d="M${L} 0 H0 Q-${2 * g} ${1.5 * g} 0 ${3 * g} H${L} Q${L + g} ${2.5 * g} ${L} ${2 * g} H0 Q-${g} ${1.5 * g} 0 ${g} H${L - 6}"/>`,
    dgate: `<path ${st} d="M${L - 6} ${2 * g} H0 Q-${g} ${2.5 * g} 0 ${3 * g} H${L} Q${L + 2.5 * g} ${1.5 * g} ${L} 0 H0 Q-${g} ${g / 2} 0 ${g} H${L - 6}"/>`,
    step: `<path ${st} d="M0 ${L} V${g} Q0 0 ${g / 2} 0 Q${g} 0 ${g} ${g} V${L * .78}"/>`,
    gate: `<path ${st} d="M${L / 2 - 3} 0 H0 Q-${g} ${g / 2} 0 ${g} H${L} Q${L + g} ${g / 2} ${L} 0 H${L / 2 + 3}"/>`,
    roll: `<path ${st} d="M${L - 8} ${g} H0 Q-${g} ${g / 2} 0 0 H${L} Q${L + g * 1.5} ${g} ${L} ${2 * g} H0"/>`,
    zig: `<path ${st} d="M0 0 H${L} Q${L + g} ${g / 2} ${L} ${g} H0 Q-${g} ${1.5 * g} 0 ${2 * g} H${L} Q${L + g} ${2.5 * g} ${L} ${3 * g} H0"/>`,
    zigv: `<path ${st} d="M0 0 V${L} Q${g / 2} ${L + g} ${g} ${L} V0 Q${1.5 * g} -${g} ${2 * g} 0 V${L}"/>`,
  }[kind];
  const tall = kind === 'zigv' || kind === 'step';
  const vb = tall ? `-30 -30 ${2 * g + 60} ${L + 60}` : `-30 -20 ${L + 60} ${4 * g + 40}`;
  return `<svg viewBox="${vb}" width="${tall ? 90 : 230}" height="${tall ? 200 : 110}">${p}</svg>`;
}

const page = (o, i) => {
  const maxW = 2150, maxH = 820, gap = 110;
  const sumW = o.states.reduce((a, s) => a + s.w, 0), maxSH = Math.max(...o.states.map(s => s.h));
  const s = Math.min((maxW - gap * (o.states.length - 1) - 40 * o.states.length - 140) / (sumW + 72), maxH / maxSH);
  const parts = o.states.map(st => stateSVG(st, s));
  const row = parts.map((p, k) => `<div class="st">${p.svg}<div class="lb">${p.label}</div></div>${k < parts.length - 1 ? '<div class="go">→</div>' : ''}`).join('') +
    `<div class="st ph"><svg width="${72 * s}" height="${147 * s}" style="overflow:visible"><rect x="0" y="0" width="${72 * s}" height="${147 * s}" rx="${9 * s}" fill="#d9d4ca" stroke="#8a8f9c" stroke-width="2"/></svg><div class="lb">phone, to scale</div></div>`;
  return `<div class="pg" id="p${i}"><div class="top"><span class="n">${i + 1}</span><h1>${o.title}</h1></div><p class="sp">${o.spec}</p>
    <div class="row">${row}</div>
    <div class="bot">${o.edge ? `<div class="edge">${edgeSVG(o.edge)}<span>edge view, closed</span></div>` : `<div class="edge"><span>${o.edgeText || 'two folds at right angles'}</span></div>`}
    <div class="lg"><span><svg width="50" height="6"><line x1="0" y1="3" x2="50" y2="3" stroke="${RED}" stroke-width="3" stroke-dasharray="10 7"/></svg>valley fold (folds towards you)</span><span><svg width="50" height="6"><line x1="0" y1="3" x2="50" y2="3" stroke="#2a6fdb" stroke-width="3" stroke-dasharray="14 5 3 5"/></svg>mountain fold (folds away)</span><span><b>⤻</b> fold this way</span></div></div></div>`;
};

const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:I;src:url(${font('Inter-Regular.otf')})}@font-face{font-family:IS;src:url(${font('Inter-SemiBold.otf')})}@font-face{font-family:D;src:url(${font('InterDisplay-Light.otf')})}
body{margin:0;background:#f3efe7}
.pg{width:2400px;height:1350px;padding:60px 80px;box-sizing:border-box;background:#f3efe7;color:${INK};font-family:I;position:relative}
.top{display:flex;align-items:center;gap:18px}.n{width:52px;height:52px;border-radius:50%;background:${INK};color:#fff;font:600 26px/52px IS;text-align:center}
h1{font:300 60px D;margin:0}.sp{font:26px I;color:#4a5263;margin:12px 0 0 70px}
.row{position:absolute;left:0;right:0;top:190px;bottom:170px;display:flex;align-items:center;justify-content:center;gap:20px}.ph{align-self:flex-end;margin-left:30px}
.st{display:flex;flex-direction:column;align-items:center}.lb{font:600 22px IS;color:#6a7080;margin-top:22px;letter-spacing:.06em}
.go{font:300 64px D;color:#9aa0ac;margin:0 6px}
.bot{position:absolute;left:70px;right:70px;bottom:46px;display:flex;justify-content:space-between;align-items:flex-end}
.edge{display:flex;align-items:center;gap:18px;font:22px I;color:#6a7080}
.lg svg{vertical-align:middle;margin-right:10px}.lg{display:flex;gap:34px;font:22px I;color:#4a5263}.lg i{display:inline-block;width:46px;vertical-align:middle;margin-right:10px;border-top:3px dashed ${RED}}
.lg i.m{border-top:3px dotted #2a6fdb}.lg b{font-size:24px;margin-right:8px}
</style></head><body>${OPTIONS.map(page).join('')}</body></html>`;

(async () => {
  const f = path.join(OUT, '_options.html'); fs.writeFileSync(f, html);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 2400, height: 1350 } });
  await p.goto('file://' + f); await p.evaluate(() => document.fonts.ready);
  for (let i = 0; i < OPTIONS.length; i++) {
    const out = path.join(OUT, `Fold_${i + 1}_${OPTIONS[i].name}.jpg`);
    await p.locator('#p' + i).screenshot({ path: out, type: 'jpeg', quality: 90 }); console.log(out);
  }
  await b.close(); fs.unlinkSync(f);
})();
