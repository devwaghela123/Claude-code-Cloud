// AVITOR pamphlet, 3 to 12 TR (Dev, 3 Dec). Replaces "The Prospectus" (too ornate, it read as AI) and the Swiss catalogue.
// Rules: darkest navy; an information pyramid with three sizes only (big: the model and one hero number; medium: two or
// three proof points; small: tables and footnotes); left-aligned, one type family (Inter) in three weights; blue only
// for cooling, red only for hot water; hot water rated at 50 °C, never more; R134a; figures only from Jivo's sheet and
// docs/reference/AVITOR_TECH_SPEC_3-12TR.md; Kunwar shown as our distributor (no street address, no project states).
// Form: one sheet, roll fold, 5 panels a side, 4 folds, 100 × 210 mm folded.
//   Outside, as it unfolds: cover · how it works · indoor units · built in · back (Jivo, then Kunwar with the QR).
//   Inside, fully open: 3, 5, 8, 10, 12 TR, one panel each, every row aligned so the open spread reads as one table.
//   node print/catalogue/make_pamphlet.js
// → out/AVITOR_Pamphlet_3-12TR_reader.pdf · out/AVITOR_Pamphlet_3-12TR_PRINT.pdf · out/AVITOR_Pamphlet_overview.jpg
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const HERE = __dirname, OUT = path.join(HERE, 'out'), A = p => path.join(HERE, 'assets', p);
fs.mkdirSync(OUT, { recursive: true });
const font = f => `data:font/${f.endsWith('ttf') ? 'ttf' : 'otf'};base64,` + fs.readFileSync(path.join(HERE, 'fonts', f)).toString('base64');
const img = p => fs.existsSync(p) ? `data:image/${p.endsWith('svg') ? 'svg+xml' : 'png'};base64,` + fs.readFileSync(p).toString('base64') : null;
const n = (v, d) => v.toLocaleString('en-IN', { minimumFractionDigits: d ?? 0, maximumFractionDigits: d ?? 2 });
const H = 210, BLEED = 3;
const W = { cover: 100, back: 100, f1: 98, f2: 96, f3: 94 };   // roll fold: each flap that rolls in is 2 mm narrower

// Jivo technical specification ("Table 2"); hot water and showers from docs/reference (25 → 50 °C at rated heating).
const M = [
  { tr: 3, scene: 'Villa', model: 'AVI36THCS', cool: 10.5, ccop: 3.8, cflow: 30, heat: 15, hcop: 4.8, hflow: 40, input: 4.73, amps: 8.57, noise: 66, conn: 'G 1″', dim: [915, 508, 1270], hw: 517, sh: 8,
    fits: 'A villa, a large apartment, a clinic.' },
  { tr: 5, scene: 'Family home', model: 'AVI60THCS', cool: 17.5, ccop: 3.2, cflow: 50, heat: 23.4, hcop: 4.2, hflow: 65, input: 8.07, amps: 14, noise: 68, conn: 'G 1″', dim: [915, 508, 1524], hw: 806, sh: 13,
    fits: 'A family residence, a restaurant, a salon.' },
  { tr: 8, scene: 'Gym', model: 'AVI96THCS', cool: 28, ccop: 3.8, cflow: 80, heat: 35.26, hcop: 4.8, hflow: 100, input: 11.5, amps: 20, noise: 68, conn: 'G 1¼″', dim: [915, 508, 1524], hw: 1215, sh: 20,
    fits: 'A gym, a commercial kitchen, an office floor.' },
  { tr: 10, scene: 'Boutique hotel', model: 'AVI120THCS', cool: 36.92, ccop: 3.8, cflow: 100, heat: 46.25, hcop: 4.8, hflow: 130, input: 14.3, amps: 24.1, noise: 74, conn: 'G 1½″', dim: [915, 560, 1830], hw: 1593, sh: 26,
    fits: 'A boutique hotel, a nursing home, a hostel.' },
  { tr: 12, scene: 'Hospital', model: 'AVI144THCS', cool: 42, ccop: 3.8, cflow: 120, heat: 53.2, hcop: 4.8, hflow: 150, input: 17.16, amps: 29.1, noise: 74, conn: 'G 1½″', dim: [915, 560, 1830], hw: 1833, sh: 30,
    fits: 'Hotels and hospitals; several side by side for more.' },
];

const HERO = img(A('avitor_hero_alpha.png')) || img(A('chatgpt/avitor_c1.png'));
const UNITS = [['one_way', 'One-way cassette'], ['four_way', 'Four-way cassette'], ['round', '360° cassette'], ['ducted', 'Ductable'],
  ['high_wall', 'High-wall'], ['console', 'Floor console'], ['suspended', 'Ceiling-suspended']];

// ---------------------------------------------------------------- the unit drawn to scale (front and side, one baseline)
function drawing(d) {
  const [L, Dp, Ht] = d, s = 1 / 44, base = 43.5, fx = 8, fw = L * s, fh = Ht * s, fy = base - fh, sx = fx + fw + 9, sw = Dp * s;
  const r = fw * 0.29, cx = fx + fw * 0.5, cy = fy + fw * 0.42;
  const dh = (x1, x2, y, t) => `<path d="M${x1} ${y}H${x2}M${x1} ${y - 1}v2M${x2} ${y - 1}v2" class="d"/><text x="${(x1 + x2) / 2}" y="${y + 3.4}" text-anchor="middle">${n(t)}</text>`;
  const dv = (x, y1, y2, t) => `<path d="M${x} ${y1}V${y2}M${x - 1} ${y1}h2M${x - 1} ${y2}h2" class="d"/><text x="${x - 1.4}" y="${(y1 + y2) / 2}" text-anchor="middle" transform="rotate(-90 ${x - 1.4} ${(y1 + y2) / 2})">${n(t)}</text>`;
  return `<svg class="dw" viewBox="0 0 76 51" xmlns="http://www.w3.org/2000/svg">
    <rect x="${fx}" y="${fy}" width="${fw}" height="${fh}" class="o"/>
    <line x1="${fx}" y1="${fy + fw * 0.86}" x2="${fx + fw}" y2="${fy + fw * 0.86}" class="t"/>
    <circle cx="${cx}" cy="${cy}" r="${r}" class="t"/><circle cx="${cx}" cy="${cy}" r="${r * 0.18}" class="t"/>
    <rect x="${fx}" y="${base - 1.4}" width="${fw}" height="1.4" class="t"/>
    <rect x="${sx}" y="${fy}" width="${sw}" height="${fh}" class="o"/>
    <rect x="${sx}" y="${base - 1.4}" width="${sw}" height="1.4" class="t"/>
    ${dh(fx, fx + fw, base + 3, L)}${dh(sx, sx + sw, base + 3, Dp)}${dv(fx - 3, fy, base, Ht)}
  </svg>`;
}

// ---------------------------------------------------------------- panels
const P = {};
const kicker = t => `<div class="k">${t}</div>`;
P.cover = `<div class="pn cover" style="width:${W.cover}mm">
  <img class="logo" src="${img(A('avitor_white.svg'))}" alt="AVITOR">
  <h1 class="hl">Cool air.<br>Hot water.<br>Less power.</h1>
  <p class="sub">Cooling and hot water from one outdoor unit.</p>
  ${HERO ? `<img class="hero" src="${HERO}">` : `<div class="hero ph">AVITOR photograph</div>`}
  <div class="cfoot"><div class="range">3 to 12 TR</div>
    <div class="s">Chilled water at 7 °C · hot water up to 50 °C</div></div>
</div>`;
P.f1 = `<div class="pn" style="width:${W.f1}mm">
  ${kicker('How it works')}
  <h2>A normal HVAC system throws away the heat you paid for. AVITOR heats your water with it, for free.</h2>
  <p>AVITOR stands outside. It sends chilled water to the indoor units to cool the rooms and, from the same heat, hot water
  to the taps, in the same moment. Only water comes indoors; the refrigerant stays sealed in the outdoor unit.</p>
  <svg class="flow" viewBox="0 0 80 40" xmlns="http://www.w3.org/2000/svg">
    <rect x="2" y="8" width="20" height="28" class="o"/><circle cx="12" cy="17" r="5.4" class="t"/>
    <path d="M22 15H50" class="cw"/><path d="M46 12l4 3-4 3" class="cw"/><text x="54" y="16.4" class="lc">Rooms, cooled</text>
    <path d="M22 29H50" class="hw"/><path d="M46 26l4 3-4 3" class="hw"/><text x="54" y="30.4" class="lh">Taps, hot</text>
  </svg>
  <div class="big3">
    <div><b class="c">7<i>°C</i></b><span>chilled water</span></div>
    <div><b class="h">50<i>°C</i></b><span>hot water, up to</span></div>
    <div><b>40<i>%</i></b><span>up to 40% less power†</span></div>
  </div>
  <h3>Where it fits</h3>
  <p class="sm">Homes and villas · offices · restaurants and kitchens · hotels · hospitals and clinics · gyms · hostels and campuses.
  Wherever a building needs cooling and hot water at the same time.</p>
</div>`;
const ROOMS = [['living', 'Living room', 'ductable unit'], ['bedroom', 'Bedroom', 'one-way cassette'],
  ['restaurant', 'Restaurant', 'four-way cassettes'], ['office', 'Meeting room', '360° cassette']];
P.f2 = `<div class="pn rooms" style="width:${W.f2}mm">${ROOMS.map(([k, t, u]) =>
  `<figure><img src="data:image/jpeg;base64,${fs.readFileSync(A(`rooms/${k}.jpg`)).toString('base64')}"><figcaption><b>${t}</b> · ${u}</figcaption></figure>`).join('')}
</div>`;
P.f3 = `<div class="pn" style="width:${W.f3}mm">
  ${kicker('Common to every model')}
  <h2>Built from standard, proven parts.</h2>
  <p>So any trained technician can work on it.</p>
  <table class="sp">${[['Refrigerant', 'R134a, sealed outdoors'], ['Compressor', 'Scroll'], ['Cooling side', 'Plate heat exchanger'],
    ['Hot-water side', 'Shell-and-coil'], ['Expansion', 'Thermostatic valve'], ['Controls', '7″ touch display'], ['Switchgear', 'Schneider'],
    ['Cables', 'Polycab'], ['Power supply', '380 V · 50 Hz · 3-phase'], ['Enclosure', 'IPX4'], ['Outdoor air', '0 to 45 °C'],
    ['Water pressure drop', '70 kPa']].map(([a, b]) => `<tr><td>${a}</td><td>${b}</td></tr>`).join('')}</table>
  <h3>It protects itself</h3>
  <p class="sm">Compressor, over-current, high and low pressure, over-temperature, water flow, phase sequence and phase loss,
  low coolant, anti-freeze and exhaust overheat.</p>
  <div class="war">3-year warranty on the outdoor unit*</div>
  <p class="sm">Alerts on your phone, in the app. Our team, always ready.</p>
  <h3>Larger buildings</h3>
  <p class="sm">Several units run side by side. Jivo sizes the units and the hot-water storage for each building.</p>
</div>`;
const qr = fs.readFileSync(A('qr_kunwar_locations.svg'), 'utf8');
P.back = `<div class="pn back" style="width:${W.back}mm">
  <img class="jivo" src="${img(A('jivo_on_dark.svg'))}" alt="Jivo Smart Climtech">
  <p>AVITOR is designed and made by Jivo Smart Climtech.</p>
  <p class="sm">A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400 077<br>
  +91 98201 12340 · +91 91526 13999 · jivoscs.com</p>
  <div class="dist">
    ${kicker('Distributor for North East')}
    <div class="kw"><img src="${img(A('kunwar_logo.svg'))}" alt=""><span>KUNWAR INFO INDIA PVT. LTD</span></div>
    <div class="person">Udham Singh</div>
    <table class="ct"><tr><td>Mobile</td><td>+91 93203 07773</td></tr><tr><td>Business Head</td><td>+91 89767 41171</td></tr>
      <tr><td>Email</td><td>info@kunwarinfoindia.com</td></tr><tr><td>Web</td><td>kunwarinfoindia.com</td></tr></table>
    <div class="qrr"><div class="qr">${qr}</div><p class="sm"><b>Scan for every location.</b> A map to call or get directions,
      and the full list as an Excel sheet.</p></div>
  </div>
  <div class="fn">* Terms and conditions apply.<br>† Compared with a standard HVAC system and a separate water heater doing the same
  work; savings depend on use.<br>‡ Mains water heated from 25 to 50 °C at rated heating capacity; a shower is 10 minutes at
  10 L/min, mixed to 40 °C.<br>Ratings from Jivo's technical specification: chilled water 7 °C, hot water 50 °C. They may change without notice.</div>
</div>`;
const model = (m, i) => `<div class="pn md" style="width:${[W.cover, W.back, W.f1, W.f2, W.f3][i]}mm">
  <div class="mc">${m.model}</div>
  <div class="tr"><b>${m.tr}</b><span>TR</span></div>
  <p class="fits">${m.fits}</p>
  <div class="two">
    <div><span class="c">Cooling</span><b>${n(m.cool)}<i>kW</i></b></div>
    <div><span class="h">Hot water at 50 °C‡</span><b>${n(m.hw)}<i>L/h</i></b><em>about ${m.sh} showers an hour</em></div>
  </div>
  ${drawing(m.dim)}
  <table class="sp mt">
    <tr><th>Cooling</th><td></td><td></td></tr>
    <tr><td>Capacity</td><td>kW</td><td>${n(m.cool)}</td></tr><tr><td>COP</td><td></td><td>${n(m.ccop, 1)}</td></tr>
    <tr><td>Chilled-water flow</td><td>L/min</td><td>${m.cflow}</td></tr>
    <tr><th>Heating and hot water</th><td></td><td></td></tr>
    <tr><td>Capacity</td><td>kW</td><td>${n(m.heat)}</td></tr><tr><td>COP</td><td></td><td>${n(m.hcop, 1)}</td></tr>
    <tr><td>Hot-water flow</td><td>L/min</td><td>${m.hflow}</td></tr>
    <tr><th>Electrical and size</th><td></td><td></td></tr>
    <tr><td>Rated input</td><td>kW</td><td>${n(m.input)}</td></tr><tr><td>Rated current</td><td>A</td><td>${n(m.amps)}</td></tr>
    <tr><td>Water connections</td><td></td><td>${m.conn}</td></tr><tr><td>Sound</td><td>dB(A)</td><td>under ${m.noise}</td></tr>
    <tr><td>L × W × H</td><td>mm</td><td>${m.dim.map(x => n(x)).join(' × ')}</td></tr>
  </table>
</div>`;
const MODELS = M.map(model);
const READ = [P.cover, P.f1, P.f2, P.f3, ...MODELS, P.back];
const OUTSIDE = [P.f3, P.f2, P.f1, P.back, P.cover];
const INSIDE = MODELS;   // backs of cover, back, f1, f2, f3: left → right once the sheet is turned over

const CSS = `
@font-face{font-family:I;font-weight:400;src:url('${font('Inter-Regular.otf')}')}
@font-face{font-family:I;font-weight:500;src:url('${font('Inter-Medium.otf')}')}
@font-face{font-family:I;font-weight:600;src:url('${font('Inter-SemiBold.otf')}')}
@font-face{font-family:ID;font-weight:500;src:url('${font('InterDisplay-Medium.otf')}')}
@font-face{font-family:ID;font-weight:600;src:url('${font('InterDisplay-SemiBold.otf')}')}
@font-face{font-family:Arc;font-weight:100 900;font-stretch:62% 125%;src:url('${font('Archivo-VF.ttf')}')}
:root{--bg:#060b18;--tx:#f1f3f8;--mu:#8f9bb6;--ln:#1f2c4a;--c:#3d9bff;--h:#ff4b57}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:I,sans-serif;color:var(--tx);-webkit-print-color-adjust:exact;print-color-adjust:exact;font-feature-settings:"tnum","cv11"}
.pn{height:${H}mm;background:var(--bg);padding:10mm 8mm 9mm;position:relative;overflow:hidden;flex:none}
.k{font:500 7.5pt/1 I;color:var(--mu);margin-bottom:5mm}
h2{font:600 17pt/1.12 ID;letter-spacing:-.01em;margin-bottom:4mm}
h3{font:600 8pt/1.2 I;margin:5mm 0 1.6mm}
p{font:400 9pt/1.42 I;color:#d7dce8}
p.sm{font-size:7.5pt;line-height:1.42;color:var(--mu)}
p+p{margin-top:2mm}
.ph{background:#0c1426;border:.2mm solid var(--ln);display:flex;align-items:center;justify-content:center;color:#3c4a6b;font:500 7pt I}
/* cover */
.cover .logo{width:34mm;display:block}
.cover .hl{font:600 25pt/1.04 ID;letter-spacing:-.015em;margin-top:14mm}
.cover .sub{margin-top:3mm;font-size:8.5pt;color:var(--mu)}
.cover .hero{position:absolute;left:12mm;bottom:27mm;width:76mm;height:112mm;object-fit:contain;object-position:center bottom}
.cover div.hero{height:100mm}
.cfoot{position:absolute;left:8mm;right:8mm;bottom:9mm;border-top:.25mm solid var(--ln);padding-top:3.5mm}
.cfoot .range{font:600 14pt/1 ID}
.cfoot .s{font:400 7.5pt/1.3 I;color:var(--mu);margin-top:1.6mm}
/* how it works */
.flow{display:block;width:100%;margin:6mm 0 2mm}
.flow .o{fill:none;stroke:#c9d1e3;stroke-width:.35}.flow .t{fill:none;stroke:#5d6a8a;stroke-width:.3}
.flow .cw{fill:none;stroke:var(--c);stroke-width:.8}.flow .hw{fill:none;stroke:var(--h);stroke-width:.8}
.flow text{font:500 3.1px I}.flow .lc{fill:var(--c)}.flow .lh{fill:var(--h)}
.big3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:2mm;margin-top:3mm;border-top:.25mm solid var(--ln);padding-top:4mm}
.big3 b{display:block;font:600 22pt/1 ID;letter-spacing:-.02em}.big3 b i{font:500 9pt I;margin-left:.6mm;letter-spacing:0}
.big3 b.c{color:var(--c)}.big3 b.h{color:var(--h)}
.big3 span{display:block;font:400 7pt/1.3 I;color:var(--mu);margin-top:1.6mm}
/* indoor units */
.units{display:grid;grid-template-columns:1fr 1fr;gap:3.6mm 3mm;margin-top:5mm}
.units figure .ph,.units img{width:100%;aspect-ratio:4/3;display:block;object-fit:cover}
.units .note{align-self:center}
.units figcaption{font:500 7.5pt/1.2 I;margin-top:1.4mm}
/* tables */
table.sp{width:100%;border-collapse:collapse;margin-top:4mm}
table.sp td,table.sp th{font:400 7.5pt/1.25 I;padding:1.15mm 0;border-bottom:.15mm solid var(--ln);vertical-align:top;text-align:left}
table.sp td:first-child{color:var(--mu);padding-right:2mm}
table.sp td:last-child{text-align:right}
.war{font:600 11pt/1.2 ID;margin:5mm 0 1.6mm;padding-top:4mm;border-top:.25mm solid var(--ln)}
/* back */
.back .jivo{width:30mm;display:block}
.back > p{margin-top:4mm}
.dist{margin-top:7mm;border-top:.25mm solid var(--ln);padding-top:5mm}
.dist .k{margin-bottom:3.5mm}
.kw{display:flex;align-items:center;gap:3mm}.kw img{width:15mm;flex:none}
.kw span{font:700 10pt/1.1 Arc;font-stretch:78%;letter-spacing:.01em}
.person{font:600 14pt/1 ID;margin-top:5mm}
table.ct{border-collapse:collapse;margin-top:2.4mm;width:100%}
table.ct td{font:400 7.5pt/1.3 I;padding:.7mm 0}table.ct td:first-child{color:var(--mu);width:24mm}
.qrr{display:flex;gap:4mm;align-items:center;margin-top:5mm}
.qr{width:25mm;height:25mm;flex:none;background:#fff;padding:1.6mm}.qr svg{width:100%;height:100%;display:block}
.qrr b{color:var(--tx);font-weight:600;display:block;margin-bottom:.8mm}
.fn{position:absolute;left:8mm;right:8mm;bottom:8mm;font:400 6.2pt/1.4 I;color:#7280a3}
/* models */
.md .mc{font:500 7.5pt/1 I;color:var(--mu)}
.md .tr{display:flex;align-items:baseline;margin-top:3mm;height:31mm}
.md .tr b{font:600 98pt/.8 ID;letter-spacing:-.045em}
.md .tr span{font:600 16pt/1 ID;margin-left:2mm;color:var(--mu)}
.md .fits{font:400 8.5pt/1.35 I;color:#d7dce8;height:8mm;margin-top:2mm}
.two{display:grid;grid-template-columns:1fr 1.25fr;gap:3mm;border-top:.25mm solid var(--ln);padding-top:3mm;height:21mm}
.two span{display:block;font:600 7pt/1.2 I}.two span.c{color:var(--c)}.two span.h{color:var(--h)}
.two b{display:block;font:600 19pt/1 ID;letter-spacing:-.015em;margin-top:1.6mm;white-space:nowrap}
.two b i{font:500 8pt I;color:var(--mu);margin-left:.8mm;letter-spacing:0}
.two em{display:block;font:400 6.8pt/1.3 I;color:var(--mu);margin-top:1.2mm;font-style:normal}
.dw{display:block;width:76mm;height:51mm;margin-top:1mm}
.dw .o{fill:none;stroke:#c9d1e3;stroke-width:.3}.dw .t{fill:none;stroke:#4d5a7a;stroke-width:.22}.dw .d{fill:none;stroke:#6d7a9a;stroke-width:.16}
.dw text{font:400 2.4px I;fill:#a3aec7}
table.mt{margin-top:1mm}
.scene{display:block;margin:-10mm -8mm 4mm;width:calc(100% + 16mm);height:66mm;object-fit:cover}
div.scene{width:auto;font-size:8pt}
.scene2{display:block;width:100%;height:84mm;object-fit:cover;margin:5mm 0 1mm}
.rooms{padding:0}.rooms figure{height:52.5mm;display:flex;flex-direction:column}
.rooms img{display:block;width:100%;height:46mm;object-fit:cover;object-position:50% 6%}
.rooms figcaption{font:400 7.5pt/1 I;color:var(--mu);padding:2.1mm 8mm 0}.rooms figcaption b{color:var(--tx);font-weight:600}
.dim{font:500 9pt/1 I;margin-top:2.6mm}.dim span{font:400 7pt I;color:var(--mu);margin-right:2mm}

table.mt th{font:600 7pt/1.2 I;padding:1.8mm 0 .7mm;border-bottom:.15mm solid #33426a}
table.mt td{padding:.62mm 0;font-size:7.2pt}
table.mt td:nth-child(2){color:var(--mu);text-align:right;padding-right:2mm;width:10mm}
`;

(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  const doc = (body, extra = '') => `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}${extra}</style></head><body>${body}</body></html>`;
  const ready = () => p.evaluate(() => document.fonts.ready);

  await p.setContent(doc(READ.map(x => `<div style="display:flex;justify-content:center;page-break-after:always">${x}</div>`).join(''),
    `@page{size:100mm ${H}mm;margin:0}`), { waitUntil: 'networkidle' });
  await ready();
  await p.pdf({ path: path.join(OUT, 'AVITOR_Pamphlet_3-12TR_reader.pdf'), width: '100mm', height: `${H}mm`, printBackground: true });

  const SW = Object.values(W).reduce((a, c) => a + c, 0), MARK = 10, PW = SW + 2 * (BLEED + MARK), PH = H + 2 * (BLEED + MARK);
  const side = (panels, widths, label) => {
    let x = 0; const folds = widths.slice(0, -1).map(w => (x += w));
    const fm = folds.map(fx => `<div class="fm" style="left:${MARK + BLEED + fx}mm;top:0"></div><div class="fm" style="left:${MARK + BLEED + fx}mm;bottom:0"></div>`).join('');
    const cm = [[0, 0], [1, 0], [0, 1], [1, 1]].map(([r, t]) => `<div class="cr h" style="${r ? 'right' : 'left'}:0;${t ? 'bottom' : 'top'}:${MARK + BLEED}mm"></div>
      <div class="cr v" style="${t ? 'bottom' : 'top'}:0;${r ? 'right' : 'left'}:${MARK + BLEED}mm"></div>`).join('');
    return `<div class="sheet"><div class="bl" style="left:${MARK}mm;top:${MARK}mm;width:${SW + 2 * BLEED}mm;height:${H + 2 * BLEED}mm"></div>
      <div class="row" style="left:${MARK + BLEED}mm;top:${MARK + BLEED}mm">${panels.join('')}</div>${fm}${cm}<div class="lab">${label}</div></div>`;
  };
  const ow = [W.f3, W.f2, W.f1, W.back, W.cover], iw = [W.cover, W.back, W.f1, W.f2, W.f3];
  const pressCSS = `@page{size:${PW}mm ${PH}mm;margin:0}
    .sheet{width:${PW}mm;height:${PH}mm;position:relative;background:#fff;page-break-after:always;overflow:hidden}
    .bl{position:absolute;background:var(--bg)}.row{position:absolute;display:flex}
    .cr{position:absolute;background:#000}.cr.h{width:${MARK - 2}mm;height:.15mm}.cr.v{height:${MARK - 2}mm;width:.15mm}
    .fm{position:absolute;width:0;height:${MARK - 2}mm;border-left:.15mm dashed #000}
    .lab{position:absolute;left:${MARK + BLEED}mm;bottom:1.5mm;font:6pt I;color:#000}
    .notes{width:${PW}mm;height:${PH}mm;padding:14mm 16mm;background:#fff;color:#060b18;font:9pt/1.5 I}.notes h2{font:600 13pt ID;margin:0 0 4mm}.notes li{margin:0 0 1.8mm 5mm}`;
  const notes = `<div class="notes"><h2>AVITOR pamphlet, 3 to 12 TR: printer notes</h2><ul>
    <li>Flat ${SW} × ${H} mm; folded ${W.cover} × ${H} mm. Roll fold, 4 folds. Outside panels left to right: ${ow.join(' / ')} mm. The inside is the reverse; its panels mirror these.</li>
    <li>3 mm bleed all round. Crop marks are solid; fold marks are dashed. Fold a blank mock-up on the chosen stock before the run.</li>
    <li>Colour: the whole sheet is one even darkest navy (screen #060B18). Print it as a rich navy, never black, e.g. C100 M85 Y40 K70 or Pantone 5395 C. Proof the blue; total ink no more than 300%.</li>
    <li>Paper: 170 to 200 gsm silk or matt, with matt lamination so the navy does not crack at the folds. Score before folding. No UV spot varnish across folds.</li>
    <li>Safe area 5 mm from every trim and fold. Text smaller than 7 pt is white or light grey on navy: hold registration tight, or print it from black plus one colour.</li>
    <li>QR code (back panel): keep it at least 25 mm square on its white tile; test-scan the printed proof.</li></ul></div>`;
  await p.setContent(doc(side(OUTSIDE, ow, 'AVITOR pamphlet · OUTSIDE · roll fold, 5 panels') + side(INSIDE, iw, 'AVITOR pamphlet · INSIDE (reverse) · 3 to 12 TR') + notes, pressCSS), { waitUntil: 'networkidle' });
  await ready();
  await p.pdf({ path: path.join(OUT, 'AVITOR_Pamphlet_3-12TR_PRINT.pdf'), width: `${PW}mm`, height: `${PH}mm`, printBackground: true });

  await p.setViewportSize({ width: 800, height: 600 });
  await p.setContent(doc(`<div style="padding:10mm;background:#c9ccd3;width:max-content">
      <div style="display:flex;gap:0">${OUTSIDE.join('')}</div><div style="height:7mm"></div><div style="display:flex">${INSIDE.join('')}</div></div>`,
    'body{width:max-content}'), { waitUntil: 'networkidle' });
  await ready();
  await p.screenshot({ path: path.join(OUT, 'AVITOR_Pamphlet_overview.jpg'), fullPage: true, type: 'jpeg', quality: 90 });
  await p.setContent(doc(`<div style="display:flex">${INSIDE.join('')}</div>`, 'body{width:max-content}'), { waitUntil: 'networkidle' });
  await ready();
  await p.screenshot({ path: path.join(OUT, 'AVITOR_Pamphlet_inside.png'), fullPage: true });
  await p.setContent(doc(`<div style="display:flex">${OUTSIDE.join('')}</div>`, 'body{width:max-content}'), { waitUntil: 'networkidle' });
  await ready();
  await p.screenshot({ path: path.join(OUT, 'AVITOR_Pamphlet_outside.png'), fullPage: true });
  await b.close();
  console.log('panels', READ.length, 'flat', SW, 'x', H, 'hero', !!HERO);
})();
