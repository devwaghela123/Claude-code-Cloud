// AVITOR technical catalogue, 3 to 12 TR, with the North East distributor (Kunwar Info India) on the back.
// Same family as the Diwali sales brochure (print/brochure, brochure 18): deep navy #0c1d42, rose-gold foil, Fraunces
// headings, Figtree text, a 4-panel gatefold (doors fold in to meet in the middle, then it closes like a book).
//   node print/catalogue/make_catalogue.js
// → out/AVITOR_catalogue_3-12TR_reader.pdf   (8 pages, 105 x 210 mm, in reading order: for WhatsApp / email)
//   out/AVITOR_catalogue_3-12TR_PRINT.pdf    (outside + inside sheets, 3 mm bleed, crop + fold marks, finishing notes)
//   out/AVITOR_catalogue_overview.jpg        (the board: closed, doors, inside)
// Specs: Jivo's JIVO_TECHINICAL_SPECIFICATION.xlsx (2 Dec 2026), mirrored in docs/reference/AVITOR_TECH_SPEC_3-12TR.md.
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const HERE = __dirname, OUT = path.join(HERE, 'out'), BRO = path.join(HERE, '..', 'brochure');
fs.mkdirSync(OUT, { recursive: true });
const svg = f => fs.readFileSync(path.join(HERE, 'assets', f), 'utf8');
const b64 = f => 'data:image/svg+xml;base64,' + Buffer.from(fs.readFileSync(f)).toString('base64');
const font = f => 'file://' + path.join(BRO, 'fonts', f);

// ---------------------------------------------------------------- data (sheet, 2 Dec 2026)
const M = [
  { tr: 3, model: 'AVI36THCS', cool: 10.5, ccop: 3.8, cflow: 30, heat: 15, hcop: 4.8, hflow: 40, comp: 3.4, input: 4.73, amps: 8.6, noise: 66, conn: 'G 1"', dim: [915, 508, 1270], hw: 517 },
  { tr: 5, model: 'AVI60THCS', cool: 17.5, ccop: 3.2, cflow: 50, heat: 23.4, hcop: 4.2, hflow: 65, comp: 5.4, input: 8.07, amps: 14.0, noise: 68, conn: 'G 1"', dim: [915, 508, 1524], hw: 806 },
  { tr: 8, model: 'AVI96THCS', cool: 28, ccop: 3.8, cflow: 80, heat: 35.26, hcop: 4.8, hflow: 100, comp: 8.1, input: 11.5, amps: 20.0, noise: 68, conn: 'G 1¼"', dim: [915, 508, 1524], hw: 1215 },
  { tr: 10, model: 'AVI120THCS', cool: 36.92, ccop: 3.8, cflow: 100, heat: 46.25, hcop: 4.8, hflow: 130, comp: 10.6, input: 14.3, amps: 24.1, noise: 74, conn: 'G 1½"', dim: [915, 560, 1830], hw: 1593 },
  { tr: 12, model: 'AVI144THCS', cool: 42, ccop: 3.8, cflow: 120, heat: 53.2, hcop: 4.8, hflow: 150, comp: 12.32, input: 17.16, amps: 29.1, noise: 74, conn: 'G 1½"', dim: [915, 560, 1830], hw: 1833 },
];
const fmt = n => n.toLocaleString('en-IN', { maximumFractionDigits: 2 });

// ---------------------------------------------------------------- pieces (DESIGN.md: print-native, Swiss grid, no slop)
const STRIP = 'linear-gradient(180deg,#a8715d,#e9bfa8 18%,#b98068 36%,#f3d2bf 55%,#b07a63 74%,#e2b39b 90%,#a06a56)';
const img = (f, cls) => `<img class="${cls}" src="${b64(path.join(HERE, 'assets', f))}">`;
const head = (n) => `<div class="rh">${img('avitor_dark.svg', 'rhl')}<span>Technical catalogue · 3 to 12 TR</span></div>
  <div class="folio">${String(n).padStart(2, '0')} / 08</div>`;
// engineering drawing at 1:40 (front, side, top), hairline strokes, real dimension lines, a title block
function drawing(d) {
  const [L, W, H] = d, s = 1 / 30;                       // 1 mm on paper = 30 mm on the machine
  const top = 4, base = top + 1830 * s, fx = 12, fw = L * s, fh = H * s, fy = base - fh;
  const sx = fx + fw + 12, sw = W * s;
  const fan = fw * 0.30, fcx = fx + fw * 0.40, fcy = fy + Math.min(fh * 0.27, 12.5);
  const louv = [...Array(7)].map((_, i) => { const y = fy + fh * 0.62 + i * (fh * 0.34 / 7); return `<line x1="${fx + 2}" y1="${y}" x2="${fx + fw - 2}" y2="${y}" class="th"/>`; }).join('');
  const dimH = (x1, x2, y, t) => `<line x1="${x1}" y1="${y}" x2="${x2}" y2="${y}" class="dm"/><line x1="${x1}" y1="${y - 1.6}" x2="${x1}" y2="${y + 1.6}" class="dm"/><line x1="${x2}" y1="${y - 1.6}" x2="${x2}" y2="${y + 1.6}" class="dm"/>
    <path d="M${x1} ${y}l1.6 -.55v1.1z M${x2} ${y}l-1.6 -.55v1.1z" class="ar"/><text x="${(x1 + x2) / 2}" y="${y - 1}" class="dt" text-anchor="middle">${fmt(t)}</text>`;
  const dimV = (x, y1, y2, t) => `<line x1="${x}" y1="${y1}" x2="${x}" y2="${y2}" class="dm"/><line x1="${x - 1.6}" y1="${y1}" x2="${x + 1.6}" y2="${y1}" class="dm"/><line x1="${x - 1.6}" y1="${y2}" x2="${x + 1.6}" y2="${y2}" class="dm"/>
    <path d="M${x} ${y1}l-.55 1.6h1.1z M${x} ${y2}l-.55 -1.6h1.1z" class="ar"/><text x="${x - 1}" y="${(y1 + y2) / 2}" class="dt" text-anchor="middle" transform="rotate(-90 ${x - 1} ${(y1 + y2) / 2})">${fmt(t)}</text>`;
  return `<svg class="draw" viewBox="0 0 87 76" xmlns="http://www.w3.org/2000/svg">
    <rect x="${fx}" y="${fy}" width="${fw}" height="${fh}" class="ln"/>
    <line x1="${fx}" y1="${fy + 1.2}" x2="${fx + fw}" y2="${fy + 1.2}" class="th"/>
    <circle cx="${fcx}" cy="${fcy}" r="${fan}" class="ln"/><circle cx="${fcx}" cy="${fcy}" r="${fan * 0.72}" class="th"/>
    <circle cx="${fcx}" cy="${fcy}" r="${fan * 0.44}" class="th"/><circle cx="${fcx}" cy="${fcy}" r="${fan * 0.12}" class="ln"/>
    <line x1="${fx}" y1="${fy + fh * 0.56}" x2="${fx + fw}" y2="${fy + fh * 0.56}" class="ln"/>${louv}
    <rect x="${fx + fw * 0.78}" y="${fy + 3}" width="${fw * 0.12}" height="${fw * 0.12}" class="th"/>
    <rect x="${fx + 1.2}" y="${base}" width="2.2" height=".9" class="ln"/><rect x="${fx + fw - 3.4}" y="${base}" width="2.2" height=".9" class="ln"/>
    <rect x="${sx}" y="${fy}" width="${sw}" height="${fh}" class="ln"/>
    <line x1="${sx}" y1="${fy + 1.2}" x2="${sx + sw}" y2="${fy + 1.2}" class="th"/><line x1="${sx}" y1="${fy + fh * 0.56}" x2="${sx + sw}" y2="${fy + fh * 0.56}" class="ln"/>
    ${[0.66, 0.72, 0.80, 0.86].map(k => `<circle cx="${sx + sw * 0.5}" cy="${fy + fh * k}" r=".55" class="ln"/>`).join('')}
    <rect x="${sx + 0.8}" y="${base}" width="2" height=".9" class="ln"/><rect x="${sx + sw - 2.8}" y="${base}" width="2" height=".9" class="ln"/>
    ${dimH(fx, fx + fw, base + 4.5, L)}${dimH(sx, sx + sw, base + 4.5, W)}${dimV(fx - 4, fy, base, H)}
    <text x="${fx + fw / 2}" y="${fy - 1.6}" class="vt" text-anchor="middle">Front</text>
    <text x="${sx + sw / 2}" y="${fy - 1.6}" class="vt" text-anchor="middle">Side</text>
    <text x="86" y="${base + 9.5}" class="tb" text-anchor="end">mm · scale 1:30</text>
  </svg>`;
}
const R = (k, v) => `<tr><td></td><td>${k}</td><td>${v}</td></tr>`;
const G = (g, k, v) => `<tr class="g"><td>${g}</td><td>${k}</td><td>${v}</td></tr>`;
function modelPanel(m, n) {
  return `<div class="pnl paper">${head(n)}
    <div class="mt"><div class="tn">${m.tr}<span>TR</span></div><div class="md">${m.model}<br><em>Cooling, heating and hot water, in one outdoor unit.</em></div></div>
    <div class="rule"></div>
    ${drawing(m.dim)}
    <div class="kf">
      <div><span class="lb"><i class="c"></i>Cooling</span><b>${fmt(m.cool)}</b><u>kW</u></div>
      <div><span class="lb"><i class="h"></i>Heating</span><b>${fmt(m.heat)}</b><u>kW</u></div>
      <div><span class="lb">Hot water*</span><b>${fmt(m.hw)}</b><u>L/h</u></div>
      <div><span class="lb">Input</span><b>${fmt(m.input)}</b><u>kW</u></div>
    </div>
    <table class="sp">
      ${G('Cooling', 'Capacity · COP', `${fmt(m.cool)} kW · ${m.ccop}`)}${R('Chilled water · flow', `7 °C · ${m.cflow} LPM`)}
      ${G('Heating', 'Capacity · COP', `${fmt(m.heat)} kW · ${m.hcop}`)}${R('Hot water · flow', `50 °C rated (max 55) · ${m.hflow} LPM`)}
      ${G('Electrical', 'Power supply', '380 V · 50 Hz · 3-ph')}${R('Rated input · current', `${fmt(m.input)} kW · ${fmt(m.amps)} A`)}${R('Compressor input', `${fmt(m.comp)} kW`)}
      ${G('General', 'Compressor · refrigerant', 'Scroll × 1 · R134a')}${R('Connections · pressure drop', `${m.conn} · 70 kPa`)}
      ${R('Noise', `< ${m.noise} dB(A)`)}${R('Ingress · ambient', 'IPX4 · 0 to 45 °C')}${R('Dimensions L × W × H', `${m.dim.map(fmt).join(' × ')} mm`)}
    </table>
    <div class="fn">*Water heated from 25 to 50 °C at rated heating capacity. Ratings from Jivo's technical specification; subject to change.</div>
  </div>`;
}
const glance = `<div class="pnl paper">${head(2)}
  <h2>One machine for cooling, heating and hot water.</h2>
  <p class="ld">AVITOR chills water for every room and turns the heat it takes out into hot water, at the same time, from one outdoor unit. Only water runs inside the building.</p>
  <div class="rule"></div>
  <table class="cm">
    <tr><th>Model</th><th>Cooling<br><u>kW</u></th><th>Heating<br><u>kW</u></th><th>Hot water*<br><u>L/h</u></th><th>Input<br><u>kW</u></th></tr>
    ${M.map(m => `<tr><td><b>${m.tr} TR</b><br><em>${m.model}</em></td><td>${fmt(m.cool)}</td><td>${fmt(m.heat)}</td><td>${fmt(m.hw)}</td><td>${fmt(m.input)}</td></tr>`).join('')}
  </table>
  <h3>Common to every model</h3>
  <table class="ev">
    <tr><td>Compressor</td><td>Scroll; refrigerant R134a, sealed in the outdoor unit</td></tr>
    <tr><td>Heat exchangers</td><td>Plate type (chilled water), shell and coil (hot water)</td></tr>
    <tr><td>Controls</td><td>7″ touch display, microcontroller, fully automatic safety; safe mode and alerts on your phone</td></tr>
    <tr><td>Protection</td><td>High and low pressure, over-current, over-temperature, flow, phase, anti-freeze, low coolant, exhaust overheat</td></tr>
    <tr><td>Operating range</td><td>0 to 45 °C ambient · IPX4 · 380 V, 3-phase</td></tr>
    <tr><td>Larger sites</td><td>Several units run side by side</td></tr>
  </table>
  <div class="fn">*Water heated from 25 to 50 °C at rated heating capacity. 1 TR = 12,000 BTU/h.</div>
</div>`;
const cover = `<div class="pnl cover">
  <div class="strip"></div>
  ${img('avitor_white_bars.svg', 'wm')}
  <div class="ct">Technical catalogue</div>
  <div class="cs">3, 5, 8, 10 and 12 TR</div>
  <div class="pa">Patent applied</div>
</div>`;
const back = `<div class="pnl paper back">${head(8)}
  ${img('jivo_colour.svg', 'jivo')}
  <div class="mk">Designed and made by Jivo Smart Climtech</div>
  <div class="ad">A701, 7th Floor, Integrated Arcade (Karma Siddhi), Above Laxmi Farsan, Near Natural Ice Creams, RB Mehta Marg,
    Patel Chowk, Ghatkopar (E), Mumbai 400 077<br>+91 98201 12340 · +91 91526 13999 · jivoscs.com</div>
  <div class="wr">3-year warranty on the outdoor unit*</div>
  <div class="rule"></div>
  <div class="dh">Authorised distributor, North East</div>
  <div class="kr">${img('kunwar_logo.svg', 'kii')}<div><div class="dn">Kunwar Info India Pvt. Ltd.</div><div class="dg">Air conditioning: sales, service and projects</div></div></div>
  <table class="ct2">
    <tr><td>Udham Singh</td><td>+91 93203 07773</td></tr>
    <tr><td>Business Head</td><td>+91 89767 41171</td></tr>
    <tr><td>Email · web</td><td>info@kunwarinfoindia.com · kunwarinfoindia.com</td></tr>
    <tr><td>Head office</td><td>Shop No. A-3, Nirmal CHS, Plot No. 37, Sector 40, Near Garden, Seawoods (W), Navi Mumbai 400 706</td></tr>
  </table>
  <div class="qrr"><div class="qr">${svg('qr_kunwar_locations.svg')}</div>
    <div class="qt"><b>Every Kunwar location, on a map.</b><br>Scan, tap a pin, then call or get directions in Google Maps.<br>kunwar-avitor.vercel.app</div></div>
  <div class="fn">*Terms and conditions apply.</div>
</div>`;

const CSS = `
@font-face{font-family:Archivo;src:url('${font('archivo/Archivo-VF.ttf')}');font-weight:100 900;font-stretch:62% 125%}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#d9d4ca;font-family:Archivo,sans-serif;font-variant-numeric:tabular-nums;color:#0c1d42;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pnl{width:105mm;height:210mm;position:relative;overflow:hidden;padding:20mm 9mm 0}
.paper{background:#f6f4ef}
.rh{position:absolute;left:9mm;right:9mm;top:8mm;display:flex;justify-content:space-between;align-items:center;font-size:6.5pt;color:#4a5672;padding-bottom:2mm;border-bottom:.2mm solid #c9cdd6}
.rhl{height:2.6mm}
.folio{position:absolute;right:9mm;bottom:7mm;font-size:6.5pt;color:#4a5672}
.fn{position:absolute;left:9mm;right:25mm;bottom:7mm;font-size:6.5pt;line-height:1.35;color:#4a5672}
.rule{height:.6mm;background:#0c1d42;margin:3mm 0}
h2{font-size:11pt;font-stretch:115%;font-weight:600;line-height:1.2;margin-top:2mm}
h3{font-size:8pt;font-weight:600;margin:6mm 0 1mm}
.ld{font-size:8pt;line-height:1.45;color:#4a5672;margin-top:2.5mm}
/* model */
.mt{display:flex;align-items:flex-end;gap:5mm}
.tn{font-size:40pt;font-stretch:115%;font-weight:600;line-height:.82;letter-spacing:-.02em;color:#0c1d42}
.tn span{font-size:11pt;font-weight:500;margin-left:1.2mm;color:#e1251b;letter-spacing:0}
.md{font-size:8pt;font-weight:600;line-height:1.35;padding-bottom:.6mm}.md em{font-style:normal;font-weight:400;color:#4a5672;font-size:6.5pt}
.draw{display:block;width:87mm;height:76mm}
.draw .ln{fill:none;stroke:#0c1d42;stroke-width:.22}
.draw .th{fill:none;stroke:#0c1d42;stroke-width:.1}
.draw .dm{stroke:#4a5672;stroke-width:.1}.draw .ar{fill:#4a5672}
.draw text{font-family:Archivo,sans-serif}
.draw .dt{font-weight:500;font-size:2.3px;fill:#0c1d42}
.draw .vt{font-weight:500;font-size:2.1px;fill:#4a5672}
.draw .tb{font-weight:400;font-size:2px;fill:#4a5672}
.kf{display:grid;grid-template-columns:repeat(4,1fr);border-top:.2mm solid #c9cdd6;border-bottom:.2mm solid #c9cdd6;margin:2mm 0 2.5mm}
.kf div{padding:2mm 0 2mm 2.2mm;border-left:.2mm solid #c9cdd6}.kf div:first-child{border-left:0;padding-left:0}
.lb{display:block;font-size:6.5pt;color:#4a5672;margin-bottom:.8mm}
.lb i{display:inline-block;width:1.6mm;height:1.6mm;margin-right:1mm;vertical-align:-.1mm}.lb i.c{background:#1e5aa8}.lb i.h{background:#e1251b}
.kf b{font-size:11pt;font-weight:600}.kf u{text-decoration:none;font-size:6.5pt;color:#4a5672;margin-left:.6mm}
.sp{width:100%;border-collapse:collapse;font-size:6.5pt}
.sp td{padding:.85mm 0;vertical-align:top}
.sp td:first-child{width:15mm;font-weight:600}
.sp td:nth-child(2){color:#4a5672}
.sp td:last-child{text-align:right}
.sp tr.g td{border-top:.2mm solid #c9cdd6;padding-top:1.4mm}
/* glance */
.cm{width:100%;border-collapse:collapse;font-size:8pt}
.cm th{font-size:6.5pt;font-weight:500;color:#4a5672;text-align:right;padding:0 0 1.5mm;border-bottom:.2mm solid #c9cdd6;line-height:1.25}
.cm th u,.cm td u{text-decoration:none}
.cm th:first-child,.cm td:first-child{text-align:left}
.cm td{text-align:right;padding:1.6mm 0;border-bottom:.2mm solid #c9cdd6}
.cm td b{font-weight:600}.cm em{font-style:normal;font-size:6.5pt;color:#4a5672}
.ev{width:100%;border-collapse:collapse;font-size:6.5pt;line-height:1.4}
.ev td{padding:1.1mm 0;border-top:.2mm solid #c9cdd6;vertical-align:top}.ev td:first-child{width:22mm;font-weight:600}.ev td:last-child{color:#4a5672}
/* cover */
.cover{background:#0c1d42;color:#f6f4ef;padding:0}
.cover .strip{position:absolute;right:7mm;top:0;bottom:0;width:2.2mm;background:${STRIP}}
.wm{position:absolute;left:9mm;top:86mm;width:64mm}
.ct{position:absolute;left:9mm;top:110mm;font-size:11pt;font-stretch:115%;font-weight:600}
.cs{position:absolute;left:9mm;top:116mm;font-size:8pt;color:#aab6cf}
.pa{position:absolute;left:9mm;bottom:9mm;font-size:6.5pt;color:#aab6cf}
/* back */
.jivo{width:27mm;display:block;margin-top:1mm}
.mk{font-size:8pt;font-weight:600;margin-top:3mm}
.ad{font-size:6.5pt;line-height:1.45;color:#4a5672;margin-top:1.2mm}
.wr{font-size:6.5pt;font-weight:600;margin-top:2mm}
.dh{font-size:8pt;font-weight:600}
.kr{display:flex;gap:3.5mm;align-items:center;margin:3mm 0 2.5mm}.kii{width:21mm}
.dn{font-size:11pt;font-stretch:115%;font-weight:600;line-height:1.15}.dg{font-size:6.5pt;color:#4a5672;margin-top:.8mm}
.ct2{width:100%;border-collapse:collapse;font-size:6.5pt;line-height:1.4}
.ct2 td{padding:1mm 0;border-top:.2mm solid #c9cdd6;vertical-align:top}.ct2 td:first-child{width:22mm;font-weight:600}
.qrr{display:flex;gap:3.5mm;align-items:flex-start;margin-top:3.5mm;padding-top:3mm;border-top:.6mm solid #0c1d42}
.qr{width:27mm;height:27mm;flex:none}.qr svg{width:100%;height:100%}
.qt{font-size:6.5pt;line-height:1.45;color:#4a5672}.qt b{color:#0c1d42;font-size:8pt;font-weight:600}
.page{page-break-after:always}
`;
const PANELS = { cover, glance, back, m3: modelPanel(M[0], 3), m5: modelPanel(M[1], 4), m8: modelPanel(M[2], 5), m10: modelPanel(M[3], 6), m12: modelPanel(M[4], 7) };
const html = (body, page) => `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}@page{size:${page};margin:0}</style></head><body>${body}</body></html>`;

// gatefold: outside sheet (as printed, left→right) = [O1 right door's face: 3 TR][O2 back][O3 cover][O4 left door's face: the range]
//           inside sheet = [5 TR][8 TR][10 TR][12 TR]; doors 104 mm, centre panels 105 mm (doors fold in without buckling)
const W = [104, 105, 105, 104], SW = 418, BL = 3;
function sheet(ids, label) {
  let x = 0;
  const cells = ids.map((id, i) => { const c = `<div style="position:absolute;left:${BL + x}mm;top:${BL}mm;width:${W[i]}mm;height:210mm;overflow:hidden">
      <div style="width:105mm;margin-left:${i === 0 ? -1 : 0}mm">${PANELS[id]}</div></div>`; x += W[i]; return c; }).join('');
  let folds = '', fx = 0;
  for (let i = 0; i < 3; i++) { fx += W[i]; folds += `<div style="position:absolute;left:${BL + fx}mm;top:0;width:0;height:${BL - 0.5}mm;border-left:.15mm dashed #000"></div><div style="position:absolute;left:${BL + fx}mm;bottom:0;width:0;height:${BL - 0.5}mm;border-left:.15mm dashed #000"></div>`; }
  const crops = [[BL, 0, 0, BL - 0.5], [BL + SW, 0, 0, BL - 0.5], [BL, 210 + BL + 0.5, 0, BL - 0.5], [BL + SW, 210 + BL + 0.5, 0, BL - 0.5]]
    .map(([l, t]) => `<div style="position:absolute;left:${l}mm;top:${t}mm;height:${BL - 0.5}mm;border-left:.15mm solid #000"></div>`).join('');
  return `<div class="page" style="position:relative;width:${SW + 2 * BL}mm;height:${210 + 2 * BL}mm;background:#f6f4ef;overflow:hidden">${cells}${folds}${crops}
    <div style="position:absolute;left:${BL + 2}mm;top:.4mm;font:500 5pt Archivo;color:#0c1d42">${label}</div></div>`;
}

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  // 1 reader PDF, reading order
  const order = ['cover', 'glance', 'm3', 'm5', 'm8', 'm10', 'm12', 'back'];
  await p.setContent(html(order.map(id => `<div class="page">${PANELS[id]}</div>`).join(''), '105mm 210mm'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: path.join(OUT, 'AVITOR_catalogue_3-12TR_reader.pdf'), width: '105mm', height: '210mm', printBackground: true });
  // 2 press PDF: outside, inside, notes
  const notes = `<div class="page" style="width:424mm;height:216mm;background:#fff;color:#111;padding:14mm;font:9pt/1.5 Archivo">
    <h1 style="font:600 18pt Archivo;margin-bottom:4mm">AVITOR technical catalogue, 3 to 12 TR · printer's sheet</h1>
    <p><b>Format:</b> gatefold, 4 panels, closed 105 × 210 mm, open 418 × 210 mm (doors 104 mm, centre panels 105 mm). 3 mm bleed on every side.
    3 creases (dashed marks), no die.</p>
    <p><b>Fold:</b> fold the two outer panels (doors) in to meet in the middle, then fold in half along the centre crease so it closes like a book.
    Closed: page 1 = cover (outside, 3rd panel), back = Jivo + distributor (outside, 2nd panel). Open the book: the doors show "The range" and 3 TR.
    Open the doors: 5, 8, 10 and 12 TR.</p>
    <p><b>Stock and finish:</b> 300 gsm uncoated (natural white) so the paper is the page colour; navy cover as a flood with rose gold hot-foil on the cover strip. No lamination inside (keeps the hairlines crisp).
    The QR code sits on the ivory card on the back (navy on ivory, 20 mm, error correction M): it opens kunwar-avitor.vercel.app.</p>
    <p><b>Colour:</b> navy #0c1d42 (rich black-free), ivory #f6f1e7. Logos: AVITOR and JIVO from the brand pack; Kunwar Info India traced to vector from kunwarinfoindia.com.</p>
    <p><b>Check before press:</b> scan the QR from the proof; confirm the distributor's region wording ("North East") and both phone numbers with Kunwar.</p></div>`;
  await p.setContent(html(sheet(['m3', 'back', 'cover', 'glance'], 'OUTSIDE · AVITOR catalogue 3–12 TR · 418 × 210 + 3 mm bleed') + sheet(['m5', 'm8', 'm10', 'm12'], 'INSIDE') + notes, '424mm 216mm'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: path.join(OUT, 'AVITOR_catalogue_3-12TR_PRINT.pdf'), width: '424mm', height: '216mm', printBackground: true });
  // 3 overview board (screen)
  const pv = (ids, cap) => `<div style="margin:0 0 14mm"><div style="font:600 3.4mm Archivo;color:#333;margin-bottom:4mm">${cap}</div>
     <div style="display:flex;gap:1.2mm">${ids.map(id => `<div style="box-shadow:0 3mm 8mm rgba(0,0,0,.25)">${PANELS[id]}</div>`).join('')}</div></div>`;
  await p.setViewportSize({ width: 2100, height: 1400 });
  await p.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${CSS} body{padding:14mm;background:#e9e4da}</style></head><body>
    <div style="font:600 5mm Archivo;font-stretch:115%;color:#111;margin-bottom:2mm">AVITOR TECHNICAL CATALOGUE · 3 TO 12 TR</div>
    <div style="font:400 3.4mm Archivo;color:#555;margin-bottom:10mm">Gatefold, same family as the Diwali sales brochure · North East distributor: Kunwar Info India</div>
    <div style="display:flex;gap:16mm">${pv(['cover', 'back'], '① CLOSED: COVER AND BACK')}${pv(['glance', 'm3'], '② OPEN THE BOOK: THE DOORS')}</div>
    ${pv(['m5', 'm8', 'm10', 'm12'], '③ OPEN THE DOORS: THE INSIDE')}</body></html>`, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(OUT, 'AVITOR_catalogue_overview.jpg'), fullPage: true, quality: 90, type: 'jpeg' });
  await b.close();
  console.log('written', fs.readdirSync(OUT));
})();
