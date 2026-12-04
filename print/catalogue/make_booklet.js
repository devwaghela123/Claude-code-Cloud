// AVITOR catalogue, 3 to 12 TR: a 16-page landscape booklet (Dev, 4 Dec). It replaces the folded pamphlet, which read
// as the Diwali card reprinted ("gourmet served on paper plates"). Same words; a better plate:
//   A4 landscape (297 × 210 mm), saddle-stitched, soft-touch cover. Big photographs, one full page each, facing their
//   model; one page per model with no drawings; a range-at-a-glance table; Jivo and the North East distributor on the back.
// Rules: darkest navy; three type sizes per page (big, medium, small); left-aligned; Inter / Inter Display only;
// blue = cooling, red = hot water; hot water up to 50 °C; R134a; figures from Jivo's sheet and
// docs/reference/AVITOR_TECH_SPEC_3-12TR.md; Kunwar: no street address.
//   node print/catalogue/make_booklet.js
// → out/AVITOR_Catalogue_2026_3-12TR.pdf (single pages, for screen), …_spreads.pdf (as it opens),
//   …_PRINT.pdf (3 mm bleed, crop marks, printer notes), out/AVITOR_Catalogue_2026_overview.jpg
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const HERE = __dirname, OUT = path.join(HERE, 'out'), A = p => path.join(HERE, 'assets', p);
fs.mkdirSync(OUT, { recursive: true });
const font = f => `data:font/otf;base64,` + fs.readFileSync(path.join(HERE, 'fonts', f)).toString('base64');
const uri = p => `data:image/${p.endsWith('svg') ? 'svg+xml' : p.endsWith('png') ? 'png' : 'jpeg'};base64,` + fs.readFileSync(p).toString('base64');
const n = (v, d) => v.toLocaleString('en-IN', { minimumFractionDigits: d ?? 0, maximumFractionDigits: d ?? 2 });
const PW = 297, PH = 210;

const M = [
  { tr: 3, model: 'AVI36THCS', cool: 10.5, ccop: 3.8, cflow: 30, heat: 15, hcop: 4.8, hflow: 40, input: 4.73, amps: 8.57, noise: 66, conn: 'G 1″', dim: [915, 508, 1270], hw: 517, sh: 8,
    fits: 'A villa, a large apartment, a clinic.', photo: 'bedroom', pic: 'A bedroom with a one-way cassette.' },
  { tr: 5, model: 'AVI60THCS', cool: 17.5, ccop: 3.2, cflow: 50, heat: 23.4, hcop: 4.2, hflow: 65, input: 8.07, amps: 14, noise: 68, conn: 'G 1″', dim: [915, 508, 1524], hw: 806, sh: 13,
    fits: 'A family residence, a salon, a small office.', photo: 'living', pic: 'A living room, cooled by a concealed ductable unit.' },
  { tr: 8, model: 'AVI96THCS', cool: 28, ccop: 3.8, cflow: 80, heat: 35.26, hcop: 4.8, hflow: 100, input: 11.5, amps: 20, noise: 68, conn: 'G 1¼″', dim: [915, 508, 1524], hw: 1215, sh: 20,
    fits: 'An office floor, a gym, a commercial kitchen.', photo: 'office', pic: 'A meeting room with a 360° cassette.' },
  { tr: 10, model: 'AVI120THCS', cool: 36.92, ccop: 3.8, cflow: 100, heat: 46.25, hcop: 4.8, hflow: 130, input: 14.3, amps: 24.1, noise: 74, conn: 'G 1½″', dim: [915, 560, 1830], hw: 1593, sh: 26,
    fits: 'A restaurant, a boutique hotel, a nursing home.', photo: 'restaurant', pic: 'A restaurant with four-way cassettes.' },
  { tr: 12, model: 'AVI144THCS', cool: 42, ccop: 3.8, cflow: 120, heat: 53.2, hcop: 4.8, hflow: 150, input: 17.16, amps: 29.1, noise: 74, conn: 'G 1½″', dim: [915, 560, 1830], hw: 1833, sh: 30,
    fits: 'Hotels and hospitals; several side by side for more.', photo: null, pic: 'AVITOR. Every model shares the same design.' },
];

function build(print) {
  const photo = k => uri(A(print ? `rooms/print/${k}.jpg` : `rooms/${k}.jpg`));
  const hero = uri(A(fs.existsSync(A('avitor_hero_alpha_hi.png')) ? 'avitor_hero_alpha_hi.png' : 'avitor_hero_alpha.png'));
  const folio = (no, side) => `<div class="fo ${side}"><span>AVITOR · 3 to 12 TR</span><span>${no}</span></div>`;
  const P = [];

  // 1 · cover
  P.push(`<section class="pg cover"><div class="in">
    <img class="logo" src="${uri(A('avitor_white.svg'))}" alt="AVITOR">
    <h1>Cool air.<br>Hot water.<br>Less power.</h1>
    <p class="lede">Cooling and hot water from one outdoor unit.</p>
    <img class="hero" src="${hero}" alt="">
    <div class="cf"><b>3 to 12 TR</b><span>Chilled water at 7 °C · hot water up to 50 °C</span></div>
  </div></section>`);

  // 2–3 · how it works
  P.push(`<section class="pg"><div class="in">
    <div class="k">How it works</div>
    <h2 class="xl">The heat it takes out of your rooms heats your water.</h2>
    <p class="body w150">AVITOR stands outside, in a yard, on a terrace or in a shaft. It sends chilled water to the indoor
    units to cool the rooms and, from the same heat, hot water to the taps, at the same time. Only water comes indoors;
    the refrigerant stays sealed in the outdoor unit.</p>
    <div class="where"><div class="k">Where it fits</div><p>Homes and villas · offices · restaurants and kitchens · hotels ·
    hospitals and clinics · gyms · hostels and campuses. Wherever a building needs cooling and hot water at the same time.</p></div>
    ${folio(2, 'l')}</div></section>`);
  P.push(`<section class="pg"><div class="in">
    <div class="big3">
      <div><b class="c">7<i>°C</i></b><span>Chilled water</span><p>Sent to the indoor unit in every room.</p></div>
      <div><b class="h">50<i>°C</i></b><span>Hot water, up to</span><p>Made from the heat taken out of the rooms, at the same time.</p></div>
      <div><b>40<i>%</i></b><span>Less power, up to†</span><p>One machine doing the work of two.</p></div>
    </div>
    ${folio(3, 'r')}</div></section>`);

  // 4–13 · photograph facing each model
  M.forEach((m, i) => {
    const no = 4 + 2 * i;
    P.push(m.photo ? `<section class="pg ph"><img class="full" src="${photo(m.photo)}" alt=""></section>`
      : `<section class="pg"><div class="in"><img class="solo" src="${hero}" alt=""></div></section>`);
    P.push(`<section class="pg md"><div class="in">
      <div class="lc">
        <div class="mc">${m.model}</div>
        <div class="tr"><b>${m.tr}</b><span>TR</span></div>
        <p class="fits">${m.fits}</p>
        <div class="two">
          <div><span class="c">Cooling</span><b>${n(m.cool)}<i>kW</i></b></div>
          <div><span class="h">Hot water at 50 °C‡</span><b>${n(m.hw)}<i>L/h</i></b><em>about ${m.sh} showers an hour</em></div>
        </div>
        <p class="pic">${i === 4 ? '' : 'Opposite: '}${m.pic}</p>
      </div>
      <table class="sp">
        <tr><th colspan="3">Cooling</th></tr>
        <tr><td>Capacity</td><td>kW</td><td>${n(m.cool)}</td></tr><tr><td>COP</td><td></td><td>${n(m.ccop, 1)}</td></tr>
        <tr><td>Chilled-water flow</td><td>L/min</td><td>${m.cflow}</td></tr>
        <tr><th colspan="3">Heating and hot water</th></tr>
        <tr><td>Capacity</td><td>kW</td><td>${n(m.heat)}</td></tr><tr><td>COP</td><td></td><td>${n(m.hcop, 1)}</td></tr>
        <tr><td>Hot-water flow</td><td>L/min</td><td>${m.hflow}</td></tr>
        <tr><th colspan="3">Electrical and size</th></tr>
        <tr><td>Rated input</td><td>kW</td><td>${n(m.input)}</td></tr><tr><td>Rated current</td><td>A</td><td>${n(m.amps)}</td></tr>
        <tr><td>Power supply</td><td></td><td>380 V · 50 Hz · 3-phase</td></tr>
        <tr><td>Water connections</td><td></td><td>${m.conn}</td></tr><tr><td>Sound</td><td>dB(A)</td><td>under ${m.noise}</td></tr>
        <tr><td>L × W × H</td><td>mm</td><td>${m.dim.map(x => n(x)).join(' × ')}</td></tr>
      </table>
      ${folio(no + 1, 'r')}</div></section>`);
  });

  // 14 · common to every model · 15 · the range at a glance
  P.push(`<section class="pg"><div class="in">
    <div class="k">Common to every model</div>
    <h2 class="l">Built from standard, proven parts.</h2>
    <p class="body">So any trained technician can work on it.</p>
    <div class="cols">
      <table class="sp sm">${[['Refrigerant', 'R134a, sealed outdoors'], ['Compressor', 'Scroll'], ['Cooling side', 'Plate heat exchanger'],
        ['Hot-water side', 'Shell-and-coil'], ['Expansion', 'Thermostatic valve'], ['Controls', '7″ touch display'], ['Switchgear', 'Schneider'],
        ['Cables', 'Polycab'], ['Enclosure', 'IPX4'], ['Outdoor air', '0 to 45 °C'], ['Water pressure drop', '70 kPa']]
        .map(([a, b]) => `<tr><td>${a}</td><td>${b}</td></tr>`).join('')}</table>
      <div>
        <div class="k">It protects itself</div>
        <p class="small">Compressor, over-current, high and low pressure, over-temperature, water flow, phase sequence and phase
        loss, low coolant, anti-freeze and exhaust overheat.</p>
        <div class="k gap">Aftercare</div>
        <p class="small">Alerts on your phone, in the app. Our team, always ready. For larger buildings, several units run side
        by side; Jivo sizes the units and the hot-water storage for each building.</p>
        <div class="war">3-year warranty on the outdoor unit*</div>
      </div>
    </div>
    ${folio(14, 'l')}</div></section>`);
  const row = (label, unit, f) => `<tr><td>${label}</td><td>${unit}</td>${M.map(m => `<td>${f(m)}</td>`).join('')}</tr>`;
  P.push(`<section class="pg"><div class="in">
    <div class="k">The range at a glance</div>
    <table class="rg">
      <tr class="hd"><td></td><td></td>${M.map(m => `<td>${m.tr}<i>TR</i></td>`).join('')}</tr>
      ${row('Model', '', m => m.model)}
      ${row('Cooling capacity', 'kW', m => n(m.cool))}
      ${row('Heating capacity', 'kW', m => n(m.heat))}
      ${row('Hot water at 50 °C‡', 'L/h', m => n(m.hw))}
      ${row('COP, cooling / heating', '', m => `${n(m.ccop, 1)} / ${n(m.hcop, 1)}`)}
      ${row('Rated input', 'kW', m => n(m.input))}
      ${row('Rated current', 'A', m => n(m.amps))}
      ${row('Water connections', '', m => m.conn)}
      ${row('Sound', 'dB(A)', m => `under ${m.noise}`)}
      ${row('Length × width', 'mm', m => `${n(m.dim[0])} × ${n(m.dim[1])}`)}
      ${row('Height', 'mm', m => n(m.dim[2]))}
    </table>
    <div class="fn">* Terms and conditions apply. † Compared with a standard HVAC system and a separate water heater doing the same
    work; savings depend on use. ‡ Mains water heated from 25 to 50 °C at rated heating capacity; a shower is 10 minutes at
    10 L/min, mixed to 40 °C. Ratings from Jivo's technical specification at chilled water 7 °C and hot water 50 °C, with a
    380 V · 50 Hz · 3-phase supply. They may change without notice.</div>
    ${folio(15, 'r')}</div></section>`);

  // 16 · back
  P.push(`<section class="pg back"><div class="in">
    <div class="bl">
      <img class="jivo" src="${uri(A('jivo_on_dark.svg'))}" alt="Jivo Smart Climtech">
      <p class="body">AVITOR is designed and made by Jivo Smart Climtech.</p>
      <p class="small">A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E),
      Mumbai 400 077</p>
      <p class="small">+91 98201 12340 · +91 91526 13999 · jivoscs.com</p>
    </div>
    <div class="br">
      <div class="k">Distributor for North East</div>
      <div class="kw"><img src="${uri(A('kunwar_logo.svg'))}" alt=""><span>KUNWAR INFO INDIA PVT. LTD</span></div>
      <div class="person">Udham Singh</div>
      <table class="ct"><tr><td>Mobile</td><td>+91 93203 07773</td></tr><tr><td>Business Head</td><td>+91 89767 41171</td></tr>
        <tr><td>Email</td><td>info@kunwarinfoindia.com</td></tr><tr><td>Web</td><td>kunwarinfoindia.com</td></tr></table>
      <div class="qrr"><div class="qr">${fs.readFileSync(A('qr_kunwar_locations.svg'), 'utf8')}</div>
        <p class="small"><b>Scan for every location.</b>A map to call or get directions, and the full list as an Excel sheet.</p></div>
    </div>
    <img class="avb" src="${uri(A('avitor_white.svg'))}" alt="AVITOR">
  </div></section>`);
  return P;
}

const CSS = b => `
@font-face{font-family:I;font-weight:400;src:url('${font('Inter-Regular.otf')}')}
@font-face{font-family:I;font-weight:500;src:url('${font('Inter-Medium.otf')}')}
@font-face{font-family:I;font-weight:600;src:url('${font('Inter-SemiBold.otf')}')}
@font-face{font-family:D;font-weight:300;src:url('${font('InterDisplay-Light.otf')}')}
@font-face{font-family:D;font-weight:400;src:url('${font('InterDisplay-Regular.otf')}')}
@font-face{font-family:D;font-weight:500;src:url('${font('InterDisplay-Medium.otf')}')}
@font-face{font-family:Arc;font-weight:100 900;font-stretch:62% 125%;src:url('data:font/ttf;base64,${fs.readFileSync(path.join(HERE, 'fonts', 'Archivo-VF.ttf')).toString('base64')}')}
:root{--bg:#060b18;--tx:#eef1f7;--mu:#8c98b4;--ln:#1d2948;--c:#3d9bff;--h:#ff4b57}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:I,sans-serif;color:var(--tx);-webkit-print-color-adjust:exact;print-color-adjust:exact;font-feature-settings:"tnum","cv11"}
.pg{width:${PW + 2 * b}mm;height:${PH + 2 * b}mm;background:var(--bg);position:relative;overflow:hidden;flex:none}
.in{position:absolute;left:${b}mm;top:${b}mm;width:${PW}mm;height:${PH}mm;padding:18mm 22mm 16mm}
.ph .full{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.k{font:500 8.5pt/1 I;color:var(--mu);letter-spacing:.02em;margin-bottom:6mm}
.xl{font:300 38pt/1.06 D;letter-spacing:-.02em;max-width:225mm}
.l{font:300 30pt/1.08 D;letter-spacing:-.015em;max-width:200mm}
.body{font:400 11.5pt/1.5 I;color:#d5dae6;margin-top:8mm}.w150{max-width:150mm}
.small{font:400 9pt/1.5 I;color:var(--mu)}.small b{display:block;color:var(--tx);font-weight:600;margin-bottom:1mm}
.fo{position:absolute;bottom:10mm;left:22mm;right:22mm;display:flex;justify-content:space-between;font:400 7pt/1 I;color:#55628a}
.where{position:absolute;left:22mm;bottom:24mm;width:150mm;border-top:.25mm solid var(--ln);padding-top:5mm}
.where .k{margin-bottom:3mm}.where p{font:400 10pt/1.5 I;color:#c8cfdf}
/* cover */
.cover .logo{width:46mm;display:block}
.cover h1{font:300 54pt/1 D;letter-spacing:-.025em;margin-top:26mm}
.cover .lede{font:400 12pt/1.4 I;color:var(--mu);margin-top:7mm}
.cover .hero{position:absolute;right:20mm;bottom:15mm;height:176mm;width:auto}
.cf{position:absolute;left:22mm;bottom:16mm}.cf b{display:block;font:400 17pt/1 D}.cf span{display:block;font:400 8.5pt/1.3 I;color:var(--mu);margin-top:2.2mm}
/* figures */
.big3{display:grid;grid-template-columns:repeat(3,1fr);gap:0;height:100%;align-content:center}
.big3>div{border-left:.25mm solid var(--ln);padding:0 8mm}.big3>div:first-child{border-left:0;padding-left:0}
.big3 b{display:block;font:300 92pt/.9 D;letter-spacing:-.04em}.big3 b i{font:400 24pt D;margin-left:1.5mm;letter-spacing:0}
.big3 b.c{color:var(--c)}.big3 b.h{color:var(--h)}
.big3 span{display:block;font:500 11pt/1.2 I;margin-top:7mm}.big3 p{font:400 9.5pt/1.5 I;color:var(--mu);margin-top:2.5mm;max-width:62mm}
/* AVITOR alone (12 TR facing page) */
.solo{position:absolute;left:50%;top:50%;height:170mm;transform:translate(-50%,-48%)}
/* model page */
.md .in{display:grid;grid-template-columns:118mm 1fr;column-gap:22mm}
.lc{position:relative;height:100%}
.mc{font:500 8.5pt/1 I;color:var(--mu)}
.tr{display:flex;align-items:baseline;margin-top:6mm}
.tr b{font:300 190pt/.78 D;letter-spacing:-.06em}
.tr span{font:400 24pt/1 D;color:var(--mu);margin-left:3mm}
.fits{font:400 12pt/1.4 I;color:#d5dae6;margin-top:9mm}
.two{display:grid;grid-template-columns:1fr 1.2fr;gap:6mm;margin-top:9mm;border-top:.25mm solid var(--ln);padding-top:5mm}
.two span{display:block;font:600 8pt/1.2 I}.two span.c{color:var(--c)}.two span.h{color:var(--h)}
.two b{display:block;font:300 30pt/1 D;letter-spacing:-.02em;margin-top:2.5mm;white-space:nowrap}
.two b i{font:400 11pt D;color:var(--mu);margin-left:1.2mm;letter-spacing:0}
.two em{display:block;font:400 8pt/1.3 I;color:var(--mu);margin-top:2mm;font-style:normal}
.pic{position:absolute;left:0;bottom:6mm;font:400 8pt/1.3 I;color:#55628a}
table.sp{width:100%;border-collapse:collapse;align-self:start;margin-top:1mm}
table.sp th{font:600 8.5pt/1.2 I;text-align:left;padding:5mm 0 1.6mm;border-bottom:.2mm solid #34436b}
table.sp tr:first-child th{padding-top:0}
table.sp td{font:400 9pt/1.2 I;padding:1.9mm 0;border-bottom:.15mm solid var(--ln)}
table.sp td:first-child{color:var(--mu)}table.sp td:nth-child(2){color:var(--mu);text-align:right;padding-right:4mm;width:14mm}
table.sp td:last-child{text-align:right}
/* common page */
.cols{display:grid;grid-template-columns:1fr 1fr;gap:16mm;margin-top:10mm}
table.sm td:last-child{text-align:right;white-space:nowrap}table.sm td{font-size:9pt}table.sm td:first-child{width:45%}
.gap{margin-top:7mm}
.war{font:400 15pt/1.2 D;margin-top:9mm;padding-top:5mm;border-top:.25mm solid var(--ln)}
/* range */
table.rg{width:100%;border-collapse:collapse;margin-top:2mm}
table.rg td{font:400 9pt/1.2 I;padding:2.4mm 0;border-bottom:.15mm solid var(--ln);text-align:right}
table.rg td:first-child{text-align:left;color:var(--mu)}table.rg td:nth-child(2){color:var(--mu);width:14mm;text-align:left}
table.rg tr.hd td{font:300 26pt/1 D;letter-spacing:-.02em;padding:0 0 4mm;border-bottom:.25mm solid #34436b;color:var(--tx)}
table.rg tr.hd td i{font:400 9pt D;color:var(--mu);margin-left:1mm}
.fn{position:absolute;left:22mm;right:22mm;bottom:20mm;font:400 7pt/1.5 I;color:#6b789c}
/* back */
.back .in{display:grid;grid-template-columns:1fr 1fr;column-gap:24mm}
.jivo{width:42mm;display:block;margin-bottom:4mm}.bl .small{margin-top:4mm}
.br{border-left:.25mm solid var(--ln);padding-left:24mm}
.kw{display:flex;align-items:center;gap:4mm}.kw img{width:19mm}.kw span{font:700 12pt/1.1 Arc;font-stretch:78%;letter-spacing:.01em}
.person{font:300 24pt/1 D;margin-top:9mm}
table.ct{border-collapse:collapse;margin-top:4mm}table.ct td{font:400 9.5pt/1.35 I;padding:.9mm 0}table.ct td:first-child{color:var(--mu);width:32mm}
.qrr{display:flex;gap:6mm;align-items:center;margin-top:9mm}
.qr{width:32mm;height:32mm;flex:none;background:#fff;padding:2mm}.qr svg{width:100%;height:100%;display:block}
.avb{position:absolute;left:22mm;bottom:18mm;width:30mm}
`;

(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  const doc = (body, bleed, extra = '') => `<!doctype html><html><head><meta charset="utf-8"><style>${CSS(bleed)}${extra}</style></head><body>${body}</body></html>`;
  const ready = () => p.evaluate(() => document.fonts.ready);
  const R = build(false);

  // screen: single pages, and spreads as the booklet opens
  await p.setContent(doc(R.join(''), 0, `@page{size:${PW}mm ${PH}mm;margin:0}`), { waitUntil: 'networkidle' });
  await ready();
  await p.pdf({ path: path.join(OUT, 'AVITOR_Catalogue_2026_3-12TR.pdf'), width: `${PW}mm`, height: `${PH}mm`, printBackground: true });
  const blank = `<section class="pg" style="background:#2a2f3a"></section>`;
  const spreads = [[blank, R[0]], ...[1, 3, 5, 7, 9, 11, 13].map(i => [R[i], R[i + 1]]), [R[15], blank]];
  await p.setContent(doc(spreads.map(s => `<div style="display:flex;page-break-after:always">${s.join('')}</div>`).join(''), 0,
    `@page{size:${2 * PW}mm ${PH}mm;margin:0}`), { waitUntil: 'networkidle' });
  await ready();
  await p.pdf({ path: path.join(OUT, 'AVITOR_Catalogue_2026_3-12TR_spreads.pdf'), width: `${2 * PW}mm`, height: `${PH}mm`, printBackground: true });

  // press: single pages with 3 mm bleed and crop marks, then the notes
  const B = 3, MK = 10, SW = PW + 2 * (B + MK), SH = PH + 2 * (B + MK);
  const P = build(true);
  const marks = [[0, 0], [1, 0], [0, 1], [1, 1]].map(([r, t]) => `<i class="cr h" style="${r ? 'right' : 'left'}:0;${t ? 'bottom' : 'top'}:${MK + B}mm"></i>
    <i class="cr v" style="${t ? 'bottom' : 'top'}:0;${r ? 'right' : 'left'}:${MK + B}mm"></i>`).join('');
  const notes = `<div class="nt"><h2>AVITOR catalogue, 3 to 12 TR: printer notes</h2><ul>
    <li>16 pages, A4 landscape (297 × 210 mm trimmed), saddle-stitched with two stitches on the 210 mm edge. Pages are supplied singly, in reading order, with 3 mm bleed and crop marks.</li>
    <li>Cover (pages 1, 2, 15, 16): 300 gsm silk with soft-touch matt lamination on the outside. Text (pages 3 to 14): 170 gsm matt or silk.</li>
    <li>Colour: every page is one even darkest navy (screen #060B18). Print it as a rich navy, never black: e.g. C100 M85 Y40 K70 or Pantone 5395 C. Total ink no more than 300%. Proof the navy and the photographs before the run.</li>
    <li>Photographs run full page to the bleed. Keep the stitched spine clear of text: nothing important within 10 mm of the spine.</li>
    <li>Small light text on navy: hold registration tight.</li>
    <li>QR code (back cover): at least 32 mm square on its white tile; test-scan the printed proof.</li></ul></div>`;
  await p.setContent(doc(P.map((x, i) => `<div class="sh">${x.replace('class="pg', 'style="position:absolute;left:' + MK + 'mm;top:' + MK + 'mm" class="pg')}${marks}<div class="lab">AVITOR catalogue · page ${i + 1} of 16</div></div>`).join('') + notes, B,
    `@page{size:${SW}mm ${SH}mm;margin:0}.sh{width:${SW}mm;height:${SH}mm;position:relative;background:#fff;page-break-after:always;overflow:hidden}
     .cr{position:absolute;background:#000}.cr.h{width:${MK - 2}mm;height:.15mm}.cr.v{height:${MK - 2}mm;width:.15mm}
     .lab{position:absolute;left:${MK + B}mm;bottom:2mm;font:6pt I;color:#000}
     .nt{width:${SW}mm;height:${SH}mm;padding:16mm 18mm;background:#fff;color:#060b18;font:9.5pt/1.55 I}.nt h2{font:500 14pt D;margin:0 0 5mm}.nt li{margin:0 0 2mm 5mm}`),
    { waitUntil: 'networkidle' });
  await ready();
  await p.pdf({ path: path.join(OUT, 'AVITOR_Catalogue_2026_3-12TR_PRINT.pdf'), width: `${SW}mm`, height: `${SH}mm`, printBackground: true });

  // overview: all eight spreads
  await p.setViewportSize({ width: 1000, height: 800 });
  await p.setContent(doc(`<div style="padding:8mm;background:#c9ccd3;display:grid;grid-template-columns:repeat(2,max-content);gap:6mm;width:max-content">
    ${spreads.map(s => `<div style="display:flex;zoom:.5">${s.join('')}</div>`).join('')}</div>`, 0, 'body{width:max-content}'), { waitUntil: 'networkidle' });
  await ready();
  await p.screenshot({ path: path.join(OUT, 'AVITOR_Catalogue_2026_overview.jpg'), fullPage: true, type: 'jpeg', quality: 88 });
  for (const [k, i] of [['cover', 0], ['model', 4], ['range', 14], ['back', 15], ['how', 2]]) {
    await p.setViewportSize({ width: 1123, height: 794 });
    await p.setContent(doc(R[i], 0, 'body{width:max-content}'), { waitUntil: 'networkidle' }); await ready();
    await p.screenshot({ path: path.join('/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/cat', `chk_${k}.png`), fullPage: true });
  }
  await b.close();
  console.log('pages', R.length);
})();
