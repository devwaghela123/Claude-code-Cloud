// AVITOR poster fold, 3 to 12 TR: the second folding design (Dev, 4 Dec: "try experimenting, show me another one").
// One A2 sheet (594 × 420 mm) folded twice, closed A4 landscape (297 × 210). It opens in two moves:
//   1 closed: the cover        2 open the cover like a book: a 594 × 210 spread, how it works and all five models
//   3 lift that spread: the A2 poster, the four rooms, each the size of an A4 page        back: warranty, Jivo with www.jivoscs.com and its QR, Kunwar (North East dealer)
// Same words as the gatefold; no drawings; darkest navy; Inter only; blue = cooling, red = hot water; 16 / 7 / 50 °C.
// Imposition (worked out from the folds; side B backs side A head to head, turned over left to right):
//   side A = poster, upright. side B: top half = spread, printed upside down; bottom left = back; bottom right = cover.
//   Fold 1: across (top half down over the bottom, poster inside). Fold 2: in half (left over right) → cover on the front.
//   node print/catalogue/make_posterfold.js
// → out/AVITOR_PosterFold_3-12TR.pdf (cover, spread, poster, back) · _PRINT.pdf (sides A and B, bleed, marks, notes) · _overview.jpg
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const HERE = __dirname, OUT = path.join(HERE, 'out'), A = p => path.join(HERE, 'assets', p);
const SCR = '/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/cat';
// VARIANT=jivo (Dev, 4 Dec): the same card 1:1 with every trace of Kunwar removed; one QR, www.jivoscs.com. → *_Jivo.pdf
const JIVO = process.env.VARIANT === 'jivo', SUF = JIVO ? '_Jivo' : '';
fs.mkdirSync(OUT, { recursive: true }); fs.mkdirSync(SCR, { recursive: true });
const font = f => `data:font/${f.endsWith('ttf') ? 'ttf' : 'otf'};base64,` + fs.readFileSync(path.join(HERE, 'fonts', f)).toString('base64');
const uri = p => `data:image/${p.endsWith('svg') ? 'svg+xml' : p.endsWith('png') ? 'png' : 'jpeg'};base64,` + fs.readFileSync(p).toString('base64');
const n = (v, d) => v.toLocaleString('en-IN', { minimumFractionDigits: d ?? 0, maximumFractionDigits: d ?? 2 });
const W = 297, HH = 210, SW = 2 * W, SH = 2 * HH;   // panel A4 landscape, sheet A2 landscape

const M = [
  { tr: 3, model: 'AVI36THCS', cool: 10.5, ccop: 3.8, cflow: 30, heat: 15, hcop: 4.8, hflow: 40, input: 4.73, amps: 8.57, noise: 66, conn: 'G 1″', dim: [915, 508, 1270], hw: 510, fits: 'A villa, a large apartment, a clinic.' },
  { tr: 5, model: 'AVI60THCS', cool: 17.5, ccop: 3.2, cflow: 50, heat: 23.4, hcop: 4.2, hflow: 65, input: 8.07, amps: 14, noise: 68, conn: 'G 1″', dim: [915, 508, 1524], hw: 800, fits: 'A family residence, a salon, a small office.' },
  { tr: 8, model: 'AVI96THCS', cool: 28, ccop: 3.8, cflow: 80, heat: 35.26, hcop: 4.8, hflow: 100, input: 11.5, amps: 20, noise: 68, conn: 'G 1¼″', dim: [915, 508, 1524], hw: 1210, fits: 'An office floor, a gym, a commercial kitchen.' },
  { tr: 10, model: 'AVI120THCS', cool: 36.92, ccop: 3.8, cflow: 100, heat: 46.25, hcop: 4.8, hflow: 130, input: 14.3, amps: 24.1, noise: 74, conn: 'G 1½″', dim: [915, 560, 1830], hw: 1590, fits: 'A restaurant, a boutique hotel, a nursing home.' },
  { tr: 12, model: 'AVI144THCS', cool: 42, ccop: 3.8, cflow: 120, heat: 53.2, hcop: 4.8, hflow: 150, input: 17.16, amps: 29.1, noise: 74, conn: 'G 1½″', dim: [915, 560, 1830], hw: 1830, fits: 'Hotels and hospitals; several side by side for more.' },
];
// poster quadrants: top left, top right, bottom left, bottom right (object-position keeps the indoor unit in frame)
const ROOMS = [['living', 'Living room', 'ductable unit', '50% 40%'], ['bedroom', 'Bedroom', 'one-way cassette', '50% 40%'],
  ['restaurant', 'Restaurant', 'four-way cassettes', '50% 40%'], ['office', 'Meeting room', '360° cassette', '50% 40%']];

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
    <tr><td>Power supply</td><td></td><td>380/400 V · 3-ph · 50 Hz</td></tr>
    <tr><td>Water connections</td><td></td><td>${m.conn}</td></tr><tr><td>Sound</td><td>dB(A)</td><td>under ${m.noise}</td></tr>
    <tr><td>Length × width × height</td><td>mm</td><td>${m.dim.map(v => n(v)).join(' × ')}</td></tr>
  </table></div>`;

// Kunwar branches (same as the locations site, print/catalogue/make_branches.py); pinned where Google-checked
const PINS = [['Navi Mumbai', 19.019973, 73.015851, 'l'], ['Pune', 18.591407, 73.782719, 'r'], ['Vadodara', 22.308645, 73.178756, 'l'],
  ['Goa', 15.618249, 73.845296, 'l'], ['Bengaluru', 12.953660, 77.623203, 'r'], ['Nagpur', 21.145800, 79.088155, 'r'],
  ['Jaunpur', 25.738891, 82.660243, 'r'], ['Dehradun', 30.316495, 78.032192, 'r']];
const ALSO_BR = ['Pune', 'Nagpur', 'Vadodara', 'Goa', 'Bengaluru', 'Dehradun', 'Karnataka', 'Kerala', 'Rajasthan'];
function indiaMap(Hmm = 104, pins_ = PINS) {
  const g = JSON.parse(fs.readFileSync(path.join(HERE, 'site', 'assets', 'india.json'), 'utf8')).geometries[0].coordinates;
  const k = Math.cos(22 * Math.PI / 180);
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  g.forEach(poly => poly[0].forEach(([lo, la]) => { x0 = Math.min(x0, lo * k); x1 = Math.max(x1, lo * k); y0 = Math.min(y0, -la); y1 = Math.max(y1, -la); }));
  const sc = Hmm / (y1 - y0), Wmm = (x1 - x0) * sc;
  const P = (lo, la) => [((lo * k - x0) * sc).toFixed(2), ((-la - y0) * sc).toFixed(2)];
  const d = g.map(poly => poly.map(r => 'M' + r.map(([lo, la]) => P(lo, la).join(' ')).join('L') + 'Z').join('')).join('');
  const pins = pins_.map(([nm, la, lo, side]) => { const [x, y] = P(lo, la).map(Number);
    return `<circle cx="${x}" cy="${y}" r="1.1" fill="#ff4b57" stroke="#060b18" stroke-width=".35"/>
      <text x="${side === 'l' ? x - 2 : x + 2}" y="${y + 0.9}" text-anchor="${side === 'l' ? 'end' : 'start'}">${nm}</text>`; }).join('');
  return `<svg class="map" viewBox="0 0 ${Wmm.toFixed(1)} ${Hmm}" style="width:${Wmm.toFixed(1)}mm;height:${Hmm}mm">
    <path d="${d}" fill="#101c3a" stroke="#34477a" stroke-width=".25" stroke-linejoin="round"/>${pins}</svg>`;
}

function build(print) {
    const logo = uri(A('avitor_white.svg'));
  const cover = `<div class="pn cv"><img class="logo" src="${logo}" alt="AVITOR">
    <h1>Cool air.<br>Hot water.<br>Less power.</h1><p class="lede">Cooling and hot water from one outdoor unit.</p>
    <div class="cf"><b>3 to 12 TR</b><span>Cool air down to 16 °C<br>Chilled water at 7 °C<br>Hot water up to 50 °C · Hot air up to 30 °C</span></div>
    <img class="hero" src="${uri(A('avitor_hero_tan_hi.png'))}" alt="">
    <div class="tc">Terms and conditions apply. Picture for illustration only; the actual machine may look different.</div></div>`;

  // first spread: two A4 halves; columns keep 10 mm clear of the fold at 297
  const X = [18, 110, 202, 307, 399, 491];
  const spread = `<div class="pn sp2">
    <div class="intro" style="left:${X[0]}mm"><div class="k">How it works</div>
      <h2>One machine. It chills your rooms and makes your hot water.</h2>
      <p class="body">AVITOR stands outside, in a yard, on a terrace or in a shaft. It sends chilled water to the indoor units to
      cool your rooms, and hot water to your taps and showers, both at the same time. Only water comes indoors; the
      refrigerant stays sealed in the outdoor unit.</p>
      <div class="big4"><div><b class="c">16<i>°C</i></b><span>cool air, down to</span></div><div><b class="c">7<i>°C</i></b><span>chilled water</span></div>
        <div><b class="h">50<i>°C</i></b><span>hot water, up to</span></div><div><b class="h">30<i>°C</i></b><span>hot air, up to</span></div>
        <div class="sav"><b>40<i>%</i></b><span>less power, up to†</span></div></div></div>
    <div class="k rk" style="left:${X[1]}mm">The range · 3 to 12 TR</div>
    ${M.map((m, i) => `<div class="col" style="left:${X[i + 1]}mm">${model(m)}</div>`).join('')}
    <div class="fn" style="left:${X[0]}mm;width:267mm">† Compared with a standard HVAC system and a separate water heater doing the same work; savings depend on use.
      ‡ Mains water heated from 25 to 50 °C at rated heating capacity. Ratings from Jivo's technical specification at chilled water 7 °C
      and hot water 50 °C; they may change without notice.</div>
    <div class="fn" style="left:${X[3]}mm;width:267mm">Every model: refrigerant R134a, R407C or R290, sealed inside the outdoor unit; only water comes indoors · 380/400 V · 3-phase · 50 Hz · alerts on your phone, in the app.</div></div>`;

  // poster (Dev, 4 Dec, later): the new photos, uncropped, one theme per A4 quadrant; the gutters sit on the folds.
  // TL cooling (two portraits) · TR heating and hot water (two portraits) · BL the whole house (cutaway + words) · BR the indoor units (studio, smaller)
  const F = 15, G = 4, PH = HH - F - G, QW = W - F - G, pw = PH * 2 / 3, gap = 6;
  const nimg = k => uri(A(`chatgpt_v2/jpg/${k}.jpg`));
  const q = (i, inner) => `<div class="q" style="left:${i % 2 ? W + G : F}mm;top:${i < 2 ? F : HH + G}mm;width:${QW}mm;height:${PH}mm">${inner}</div>`;
  const ph = (k, t, u, left, tag = '') => `<figure style="left:${left}mm;width:${pw}mm;height:${PH}mm"><img src="${nimg(k)}" alt=""><figcaption>${tag}<b>${t}</b>${u}</figcaption></figure>`;
  const TC = '<span class="tg c">Cooling</span>', TH = '<span class="tg h">Heating and hot water</span>';
  const pair = (a, b2, side, tag) => { const x0 = side ? 0 : QW - 2 * pw - gap; return ph(...a, x0, tag) + ph(...b2, x0 + pw + gap, tag); };
  const poster = `<div class="pn ps">
    ${q(0, pair(['1_cooling_bedroom_v1', 'Bedroom', 'Cool, quiet air'], ['2_cooling_living_hall', 'Living hall', 'Even cooling under high ceilings'], 0, TC))}
    ${q(1, pair(['3_heating_pool_v1', 'Indoor pool', 'Warm water, warm floor'], ['4_heating_bathroom', 'Bathroom', 'Hot water, warm air'], 1, TH))}
    ${q(2, `<div class="whole"><div class="k">The whole house</div><h3>One outdoor unit. Cool rooms, warm floors, hot water.</h3>
        <ul><li class="c"><b>Cool air</b>Chilled water to every indoor unit, down to 16 °C in the room.</li>
        <li class="h"><b>Hot water</b>Up to 50 °C at every tap and shower, while it cools.</li>
        <li class="h"><b>Warm floors, a warm pool</b>The same hot water heats floors and pools in winter.</li>
        <li><b>For safety, no gas inside the premises. Only water comes indoors.</b>The outdoor unit stands in a yard, on a terrace or in a shaft.</li></ul></div>` +
      ph('5_all_in_one_cutaway', 'One outdoor unit', 'The whole house, at once', QW - pw))}
    ${q(3, `<div class="units"><div class="uh"><div><div class="k">Works with your indoor units</div>
        <h3>Eight kinds of indoor unit. One AVITOR outside.</h3></div>
        <p>Pick the unit that suits each room; mix them in one home.</p></div>
        <div class="ug">${[['One-way cassette', 'Ceiling'], ['Two-way cassette', 'Ceiling'], ['Four-way cassette', 'Ceiling'], ['Ductable', 'Hidden in the ceiling'],
          ['Tower', 'Floor-standing'], ['High-wall', 'Wall'], ['Floor console', 'Floor, under a window'], ['Under-ceiling', 'Below the ceiling']]
          .map(([n, m], i) => `<div class="uc"><img src="${uri(A(`chatgpt_v2/jpg/units/u${i + 1}.jpg`))}" alt=""><div class="un"><i>0${i + 1}</i><b>${n}</b><span>${m}</span></div></div>`).join('')}</div></div>`)}
    <img class="plogo" src="${logo}" alt="AVITOR">
    <div class="pline">Cool air down to 16 °C · Chilled water at 7 °C · Hot water up to 50 °C · Hot air up to 30 °C · 3 to 12 TR · www.jivoscs.com</div></div>`;

  const back = `<div class="pn bk">
    <div class="bL">
      <img class="blogo" src="${logo}" alt="AVITOR">
      <div class="war">3-year warranty on the outdoor unit*<span>Built from standard, proven parts, so any trained technician can work on it.</span></div>
      <div class="blk"><img class="jivo" src="${uri(A('jivo_on_dark.svg'))}" alt="Jivo Smart Climtech">
        <p class="small">AVITOR is designed and made by Jivo Smart Climtech.<br>A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta
        Marg, Patel Chowk, Ghatkopar (E), Mumbai 400 077<br>+91 98201 12340 · +91 91526 13999</p>
        <div class="qrr"><div class="qr qj">${fs.readFileSync(A('qr_jivoscs.svg'), 'utf8')}</div>
          <p class="small"><b>www.jivoscs.com</b>Scan to visit.</p></div></div>
      <div class="blk"><div class="k">North East dealer</div>
        <div class="kw"><img src="${uri(A('kunwar_logo.svg'))}" alt=""><span>KUNWAR INFO INDIA PVT. LTD</span></div>
        <div class="person">Namita Singh <span class="role">Director</span></div>
        <p class="small">+91 93203 07773<br>Branch Head: Sanjay Mali · +91 86553 90141<br>Business Head: +91 89767 41171<br>info@kunwarinfoindia.com · kunwarinfoindia.com</p></div>
    </div>
    <div class="bR">
      <div class="k">Our branches</div>
      <div class="adr">
        <div><b>Navi Mumbai</b>Shop No. A-03, Nirmal CHS, Plot No. 37, Sector 40, Seawoods (W), Navi Mumbai, Maharashtra 400706</div>
        <div><b>Jaunpur, Uttar Pradesh</b>Shop No. 1 &amp; 2, Prayagraj–Jaunpur Road, in front of 220 kV Power House, Turatipur (Nayaganj), Jaunpur 222002</div>
      </div>
      <p class="also"><b>Also our branches</b>${ALSO_BR.join(' · ')}</p>
      <div class="mapq">${indiaMap()}
        <div class="qcol"><div class="qr qk">${fs.readFileSync(A('qr_kunwar_locations.svg'), 'utf8')}</div>
          <p class="small"><b>Scan for every branch.</b>Call, or get directions in Google Maps.<br>kunwar-avitor.vercel.app</p></div></div>
    </div>
    <div class="fn" style="left:20mm">* Terms and conditions apply.</div></div>`;
  const backJivo = `<div class="pn bk">
    <div class="bL">
      <img class="blogo" src="${logo}" alt="AVITOR">
      <div class="war">3-year warranty on the outdoor unit*<span>Built from standard, proven parts, so any trained technician can work on it.</span></div>
      <div class="blk"><img class="jivo" src="${uri(A('jivo_on_dark.svg'))}" alt="Jivo Smart Climtech">
        <p class="small">AVITOR is designed and made by Jivo Smart Climtech.</p></div>
    </div>
    <div class="bR">
      <div class="k">Head office</div>
      <div class="adr">
        <div><b>Mumbai</b>A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400 077</div>
        <div><b>Call</b>+91 98201 12340<br>+91 91526 13999</div>
      </div>
      <div class="mapq">${indiaMap(104, [['Mumbai', 19.086, 72.908, 'l']])}
        <div class="qcol"><div class="qr qk qkj">${fs.readFileSync(A('qr_jivoscs.svg'), 'utf8')}</div>
          <p class="small"><b>Scan to visit.</b>www.jivoscs.com</p></div></div>
    </div>
    <div class="fn" style="left:20mm">* Terms and conditions apply.</div></div>`;
  return { cover, spread, poster, back: JIVO ? backJivo : back };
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
.pn{position:relative;background:var(--bg);overflow:hidden;flex:none}
.k{font:500 8pt/1 I;color:var(--mu);letter-spacing:.02em}
.small{font:400 8pt/1.55 I;color:var(--mu)}.small b{display:block;color:var(--tx);font-weight:600;margin-bottom:.8mm}
.fn{position:absolute;bottom:10mm;font:400 6.2pt/1.5 I;color:#5d6a8c}
/* cover: A4 landscape, its left edge and top edge are folds */
.cv{width:${W}mm;height:${HH}mm;padding:18mm 0 0 22mm}
.cv .logo{width:42mm;display:block}
.cv h1{font:300 38pt/1 D;letter-spacing:-.025em;margin-top:30mm}
.cv .lede{font:400 9.5pt/1.45 I;color:var(--mu);margin-top:6mm}
.cf{position:absolute;left:22mm;bottom:16mm}.cf b{display:block;font:400 14pt/1 D}.cf span{display:block;font:400 7.8pt/1.45 I;color:var(--mu);margin-top:2.2mm}
.cv .hero{position:absolute;right:20mm;bottom:16mm;height:172mm;width:auto}
/* first spread: 594 × 210 */
.sp2{width:${SW}mm;height:${HH}mm}
.intro{position:absolute;top:16mm;width:83mm}
.intro h2{font:300 20pt/1.12 D;letter-spacing:-.015em;margin-top:5mm}
.intro .body{font:400 8.6pt/1.6 I;color:#cdd3e1;margin-top:5mm}
.big4{display:grid;grid-template-columns:1fr 1fr;row-gap:8mm;margin-top:9mm;border-top:.2mm solid var(--ln);padding-top:5mm}
.big4 b{display:block;font:300 40pt/.95 D;letter-spacing:-.035em}.big4 b i{font:400 11pt D;margin-left:1mm;letter-spacing:0}
.big4 .sav{grid-column:1/-1;border-top:.2mm solid var(--ln);padding-top:5mm}.big4 .sav b{font-size:62pt}.big4 .sav b i{font-size:15pt}.big4 .sav span{font-size:8.4pt;color:#c8cfdf}
.big4 b.c{color:var(--c)}.big4 b.h{color:var(--h)}.big4 span{display:block;font:400 7.4pt/1.3 I;color:var(--mu);margin-top:2mm}
.rk{position:absolute;top:16mm}
.col{position:absolute;top:26mm;width:83mm}
.mc{font:500 7.2pt/1 I;color:var(--mu)}
.tr{display:flex;align-items:baseline;margin-top:2mm}.tr b{font:300 86pt/.8 D;letter-spacing:-.05em}.tr span{font:400 15pt D;color:var(--mu);margin-left:1.8mm}
.fits{font:400 8.4pt/1.35 I;color:#cdd3e1;margin-top:5mm;height:8mm}
.two{display:grid;grid-template-columns:1fr 1fr;gap:3mm;margin-top:3mm;border-top:.2mm solid var(--ln);padding-top:3.2mm}
.two span{display:block;font:600 7pt/1.2 I}.two span.c{color:var(--c)}.two span.h{color:var(--h)}
.two b{display:block;font:300 22pt/1 D;letter-spacing:-.02em;margin-top:1.8mm;white-space:nowrap}.two b i{font:400 8pt D;color:var(--mu);margin-left:.8mm;letter-spacing:0}
table.sp{width:100%;border-collapse:collapse;margin-top:6mm}
table.sp td{font:400 7.6pt/1.2 I;padding:1.55mm 0;border-bottom:.12mm solid var(--ln)}
table.sp td:first-child{color:var(--mu)}table.sp td:nth-child(2){color:#5d6a8c;text-align:right;padding-right:2.5mm;width:10mm}table.sp td:last-child{text-align:right;white-space:nowrap}
/* poster: A2 landscape, four themed quadrants */
.ps{width:${SW}mm;height:${SH}mm}
.ps .q{position:absolute}
.ps figure{position:absolute;top:0;overflow:hidden}
.ps figure img{display:block;width:100%;height:100%;object-fit:cover}
.ps figure:after{content:"";position:absolute;left:0;right:0;bottom:0;height:34mm;background:linear-gradient(rgba(6,11,24,0),rgba(6,11,24,.66))}
.ps figcaption{position:absolute;left:6mm;right:6mm;bottom:6mm;z-index:1;font:400 8.6pt/1.35 I;color:#dfe4ee}.ps figcaption b{display:block;font:600 10.5pt/1.2 I;color:#fff;margin-bottom:.8mm}
.tg{display:block;font:600 7pt/1 I;letter-spacing:.08em;text-transform:uppercase;margin-bottom:1.6mm}.tg.c{color:#7cc0ff}.tg.h{color:#ff8a92}
.whole{position:absolute;left:0;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;width:${(W - 19) - (HH - 19) * 2 / 3 - 12}mm}
.whole h3{font:300 27pt/1.1 D;letter-spacing:-.015em;margin-top:5mm}
.whole ul{list-style:none;margin-top:8mm;border-top:.2mm solid var(--ln)}
.whole li{font:400 9.2pt/1.5 I;color:#c8cfdf;padding:4mm 0 4mm 5.5mm;border-bottom:.2mm solid var(--ln);position:relative}
.whole li:before{content:"";position:absolute;left:0;top:5.4mm;width:2mm;height:2mm;border-radius:50%;background:#8c98b4}
.whole li.c:before{background:var(--c)}.whole li.h:before{background:var(--h)}
.whole li b{display:block;font:600 10pt/1.3 I;color:var(--tx);margin-bottom:.6mm}
.units{position:absolute;left:0;right:0;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center}
.units .uh{display:flex;justify-content:space-between;align-items:flex-end;gap:8mm;padding-bottom:4.5mm;border-bottom:.2mm solid var(--ln)}
.units h3{font:300 20pt/1.1 D;letter-spacing:-.015em;margin-top:2.5mm}
.units .uh p{font:400 8.6pt/1.45 I;color:var(--mu);text-align:right;white-space:nowrap}
.units .ug{display:grid;grid-template-columns:repeat(4,1fr);gap:5mm 5mm;margin-top:5mm}
.units .uc{border-radius:2.2mm;overflow:hidden;background:#141c33}
.units .uc img{display:block;width:100%;aspect-ratio:1/1;object-fit:cover}
.units .un{padding:2.4mm 3mm 2.6mm;position:relative}
.units .un i{position:absolute;right:3mm;top:2.6mm;font:600 7pt/1 I;font-style:normal;color:#7cc0ff;letter-spacing:.06em}
.units .un b{display:block;font:600 9pt/1.2 I;color:var(--tx)}.units .un span{display:block;font:400 7.2pt/1.3 I;color:var(--mu);margin-top:.6mm}
.plogo{position:absolute;left:15mm;bottom:4.4mm;height:6.2mm;width:auto}
.pline{position:absolute;right:15mm;bottom:5.6mm;font:400 8pt/1 I;color:var(--mu)}
/* back: A4 landscape; its right edge and top edge are folds */
.bk{width:${W}mm;height:${HH}mm}
.bL{position:absolute;left:20mm;top:16mm;width:112mm}.bR{position:absolute;left:150mm;top:16mm;width:127mm}
.blogo{width:30mm;display:block}
.war{font:300 14pt/1.2 D;letter-spacing:-.01em;margin-top:7mm}.war span{display:block;font:400 7.4pt/1.45 I;color:var(--mu);margin-top:1.5mm}
.blk{border-top:.2mm solid var(--ln);margin-top:6mm;padding-top:5mm}
.jivo{width:26mm;display:block;margin-bottom:3mm}
.kw{display:flex;align-items:center;gap:3mm;margin-top:3.5mm}.kw img{width:13mm}.kw span{font:700 9pt/1.1 Arc;font-stretch:78%;letter-spacing:.01em}
.person{font:300 13pt/1 D;margin-top:3.5mm}.person .role{font:400 8pt I;color:var(--mu);margin-left:2mm;letter-spacing:.02em}.blk .small{margin-top:2mm}
.qrr{display:flex;gap:4mm;align-items:center;margin-top:3.5mm}.qrr b{display:block}
.qr{flex:none;background:#fff}.qr svg{width:100%;height:100%;display:block}
.qj{width:26mm;height:26mm;padding:3.15mm}.qk.qkj{padding:3.64mm}.qk{width:30mm;height:30mm;padding:3.3mm}
.adr{display:grid;grid-template-columns:1fr 1fr;gap:7mm;margin-top:4mm}
.adr div{font:400 7.4pt/1.5 I;color:#c8cfdf}.adr b,.also b{display:block;font:600 8pt/1.2 I;color:var(--tx);margin-bottom:1.2mm}
.also{font:400 7.6pt/1.5 I;color:#c8cfdf;margin-top:5mm;padding-top:4mm;border-top:.2mm solid var(--ln)}
.mapq{display:flex;align-items:flex-end;justify-content:space-between;margin-top:5mm}
.map{display:block;flex:none;overflow:visible}.map text{font:500 2.3px I;fill:#dfe4ee}
.qcol{width:32mm}.qcol .small{margin-top:2.5mm;font-size:6.8pt}
.cv .tc{position:absolute;right:22mm;bottom:8mm;font:400 6.6pt/1 I;color:#6b789c}
`;

(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  const doc = (body, extra = '') => `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}${extra}</style></head><body>${body}</body></html>`;
  const ready = () => p.evaluate(() => document.fonts.ready);
  const R = build(false);

  // screen PDF in reading order: cover, first spread, poster, back (pages of different sizes, merged with pypdf)
  const one = async (html, w, h, name) => { await p.setContent(doc(html, `@page{size:${w}mm ${h}mm;margin:0}`), { waitUntil: 'networkidle' }); await ready();
    await p.pdf({ path: path.join(SCR, name), width: `${w}mm`, height: `${h}mm`, printBackground: true }); };
  await one(R.cover, W, HH, 'pf1.pdf'); await one(R.spread, SW, HH, 'pf2.pdf'); await one(R.poster, SW, SH, 'pf3.pdf'); await one(R.back, W, HH, 'pf4.pdf');
  execFileSync('python3', ['-c', `from pypdf import PdfWriter
w=PdfWriter()
for f in ['pf1','pf2','pf3','pf4']: w.append('${SCR}/'+f+'.pdf')
w.write('${path.join(OUT, 'AVITOR_PosterFold_3-12TR' + SUF + '.pdf')}')`]);

  // press sheets: side A (poster) and side B (spread upside down on top; back, cover below), 3 mm bleed, crop + fold marks
  const P = build(true), B = 3, MK = 12, TW = SW + 2 * (B + MK), TH = SH + 2 * (B + MK);
  const marks = () => [[0, 0], [1, 0], [0, 1], [1, 1]].map(([r, t]) => `<i class="cr h" style="${r ? 'right' : 'left'}:0;${t ? 'bottom' : 'top'}:${MK + B}mm"></i>
      <i class="cr v" style="${t ? 'bottom' : 'top'}:0;${r ? 'right' : 'left'}:${MK + B}mm"></i>`).join('') +
    `<i class="fv" style="left:${MK + B + W}mm;top:0"></i><i class="fv" style="left:${MK + B + W}mm;bottom:0"></i>
     <i class="fh" style="top:${MK + B + HH}mm;left:0"></i><i class="fh" style="top:${MK + B + HH}mm;right:0"></i>`;
  const sheet = (inner, label) => `<div class="sh"><div class="bl"></div><div class="art">${inner}</div>${marks()}<div class="lab">${label}</div></div>`;
  const sideB = `<div style="width:${SW}mm;height:${SH}mm;position:relative">
      <div style="position:absolute;left:0;top:0;transform:rotate(180deg)">${P.spread}</div>
      <div style="position:absolute;left:0;top:${HH}mm;display:flex">${P.back}${P.cover}</div></div>`;
  const notes = `<div class="nt"><h2>AVITOR poster fold, 3 to 12 TR: printer notes</h2><ul>
    <li>One sheet, A2 landscape, flat ${SW} × ${SH} mm; folded twice to A4 landscape, closed ${W} × ${HH} mm.</li>
    <li>SIDE A: the poster (four rooms), upright. SIDE B backs side A head to head (turned over left to right, same top edge):
      top half = the first spread, printed upside down on purpose; bottom left = back cover; bottom right = front cover.</li>
    <li>Folding: score both folds. Fold 1 across the middle, top half down over the bottom half, poster inside. Fold 2 in half,
      left over right, so the front cover lands on top with the folds on its left and top edges.</li>
    <li>The reader opens the cover like a book (a 594 × 210 spread), then lifts the spread to open the A2 poster.</li>
    <li>3 mm bleed all round; crop marks solid, fold marks dashed. Fold a blank mock-up on the chosen stock first and check that each panel comes up the right way.</li>
    <li>Stock: 170 gsm silk or matt, scored and folded with the grain on fold 1. Heavier stock cracks on a cross fold.
      Optional matt varnish on side B. The navy is a full flood on both sides: score carefully so it does not crack.</li>
    <li>Colour: one even darkest navy everywhere (screen #060B18). Print it as a rich navy, never black: e.g. C100 M85 Y40 K70 or Pantone 5395 C;
      total ink no more than 300%. Proof the navy and the photographs.</li>
    <li>The photographs sit 4 mm off each fold, so the folds run through navy, never through a picture.</li>
    ${JIVO ? '<li>QR code (back), vector: 30 mm white tile, 25 modules with a 4-module white quiet zone; opens https://www.jivoscs.com. Never shrink it or crop the white. Test-scan the printed proof.</li>' : `<li>Two QR codes on the back, vector, each with a white 4-module quiet zone: Jivo, 26 mm tile (25 modules), opens https://www.jivoscs.com; Kunwar branches, 30 mm tile (29 modules), opens kunwar-avitor.vercel.app. Never shrink them or crop the white. Test-scan both on the printed proof.</li>`}</ul></div>`;
  const pressCSS = `@page{size:${TW}mm ${TH}mm;margin:0}
    .sh{width:${TW}mm;height:${TH}mm;position:relative;background:#fff;page-break-after:always;overflow:hidden}
    .bl{position:absolute;left:${MK}mm;top:${MK}mm;width:${SW + 2 * B}mm;height:${SH + 2 * B}mm;background:var(--bg)}
    .art{position:absolute;left:${MK + B}mm;top:${MK + B}mm}
    .cr{position:absolute;background:#000}.cr.h{width:${MK - 2}mm;height:.15mm}.cr.v{height:${MK - 2}mm;width:.15mm}
    .fv{position:absolute;width:0;height:${MK - 2}mm;border-left:.15mm dashed #000}.fh{position:absolute;height:0;width:${MK - 2}mm;border-top:.15mm dashed #000}
    .lab{position:absolute;left:${MK + B}mm;bottom:2mm;font:6pt I;color:#000}
    .nt{width:${TW}mm;height:${TH}mm;padding:20mm 24mm;background:#fff;color:#060b18;font:10.5pt/1.6 I}.nt h2{font:400 16pt D;margin:0 0 6mm}.nt li{margin:0 0 2.5mm 5mm;max-width:250mm}`;
  await p.setContent(doc(sheet(P.poster, 'AVITOR poster fold · SIDE A · poster, upright') +
    sheet(sideB, 'AVITOR poster fold · SIDE B · head to head with side A · top half (first spread) printed upside down · bottom left: back · bottom right: front cover') + notes, pressCSS), { waitUntil: 'networkidle' });
  await ready();
  await p.pdf({ path: path.join(OUT, 'AVITOR_PosterFold_3-12TR' + SUF + '_PRINT.pdf'), width: `${TW}mm`, height: `${TH}mm`, printBackground: true });

  // overview: the three moves and the back
  const lab = t => `<div style="font:500 11pt I;color:#3a4256;margin:0 0 3mm">${t}</div>`;
  await p.setViewportSize({ width: 1400, height: 900 });
  await p.setContent(doc(`<div style="padding:12mm;background:#c9ccd3;width:max-content">
    <div style="display:flex;gap:0">
      <div>${lab('1 · Closed, A4 landscape')}${R.cover}</div>
      <div style="margin-left:12mm">${lab('Back')}${R.back}</div></div>
    <div style="height:10mm"></div>${lab('2 · Open the cover like a book: how it works and the range')}${R.spread}
    <div style="height:10mm"></div>${lab('3 · Lift the spread: the A2 poster')}${R.poster}</div>`,
    'body{width:max-content}.pn+.pn{margin-left:0}'), { waitUntil: 'networkidle' });
  await ready();
  await p.screenshot({ path: path.join(OUT, 'AVITOR_PosterFold' + SUF + '_overview.jpg'), fullPage: true, type: 'jpeg', quality: 88 });
  for (const [k, w] of [['cover', 1200], ['spread', 2400], ['poster', 2400], ['back', 1200]]) {
    await p.setViewportSize({ width: w, height: 900 });
    await p.setContent(doc(R[k], 'body{width:max-content}'), { waitUntil: 'networkidle' }); await ready();
    await p.screenshot({ path: path.join(SCR, `pf_${k}.png`), fullPage: true });
  }
  await b.close();
  console.log('flat', SW, 'x', SH, '· closed', W, 'x', HH);
})();
