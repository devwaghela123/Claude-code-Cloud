// AVITOR: the prospectus. A folded catalogue in the manner of a Waystar Royco document (Dev, 2 Dec: "as if it came
// directly from Succession… dark blues, darkest blues, no blacks"; the four-fold is "how this thing would be in real
// life", not a Diwali piece). Same physical form as the gatefold reference (one sheet, tall panels, folds like a book),
// with one more fold so every model gets its own panel:
//   one sheet, 5 tall panels a side, 4 folds (roll fold), 210 mm tall.
//   Outside (read as you unfold): cover · I The proposition · II The machine and its aftercare · III Where it serves,
//            the range and the indoor units · back: Jivo, then the North East distributor (Kunwar) with the locations QR.
//   Inside (fully open): IV Particulars: 3, 5, 8, 10 and 12 TR side by side, all drawn to one scale.
// Facts only from the register (CLAUDE.md, docs/reference/AVITOR_TECH_SPEC_3-12TR.md, TG / TMS, Plan B).
//   node print/catalogue/make_prospectus.js
// → out/AVITOR_Prospectus_3-12TR_reader.pdf  (10 panels in reading order, for screen and email)
//   out/AVITOR_Prospectus_3-12TR_PRINT.pdf   (outside + inside sheet, 3 mm bleed, crop and fold marks, printer notes)
//   out/AVITOR_Prospectus_overview.jpg
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const HERE = __dirname, OUT = path.join(HERE, 'out'), REPO = path.join(HERE, '..', '..');
fs.mkdirSync(OUT, { recursive: true });
const f = p => `data:font/${p.endsWith('woff2') ? 'woff2' : 'ttf'};base64,` + fs.readFileSync(path.join(REPO, p)).toString('base64');   // embedded: setContent pages cannot load file:// fonts
const b64 = p => 'data:image/svg+xml;base64,' + Buffer.from(fs.readFileSync(path.join(REPO, p))).toString('base64');
const fmt = n => n.toLocaleString('en-IN', { maximumFractionDigits: 2 });
const H = 210, BLEED = 3;
// roll fold: the cover and back are full width; each flap that rolls in is 2 mm narrower than the one outside it
const W = { cover: 100, back: 100, f1: 98, f2: 96, f3: 94 };

const M = [
  { tr: 3, model: 'AVI36THCS', cool: 10.5, ccop: 3.8, cflow: 30, heat: 15, hcop: 4.8, hflow: 40, comp: 3.4, input: 4.73, amps: 8.6, noise: 66, conn: 'G 1″', dim: [915, 508, 1270], hw: 517,
    fits: 'A villa or a large apartment, a salon, a boutique clinic.' },
  { tr: 5, model: 'AVI60THCS', cool: 17.5, ccop: 3.2, cflow: 50, heat: 23.4, hcop: 4.2, hflow: 65, comp: 5.4, input: 8.07, amps: 14.0, noise: 68, conn: 'G 1″', dim: [915, 508, 1524], hw: 806,
    fits: 'A family residence with a pool, a restaurant, a day spa.' },
  { tr: 8, model: 'AVI96THCS', cool: 28, ccop: 3.8, cflow: 80, heat: 35.26, hcop: 4.8, hflow: 100, comp: 8.1, input: 11.5, amps: 20.0, noise: 68, conn: 'G 1¼″', dim: [915, 508, 1524], hw: 1215,
    fits: 'A flagship salon, a gym with showers, a commercial kitchen.' },
  { tr: 10, model: 'AVI120THCS', cool: 36.92, ccop: 3.8, cflow: 100, heat: 46.25, hcop: 4.8, hflow: 130, comp: 10.6, input: 14.3, amps: 24.1, noise: 74, conn: 'G 1½″', dim: [915, 560, 1830], hw: 1593,
    fits: 'A boutique hotel, a nursing home, a hostel block.' },
  { tr: 12, model: 'AVI144THCS', cool: 42, ccop: 3.8, cflow: 120, heat: 53.2, hcop: 4.8, hflow: 150, comp: 12.32, input: 17.16, amps: 29.1, noise: 74, conn: 'G 1½″', dim: [915, 560, 1830], hw: 1833,
    fits: 'Hotels, hospitals and plants, alone or several side by side.' },
];

// ---------------------------------------------------------------- pieces
const head = (n, t) => `<div class="ch"><span>${n}</span>${t}</div>`;
const folio = (l, r) => `<div class="fo"><span>${l}</span><span>${r}</span></div>`;
const lead = rows => rows.map(([k, v]) => `<div class="ld"><span>${k}</span><i></i><span>${v}</span></div>`).join('');
function plate(d) {   // gilt line drawing; every model on the same scale so the inside spread reads as one range
  const [L, Wd, Ht] = d, s = 1 / 30, top = 4, base = top + 1830 * s, fx = 12, fw = L * s, fh = Ht * s, fy = base - fh, sx = fx + fw + 11, sw = Wd * s;
  const fan = fw * 0.30, fcx = fx + fw * 0.40, fcy = fy + Math.min(fh * 0.27, 12.5);
  const louv = [...Array(7)].map((_, i) => `<line x1="${fx + 2}" y1="${fy + fh * 0.62 + i * fh * 0.048}" x2="${fx + fw - 2}" y2="${fy + fh * 0.62 + i * fh * 0.048}" class="t"/>`).join('');
  const dh = (x1, x2, y, t) => `<line x1="${x1}" y1="${y}" x2="${x2}" y2="${y}" class="d"/><line x1="${x1}" y1="${y - 1.3}" x2="${x1}" y2="${y + 1.3}" class="d"/><line x1="${x2}" y1="${y - 1.3}" x2="${x2}" y2="${y + 1.3}" class="d"/><text x="${(x1 + x2) / 2}" y="${y - 1}" text-anchor="middle">${fmt(t)}</text>`;
  const dv = (x, y1, y2, t) => `<line x1="${x}" y1="${y1}" x2="${x}" y2="${y2}" class="d"/><line x1="${x - 1.3}" y1="${y1}" x2="${x + 1.3}" y2="${y1}" class="d"/><line x1="${x - 1.3}" y1="${y2}" x2="${x + 1.3}" y2="${y2}" class="d"/><text x="${x - 1.1}" y="${(y1 + y2) / 2}" text-anchor="middle" transform="rotate(-90 ${x - 1.1} ${(y1 + y2) / 2})">${fmt(t)}</text>`;
  return `<svg class="pl" viewBox="0 0 76 74" xmlns="http://www.w3.org/2000/svg">
    <line x1="2" y1="${base + .6}" x2="74" y2="${base + .6}" class="g"/>
    <rect x="${fx}" y="${fy}" width="${fw}" height="${fh}" class="l"/><line x1="${fx}" y1="${fy + 1.2}" x2="${fx + fw}" y2="${fy + 1.2}" class="t"/>
    <circle cx="${fcx}" cy="${fcy}" r="${fan}" class="l"/><circle cx="${fcx}" cy="${fcy}" r="${fan * .72}" class="t"/><circle cx="${fcx}" cy="${fcy}" r="${fan * .44}" class="t"/><circle cx="${fcx}" cy="${fcy}" r="${fan * .12}" class="l"/>
    <line x1="${fx}" y1="${fy + fh * .56}" x2="${fx + fw}" y2="${fy + fh * .56}" class="l"/>${louv}
    <rect x="${sx}" y="${fy}" width="${sw}" height="${fh}" class="l"/><line x1="${sx}" y1="${fy + fh * .56}" x2="${sx + sw}" y2="${fy + fh * .56}" class="l"/>
    ${[.66, .72, .8, .86].map(k => `<circle cx="${sx + sw / 2}" cy="${fy + fh * k}" r=".55" class="l"/>`).join('')}
    ${dh(fx, fx + fw, base + 5, L)}${dh(sx, sx + sw, base + 5, Wd)}${dv(fx - 3.5, fy, base, Ht)}
    <text x="${fx + fw / 2}" y="${fy - 1.6}" text-anchor="middle" class="v">FRONT</text><text x="${sx + sw / 2}" y="${fy - 1.6}" text-anchor="middle" class="v">SIDE</text>
  </svg>`;
}

// ---------------------------------------------------------------- panels
const PN = {};
PN.cover = `<div class="pn cover" style="width:${W.cover}mm">
  <div class="frame"></div>
  <div class="cm">MMXXVI</div>
  <img class="cw" src="${b64('print/brochure/assets/logo_white.svg')}">
  <div class="crule"></div>
  <div class="ct">The Prospectus</div>
  <div class="cs">Cooling, heating and hot water,<br>from one machine.</div>
  <div class="cy">Particulars of the range<br>3 to 12 TR</div>
</div>`;
PN.f1 = `<div class="pn" style="width:${W.f1}mm">
  ${head('I', 'The proposition')}
  <h1>Every property needs two things, at once.</h1>
  <p class="big">Cool rooms, and hot water at every tap.</p>
  <p>Most buildings keep two or more machines for this: one to cool, another to heat, each with its own power, space,
  pipes and upkeep. The heat a cooling system draws out of the rooms is simply let go.</p>
  <p><b>AVITOR keeps it.</b> The heat it takes out of every room becomes the building's hot water, in the same moment,
  from one outdoor unit. In winter, the same machine warms the rooms.</p>
  <table class="fig"><tr><td><b>16°</b>cool air,<br>down to</td><td><b>30°</b>warm air,<br>up to</td></tr>
    <tr><td><b>7°</b>chilled water,<br>down to</td><td><b>55°</b>hot water,<br>up to</td></tr></table>
  <div class="pull"><b>Up to 40%</b> less power‡</div>
  <p class="sm">than a separate air conditioner and water heater doing the same work.</p>
  ${folio('AVITOR', 'I')}
</div>`;
PN.f2 = `<div class="pn" style="width:${W.f2}mm">
  ${head('II', 'The machine')}
  <h1>Only water comes indoors.</h1>
  <p>AVITOR stands outside: in a yard, on a terrace or in a shaft. Insulated pipes carry chilled water to the rooms and hot
  water to the taps. The refrigerant stays sealed inside the outdoor unit. When the tank is full, it switches by itself and carries on cooling.</p>
  ${lead([['Runs', '24 × 7, cooling and hot water together'], ['Refrigerant', 'R134a, sealed outdoors'], ['Pumps', 'Twin, built in'],
    ['Coil', 'Anti-corrosive'], ['Compressor', 'Scroll'], ['Display', '7″ touch, switches mode itself'], ['Supply', '380 V · 50 Hz · 3-phase'],
    ['Protection', 'IPX4 · works from 0 to 45 °C'], ['Storage', 'One large tank or several smaller, sized by Jivo'], ['Larger buildings', 'Several units side by side']])}
  <h2>Aftercare</h2>
  ${lead([['Warranty', '3-year warranty on the outdoor unit*'], ['Parts', 'Standard and proven; any trained technician can work on it'],
    ['Safe mode', 'It protects itself; the building keeps running'], ['Alerts', 'On your phone, in the app'], ['Our team', 'Always ready']])}
  <div class="pa">Patent applied</div>
  ${folio('AVITOR', 'II')}
</div>`;
PN.f3 = `<div class="pn" style="width:${W.f3}mm">
  ${head('III', 'Where it serves')}
  <h1>Wherever cooling and hot water are needed together.</h1>
  ${[['Hotels and resorts', 'rooms and banquets cool; showers, kitchen, laundry, spa and pool hot'],
     ['Hospitals and clinics', 'wards cool around the clock; bathing and laundry water'],
     ['Restaurants and kitchens', 'the dining room cool, washing water hot'],
     ['Spas, salons and gyms', 'rooms cool; showers, jacuzzi and pool warm'],
     ['Villas and residences', 'every room, every bathroom, warm floors and the pool'],
     ['Hostels, campuses and defence', 'dormitories cool; many showers at one hour'],
     ['Food, dairy and pharma', 'process chilled water; wash-down water pre-heated']]
    .map(([t, d]) => `<div class="sv"><b>${t}</b>${d}</div>`).join('')}
  <h2>The range</h2>
  <p class="sm2">Seven models, <b>3 to 20 TR</b>. Particulars for 3 to 12 TR are inside; 16 and 20 TR, and installations of
  several units, are specified by Jivo for each building.</p>
  <h2>Indoor units</h2>
  <p class="sm2">Supplied with the machine and commissioned with it, each carrying chilled water, never refrigerant:
  concealed ducted, four-way and one-way cassette, hi-wall and floor standing.</p>
  ${folio('AVITOR', 'III')}
</div>`;
PN.back = `<div class="pn back" style="width:${W.back}mm">
  <img class="jv" src="${b64('materials/08_brand/logo_system/out/JIVO/04_SVG_RGB_screen/JIVO_logo_white.svg')}">
  <p class="co">AVITOR is designed and made by <b>Jivo Smart Climtech</b>.</p>
  <p class="ad">A701, 7th Floor, Integrated Arcade (Karma Siddhi), above Laxmi Farsan, RB Mehta Marg, Patel Chowk, Ghatkopar (E),
  Mumbai 400 077<br>+91 98201 12340 · +91 91526 13999 · jivoscs.com</p>
  <div class="dk">Distributor for North East</div>
  <div class="dist"><div class="kb"><img src="${b64('print/catalogue/assets/kunwar_logo.svg')}"></div>
    <div><b class="dn">Kunwar Info India<br>Pvt. Ltd.</b></div></div>
  ${lead([['Udham Singh', '+91 93203 07773'], ['Business Head', '+91 89767 41171'], ['Email', 'info@kunwarinfoindia.com']])}
  <p class="ad">Shop No. A-3, Nirmal CHS, Plot 37, Sector 40, Seawoods (W), Navi Mumbai 400 706 · kunwarinfoindia.com</p>
  <div class="qrb"><div class="qr">${fs.readFileSync(path.join(HERE, 'assets', 'qr_kunwar_locations.svg'), 'utf8').replace('#0c1d42', '#0a1530')}</div>
    <div><b>Every location, on a map.</b>Scan, choose a location, then call or open it in Google Maps.</div></div>
  <div class="fn">‡ Up to 40% less power: compared with a separate air conditioner and water heater doing the same work; savings
  depend on use. *Terms and conditions apply. † Water heated from 25 to 50 °C at rated
  heating capacity. Ratings from Jivo's technical specification; they may change without notice.</div>
</div>`;
const mp = (m, i) => `<div class="pn md" style="width:${[W.cover, W.back, W.f1, W.f2, W.f3][i]}mm">
  ${head('IV', `Particulars · ${['one', 'two', 'three', 'four', 'five'][i]} of five`)}
  <div class="pt"><b>${m.tr}</b><span>TR</span></div>
  <div class="mc">${m.model}</div>
  <p class="it">${m.fits}</p>
  ${plate(m.dim)}
  <div class="dm">${m.dim.map(fmt).join(' × ')} mm · L × W × H</div>
  <h3>Cooling</h3>${lead([['Capacity', `${fmt(m.cool)} kW`], ['COP', m.ccop], ['Chilled water flow', `${m.cflow} L/min`]])}
  <h3>Heating and hot water</h3>${lead([['Capacity', `${fmt(m.heat)} kW`], ['COP', m.hcop], ['Hot water flow', `${m.hflow} L/min`], ['Hot water an hour†', `about ${fmt(m.hw)} L`]])}
  <h3>Electrical and build</h3>${lead([['Rated input', `${fmt(m.input)} kW`], ['Rated current', `${fmt(m.amps)} A`], ['Water connections', m.conn], ['Noise', `under ${m.noise} dB(A)`]])}
  ${folio('Chilled water 7 °C · hot water 50 °C, up to 55 °C', 'IV')}
</div>`;
const MODELS = M.map(mp);

// reading order (reader PDF) and the two sheet sides (press). Inside widths mirror the outside panels they back.
const READ = [PN.cover, PN.f1, PN.f2, PN.f3, ...MODELS, PN.back];
const OUTSIDE = [PN.f3, PN.f2, PN.f1, PN.back, PN.cover];
const INSIDE = MODELS;   // backs of: cover, back, f1, f2, f3 (left → right when the sheet is turned)

const CSS = `
@font-face{font-family:Corm;src:url('${f('film/hotel/fonts/CormorantGaramond.ttf')}')}
@font-face{font-family:EBG;font-weight:400;src:url('${f('print/brochure/fonts/eb-garamond/eb-garamond-latin-400-normal.woff2')}')}
@font-face{font-family:EBG;font-weight:500;src:url('${f('print/brochure/fonts/eb-garamond/eb-garamond-latin-500-normal.woff2')}')}
@font-face{font-family:EBG;font-weight:600;src:url('${f('print/brochure/fonts/eb-garamond/eb-garamond-latin-600-normal.woff2')}')}
:root{--deep:#0a1530;--navy:#0e1d40;--ivory:#ece4d2;--text:#d6cfbf;--mut:#9aa5bf;--gilt:#b89b5e;--hair:#2a3a64}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:EBG,serif;color:var(--ivory);-webkit-print-color-adjust:exact;print-color-adjust:exact;font-variant-numeric:lining-nums}
.pn{height:${H}mm;background:var(--navy);position:relative;overflow:hidden;padding:13mm 8.5mm 0 8.5mm;flex:none}
.ch{font-size:6.6pt;letter-spacing:.26em;text-transform:uppercase;color:var(--gilt);border-bottom:.2mm solid var(--gilt);padding-bottom:1.8mm;margin-bottom:6mm}
.ch span{display:inline-block;min-width:6.5mm;font-family:Corm;font-size:9pt;letter-spacing:0}
h1{font-family:Corm;font-weight:400;font-size:19pt;line-height:1.06;color:#f2ebdc;margin-bottom:4mm}
h2{font-family:Corm;font-weight:400;font-size:13pt;color:#f2ebdc;margin:5mm 0 1.5mm}
h3{font-family:Corm;font-weight:400;font-size:10.5pt;color:var(--gilt);margin:2.6mm 0 .4mm}
p{font-size:8.3pt;line-height:1.5;color:var(--text);margin-bottom:2.6mm;hyphens:auto}
p b{font-weight:600;color:#f2ebdc}
p.big{font-family:Corm;font-style:italic;font-size:12.5pt;line-height:1.25;color:#f2ebdc}
p.sm{font-size:7.6pt;color:var(--mut);font-style:italic}
p.sm2{font-size:7.9pt}
p.it{font-style:italic;color:var(--mut);font-size:7.8pt;line-height:1.35;min-height:7mm;margin:1mm 0 0}
.ld{display:flex;align-items:baseline;gap:1.4mm;font-size:7.7pt;line-height:1.35;padding:.75mm 0}
.ld span:first-child{color:var(--text);flex:none;max-width:48%}
.ld i{flex:1;border-bottom:.25mm dotted #53648c;transform:translateY(-.8mm);min-width:3mm}
.ld span:last-child{color:#f2ebdc;text-align:right;max-width:64%}
.fo{position:absolute;left:8.5mm;right:8.5mm;bottom:7mm;display:flex;justify-content:space-between;align-items:baseline;font-size:5.8pt;letter-spacing:.18em;text-transform:uppercase;color:#76829f;border-top:.2mm solid var(--hair);padding-top:1.8mm}
.fo span:last-child{font-family:Corm;font-size:9pt;letter-spacing:0;color:var(--gilt)}
/* cover */
.cover{background:var(--deep);padding:0}
.frame{position:absolute;inset:6mm;border:.25mm solid var(--gilt);opacity:.8}
.frame:after{content:"";position:absolute;inset:1.3mm;border:.12mm solid var(--gilt);opacity:.6}
.cm{position:absolute;left:0;right:0;top:20mm;text-align:center;font-family:Corm;font-size:10pt;letter-spacing:.3em;color:var(--gilt)}
.cw{position:absolute;left:50%;top:84mm;width:62mm;transform:translateX(-50%)}
.crule{position:absolute;left:44mm;right:44mm;top:106mm;height:.2mm;background:var(--gilt)}
.ct{position:absolute;left:0;right:0;top:113mm;text-align:center;font-family:Corm;font-size:17pt;letter-spacing:.05em;color:#f2ebdc}
.cs{position:absolute;left:0;right:0;top:124mm;text-align:center;font-style:italic;font-size:8.6pt;line-height:1.45;color:var(--mut)}
.cy{position:absolute;left:0;right:0;bottom:19mm;text-align:center;font-size:6.2pt;line-height:1.9;letter-spacing:.3em;text-transform:uppercase;color:var(--gilt)}
/* I */
.fig{width:100%;border-collapse:collapse;margin:4mm 0 4.5mm;border-top:.2mm solid var(--gilt);border-bottom:.2mm solid var(--gilt)}
.fig td{width:50%;padding:2.6mm 0 2.4mm;font-size:7.4pt;font-style:italic;color:var(--mut);line-height:1.25;vertical-align:top}
.fig tr+tr td{border-top:.15mm solid var(--hair)}.fig td+td{padding-left:4mm;border-left:.15mm solid var(--hair)}
.fig b{display:block;font-family:Corm;font-style:normal;font-weight:400;font-size:24pt;line-height:1;color:#f2ebdc;margin-bottom:.6mm}
.pull{font-family:Corm;font-size:13pt;color:#f2ebdc;margin-bottom:.5mm}.pull b{font-weight:400;font-size:20pt;color:var(--gilt)}
/* II, III */
.pa{position:absolute;left:0;right:0;bottom:17mm;text-align:center;font-size:6pt;letter-spacing:.38em;text-transform:uppercase;color:var(--gilt)}
.sv{font-size:7.7pt;line-height:1.35;color:var(--text);padding:1.5mm 0;border-top:.15mm solid var(--hair)}
.sv b{display:block;font-family:Corm;font-weight:400;font-size:10.2pt;color:#f2ebdc}
/* back */
.back{background:var(--deep);padding-top:13mm}
.jv{width:30mm;display:block;margin-bottom:4mm}
p.co{font-size:8.4pt;margin-bottom:1.6mm}
p.ad{font-size:7pt;line-height:1.45;color:var(--mut);margin-bottom:0}
.dk{margin:5.5mm 0 3mm;padding-top:2.5mm;border-top:.2mm solid var(--gilt);font-size:6.4pt;letter-spacing:.26em;text-transform:uppercase;color:var(--gilt)}
.dist{display:flex;gap:4mm;align-items:center;margin-bottom:2mm}
.kb{width:22mm;height:16mm;flex:none;background:var(--ivory);display:flex;align-items:center;justify-content:center}
.kb img{width:18mm}
.dn{font-family:Corm;font-weight:400;font-size:13pt;line-height:1.1;color:#f2ebdc}
.qrb{display:flex;gap:4mm;align-items:center;margin-top:3.5mm;font-size:7.2pt;line-height:1.4;color:var(--text)}
.qrb b{display:block;font-family:Corm;font-weight:400;font-size:10.5pt;color:#f2ebdc}
.qr{width:23mm;height:23mm;flex:none;background:var(--ivory);padding:2mm}.qr svg{width:100%;height:100%;display:block}
.fn{position:absolute;left:8.5mm;right:8.5mm;bottom:7mm;font-size:5.6pt;line-height:1.45;color:#76829f;border-top:.2mm solid var(--hair);padding-top:1.8mm}
/* particulars */
.pt{display:flex;align-items:baseline;gap:1.6mm}
.pt b{font-family:Corm;font-weight:400;font-size:44pt;line-height:.86;color:#f2ebdc}
.pt span{font-family:Corm;font-size:14pt;color:var(--gilt)}
.mc{font-size:6.6pt;letter-spacing:.24em;color:var(--mut);margin-top:1.6mm}
.pl{display:block;width:64mm;height:auto;margin:0 auto}
.pl .l{fill:none;stroke:#c9ad72;stroke-width:.24}.pl .t{fill:none;stroke:#c9ad72;stroke-width:.11}.pl .d{stroke:#7d89a8;stroke-width:.12}.pl .g{stroke:#3a4a76;stroke-width:.15}
.pl text{font-family:EBG,serif;font-size:2.5px;fill:#ece4d2}.pl .v{font-size:1.8px;letter-spacing:.32px;fill:#b89b5e}
.dm{font-size:7pt;font-style:italic;color:var(--mut);margin:.4mm 0 0;text-align:center}
.md .fo span:first-child{letter-spacing:.06em;text-transform:none;font-style:italic;font-size:6.4pt}
`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  const doc = (body, extra = '') => `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}${extra}</style></head><body>${body}</body></html>`;
  const ready = async () => { await p.evaluate(() => document.fonts.ready); };

  // reader: one panel per page, in reading order
  await p.setContent(doc(READ.map(x => `<div style="display:flex;justify-content:center;page-break-after:always">${x}</div>`).join(''),
    `@page{size:100mm ${H}mm;margin:0}.pn{margin:0 auto}`), { waitUntil: 'networkidle' });
  await ready();
  await p.pdf({ path: path.join(OUT, 'AVITOR_Prospectus_3-12TR_reader.pdf'), width: '100mm', height: `${H}mm`, printBackground: true });

  // press: two sheet sides with bleed, crop and fold marks
  const SW = Object.values(W).reduce((a, c) => a + c, 0), MARK = 10, PW = SW + 2 * (BLEED + MARK), PH = H + 2 * (BLEED + MARK);
  const side = (panels, widths, label) => {
    let x = 0; const folds = widths.slice(0, -1).map(w => (x += w));
    const fm = folds.map(fx => `<div class="fm" style="left:${MARK + BLEED + fx}mm;top:0"></div><div class="fm" style="left:${MARK + BLEED + fx}mm;bottom:0"></div>`).join('');
    const cm = [[0, 0], [1, 0], [0, 1], [1, 1]].map(([r, t]) => `
      <div class="cr h" style="${r ? 'right' : 'left'}:0;${t ? 'bottom' : 'top'}:${MARK + BLEED}mm"></div>
      <div class="cr v" style="${t ? 'bottom' : 'top'}:0;${r ? 'right' : 'left'}:${MARK + BLEED}mm"></div>`).join('');
    return `<div class="sheet"><div class="bl" style="left:${MARK}mm;top:${MARK}mm;width:${SW + 2 * BLEED}mm;height:${H + 2 * BLEED}mm"></div>
      <div class="row" style="left:${MARK + BLEED}mm;top:${MARK + BLEED}mm">${panels.join('')}</div>${fm}${cm}
      <div class="lab">${label}</div></div>`;
  };
  const pressCSS = `@page{size:${PW}mm ${PH}mm;margin:0}
    .sheet{width:${PW}mm;height:${PH}mm;position:relative;background:#fff;page-break-after:always;overflow:hidden}
    .bl{position:absolute;background:var(--deep)}.row{position:absolute;display:flex}
    .cr{position:absolute;background:#000}.cr.h{width:${MARK - 2}mm;height:.15mm}.cr.v{height:${MARK - 2}mm;width:.15mm}
    .fm{position:absolute;width:0;height:${MARK - 2}mm;border-left:.15mm dashed #000}
    .lab{position:absolute;left:${MARK + BLEED}mm;bottom:1.5mm;font:6pt sans-serif;color:#000}
    .notes{width:${PW}mm;height:${PH}mm;padding:16mm;background:#fff;color:#0a1530;font:9.5pt/1.5 EBG,serif}.notes h2{color:#0a1530;margin:0 0 4mm}.notes li{margin:0 0 2mm 5mm}`;
  const ow = [W.f3, W.f2, W.f1, W.back, W.cover], iw = [W.cover, W.back, W.f1, W.f2, W.f3];
  const notes = `<div class="notes"><h2>AVITOR Prospectus: printer notes</h2><ul>
    <li>Finished size flat ${SW} × ${H} mm; folded ${W.cover} × ${H} mm. Roll fold, 4 folds; panels ${ow.join(' / ')} mm (outside, left to right).</li>
    <li>3 mm bleed all round; crop marks solid, fold marks dashed. Inside sheet is the reverse of the outside: the cover's back carries 3 TR.</li>
    <li>Colour: the whole sheet is printed in deep blue (#0a1530 / #0e1d40), never black. Rich, even solid; please proof the blue.</li>
    <li>Paper: uncoated or soft-touch laminated, 250–300 gsm, creased before folding. Gilt lines may be printed in a metallic gold (Pantone 871 C) if budget allows; otherwise CMYK.</li>
    <li>QR code (back panel) must stay at least 23 mm square with its ivory border; test-scan the proof before the run.</li></ul></div>`;
  await p.setContent(doc(side(OUTSIDE, ow, 'AVITOR Prospectus · OUTSIDE · roll fold, 5 panels') + side(INSIDE, iw, 'AVITOR Prospectus · INSIDE (reverse) · 3 to 12 TR') + notes, pressCSS), { waitUntil: 'networkidle' });
  await ready();
  await p.pdf({ path: path.join(OUT, 'AVITOR_Prospectus_3-12TR_PRINT.pdf'), width: `${PW}mm`, height: `${PH}mm`, printBackground: true });

  // overview: outside above inside, as the flat sheet
  await p.setViewportSize({ width: 800, height: 600 });
  await p.setContent(doc(`<div style="padding:12mm;background:#d9d3c6">
      <div style="font:500 6mm EBG;color:#0a1530">AVITOR · The Prospectus</div>
      <div style="font:italic 3.6mm EBG;color:#3a4566;margin:1mm 0 7mm">One sheet, five tall panels a side, four folds (${W.cover} × ${H} mm folded). Above: outside, read as it unfolds. Below: inside, fully open.</div>
      <div style="display:flex">${OUTSIDE.join('')}</div><div style="height:8mm"></div><div style="display:flex">${INSIDE.join('')}</div></div>`, 'body{width:max-content;background:#d9d3c6}'),
    { waitUntil: 'networkidle' });
  await ready();
  await p.screenshot({ path: path.join(OUT, 'AVITOR_Prospectus_overview.jpg'), fullPage: true, type: 'jpeg', quality: 90 });
  await b.close();
  console.log('panels', READ.length, 'flat width', SW);
})();
