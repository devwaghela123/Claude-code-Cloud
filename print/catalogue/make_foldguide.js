// AVITOR poster fold: a picture guide to folding it (Dev, 4 Dec: "how do I even print it? like those origami 2D tutorials").
// Uses the real artwork from out/AVITOR_PosterFold_3-12TR<SUF>.pdf, so it always matches the card.
//   node print/catalogue/make_foldguide.js            → out/AVITOR_PosterFold_folding_guide.jpg
//   VARIANT=jivo node print/catalogue/make_foldguide.js → out/AVITOR_PosterFold_Jivo_folding_guide.jpg
// Fold geometry (checked against the imposition in make_posterfold.js): side A (poster) face up; fold 1 brings the top half
// down over the bottom (poster inside), the spread lands face up and upright; fold 2 brings the left half over the right
// (spread inside), the front cover lands on top, upright, folds on its left and top edges; the back is underneath.
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const HERE = __dirname, OUT = path.join(HERE, 'out');
const SUF = process.env.VARIANT === 'jivo' ? '_Jivo' : '';
const SCR = '/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/fold';
fs.mkdirSync(SCR, { recursive: true });
execFileSync('pdftoppm', ['-r', '90', '-png', path.join(OUT, 'AVITOR_PosterFold_3-12TR' + SUF + '.pdf'), path.join(SCR, 'pg' + SUF)], { stdio: 'ignore' });
const img = i => 'file://' + path.join(SCR, `pg${SUF}-${i}.png`);
const COVER = img(1), SPREAD = img(2), POSTER = img(3), BACK = img(4);
const font = f => 'file://' + path.join(HERE, 'fonts', f);

const K = 1.12;                      // px per mm in the step pictures
const mm = v => (v * K).toFixed(1) + 'px';
const W = 297, H = 210;
const bg = (u, w, h, x = 0, y = 0) => `background:url(${u}) ${-x * K}px ${-y * K}px/${w * K}px ${h * K}px no-repeat`;
const box = (x, y, w, h, style, inner = '') => `<div style="position:absolute;left:${mm(x)};top:${mm(y)};width:${mm(w)};height:${mm(h)};${style}">${inner}</div>`;

// dashed fold line + arrows in mm coordinates, drawn on top of a flat sheet
const svg = (w, h, body) => `<svg style="position:absolute;left:0;top:0;overflow:visible" width="${w * K}" height="${h * K}" viewBox="0 0 ${w} ${h}">
  <defs><marker id="ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
  <path d="M0 0 L10 5 L0 10 z" fill="#e8412f"/></marker></defs>${body}</svg>`;
const fold = (x1, y1, x2, y2, t, tx, ty) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#ffd34d" stroke-width="2.2" stroke-dasharray="9 6"/>
  ${t ? `<text x="${tx}" y="${ty}" fill="#ffd34d" font-size="13" font-family="IS" font-weight="600">${t}</text>` : ''}`;
const arrow = d => `<path d="${d}" fill="none" stroke="#e8412f" stroke-width="3.4" stroke-linecap="round" marker-end="url(#ah)"/>`;

const sheetA = box(0, 0, 2 * W, 2 * H, bg(POSTER, 2 * W, 2 * H));
const sideB = box(0, 0, 2 * W, H, bg(SPREAD, 2 * W, H) + ';transform:rotate(180deg)') +
  box(0, H, W, H, bg(BACK, W, H)) + box(W, H, W, H, bg(COVER, W, H));
const chip = (cx, cy, t) => `<div class="chip" style="left:${mm(cx)};top:${mm(cy)}">${t}</div>`;
const flat = (w, h, inner) => `<div class="flat" style="width:${mm(w)};height:${mm(h)}">${inner}</div>`;

// 3D: the table tilted away; the moving flap carries its front face and the face that ends up showing
const t3 = (w, h, inner, dx = 0, dy = 0) => `<div class="scene" style="width:${mm(w)};height:${mm(h)};left:${dx}px;top:${dy}px"><div class="table" style="width:${mm(w)};height:${mm(h)}">${inner}</div></div>`;
const fold1mid = t3(2 * W, 2 * H,
  box(0, H, 2 * W, H, bg(POSTER, 2 * W, 2 * H, 0, H)) +
  `<div class="flap" style="left:0;top:0;width:${mm(2 * W)};height:${mm(H)};transform-origin:50% 100%;transform:rotateX(-${process.env.A1||150}deg)">
     <div class="face" style="${bg(POSTER, 2 * W, 2 * H)}"></div>
     <div class="face" style="${bg(SPREAD, 2 * W, H)};transform:rotateX(180deg)"></div></div>`, 0, -150);
const fold2mid = t3(2 * W, H,
  box(W, 0, W, H, bg(SPREAD, 2 * W, H, W, 0)) +
  `<div class="flap" style="left:0;top:0;width:${mm(W)};height:${mm(H)};transform-origin:100% 50%;transform:rotateY(${process.env.A2||140}deg)">
     <div class="face" style="${bg(SPREAD, 2 * W, H)}"></div>
     <div class="face" style="${bg(COVER, W, H)};transform:rotateY(180deg)"></div></div>`, -170, -20);

const step = (n, title, line, fig, extra = '') => `<section class="st"><div class="hd"><span class="n">${n}</span><div><h3>${title}</h3><p>${line}</p></div></div>
  <div class="fig">${fig}${extra}</div></section>`;

const steps = [
  step(1, 'Print side A', 'One A2 sheet, 594 × 420 mm, landscape. Side A is the poster with the four rooms.',
    flat(2 * W, 2 * H, sheetA) + `<div class="tag">SIDE A</div>`),
  step(2, 'Print side B on the back', 'Same sheet, turned over left to right, same top edge. The top half is upside down on purpose.',
    flat(2 * W, 2 * H, sideB + chip(W, H / 2, 'SPREAD, upside down on purpose') + chip(W / 2, H * 1.5, 'BACK') + chip(W * 1.5, H * 1.5, 'FRONT COVER'))+ `<div class="tag">SIDE B</div>`),
  step(3, 'Fold 1: top half down', 'Poster face up. Fold the top half down onto the bottom half, poster inside. Crease firmly.',
    flat(2 * W, 2 * H, sheetA + svg(2 * W, 2 * H, fold(0, H, 2 * W, H, 'FOLD 1', 8, H - 8) +
      arrow(`M ${W - 40} 30 C ${W + 120} 40, ${W + 130} ${H + 120}, ${W + 10} ${H + 180}`)))),
  step(4, 'Halfway through fold 1', 'The back of the top half is the spread. It lands face up and the right way round.',
    fold1mid),
  step(5, 'Fold 2: left half over the right', 'Spread face up. Fold the left half over onto the right half, spread inside.',
    flat(2 * W, H, box(0, 0, 2 * W, H, bg(SPREAD, 2 * W, H)) + svg(2 * W, H, fold(W, 0, W, H, 'FOLD 2', W + 8, 18) +
      arrow(`M 60 ${H - 40} C 140 ${-40}, ${W + 90} ${-40}, ${W + 200} ${H - 60}`)))),
  step(6, 'Halfway through fold 2', 'The back of the left half is the front cover. It lands on top.', fold2mid),
];
const done = `<section class="st done"><div class="hd"><span class="n">7</span><div><h3>Done: A4 landscape, 297 × 210 mm</h3>
  <p>Front cover on top; the folds are its left and top edges. Turn it over: the back, with the contacts and QR codes.</p></div></div>
  <div class="fig row">${flat(W, H, box(0, 0, W, H, bg(COVER, W, H)) + svg(W, H, `<line x1="0" y1="0" x2="0" y2="${H}" stroke="#ffd34d" stroke-width="4"/><line x1="0" y1="0" x2="${W}" y2="0" stroke="#ffd34d" stroke-width="4"/>`))}
  <div class="turn">turn over<br><span>⟲</span></div>${flat(W, H, box(0, 0, W, H, bg(BACK, W, H)))}</div></section>`;
const R = 0.42;   // the opening strip, smaller
const sm = (u, w, h) => `<div class="thumb" style="width:${(w * K * R).toFixed(0)}px;height:${(h * K * R).toFixed(0)}px;background:url(${u}) 0 0/100% 100%"></div>`;
const opens = `<section class="st open"><div class="hd"><span class="n">✓</span><div><h3>How the customer opens it</h3>
  <p>Open the cover like a book; then lift the spread up to open the A2 poster.</p></div></div>
  <div class="fig row">${sm(COVER, W, H)}<div class="ar">→</div>${sm(SPREAD, 2 * W, H)}<div class="ar">→</div>${sm(POSTER, 2 * W, 2 * H)}</div></section>`;

const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:I;src:url(${font('Inter-Regular.otf')})}@font-face{font-family:IS;src:url(${font('Inter-SemiBold.otf')})}
@font-face{font-family:D;src:url(${font('InterDisplay-Light.otf')})}
*{box-sizing:border-box}body{margin:0;background:#efeae1;color:#1b2233;font-family:I}
.pg{width:2280px;padding:56px 60px 50px}
h1{font:300 54px/1.1 D;margin:0}.sub{font:20px/1.5 I;color:#4a5263;margin:12px 0 0}
.legend{display:flex;gap:36px;margin:22px 0 34px;font:17px I;color:#4a5263;align-items:center}
.legend i{display:inline-block;width:46px;border-top:3px dashed #c99a00;vertical-align:middle;margin-right:10px}
.legend b{display:inline-block;width:40px;height:3px;background:#e8412f;vertical-align:middle;margin-right:10px;position:relative}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:26px}
.st{background:#fff;border-radius:14px;padding:24px 26px 26px;box-shadow:0 1px 0 #d8d1c4}
.hd{display:flex;gap:16px;align-items:flex-start;min-height:92px}
.n{flex:none;width:44px;height:44px;border-radius:50%;background:#1b2233;color:#fff;font:600 22px/44px IS;text-align:center}
h3{font:600 22px/1.25 IS;margin:4px 0 6px}.hd p{font:16.5px/1.45 I;color:#4a5263;margin:0}
.fig{position:relative;height:500px;display:flex;align-items:center;justify-content:center}
.flat{position:relative;box-shadow:0 6px 18px rgba(20,25,40,.28)}
.chip{position:absolute;transform:translate(-50%,-50%);background:#fff;color:#1b2233;font:600 15px IS;padding:7px 14px;border-radius:20px;white-space:nowrap;box-shadow:0 2px 8px rgba(0,0,0,.35)}
.tag{position:absolute;right:30px;top:2px;font:600 14px IS;color:#8a8f9c;letter-spacing:.08em}
.scene{position:relative;perspective:1900px;perspective-origin:50% 30%}
.table{position:relative;transform-style:preserve-3d;transform:translateY(40px) rotateX(32deg)}
.table>div{transform-style:preserve-3d}
.flap{position:absolute;transform-style:preserve-3d}
.face{position:absolute;inset:0;backface-visibility:hidden;box-shadow:0 0 0 .5px rgba(0,0,0,.25)}
.done,.open{grid-column:span 3}
.done .fig{height:290px;gap:60px}.open .fig{height:300px;gap:34px}
.row{display:flex;align-items:center;justify-content:center}
.turn{font:600 17px/1.4 IS;color:#4a5263;text-align:center}.turn span{font-size:40px;color:#e8412f}
.thumb{box-shadow:0 6px 18px rgba(20,25,40,.28)}.ar{font:300 54px D;color:#e8412f}
.foot{margin-top:26px;font:16px/1.5 I;color:#6a7080}
</style></head><body><div class="pg">
<h1>AVITOR poster fold: how to print and fold it</h1>
<p class="sub">One A2 sheet (594 × 420 mm), printed on both sides, folded twice to A4 landscape (297 × 210 mm). Send the printer the <b>_PRINT.pdf</b>; it has both sides with bleed, crop and fold marks.</p>
<div class="legend"><span><i></i>fold line (yellow dashes)</span><span><b></b>direction to fold (red arrow)</span><span>Ask the printer to score both folds first (170 gsm silk or matt) so the navy does not crack.</span></div>
<div class="grid">${steps.join('')}${done}${opens}</div>
</div></body></html>`;

(async () => {
  const f = path.join(SCR, 'guide' + SUF + '.html');
  fs.writeFileSync(f, html);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 2280, height: 1000 }, deviceScaleFactor: 1 });
  await p.goto('file://' + f, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  const out = path.join(OUT, 'AVITOR_PosterFold' + SUF + '_folding_guide.jpg');
  await p.locator('.pg').screenshot({ path: out, type: 'jpeg', quality: 90 });
  await b.close(); console.log(out);
})();
