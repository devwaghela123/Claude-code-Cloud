// AVITOR gatefold, 3 to 12 TR (Dev, 4 Dec: "something folding", not a catalogue; chose the A4 gatefold).
// Closed: A4 portrait, two doors meeting down the middle of the cover. Open: one 418 × 297 mm inside, seen all at once:
// the four room photographs big across the top, the five models side by side below. Back: how it works, Jivo, and
// the North East distributor with the locations QR. Same words as before; no drawings; darkest navy; Inter only;
// blue = cooling, red = hot water; hot water up to 50 °C; figures from Jivo's sheet and the tech reference.
// Sheet: doors 104 mm, centre 210 mm (doors 1 mm short of half so they close flat) → 418 × 297 mm flat.
//   node print/catalogue/make_gatefold.js
// → out/AVITOR_Gatefold_3-12TR.pdf (cover, inside, back: for screen) · out/AVITOR_Gatefold_3-12TR_PRINT.pdf
//   (outside + inside sheets, 3 mm bleed, crop and fold marks, notes) · out/AVITOR_Gatefold_overview.jpg
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const HERE = __dirname, OUT = path.join(HERE, 'out'), A = p => path.join(HERE, 'assets', p);
const SCR = '/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/cat';
fs.mkdirSync(OUT, { recursive: true });
const font = f => `data:font/${f.endsWith('ttf') ? 'ttf' : 'otf'};base64,` + fs.readFileSync(path.join(HERE, 'fonts', f)).toString('base64');
const uri = p => `data:image/${p.endsWith('svg') ? 'svg+xml' : p.endsWith('png') ? 'png' : 'jpeg'};base64,` + fs.readFileSync(p).toString('base64');
const n = (v, d) => v.toLocaleString('en-IN', { minimumFractionDigits: d ?? 0, maximumFractionDigits: d ?? 2 });
const H = 297, D = 104, C = 210, FW = D + C + D;

const M = [
  { tr: 3, model: 'AVI36THCS', cool: 10.5, ccop: 3.8, cflow: 30, heat: 15, hcop: 4.8, hflow: 40, input: 4.73, amps: 8.57, noise: 66, conn: 'G 1″', dim: [915, 508, 1270], hw: 510, sh: 8, fits: 'A villa, a large apartment, a clinic.' },
  { tr: 5, model: 'AVI60THCS', cool: 17.5, ccop: 3.2, cflow: 50, heat: 23.4, hcop: 4.2, hflow: 65, input: 8.07, amps: 14, noise: 68, conn: 'G 1″', dim: [915, 508, 1524], hw: 800, sh: 13, fits: 'A family residence, a salon, a small office.' },
  { tr: 8, model: 'AVI96THCS', cool: 28, ccop: 3.8, cflow: 80, heat: 35.26, hcop: 4.8, hflow: 100, input: 11.5, amps: 20, noise: 68, conn: 'G 1¼″', dim: [915, 508, 1524], hw: 1210, sh: 20, fits: 'An office floor, a gym, a commercial kitchen.' },
  { tr: 10, model: 'AVI120THCS', cool: 36.92, ccop: 3.8, cflow: 100, heat: 46.25, hcop: 4.8, hflow: 130, input: 14.3, amps: 24.1, noise: 74, conn: 'G 1½″', dim: [915, 560, 1830], hw: 1590, sh: 26, fits: 'A restaurant, a boutique hotel, a nursing home.' },
  { tr: 12, model: 'AVI144THCS', cool: 42, ccop: 3.8, cflow: 120, heat: 53.2, hcop: 4.8, hflow: 150, input: 17.16, amps: 29.1, noise: 74, conn: 'G 1½″', dim: [915, 560, 1830], hw: 1830, sh: 30, fits: 'Hotels and hospitals; several side by side for more.' },
];
// one photograph per fold zone, cropped to keep the indoor unit and the room
const ROOMS = [['bedroom', 'Bedroom', 'one-way cassette', '18%'], ['living', 'Living room', 'ductable unit', '64%'],
  ['restaurant', 'Restaurant', 'four-way cassettes', '46%'], ['office', 'Meeting room', '360° cassette', '50%']];

const model = m => `<div class="mdl">
  <div class="mc">${m.model}</div>
  <div class="tr"><b>${m.tr}</b><span>TR</span></div>
  <p class="fits">${m.fits}</p>
  <div class="two"><div><span class="c">Cooling</span><b>${n(m.cool)}<i>kW</i></b></div>
    <div><span class="h">Hot water at 50 °C‡</span><b>${n(m.hw)}<i>L/h</i></b></div></div>
  <table class="sp">
    <tr><td>Cooling COP</td><td></td><td>${n(m.ccop, 1)}</td></tr><tr><td>Chilled-water flow</td><td>L/min</td><td>${m.cflow}</td></tr>
    <tr><td>Heating capacity</td><td>kW</td><td>${n(m.heat)}</td></tr><tr><td>Heating COP</td><td></td><td>${n(m.hcop, 1)}</td></tr>
    <tr><td>Hot-water flow</td><td>L/min</td><td>${m.hflow}</td></tr>
    <tr><td>Rated input</td><td>kW</td><td>${n(m.input)}</td></tr><tr><td>Rated current</td><td>A</td><td>${n(m.amps)}</td></tr>
    <tr><td>Power supply</td><td></td><td>380/400 V · 3-ph · 50 Hz</td></tr><tr><td>Water connections</td><td></td><td>${m.conn}</td></tr><tr><td>Sound</td><td>dB(A)</td><td>under ${m.noise}</td></tr>
    <tr><td>Length</td><td>mm</td><td>${n(m.dim[0])}</td></tr><tr><td>Width</td><td>mm</td><td>${n(m.dim[1])}</td></tr><tr><td>Height</td><td>mm</td><td>${n(m.dim[2])}</td></tr>
  </table></div>`;

function build(print) {
  const photo = k => uri(A(print ? `rooms/print/${k}.jpg` : `rooms/${k}.jpg`));
  const hero = uri(A('avitor_hero_white_hi.png'));
  // panels as boxes on a sheet; b = bleed. Each sheet is one flex row of panels whose outer edges carry the bleed.
  const S = {};
  // inside: L door | centre | R door
  S.inside = `<div class="sheet inside">
    <div class="band">${ROOMS.map(([k, t, u, x], i) => `<figure style="left:${[0, D, D + C / 2, D + C][i]}mm;width:${[D, C / 2, C / 2, D][i]}mm">
      <img src="${photo(k)}" style="object-position:${x} 50%"><figcaption><b>${t}</b> · ${u}</figcaption></figure>`).join('')}</div>
    <div class="kick" style="left:22mm">The range</div>
    ${M.map((m, i) => `<div class="col" style="left:${[22, D + 8, D + 8 + 67, D + 8 + 134, D + C + 22][i]}mm">${model(m)}</div>`).join('')}
    <div class="every" style="left:${D + 8}mm;width:${C - 16}mm">Every model: the same outdoor design · 380/400 V · 3-phase · 50 Hz · alerts on your phone, in the app · built from standard, proven parts.</div>
  </div>`;
  // outside: R door (cover, right half) | centre (back) | L door (cover, left half)
  const coverL = `<div class="cvL"><img class="logo" src="${uri(A('avitor_white.svg'))}" alt="AVITOR">
      <h1>Cool air.<br>Hot water.<br>Less power.</h1><p class="lede">Cooling and hot water from one outdoor unit.</p>
      <div class="cf"><b>3 to 12 TR</b><span>Cool air down to 16 °C<br>Chilled water at 7 °C<br>Hot water up to 50 °C</span></div></div>`;
  const coverR = `<div class="cvR"><img class="hero" src="${hero}" alt=""></div>`;
  const back = `<div class="bk">
      <div class="k">How it works</div>
      <h2>A normal HVAC system throws away the heat you paid for. AVITOR heats your water with it, for free.</h2>
      <p class="body">AVITOR stands outside, in a yard, on a terrace or in a shaft. It sends chilled water to the indoor units to
      cool the rooms and, from the same heat, hot water to the taps, at the same time. Only water comes indoors; the
      refrigerant stays sealed in the outdoor unit.</p>
      <div class="big3"><div><b class="c">16<i>°C</i></b><span>cool air, down to</span></div><div><b class="c">7<i>°C</i></b><span>chilled water</span></div><div><b class="h">50<i>°C</i></b><span>hot water, up to</span></div>
        <div><b>40<i>%</i></b><span>less power, up to†</span></div></div>
      <div class="war">3-year warranty on the outdoor unit*<span>Built from standard, proven parts, so any trained technician can work on it.</span></div>
      <div class="two2">
        <div><img class="jivo" src="${uri(A('jivo_on_dark.svg'))}" alt="Jivo Smart Climtech">
          <p class="small">AVITOR is designed and made by Jivo Smart Climtech.<br>A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta
          Marg, Patel Chowk, Ghatkopar (E), Mumbai 400 077<br>+91 98201 12340 · +91 91526 13999 · jivoscs.com</p></div>
        <div><div class="k">Distributor for North East</div>
          <div class="kw"><img src="${uri(A('kunwar_logo.svg'))}" alt=""><span>KUNWAR INFO INDIA PVT. LTD</span></div>
          <div class="person">Udham Singh</div>
          <p class="small">+91 93203 07773 · Business Head +91 89767 41171<br>info@kunwarinfoindia.com · kunwarinfoindia.com</p>
          <div class="qrr"><div class="qr">${fs.readFileSync(A('qr_kunwar_locations.svg'), 'utf8')}</div>
            <p class="small"><b>Scan for every location.</b>Call, or get directions in Google Maps.</p></div></div>
      </div>
      <div class="fn">* Terms and conditions apply. † Compared with a standard HVAC system and a separate water heater doing the same work;
      savings depend on use. ‡ Mains water heated from 25 to 50 °C at rated heating capacity. Ratings from Jivo's technical
      specification at chilled water 7 °C and hot water 50 °C; they may change without notice.</div></div>`;
  return { coverL, coverR, back, inside: S.inside };
}

const CSS = `
@font-face{font-family:I;font-weight:400;src:url('${font('Inter-Regular.otf')}')}
@font-face{font-family:I;font-weight:500;src:url('${font('Inter-Medium.otf')}')}
@font-face{font-family:I;font-weight:600;src:url('${font('Inter-SemiBold.otf')}')}
@font-face{font-family:D;font-weight:300;src:url('${font('InterDisplay-Light.otf')}')}
@font-face{font-family:D;font-weight:400;src:url('${font('InterDisplay-Regular.otf')}')}
@font-face{font-family:Arc;font-weight:100 900;font-stretch:62% 125%;src:url('${font('Archivo-VF.ttf')}')}
:root{--bg:#060b18;--tx:#eef1f7;--mu:#8c98b4;--ln:#1d2948;--c:#3d9bff;--h:#ff4b57}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:I,sans-serif;color:var(--tx);-webkit-print-color-adjust:exact;print-color-adjust:exact;font-feature-settings:"tnum","cv11"}
.k,.kick{font:500 8pt/1 I;color:var(--mu);letter-spacing:.02em}
.small{font:400 8pt/1.55 I;color:var(--mu)}.small b{display:block;color:var(--tx);font-weight:600;margin-bottom:.8mm}
/* inside */
.sheet{position:relative;background:var(--bg);overflow:hidden}
.inside{width:${FW}mm;height:${H}mm}
.band figure{position:absolute;top:0;height:128mm}
.band img{display:block;width:100%;height:121mm;object-fit:cover}
.band figcaption{font:400 7pt/1 I;color:var(--mu);padding:2.4mm 0 0 8mm}.band figcaption b{color:var(--tx);font-weight:600}
.band figure:first-child figcaption{padding-left:16mm}
.kick{position:absolute;top:139mm}
.col{position:absolute;top:146mm;width:60mm}
.mc{font:500 7pt/1 I;color:var(--mu)}
.tr{display:flex;align-items:baseline;margin-top:2mm}.tr b{font:300 62pt/.8 D;letter-spacing:-.05em}.tr span{font:400 12pt D;color:var(--mu);margin-left:1.6mm}
.fits{font:400 7.6pt/1.35 I;color:#cdd3e1;margin-top:4mm;height:7mm}
.two{display:grid;grid-template-columns:1fr 1fr;gap:3mm;margin-top:2.5mm;border-top:.2mm solid var(--ln);padding-top:3mm}
.two span{display:block;font:600 6.6pt/1.2 I}.two span.c{color:var(--c)}.two span.h{color:var(--h)}
.two b{display:block;font:300 17pt/1 D;letter-spacing:-.02em;margin-top:1.6mm;white-space:nowrap}.two b i{font:400 7.5pt D;color:var(--mu);margin-left:.8mm;letter-spacing:0}
table.sp{width:100%;border-collapse:collapse;margin-top:4mm}
table.sp td{font:400 6.9pt/1.2 I;padding:1.05mm 0;border-bottom:.12mm solid var(--ln)}
table.sp td:first-child{color:var(--mu)}table.sp td:nth-child(2){color:#5d6a8c;text-align:right;padding-right:2mm;width:9mm}table.sp td:last-child{text-align:right}
.every{position:absolute;bottom:11mm;font:400 6.6pt/1.5 I;color:#6b789c}
/* cover halves (doors) */
.cvL,.cvR,.bk{position:relative;height:${H}mm;background:var(--bg)}
.cvL{width:${D}mm;padding:20mm 0 0 16mm}
.cvL .logo{width:44mm;display:block}
.cvL h1{font:300 33pt/1.02 D;letter-spacing:-.025em;margin-top:56mm}
.cvL .lede{font:400 9pt/1.45 I;color:var(--mu);margin-top:6mm;max-width:70mm}
.cf{position:absolute;left:16mm;bottom:18mm}.cf b{display:block;font:400 14pt/1 D}.cf span{display:block;font:400 7.5pt/1.45 I;color:var(--mu);margin-top:2.2mm}
.cvR{width:${D}mm}
.cvR .hero{position:absolute;right:6mm;bottom:20mm;width:100mm;height:auto}
/* back */
.bk{width:${C}mm;padding:20mm 18mm 0}
.bk h2{font:300 22pt/1.08 D;letter-spacing:-.015em;margin-top:5mm;max-width:160mm}
.bk .body{font:400 9pt/1.55 I;color:#cdd3e1;margin-top:5mm;max-width:160mm}
.big3{display:grid;grid-template-columns:repeat(4,1fr);margin-top:9mm;border-top:.2mm solid var(--ln);padding-top:5mm}
.big3 b{display:block;font:300 40pt/.95 D;letter-spacing:-.035em}.big3 b i{font:400 12pt D;margin-left:1mm;letter-spacing:0}.big3 b.c{color:var(--c)}.big3 b.h{color:var(--h)}
.big3 span{display:block;font:400 7.5pt/1.3 I;color:var(--mu);margin-top:2.5mm}
.war{font:400 11.5pt/1.2 D;margin-top:9mm}.war span{display:block;font:400 7.5pt/1.45 I;color:var(--mu);margin-top:1.6mm}
.two2{display:grid;grid-template-columns:1fr 1fr;gap:12mm;margin-top:11mm;border-top:.2mm solid var(--ln);padding-top:7mm}
.jivo{width:30mm;display:block;margin-bottom:4mm}
.kw{display:flex;align-items:center;gap:3mm;margin-top:4mm}.kw img{width:14mm}.kw span{font:700 9pt/1.1 Arc;font-stretch:78%;letter-spacing:.01em}
.person{font:300 15pt/1 D;margin-top:5mm}.two2 .small{margin-top:2mm}
.qrr{display:flex;gap:4mm;align-items:center;margin-top:5mm}
.qr{width:30mm;height:30mm;flex:none;background:#fff;padding:3.3mm}.qr svg{width:100%;height:100%;display:block}
.fn{position:absolute;left:18mm;right:18mm;bottom:10mm;font:400 6pt/1.5 I;color:#5d6a8c}
`;

(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  const doc = (body, extra = '') => `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}${extra}</style></head><body>${body}</body></html>`;
  const ready = () => p.evaluate(() => document.fonts.ready);
  const R = build(false);

  // screen PDF: 1 the closed front (two doors), 2 the inside as it opens, 3 the back
  await p.setContent(doc(`<div style="display:flex;width:${2 * D + 2}mm;background:#000;gap:2mm">${R.coverL}${R.coverR}</div>
    <div style="page-break-before:always">${R.inside}</div><div style="page-break-before:always">${R.back}</div>`,
    `@page{margin:0}`), { waitUntil: 'networkidle' });
  await ready();
  // pages of different sizes: print each separately and merge with pdf-lib-free approach (three single-page PDFs)
  const one = async (html, w, name) => { await p.setContent(doc(html, `@page{size:${w}mm ${H}mm;margin:0}`), { waitUntil: 'networkidle' }); await ready();
    await p.pdf({ path: path.join(SCR, name), width: `${w}mm`, height: `${H}mm`, printBackground: true }); };
  await one(`<div style="display:flex">${R.coverL}${R.coverR}</div>`, 2 * D, 'g1.pdf');
  await one(R.inside, FW, 'g2.pdf');
  await one(R.back, C, 'g3.pdf');

  // press sheets: outside (R door · back · L door) and inside, 3 mm bleed, crop and fold marks
  const P = build(true), B = 3, MK = 12, SW = FW + 2 * (B + MK), SH = H + 2 * (B + MK);
  const marks = folds => [[0, 0], [1, 0], [0, 1], [1, 1]].map(([r, t]) => `<i class="cr h" style="${r ? 'right' : 'left'}:0;${t ? 'bottom' : 'top'}:${MK + B}mm"></i>
      <i class="cr v" style="${t ? 'bottom' : 'top'}:0;${r ? 'right' : 'left'}:${MK + B}mm"></i>`).join('') +
    folds.map(x => `<i class="fm" style="left:${MK + B + x}mm;top:0"></i><i class="fm" style="left:${MK + B + x}mm;bottom:0"></i>`).join('');
  const sheet = (inner, folds, label) => `<div class="sh"><div class="bl"></div><div class="art">${inner}</div>${marks(folds)}<div class="lab">${label}</div></div>`;
  const outside = `<div style="display:flex">${P.coverR}${P.back}${P.coverL}</div>`;
  const notes = `<div class="nt"><h2>AVITOR gatefold, 3 to 12 TR: printer notes</h2><ul>
    <li>Gatefold. Flat ${FW} × ${H} mm; closed ${C} × ${H} mm (A4 portrait). Panels: doors ${D} mm, centre ${C} mm. The doors are 1 mm short of half, so they meet with a 2 mm gap and close flat.</li>
    <li>Two sides. OUTSIDE, left to right: right door (cover, right half), centre (back cover), left door (cover, left half). INSIDE, left to right: left door, centre, right door.</li>
    <li>3 mm bleed all round; crop marks solid, fold marks dashed. Score both folds before folding. Fold a blank mock-up on the chosen stock first.</li>
    <li>Stock: 300 to 350 gsm silk with soft-touch matt lamination on both sides (the navy must not crack at the folds).</li>
    <li>Colour: one even darkest navy everywhere (screen #060B18). Print it as a rich navy, never black: e.g. C100 M85 Y40 K70 or Pantone 5395 C; total ink no more than 300%. Proof the navy and the photographs.</li>
    <li>Photographs run to the top bleed of the inside. Small light text on navy: hold registration tight.</li>
    <li>QR code (back), vector: 30 mm white tile, code 23.4 mm (29 modules of 0.81 mm) with a 4-module white quiet zone; links to kunwar-avitor.vercel.app. Never shrink it or crop the white. Test-scan the printed proof.</li></ul></div>`;
  const pressCSS = `@page{size:${SW}mm ${SH}mm;margin:0}
    .sh{width:${SW}mm;height:${SH}mm;position:relative;background:#fff;page-break-after:always;overflow:hidden}
    .bl{position:absolute;left:${MK}mm;top:${MK}mm;width:${FW + 2 * B}mm;height:${H + 2 * B}mm;background:var(--bg)}
    .art{position:absolute;left:${MK + B}mm;top:${MK + B}mm}
    .art .band figure:first-child{left:-${B}mm!important;width:${D + B}mm!important}.art .band figure:last-child{width:${D + B}mm!important}
    .art .band figure{top:-${B}mm}.art .band img{height:${121 + B}mm}
    .cr{position:absolute;background:#000}.cr.h{width:${MK - 2}mm;height:.15mm}.cr.v{height:${MK - 2}mm;width:.15mm}
    .fm{position:absolute;width:0;height:${MK - 2}mm;border-left:.15mm dashed #000}
    .lab{position:absolute;left:${MK + B}mm;bottom:2mm;font:6pt I;color:#000}
    .nt{width:${SW}mm;height:${SH}mm;padding:18mm 20mm;background:#fff;color:#060b18;font:9.5pt/1.55 I}.nt h2{font:400 14pt D;margin:0 0 5mm}.nt li{margin:0 0 2mm 5mm}`;
  await p.setContent(doc(sheet(outside, [D, D + C], 'AVITOR gatefold · OUTSIDE') + sheet(P.inside, [D, D + C], 'AVITOR gatefold · INSIDE') + notes, pressCSS), { waitUntil: 'networkidle' });
  await ready();
  await p.pdf({ path: path.join(OUT, 'AVITOR_Gatefold_3-12TR_PRINT.pdf'), width: `${SW}mm`, height: `${SH}mm`, printBackground: true });

  // overview: closed, open, back
  await p.setViewportSize({ width: 1200, height: 900 });
  await p.setContent(doc(`<div style="padding:10mm;background:#c9ccd3;width:max-content">
    <div style="display:flex;gap:12mm;align-items:flex-start">
      <div style="display:flex;gap:1.2mm;background:#c9ccd3">${R.coverL}${R.coverR}</div>${R.back}</div>
    <div style="height:10mm"></div>${R.inside}</div>`, 'body{width:max-content}'), { waitUntil: 'networkidle' });
  await ready();
  await p.screenshot({ path: path.join(OUT, 'AVITOR_Gatefold_overview.jpg'), fullPage: true, type: 'jpeg', quality: 88 });
  await p.setContent(doc(R.inside, 'body{width:max-content}'), { waitUntil: 'networkidle' }); await ready();
  await p.screenshot({ path: path.join(SCR, 'gf_inside.png'), fullPage: true });
  await b.close();
  console.log('flat', FW, 'x', H);
})();
