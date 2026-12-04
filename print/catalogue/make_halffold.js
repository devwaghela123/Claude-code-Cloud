// AVITOR half fold, 3 to 12 TR (Dev, 4 Dec: "lets go with this design", fold option 6). One A3 sheet (420 × 297 mm) folded once
// to A4 portrait (210 × 297): front cover · inside spread (how it works + the range | the photos + the indoor units) · back.
// Same look as the poster fold: darkest navy, Inter, blue = cooling, red = hot water. Six images (Dev, 4 Dec): two cooling, two
// heating with visible steam, the all-in-one cutaway, and the studio indoor units shown smaller.
//   node print/catalogue/make_halffold.js                → out/AVITOR_HalfFold_3-12TR.pdf, _PRINT.pdf, _overview.jpg (Kunwar card)
//   VARIANT=jivo node print/catalogue/make_halffold.js   → the same with every Kunwar trace removed (*_Jivo*)
// Imposition: OUTSIDE = back | front cover; INSIDE = page 2 | page 3; the inside backs the outside head to head, turned over left to right.
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const HERE = __dirname, OUT = path.join(HERE, 'out'), A = p => path.join(HERE, 'assets', p);
const SCR = '/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/cat';
const JIVO = process.env.VARIANT === 'jivo', SUF = JIVO ? '_Jivo' : '';
fs.mkdirSync(OUT, { recursive: true }); fs.mkdirSync(SCR, { recursive: true });
const font = f => `data:font/${f.endsWith('ttf') ? 'ttf' : 'otf'};base64,` + fs.readFileSync(path.join(HERE, 'fonts', f)).toString('base64');
const uri = p => `data:image/${p.endsWith('svg') ? 'svg+xml' : p.endsWith('png') ? 'png' : 'jpeg'};base64,` + fs.readFileSync(p).toString('base64');
const img = k => uri(A(`chatgpt_v2/jpg/${k}.jpg`));
const n = (v, d) => v.toLocaleString('en-IN', { minimumFractionDigits: d ?? 0, maximumFractionDigits: d ?? 2 });
const W = 210, H = 297, SW = 2 * W;   // page A4 portrait, sheet A3 landscape

const M = [
  { tr: 3, model: 'AVI36THCS', cool: 10.5, ccop: 3.8, cflow: 30, heat: 15, hcop: 4.8, hflow: 40, input: 4.73, amps: 8.57, noise: 66, conn: 'G 1″', dim: [915, 508, 1270], hw: 510, fits: 'Villa, large apartment, clinic' },
  { tr: 5, model: 'AVI60THCS', cool: 17.5, ccop: 3.2, cflow: 50, heat: 23.4, hcop: 4.2, hflow: 65, input: 8.07, amps: 14, noise: 68, conn: 'G 1″', dim: [915, 508, 1524], hw: 800, fits: 'Family home, salon, small office' },
  { tr: 8, model: 'AVI96THCS', cool: 28, ccop: 3.8, cflow: 80, heat: 35.26, hcop: 4.8, hflow: 100, input: 11.5, amps: 20, noise: 68, conn: 'G 1¼″', dim: [915, 508, 1524], hw: 1210, fits: 'Office floor, gym, kitchen' },
  { tr: 10, model: 'AVI120THCS', cool: 36.92, ccop: 3.8, cflow: 100, heat: 46.25, hcop: 4.8, hflow: 130, input: 14.3, amps: 24.1, noise: 74, conn: 'G 1½″', dim: [915, 560, 1830], hw: 1590, fits: 'Restaurant, hotel, nursing home' },
  { tr: 12, model: 'AVI144THCS', cool: 42, ccop: 3.8, cflow: 120, heat: 53.2, hcop: 4.8, hflow: 150, input: 17.16, amps: 29.1, noise: 74, conn: 'G 1½″', dim: [915, 560, 1830], hw: 1830, fits: 'Hotels, hospitals; several for more' },
];
const ROWS = [
  ['Cooling', 'kW', m => n(m.cool), 'c'], ['Hot water at 50 °C‡', 'L/h', m => n(m.hw), 'h'],
  ['Cooling COP', '', m => n(m.ccop, 1)], ['Chilled-water flow', 'L/min', m => m.cflow],
  ['Heating capacity', 'kW', m => n(m.heat)], ['Heating COP', '', m => n(m.hcop, 1)], ['Hot-water flow', 'L/min', m => m.hflow],
  ['Rated input', 'kW', m => n(m.input)], ['Rated current', 'A', m => n(m.amps)],
  ['Water connections', '', m => m.conn], ['Sound', 'dB(A)', m => 'under ' + m.noise],
  ['Length', 'mm', m => n(m.dim[0])], ['Width', 'mm', m => n(m.dim[1])], ['Height', 'mm', m => n(m.dim[2])],
];

// Kunwar branches (same as the locations site, print/catalogue/make_branches.py); pinned where Google-checked
const PINS = [['Navi Mumbai', 19.019973, 73.015851, 'l'], ['Pune', 18.591407, 73.782719, 'r'], ['Vadodara', 22.308645, 73.178756, 'l'],
  ['Goa', 15.618249, 73.845296, 'l'], ['Bengaluru', 12.953660, 77.623203, 'r'], ['Nagpur', 21.145800, 79.088155, 'r'],
  ['Jaunpur', 25.738891, 82.660243, 'r'], ['Dehradun', 30.316495, 78.032192, 'r']];
const ALSO_BR = ['Pune', 'Nagpur', 'Vadodara', 'Goa', 'Bengaluru', 'Dehradun', 'Karnataka', 'Kerala', 'Rajasthan'];
function indiaMap(Hmm, pins_ = PINS) {
  const g = JSON.parse(fs.readFileSync(path.join(HERE, 'site', 'assets', 'india.json'), 'utf8')).geometries[0].coordinates;
  const k = Math.cos(22 * Math.PI / 180);
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  g.forEach(poly => poly[0].forEach(([lo, la]) => { x0 = Math.min(x0, lo * k); x1 = Math.max(x1, lo * k); y0 = Math.min(y0, -la); y1 = Math.max(y1, -la); }));
  const sc = Hmm / (y1 - y0), Wmm = (x1 - x0) * sc, t = Hmm / 104;
  const P = (lo, la) => [((lo * k - x0) * sc).toFixed(2), ((-la - y0) * sc).toFixed(2)];
  const d = g.map(poly => poly.map(r => 'M' + r.map(([lo, la]) => P(lo, la).join(' ')).join('L') + 'Z').join('')).join('');
  const pins = pins_.map(([nm, la, lo, side]) => { const [x, y] = P(lo, la).map(Number);
    return `<circle cx="${x}" cy="${y}" r="${1.1 * t}" fill="#ff4b57" stroke="#060b18" stroke-width="${.35 * t}"/>
      <text x="${side === 'l' ? x - 2 * t : x + 2 * t}" y="${y + 0.9 * t}" text-anchor="${side === 'l' ? 'end' : 'start'}" style="font-size:${2.3 * t}px">${nm}</text>`; }).join('');
  return `<svg class="map" viewBox="0 0 ${Wmm.toFixed(1)} ${Hmm}" style="width:${Wmm.toFixed(1)}mm;height:${Hmm}mm">
    <path d="${d}" fill="#101c3a" stroke="#34477a" stroke-width="${.25 * t}" stroke-linejoin="round"/>${pins}</svg>`;
}

function build() {
  const logo = uri(A('avitor_white.svg'));
  const cover = `<div class="pn cv"><img class="logo" src="${logo}" alt="AVITOR">
    <h1>Cool air.<br>Hot water.<br>Less power.</h1><p class="lede">Cooling and hot water<br>from one outdoor unit.</p>
    <div class="cf"><b>3 to 12 TR</b><span>Cool air down to 16 °C<br>Chilled water at 7 °C<br>Hot water up to 50 °C</span></div>
    <img class="hero" src="${uri(A('avitor_hero_tan_hi.png'))}" alt="">
    <div class="tc">Terms and conditions apply. Picture for illustration only; the actual machine may look different.</div></div>`;

  // page 2: how it works (text + the all-in-one cutaway), then the range as one table
  const p2 = `<div class="pn pg p2">
    <div class="intro"><div class="k">How it works</div>
      <h2>A normal HVAC system throws away the heat you paid for. AVITOR heats your water with it, for free.</h2>
      <p class="body">AVITOR stands outside, in a yard, on a terrace or in a shaft. It sends chilled water to the indoor units to cool the
      rooms and, from the same heat, hot water to the taps, at the same time. Only water comes indoors; the refrigerant stays sealed in the outdoor unit.</p>
      <div class="big4"><div><b class="c">16<i>°C</i></b><span>cool air, down to</span></div><div><b class="c">7<i>°C</i></b><span>chilled water</span></div>
        <div><b class="h">50<i>°C</i></b><span>hot water, up to</span></div><div><b>40<i>%</i></b><span>less power, up to†</span></div></div></div>
    <figure class="cut"><img src="${img('5_all_in_one_cutaway')}" alt=""><figcaption><b>One outdoor unit, the whole house</b>Cool rooms, warm floors, hot water.</figcaption></figure>
    <div class="range"><div class="k">The range · 3 to 12 TR</div>
      <table class="rg"><thead><tr><th></th><th></th>${M.map(m => `<th><span class="mc">${m.model}</span><b>${m.tr}<i>TR</i></b><span class="fits">${m.fits}</span></th>`).join('')}</tr></thead>
      <tbody>${ROWS.map(([l, u, f, c]) => `<tr class="${c || ''}"><td>${l}</td><td>${u}</td>${M.map(m => `<td>${f(m)}</td>`).join('')}</tr>`).join('')}
      <tr><td>Power supply</td><td></td><td colspan="5">380/400 V · 3-phase · 50 Hz, every model</td></tr></tbody></table></div>
    <div class="fn">† Compared with a standard HVAC system and a separate water heater doing the same work; savings depend on use.
      ‡ Mains water heated from 25 to 50 °C at rated heating capacity. Ratings from Jivo's technical specification at chilled water 7 °C and hot water 50 °C; they may change without notice.
      Every model: refrigerant R134a, R407C or R290, sealed inside the outdoor unit; only water comes indoors · alerts on your phone, in the app.</div></div>`;

  // page 3: two cooling, two heating, then the indoor units (smaller)
  const fig = (k, t, u, op = '50% 50%') => `<figure class="ph"><img src="${img(k)}" style="object-position:${op}" alt=""><figcaption><b>${t}</b>${u}</figcaption></figure>`;
  const p3 = `<div class="pn pg p3">
    <div class="k kc">Cooling</div>
    <div class="row">${fig('1_cooling_bedroom_v1', 'Bedroom', 'Cool, quiet air', '50% 40%')}${fig('2_cooling_living_hall', 'Living hall', 'Even cooling, high ceilings', '50% 35%')}</div>
    <div class="k kh">Heating and hot water</div>
    <div class="row">${fig('3_heating_pool_v1', 'Indoor pool', 'Warm water, warm floor', '50% 55%')}${fig('4_heating_bathroom', 'Bathroom', 'Hot water, warm air', '50% 55%')}</div>
    <div class="units"><div class="ut"><div class="k">Works with your indoor units</div>
      <p>AVITOR sends chilled and hot water to standard indoor units, so every room gets the one that suits it.</p>
      <p class="ul">One-way, two-way and four-way cassettes · Ductable · Tower · High-wall · Floor console · Under-ceiling</p></div>
      <img src="${img('6_studio_set1')}" alt=""><img src="${img('7_studio_set2')}" alt=""></div></div>`;

  const war = `<img class="blogo" src="${logo}" alt="AVITOR">
    <div class="war">3-year warranty on the outdoor unit*<span>Built from standard, proven parts, so any trained technician can work on it.</span></div>`;
  const back = `<div class="pn pg bk">${war}
    <div class="two2">
      <div class="blk"><img class="jivo" src="${uri(A('jivo_on_dark.svg'))}" alt="Jivo Smart Climtech">
        <p class="small">AVITOR is designed and made by Jivo Smart Climtech.<br>A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta
        Marg, Patel Chowk, Ghatkopar (E), Mumbai 400 077<br>+91 98201 12340 · +91 91526 13999</p>
        <div class="qrr"><div class="qr qj">${fs.readFileSync(A('qr_jivoscs.svg'), 'utf8')}</div><p class="small"><b>www.jivoscs.com</b>Scan to visit.</p></div></div>
      <div class="blk"><div class="k">North East dealer</div>
        <div class="kw"><img src="${uri(A('kunwar_logo.svg'))}" alt=""><span>KUNWAR INFO INDIA PVT. LTD</span></div>
        <div class="person">Namita Singh <span class="role">Director</span></div>
        <p class="small">+91 93203 07773<br>Branch Head: Sanjay Mali · +91 86553 90141<br>Business Head: +91 89767 41171<br>info@kunwarinfoindia.com<br>kunwarinfoindia.com</p></div>
    </div>
    <div class="blk"><div class="k">Our branches</div>
      <div class="adr">
        <div><b>Navi Mumbai</b>Shop No. A-03, Nirmal CHS, Plot No. 37, Sector 40, Seawoods (W), Navi Mumbai, Maharashtra 400706</div>
        <div><b>Jaunpur, Uttar Pradesh</b>Shop No. 1 &amp; 2, Prayagraj–Jaunpur Road, in front of 220 kV Power House, Turatipur (Nayaganj), Jaunpur 222002</div></div>
      <p class="also"><b>Also our branches</b>${ALSO_BR.join(' · ')}</p></div>
    <div class="mapq">${indiaMap(92)}
      <div class="qcol"><div class="qr qk">${fs.readFileSync(A('qr_kunwar_locations.svg'), 'utf8')}</div>
        <p class="small"><b>Scan for every branch.</b>Call, or get directions in Google Maps.<br>kunwar-avitor.vercel.app</p></div></div>
    <div class="fn">* Terms and conditions apply.</div></div>`;
  const backJivo = `<div class="pn pg bk">${war}
    <div class="blk"><img class="jivo" src="${uri(A('jivo_on_dark.svg'))}" alt="Jivo Smart Climtech">
      <p class="small">AVITOR is designed and made by Jivo Smart Climtech.</p></div>
    <div class="blk"><div class="k">Head office</div>
      <div class="adr">
        <div><b>Mumbai</b>A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400 077</div>
        <div><b>Call</b>+91 98201 12340<br>+91 91526 13999</div></div></div>
    <div class="mapq">${indiaMap(120, [['Mumbai', 19.086, 72.908, 'l']])}
      <div class="qcol"><div class="qr qk qkj">${fs.readFileSync(A('qr_jivoscs.svg'), 'utf8')}</div>
        <p class="small"><b>Scan to visit.</b>www.jivoscs.com</p></div></div>
    <div class="fn">* Terms and conditions apply.</div></div>`;
  return { cover, p2, p3, back: JIVO ? backJivo : back };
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
.pn{position:relative;background:var(--bg);overflow:hidden;flex:none;width:${W}mm;height:${H}mm}
.pg{padding:16mm 18mm 0}
.k{font:500 8pt/1 I;color:var(--mu);letter-spacing:.02em}.kc{color:var(--c)}.kh{color:var(--h)}
.small{font:400 7.8pt/1.55 I;color:var(--mu)}.small b{display:block;color:var(--tx);font-weight:600;margin-bottom:.8mm}
.fn{position:absolute;left:18mm;right:18mm;bottom:8mm;font:400 5.9pt/1.5 I;color:#5d6a8c}
/* cover */
.cv{padding:20mm 0 0 20mm}
.cv .logo{width:46mm;display:block}
.cv h1{font:300 46pt/1 D;letter-spacing:-.025em;margin-top:24mm}
.cv .lede{font:400 10pt/1.45 I;color:var(--mu);margin-top:7mm}
.cf{position:absolute;left:20mm;bottom:26mm;width:58mm}.cf b{display:block;font:400 15pt/1 D}.cf span{display:block;font:400 8pt/1.5 I;color:var(--mu);margin-top:2.4mm}
.cv .hero{position:absolute;right:12mm;bottom:22mm;height:168mm;width:auto}
.cv .tc{position:absolute;left:20mm;right:20mm;bottom:9mm;font:400 6.4pt/1 I;color:#6b789c;text-align:right}
/* page 2 */
.p2 .intro{position:absolute;left:18mm;top:16mm;width:80mm}
.p2 h2{font:300 17pt/1.14 D;letter-spacing:-.015em;margin-top:5mm}
.p2 .body{font:400 8.2pt/1.6 I;color:#cdd3e1;margin-top:5mm}
.big4{display:grid;grid-template-columns:1fr 1fr;row-gap:6mm;margin-top:7mm;border-top:.2mm solid var(--ln);padding-top:5mm}
.big4 b{display:block;font:300 34pt/.95 D;letter-spacing:-.035em}.big4 b i{font:400 10pt D;margin-left:1mm;letter-spacing:0}
.big4 b.c{color:var(--c)}.big4 b.h{color:var(--h)}.big4 span{display:block;font:400 7.2pt/1.3 I;color:var(--mu);margin-top:1.8mm}
.cut{position:absolute;right:14mm;top:14mm;width:86mm;height:129mm;overflow:hidden}
.cut img{width:100%;height:100%;object-fit:cover;display:block}
figure figcaption{position:absolute;left:5mm;right:5mm;bottom:4.5mm;z-index:1;font:400 7.4pt/1.35 I;color:#dfe4ee}
figure figcaption b{display:block;font:600 8.6pt/1.2 I;color:#fff;margin-bottom:.6mm}
figure{position:relative}figure:after{content:"";position:absolute;left:0;right:0;bottom:0;height:26mm;background:linear-gradient(rgba(6,11,24,0),rgba(6,11,24,.7))}
.range{position:absolute;left:18mm;right:14mm;top:152mm}
table.rg{width:100%;border-collapse:collapse;margin-top:3mm;table-layout:fixed}
table.rg col{width:auto}
table.rg th{text-align:right;vertical-align:bottom;padding-bottom:2mm;border-bottom:.2mm solid #2a3a63;font-weight:400}
table.rg th:first-child{width:31mm}table.rg th:nth-child(2){width:9mm}
table.rg .mc{display:block;font:500 5.6pt/1 I;color:var(--mu)}
table.rg th b{display:block;font:300 25pt/.9 D;letter-spacing:-.04em;margin-top:1.5mm}table.rg th b i{font:400 7.5pt D;color:var(--mu);margin-left:.6mm;letter-spacing:0}
table.rg .fits{display:block;font:400 5.6pt/1.25 I;color:#9aa6c2;margin-top:1.4mm;height:5mm}
table.rg td{font:400 7.2pt/1.15 I;padding:1.32mm 0;border-bottom:.12mm solid var(--ln);text-align:right;white-space:nowrap}
table.rg td:first-child{text-align:left;color:var(--mu)}table.rg td:nth-child(2){color:#5d6a8c;font-size:6.2pt}
table.rg tr.c td:not(:nth-child(-n+2)){color:var(--c);font:500 9pt/1.1 I}table.rg tr.h td:not(:nth-child(-n+2)){color:var(--h);font:500 9pt/1.1 I}
table.rg tr.c td:first-child{color:var(--c)}table.rg tr.h td:first-child{color:var(--h)}
table.rg td[colspan]{text-align:right}
/* page 3 */
.p3 .row{display:grid;grid-template-columns:1fr 1fr;gap:4mm;margin:3mm 0 6mm}
.p3 .ph{height:88mm;overflow:hidden}.p3 .ph img{width:100%;height:100%;object-fit:cover;display:block}
.units{display:grid;grid-template-columns:1fr 56mm 56mm;gap:4mm;align-items:end;border-top:.2mm solid var(--ln);padding-top:5mm}
.units img{width:56mm;height:56mm;display:block;object-fit:cover}
.ut p{font:400 7.6pt/1.5 I;color:#cdd3e1;margin-top:3mm}.ut p.ul{color:var(--mu);font-size:7pt}
/* back */
.bk .blogo{width:34mm;display:block}
.war{font:300 15pt/1.2 D;letter-spacing:-.01em;margin-top:7mm}.war span{display:block;font:400 7.6pt/1.45 I;color:var(--mu);margin-top:1.5mm}
.blk{border-top:.2mm solid var(--ln);margin-top:6mm;padding-top:5mm}
.two2{display:grid;grid-template-columns:1fr 1fr;gap:8mm}
.jivo{width:28mm;display:block;margin-bottom:3mm}
.kw{display:flex;align-items:center;gap:3mm;margin-top:3.5mm}.kw img{width:13mm}.kw span{font:700 9pt/1.1 Arc;font-stretch:78%;letter-spacing:.01em}
.person{font:300 13pt/1 D;margin-top:3.5mm}.person .role{font:400 8pt I;color:var(--mu);margin-left:2mm;letter-spacing:.02em}.blk .small{margin-top:2mm}
.qrr{display:flex;gap:4mm;align-items:center;margin-top:3.5mm}
.qr{flex:none;background:#fff}.qr svg{width:100%;height:100%;display:block}
.qj{width:26mm;height:26mm;padding:3.15mm}.qk.qkj{padding:3.64mm}.qk{width:30mm;height:30mm;padding:3.3mm}
.adr{display:grid;grid-template-columns:1fr 1fr;gap:8mm;margin-top:4mm}
.adr div{font:400 7.4pt/1.5 I;color:#c8cfdf}.adr b,.also b{display:block;font:600 8pt/1.2 I;color:var(--tx);margin-bottom:1.2mm}
.also{font:400 7.6pt/1.5 I;color:#c8cfdf;margin-top:5mm}
.mapq{position:absolute;left:18mm;right:18mm;bottom:18mm;display:flex;align-items:flex-end;justify-content:space-between}
.map{display:block;flex:none;overflow:visible}.map text{font-family:I;font-weight:500;fill:#dfe4ee}
.qcol{width:34mm}.qcol .small{margin-top:2.5mm;font-size:6.8pt}
`;

(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  const doc = (body, extra = '') => `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}${extra}</style></head><body>${body}</body></html>`;
  const ready = () => p.evaluate(() => document.fonts.ready);
  const R = build();

  // screen PDF in reading order: cover (A4), inside spread (A3), back (A4)
  const one = async (html, w, h, name) => { await p.setContent(doc(html, `@page{size:${w}mm ${h}mm;margin:0}`), { waitUntil: 'networkidle' }); await ready();
    await p.pdf({ path: path.join(SCR, name), width: `${w}mm`, height: `${h}mm`, printBackground: true }); };
  await one(R.cover, W, H, 'hf1.pdf'); await one(`<div style="display:flex">${R.p2}${R.p3}</div>`, SW, H, 'hf2.pdf'); await one(R.back, W, H, 'hf3.pdf');
  execFileSync('python3', ['-c', `from pypdf import PdfWriter
w=PdfWriter()
for f in ['hf1','hf2','hf3']: w.append('${SCR}/'+f+'.pdf')
w.write('${path.join(OUT, 'AVITOR_HalfFold_3-12TR' + SUF + '.pdf')}')`]);

  // press: OUTSIDE (back | cover) and INSIDE (page 2 | page 3), A3 + 3 mm bleed, crop marks and the fold mark
  const B = 3, MK = 12, TW = SW + 2 * (B + MK), TH = H + 2 * (B + MK);
  const marks = () => [[0, 0], [1, 0], [0, 1], [1, 1]].map(([r, t]) => `<i class="cr h" style="${r ? 'right' : 'left'}:0;${t ? 'bottom' : 'top'}:${MK + B}mm"></i>
      <i class="cr v" style="${t ? 'bottom' : 'top'}:0;${r ? 'right' : 'left'}:${MK + B}mm"></i>`).join('') +
    `<i class="fv" style="left:${MK + B + W}mm;top:0"></i><i class="fv" style="left:${MK + B + W}mm;bottom:0"></i>`;
  const sheet = (inner, label) => `<div class="sh"><div class="bl"></div><div class="art" style="display:flex">${inner}</div>${marks()}<div class="lab">${label}</div></div>`;
  const notes = `<div class="nt"><h2>AVITOR half fold, 3 to 12 TR: printer notes</h2><ul>
    <li>One sheet, A3 landscape, flat ${SW} × ${H} mm; folded once down the middle to A4 portrait, closed ${W} × ${H} mm.</li>
    <li>OUTSIDE: left = back, right = front cover. INSIDE: left = page 2 (how it works, the range), right = page 3 (photos, indoor units).
      The inside backs the outside head to head (turned over left to right, same top edge), so page 2 is behind the cover.</li>
    <li>Score, then fold with the outside out: the front cover lands on top, the fold on its left edge.</li>
    <li>3 mm bleed all round; crop marks solid, fold mark dashed. Fold a proof first and check each page comes up the right way.</li>
    <li>Stock: 250–300 gsm silk or matt, scored before folding so the navy does not crack. Optional matt lamination on the outside.</li>
    <li>Colour: one even darkest navy everywhere (screen #060B18). Print it as a rich navy, never black: e.g. C100 M85 Y40 K70 or Pantone 5395 C;
      total ink no more than 300%. Proof the navy and the photographs.</li>
    <li>Nothing crosses the fold: every photograph sits at least 14 mm from it.</li>
    ${JIVO ? '<li>QR code (back), vector: 30 mm white tile, 25 modules with a 4-module white quiet zone; opens https://www.jivoscs.com. Never shrink it or crop the white. Test-scan the printed proof.</li>' : `<li>Two QR codes on the back, vector, each with a white 4-module quiet zone: Jivo, 26 mm tile (25 modules), opens https://www.jivoscs.com; Kunwar branches, 30 mm tile (29 modules), opens kunwar-avitor.vercel.app. Never shrink them or crop the white. Test-scan both on the printed proof.</li>`}</ul></div>`;
  const pressCSS = `@page{size:${TW}mm ${TH}mm;margin:0}
    .sh{width:${TW}mm;height:${TH}mm;position:relative;background:#fff;page-break-after:always;overflow:hidden}
    .bl{position:absolute;left:${MK}mm;top:${MK}mm;width:${SW + 2 * B}mm;height:${H + 2 * B}mm;background:var(--bg)}
    .art{position:absolute;left:${MK + B}mm;top:${MK + B}mm}
    .cr{position:absolute;background:#000}.cr.h{width:${MK - 2}mm;height:.15mm}.cr.v{height:${MK - 2}mm;width:.15mm}
    .fv{position:absolute;width:0;height:${MK - 2}mm;border-left:.15mm dashed #000}
    .lab{position:absolute;left:${MK + B}mm;bottom:2mm;font:6pt I;color:#000}
    .nt{width:${TW}mm;height:${TH}mm;padding:18mm 22mm;background:#fff;color:#060b18;font:10pt/1.55 I}.nt h2{font:400 15pt D;margin:0 0 5mm}.nt li{margin:0 0 2.2mm 5mm;max-width:380mm}`;
  await p.setContent(doc(sheet(R.back + R.cover, 'AVITOR half fold · OUTSIDE · left: back · right: front cover') +
    sheet(R.p2 + R.p3, 'AVITOR half fold · INSIDE · head to head with the outside, turned over left to right · left: page 2 · right: page 3') + notes, pressCSS), { waitUntil: 'networkidle' });
  await ready();
  await p.pdf({ path: path.join(OUT, 'AVITOR_HalfFold_3-12TR' + SUF + '_PRINT.pdf'), width: `${TW}mm`, height: `${TH}mm`, printBackground: true });

  // overview: closed, open, back
  const lab = t => `<div style="font:500 11pt I;color:#3a4256;margin:0 0 3mm">${t}</div>`;
  await p.setViewportSize({ width: 1400, height: 900 });
  await p.setContent(doc(`<div style="padding:12mm;background:#c9ccd3;width:max-content;display:flex;gap:12mm;align-items:flex-start">
      <div>${lab('1 · Closed: the cover')}${R.cover}</div>
      <div>${lab('2 · Open: inside')}<div style="display:flex">${R.p2}${R.p3}</div></div>
      <div>${lab('3 · Back')}${R.back}</div></div>`), { waitUntil: 'networkidle' });
  await ready();
  await p.locator('body > div').screenshot({ path: path.join(OUT, 'AVITOR_HalfFold' + SUF + '_overview.jpg'), type: 'jpeg', quality: 88 });
  await b.close();
  console.log('done', SUF || '(Kunwar)');
})();
