// AVITOR catalogue, 3 to 12 TR: a 16-page landscape booklet (Dev, 4 Dec; more information added inside the 16 pages). It replaces the folded pamphlet, which read
// as the Diwali card reprinted ("gourmet served on paper plates"). Same words; a better plate:
//   A4 landscape (297 × 210 mm), saddle-stitched, soft-touch cover. Big photographs, one full page each, facing their
//   model; one page per model with no drawings; a range-at-a-glance table; Jivo and www.jivoscs.com (with its QR) on the back.
//   No Kunwar (Dev, 4 Dec). Worked-out figures are rounded down to the nearest 10 (510 L/h, not 517).
// Rules: darkest navy; three type sizes per page (big, medium, small); left-aligned; Inter / Inter Display only;
// blue = cooling, red = hot water; hot water up to 50 °C; figures from Jivo's sheet and
// docs/reference/AVITOR_TECH_SPEC_3-12TR.md; cool air down to 16 °C.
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
  { tr: 3, model: 'AVI36THCS', cool: 10.5, ccop: 3.8, cflow: 30, heat: 15, hcop: 4.8, hflow: 40, input: 4.73, amps: 8.57, noise: 66, conn: 'G 1″', dim: [915, 508, 1270], hw: 510, sh: 8,
    fits: 'A villa, a large apartment, a clinic.', face: 'cool', pic: 'cooling, in a bedroom and a living hall.' },
  { tr: 5, model: 'AVI60THCS', cool: 17.5, ccop: 3.2, cflow: 50, heat: 23.4, hcop: 4.2, hflow: 65, input: 8.07, amps: 14, noise: 68, conn: 'G 1″', dim: [915, 508, 1524], hw: 800, sh: 13,
    fits: 'A family residence, a salon, a small office.', face: 'heat', pic: 'heating and hot water, at an indoor pool and in a bathroom.' },
  { tr: 8, model: 'AVI96THCS', cool: 28, ccop: 3.8, cflow: 80, heat: 35.26, hcop: 4.8, hflow: 100, input: 11.5, amps: 20, noise: 68, conn: 'G 1¼″', dim: [915, 508, 1524], hw: 1210, sh: 20,
    fits: 'An office floor, a gym, a commercial kitchen.', face: 'whole', pic: 'the whole house, from one outdoor unit.' },
  { tr: 10, model: 'AVI120THCS', cool: 36.92, ccop: 3.8, cflow: 100, heat: 46.25, hcop: 4.8, hflow: 130, input: 14.3, amps: 24.1, noise: 74, conn: 'G 1½″', dim: [915, 560, 1830], hw: 1590, sh: 26,
    fits: 'A restaurant, a boutique hotel, a nursing home.', face: 'units', pic: 'the indoor units AVITOR works with.' },
  { tr: 12, model: 'AVI144THCS', cool: 42, ccop: 3.8, cflow: 120, heat: 53.2, hcop: 4.8, hflow: 150, input: 17.16, amps: 29.1, noise: 74, conn: 'G 1½″', dim: [915, 560, 1830], hw: 1830, sh: 30,
    fits: 'Hotels and hospitals; several side by side for more.', face: null, pic: 'AVITOR. Every model shares the same design.' },
];

function build(print, b0 = 0) {
  // the new real-photo set (as on the poster fold, Dev 4–5 Dec) and the AVITOR render without the electrical box
  const nimg = k => uri(A(`chatgpt_v2/jpg/${k}.jpg`));
  const hero = uri(A('avitor_hero_tan_hi.png'));
  const TCN = 'Terms and conditions apply. Picture for illustration only; the actual machine may look different.';
  const FT = 14, FH = PH - 2 * FT, FW = FH * 2 / 3, FG = 6;
  const fig = (k, tag, t, u, x) => `<figure style="left:${x}mm;top:${FT}mm;width:${FW}mm;height:${FH}mm"><img src="${nimg(k)}" alt=""><figcaption>${tag}<b>${t}</b>${u}</figcaption></figure>`;
  const TC = '<span class="tg c">Cooling</span>', TH = '<span class="tg h">Heating and hot water</span>';
  const x0 = (PW - 2 * FW - FG) / 2;
  const FACE = {
    cool: fig('1_cooling_bedroom_v1', TC, 'Bedroom', 'Cool, quiet air', x0) + fig('2_cooling_living_hall', TC, 'Living hall', 'Even cooling under high ceilings', x0 + FW + FG),
    heat: fig('3_heating_pool_v1', TH, 'Indoor pool', 'Warm water, warm floor', x0) + fig('4_heating_bathroom', TH, 'Bathroom', 'Hot water, warm air', x0 + FW + FG),
    whole: `<div class="whole" style="left:${x0}mm;width:${FW + 4}mm"><div class="k">The whole house</div><h3>One outdoor unit. Cool rooms, warm floors, hot water.</h3>
        <ul><li class="c"><b>Cool air</b>Chilled water to every indoor unit, down to 16 °C in the room.</li>
        <li class="h"><b>Hot water</b>Up to 50 °C at every tap and shower, while it cools.</li>
        <li class="h"><b>Warm floors, a warm pool</b>The same hot water heats floors and pools in winter.</li>
        <li><b>For safety, no gas inside the premises. Only water comes indoors.</b>The outdoor unit stands in a yard, on a terrace or in a shaft.</li></ul></div>`
      + fig('5_all_in_one_cutaway', '', 'One outdoor unit', 'The whole house, at once', x0 + FW + FG),
    units: `<div class="units"><div class="uh"><div><div class="k">Works with your indoor units</div>
        <h3>Eight kinds of indoor unit. One AVITOR outside.</h3></div>
        <p>Pick the unit that suits each room; mix them in one home.</p></div>
        <div class="ug">${[['One-way cassette', 'Ceiling'], ['Two-way cassette', 'Ceiling'], ['Four-way cassette', 'Ceiling'], ['Ductable', 'Hidden in the ceiling'],
          ['Tower', 'Floor-standing'], ['High-wall', 'Wall'], ['Floor console', 'Floor, under a window'], ['Under-ceiling', 'Below the ceiling']]
          .map(([nm, mt], i) => `<div class="ut"><img src="${uri(A(`chatgpt_v2/jpg/units/u${i + 1}.jpg`))}" alt=""><div class="un"><i>0${i + 1}</i><b>${nm}</b><span>${mt}</span></div></div>`).join('')}</div></div>`,
  };
  const folio = (no, side) => `<div class="fo ${side}"><span>AVITOR · 3 to 12 TR</span><span>${no}</span></div>`;
  const P = [];

  // 1 · cover
  P.push(`<section class="pg cover"><div class="in">
    <img class="logo" src="${uri(A('avitor_white.svg'))}" alt="AVITOR">
    <h1>Cool air.<br>Hot water.<br>Less power.</h1>
    <p class="lede">Cooling and hot water from one outdoor unit.</p>
    <img class="hero" src="${hero}" alt=""><div class="tc tch">${TCN}</div>
    <div class="cf"><b>3 to 12 TR</b><span>Cool air down to 16 °C<br>Chilled water at 7 °C<br>Hot water up to 50 °C · Hot air up to 30 °C</span></div>
  </div></section>`);

  // 2–3 · how it works
  P.push(`<section class="pg"><div class="in">
    <div class="k">How it works</div>
    <h2 class="xl">One machine. It chills your rooms and makes your hot water.</h2>
    <p class="body w150">AVITOR stands outside, in a yard, on a terrace or in a shaft. It sends chilled water to the indoor units to
    cool your rooms, and hot water to your taps and showers, both at the same time. Only water comes indoors; the
    refrigerant stays sealed in the outdoor unit.</p>
    <div class="where">
      <div><div class="k">Where it fits</div><p>Homes and villas, offices, restaurants and kitchens, hotels, hospitals and clinics,
      gyms, hostels and campuses: wherever a building needs cooling and hot water.</p></div>
      <div><div class="k">Where it stands</div><p>In a yard, on a terrace or in a service shaft: open air, no plant room. Units can stand
      side by side as the building grows.</p></div>
      <div><div class="k">What comes indoors</div><p>For safety, no gas inside the premises. Only water comes indoors: four pipes in one bundle,
      two for chilled water and two for hot water, to cassettes, ductable, tower, high-wall, console or under-ceiling units.</p></div></div>
    ${folio(2, 'l')}</div></section>`);
  P.push(`<section class="pg"><div class="in">
    <div class="big3">
      <div><b class="c">16<i>°C</i></b><span>Cool air, down to</span><p>From the indoor unit in every room.</p></div>
      <div><b class="c">7<i>°C</i></b><span>Chilled water</span><p>Sent to the indoor units.</p></div>
      <div><b class="h">50<i>°C</i></b><span>Hot water, up to</span><p>To your taps and showers, while it cools.</p></div>
      <div><b class="h">30<i>°C</i></b><span>Hot air, up to</span><p>Warm air from the indoor units in winter.</p></div>
    </div>
    <div class="sav"><b>40<i>%</i></b><div><span>Less power, up to†</span><p>One machine doing the work of two: cooling and hot water.</p></div></div>
    <table class="cmp">
      <tr class="hd"><td></td><td>A standard system†</td><td>AVITOR</td></tr>
      <tr><td>Machines</td><td>Air conditioning, plus a separate water heater</td><td>One outdoor unit</td></tr>
      <tr><td>Hot water</td><td>From a separate water heater</td><td>From the same outdoor unit, while it cools</td></tr>
      <tr><td>What runs indoors</td><td>Split and VRF systems pipe refrigerant to every room</td><td>For safety, no gas inside the premises: only water comes indoors</td></tr>
      <tr><td>Efficiency</td><td></td><td>Rated COP 3.8 cooling, 4.8 heating on most models (5 TR: 3.2 / 4.2)</td></tr>
    </table>
    <div class="fn">† Compared with a standard HVAC system and a separate water heater doing the same work; savings depend on use.</div>
    ${folio(3, 'r')}</div></section>`);

  // 4–13 · photograph facing each model
  M.forEach((m, i) => {
    const no = 4 + 2 * i;
    P.push(m.face ? `<section class="pg fc"><div class="in">${FACE[m.face]}</div></section>`
      : `<section class="pg sz"><div class="in">
        <div class="szt"><div class="k">Hot water and sizing</div>
          <h2 class="m">Sized for each building.</h2>
          <p class="body">Hot water is kept in insulated storage tanks, ready for taps, showers and the kitchen: one large tank or
          several smaller ones. Jivo works out the storage for each building.</p>
          <p class="body">The outdoor unit is sized from your floor plan, room by room. Not every room runs flat out at once, so the
          indoor units can add up to 120 to 140% of the outdoor unit's capacity; every room still gets an indoor unit big enough
          for it. Larger buildings use several units side by side.</p>
</div>
        <img class="solo" src="${hero}" alt=""><div class="tc tcs">${TCN}</div></div></section>`);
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
        <tr><td>Power supply</td><td></td><td>380/400 V · 3-phase · 50 Hz</td></tr>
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
      <div class="soon">
        <div class="k">Coming soon</div>
        <h3>Larger models,<br>above 12 TR.</h3>
        <p class="body">Higher-capacity AVITOR models are on the way for larger buildings, with outdoor units that move more air.
        Until they arrive, several units run side by side to cover a bigger load.</p>
        <p class="small">Ask Jivo for availability and sizing.</p>
      </div>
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
    <div class="fn">* Terms and conditions apply.</div>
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
      ${row('Showers an hour, about‡', '', m => m.sh)}
      ${row('Chilled-water / hot-water flow', 'L/min', m => `${m.cflow} / ${m.hflow}`)}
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
    10 L/min, mixed to 40 °C. Litres an hour are rounded down to the nearest 10. Ratings from Jivo's technical specification at chilled water 7 °C and hot water 50 °C, with a
    380/400 V · 3-phase · 50 Hz supply. They may change without notice.</div>
    ${folio(15, 'r')}</div></section>`);

  // 16 · back
  P.push(`<section class="pg back"><div class="in">
    <div class="bl">
      <img class="jivo" src="${uri(A('jivo_on_dark.svg'))}" alt="Jivo Smart Climtech">
      <p class="body">AVITOR is designed and made by Jivo Smart Climtech.</p>
      <p class="small">A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E),
      Mumbai 400 077</p>
      <p class="small">+91 98201 12340 · +91 91526 13999</p>
      <div class="war bw">3-year warranty on the outdoor unit*</div>
      <p class="small">Built from standard, proven parts, so any trained technician can work on it.<br>* Terms and conditions apply.</p>
    </div>
    <div class="br">
      <div class="k">Website</div>
      <div class="person">www.jivoscs.com</div>
      <div class="qrr"><div class="qr">${fs.readFileSync(A('qr_jivoscs.svg'), 'utf8')}</div>
        <p class="small"><b>Scan to visit.</b></p></div>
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
.xl{font:300 31pt/1.1 D;letter-spacing:-.02em;max-width:225mm}
.l{font:300 30pt/1.08 D;letter-spacing:-.015em;max-width:200mm}
.body{font:400 11.5pt/1.5 I;color:#d5dae6;margin-top:8mm}.w150{max-width:150mm}
.small{font:400 9pt/1.5 I;color:var(--mu)}.small b{display:block;color:var(--tx);font-weight:600;margin-bottom:1mm}
.fo{position:absolute;bottom:10mm;left:22mm;right:22mm;display:flex;justify-content:space-between;font:400 7pt/1 I;color:#55628a}
.where{position:absolute;left:22mm;right:22mm;bottom:22mm;display:grid;grid-template-columns:repeat(3,1fr);column-gap:12mm;border-top:.25mm solid var(--ln);padding-top:5mm}
.where .k{margin-bottom:3mm}.where p{font:400 9.5pt/1.5 I;color:#c8cfdf}
/* cover */
.cover .logo{width:46mm;display:block}
.cover h1{font:300 54pt/1 D;letter-spacing:-.025em;margin-top:26mm}
.cover .lede{font:400 12pt/1.4 I;color:var(--mu);margin-top:7mm}
.cover .hero{position:absolute;right:20mm;bottom:24mm;height:168mm;width:auto}
.tc{position:absolute;font:400 7pt/1.3 I;color:#6b789c;text-align:right;max-width:120mm}.tch{right:22mm;bottom:15mm}.tcs{right:18mm;bottom:12mm}
.cf{position:absolute;left:22mm;bottom:16mm}.cf b{display:block;font:400 17pt/1 D}.cf span{display:block;font:400 8.5pt/1.3 I;color:var(--mu);margin-top:2.2mm}
/* figures */
.big3{display:grid;grid-template-columns:repeat(4,1fr);gap:0;margin-top:0}
.big3>div{border-left:.25mm solid var(--ln);padding:0 6mm}.big3>div:first-child{border-left:0;padding-left:0}
.big3 b{display:block;font:300 54pt/.9 D;letter-spacing:-.04em}.big3 b i{font:400 16pt D;margin-left:1.5mm;letter-spacing:0}
.sav{display:flex;align-items:flex-end;gap:8mm;margin-top:9mm;padding-top:7mm;border-top:.25mm solid var(--ln)}.sav b{display:block;font:300 104pt/.8 D;letter-spacing:-.045em}.sav b i{font:400 28pt D;margin-left:2mm;letter-spacing:0}
.sav span{display:block;font:500 12pt/1.2 I}.sav p{font:400 9.5pt/1.45 I;color:var(--mu);margin-top:2mm;max-width:90mm}
.big3 b.c{color:var(--c)}.big3 b.h{color:var(--h)}
.big3 span{display:block;font:500 10.5pt/1.2 I;margin-top:5mm}.big3 p{font:400 9pt/1.45 I;color:var(--mu);margin-top:2mm;max-width:52mm}
table.cmp{width:100%;border-collapse:collapse;margin-top:10mm}
table.cmp td{font:400 9pt/1.35 I;padding:2.4mm 6mm 2.4mm 0;border-bottom:.15mm solid var(--ln);vertical-align:top;width:38%}
table.cmp td:first-child{color:var(--mu);width:24%}table.cmp td:nth-child(2){color:#aab3c9}table.cmp td:last-child{color:var(--tx)}
table.cmp tr.hd td{font:500 8.5pt/1.2 I;color:var(--mu);border-bottom:.25mm solid #34436b}table.cmp tr.hd td:last-child{color:var(--c)}
/* AVITOR alone (12 TR facing page) */
.solo{position:absolute;left:50%;top:50%;height:170mm;transform:translate(-50%,-48%)}
.sz .solo{left:auto;right:16mm;top:auto;bottom:20mm;height:160mm;transform:none}
.szt{width:132mm}.m{font:300 26pt/1.1 D;letter-spacing:-.015em}.szt .body{font-size:10.5pt;margin-top:6mm}.sm2{margin-top:8mm}
.uc{position:absolute;margin:0 0 14mm 22mm;max-width:120mm;font:400 9pt/1.45 I;color:#e4e8f1;padding:4mm 5mm;background:rgba(6,11,24,.72)}
.uc b{display:block;font:600 10pt/1.3 I;color:#fff;margin-bottom:.8mm}
/* facing pages: the new photos, uncropped */
.fc figure{position:absolute;overflow:hidden;margin:0}
.fc figure img{display:block;width:100%;height:100%;object-fit:cover}
.fc figure:after{content:"";position:absolute;left:0;right:0;bottom:0;height:34mm;background:linear-gradient(rgba(6,11,24,0),rgba(6,11,24,.66))}
.fc figcaption{position:absolute;left:6mm;right:6mm;bottom:6mm;z-index:1;font:400 8.6pt/1.35 I;color:#dfe4ee}.fc figcaption b{display:block;font:600 10.5pt/1.2 I;color:#fff;margin-bottom:.8mm}
.tg{display:block;font:600 7pt/1 I;letter-spacing:.08em;text-transform:uppercase;margin-bottom:1.6mm}.tg.c{color:#7cc0ff}.tg.h{color:#ff8a92}
.whole{position:absolute;top:14mm;bottom:14mm;display:flex;flex-direction:column;justify-content:center;padding-right:8mm}
.whole h3{font:300 25pt/1.1 D;letter-spacing:-.015em}
.whole ul{list-style:none;margin-top:7mm;border-top:.2mm solid var(--ln)}
.whole li{font:400 9pt/1.5 I;color:#c8cfdf;padding:3.6mm 0 3.6mm 5.5mm;border-bottom:.2mm solid var(--ln);position:relative}
.whole li:before{content:"";position:absolute;left:0;top:5mm;width:2mm;height:2mm;border-radius:50%;background:#8c98b4}
.whole li.c:before{background:var(--c)}.whole li.h:before{background:var(--h)}
.whole li b{display:block;font:600 9.8pt/1.3 I;color:var(--tx);margin-bottom:.6mm}
.units{position:absolute;left:22mm;right:22mm;top:14mm;bottom:14mm;display:flex;flex-direction:column;justify-content:center}
.units .uh{display:flex;justify-content:space-between;align-items:flex-end;gap:8mm;padding-bottom:4mm;border-bottom:.2mm solid var(--ln)}
.units .k{margin-bottom:0}.units h3{font:300 22pt/1.1 D;letter-spacing:-.015em;margin-top:2.5mm}
.units .uh p{font:400 8.6pt/1.45 I;color:var(--mu);text-align:right;white-space:nowrap}
.units .ug{display:grid;grid-template-columns:repeat(4,1fr);gap:4.5mm;margin-top:4.5mm}
.units .ut{border-radius:2.2mm;overflow:hidden;background:#141c33}
.units .ut img{display:block;width:100%;aspect-ratio:1/1;object-fit:cover}
.units .un{padding:2.2mm 3mm 2.4mm;position:relative}
.units .un i{position:absolute;right:3mm;top:2.4mm;font:600 7pt/1 I;font-style:normal;color:#7cc0ff;letter-spacing:.06em}
.units .un b{display:block;font:600 9pt/1.2 I;color:var(--tx)}.units .un span{display:block;font:400 7.2pt/1.3 I;color:var(--mu);margin-top:.5mm}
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
.soon{border-top:.25mm solid var(--ln);padding-top:6mm}.soon h3{font:300 24pt/1.12 D;letter-spacing:-.015em}.soon .body{font-size:10.5pt;margin-top:5mm}.soon .small{margin-top:4mm}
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
.jivo{width:42mm;display:block;margin-bottom:4mm}.bl .small{margin-top:4mm}.war.bw{margin-top:12mm}
.br{border-left:.25mm solid var(--ln);padding-left:24mm}
.person{font:300 24pt/1 D;margin-top:9mm}
.qrr{display:flex;gap:6mm;align-items:center;margin-top:9mm}
.qr{width:32mm;height:32mm;flex:none;background:#fff;padding:3.88mm}.qr svg{width:100%;height:100%;display:block}
.avb{position:absolute;left:22mm;bottom:18mm;width:30mm}
`;

(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  const doc = (body, bleed, extra = '') => `<!doctype html><html><head><meta charset="utf-8"><style>${CSS(bleed)}${extra}</style></head><body>${body}</body></html>`;
  const ready = () => p.evaluate(() => document.fonts.ready);
  const R = build(false);

  // screen: single pages, and spreads as the booklet opens
  await p.setContent(doc(R.map(x => `<div style="width:${PW}mm;height:${PH}mm;overflow:hidden;break-after:page">${x}</div>`).join(''), 0, `@page{size:${PW}mm ${PH}mm;margin:0}`), { waitUntil: 'networkidle' });
  await ready();
  await p.pdf({ path: path.join(OUT, 'AVITOR_Catalogue_2026_3-12TR.pdf'), width: `${PW}mm`, height: `${PH}mm`, printBackground: true });
  const blank = `<section class="pg" style="background:#2a2f3a"></section>`;
  const spreads = [[blank, R[0]], ...[1, 3, 5, 7, 9, 11, 13].map(i => [R[i], R[i + 1]]), [R[15], blank]];
  await p.setContent(doc(spreads.map(s => `<div style="display:flex;width:${2 * PW}mm;height:${PH}mm;overflow:hidden;break-after:page">${s.join('')}</div>`).join(''), 0,
    `@page{size:${2 * PW}mm ${PH}mm;margin:0}`), { waitUntil: 'networkidle' });
  await ready();
  await p.pdf({ path: path.join(OUT, 'AVITOR_Catalogue_2026_3-12TR_spreads.pdf'), width: `${2 * PW}mm`, height: `${PH}mm`, printBackground: true });

  // press: single pages with 3 mm bleed and crop marks, then the notes
  const B = 3, MK = 10, SW = PW + 2 * (B + MK), SH = PH + 2 * (B + MK);
  const P = build(true, B);
  const marks = [[0, 0], [1, 0], [0, 1], [1, 1]].map(([r, t]) => `<i class="cr h" style="${r ? 'right' : 'left'}:0;${t ? 'bottom' : 'top'}:${MK + B}mm"></i>
    <i class="cr v" style="${t ? 'bottom' : 'top'}:0;${r ? 'right' : 'left'}:${MK + B}mm"></i>`).join('');
  const notes = `<div class="nt"><h2>AVITOR catalogue, 3 to 12 TR: printer notes</h2><ul>
    <li>16 pages, A4 landscape (297 × 210 mm trimmed), saddle-stitched with two stitches on the 210 mm edge. Pages are supplied singly, in reading order, with 3 mm bleed and crop marks.</li>
    <li>Cover (pages 1, 2, 15, 16): 300 gsm silk with soft-touch matt lamination on the outside. Text (pages 3 to 14): 170 gsm matt or silk.</li>
    <li>Colour: every page is one even darkest navy (screen #060B18). Print it as a rich navy, never black: e.g. C100 M85 Y40 K70 or Pantone 5395 C. Total ink no more than 300%. Proof the navy and the photographs before the run.</li>
    <li>Photographs sit inside the page on the navy, which runs to the bleed. Keep the stitched spine clear: nothing important within 10 mm of the spine.</li>
    <li>Small light text on navy: hold registration tight.</li>
    <li>QR code (back cover), vector: 32 mm white tile, 25 modules with a 4-module white quiet zone; opens https://www.jivoscs.com. Never shrink it or crop the white; test-scan the printed proof.</li></ul></div>`;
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
  for (const [k, i] of [['cover', 0], ['how', 1], ['figs', 2], ['photo', 3], ['model', 4], ['sized', 11], ['common', 13], ['range', 14], ['back', 15]]) {
    await p.setViewportSize({ width: 1123, height: 794 });
    await p.setContent(doc(R[i], 0, 'body{width:max-content}'), { waitUntil: 'networkidle' }); await ready();
    await p.screenshot({ path: path.join('/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/cat', `chk_${k}.png`), fullPage: true });
  }
  await b.close();
  console.log('pages', R.length);
})();
