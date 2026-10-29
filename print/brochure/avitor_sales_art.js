// AVITOR sales brochure: the gatefold (four tall panels, the sides fold in to meet in the middle, then it closes
// like a book), in the deepest navy that still reads blue, with a metal strip where it opens. Information only:
// no picture of the outdoor unit. Written for paper from the 12 October deck, not a shrunk copy of it.
// Loaded after avitor_x_art.js and avitor_gate_art.js (uses gate(), SF, WM_W and the panel sizes).
// 18 = rose gold, 19 = the same brochure in gold.
const NAVY = '#0c1d42', NAVY_LO = '#0a1838', RULE = 'rgba(214,224,245,.16)', IVORY = '#efe9dc', BODY = '#c3cde0', MUTE = '#8d9cbb';
const METALS = {
 rose: {strip: 'linear-gradient(180deg,#a8715d,#e9bfa8 18%,#b98068 36%,#f3d2bf 55%,#b07a63 74%,#e2b39b 90%,#a06a56)', ink: '#e2b09a', name: 'rose gold'},
 gold: {strip: 'linear-gradient(180deg,#9d7b35,#ecd08f 18%,#b58f42 36%,#f5e2a8 55%,#a9853d 74%,#e3c37c 90%,#97762f)', ink: '#d9b66e', name: 'gold'},
};
function sales(id, metal) {
 const M = METALS[metal];
 const ground = () => abs(`inset:0;background:linear-gradient(160deg,${NAVY},${NAVY_LO})`);
 const strip = (css, w = 10) => abs(`${css};width:${w}px;background:${M.strip};box-shadow:0 0 6px rgba(0,0,0,.25)`);
 const lab = (t, extra = '') => `<div style="font-family:L;font-size:10.5px;letter-spacing:.3em;text-transform:uppercase;color:${M.ink};${extra}">${t}</div>`;
 const head = (t, px = 31) => `<div style="font-family:F;font-variation-settings:'opsz' 72;font-weight:300;font-size:${px}px;line-height:1.14;color:${IVORY};margin-top:14px">${t}</div>`;
 const body = (t, extra = '') => `<div style="${SF(400, 12.5, BODY, 'line-height:1.6;' + extra)}">${t}</div>`;
 const hair = (extra = '') => `<div style="height:1px;background:${RULE};${extra}"></div>`;
 const block = (top, html, l = 44, r = 40) => abs(`left:${l}px;right:${r}px;top:${top}px`, html);
 const rows = (R, keyW = 112) => R.map(([a, b]) => `${hair()}<div style="display:flex;gap:14px;padding:11px 0">
   <div style="${SF(500, 12.5, IVORY, `flex:0 0 ${keyW}px`)}">${a}</div><div style="${SF(400, 12.5, BODY, 'line-height:1.5')}">${b}</div></div>`).join('') + hair();
 const yes = `<span style="display:inline-block;width:9px;height:9px;border-radius:50%;background:${M.ink}"></span>`;
 const no = `<span style="display:inline-block;width:10px;height:1px;background:${MUTE};vertical-align:middle"></span>`;

 // the middle two panels together are a 210 × 210 mm square: four 105 mm photographs, the delta where they meet
 const PH = [['kitchen', 'Hot tap, cool air'], ['living_cool', 'Cool air, every room'], ['floor_warm', 'Warm floors, warm air'], ['bath', 'Hot shower, cool air']];
 const photo = (n, top, label, side) => abs(`left:0;right:0;top:${top}px;height:${mm(GH / 2)}px;overflow:hidden`,
   `<img src="assets/sales/${PH[n][0]}.jpg" style="width:100%;height:100%;object-fit:cover;display:block">` +
   abs(`${side}:22px;${top ? 'bottom' : 'top'}:20px;text-align:${side}`, `<div style="font-family:L;font-size:9px;letter-spacing:.24em;text-transform:uppercase;color:#f3ede2;text-shadow:0 1px 6px rgba(0,0,0,.6)">${label}</div>`));
 const D = 132, symbol = side => abs(`left:${side == 'left' ? mm(GC) - D / 2 : -D / 2}px;top:${mm(GH / 2) - D / 2}px;width:${D}px;height:${D}px;border-radius:50%;background:${NAVY};box-shadow:0 0 0 2px #0c1d42,0 0 0 4px rgba(0,0,0,0)`,
   abs(`inset:5px;border-radius:50%;border:1.5px solid transparent;background:linear-gradient(${NAVY},${NAVY}) padding-box,${M.strip.replace('180deg', '135deg')} border-box`) +
   `<img src="../../materials/08_brand/logos_white/AVITOR-symbol-white.svg" style="position:absolute;left:50%;top:50%;width:66px;transform:translate(-50%,-56%)">`);
 const photos = side => `${ground()}${side == 'left' ? photo(0, 0, PH[0][1], 'left') + photo(2, mm(GH / 2), PH[2][1], 'left') : photo(1, 0, PH[1][1], 'right') + photo(3, mm(GH / 2), PH[3][1], 'right')}
   ${abs(`left:0;right:0;top:${mm(GH / 2) - 2}px;height:4px;background:${NAVY}`)}${abs(`${side == 'left' ? 'right' : 'left'}:0;top:0;bottom:0;width:2px;background:${NAVY}`)}${symbol(side)}`;
 const X = gate(id, `The brochure, ${M.name}`, {
  // front cover: B-view, the opening edge is on the right
  C1out: () => `${ground()}${strip('right:30px;top:0;bottom:0')}
   ${mid(96, lab('Smart Hydronic System', 'letter-spacing:.34em'))}
   ${mid(330, `<img src="${WM_W}" style="width:250px">`)}
   ${mid(410, `<div style="font-family:F;font-style:italic;font-variation-settings:'opsz' 72;font-size:22px;line-height:1.4;color:${IVORY}">Cooling, heating and hot water.<br>One machine.</div>`)}
   ${mid(766, lab('Patent applied', `color:${MUTE};font-size:9.5px`))}`,
  // the doors, read with the book open: L-out on the left, R-out on the right, the seam between them
  Lout: () => `${ground()}${strip('right:0;top:0;bottom:0', 5)}
   ${block(250, lab('The problem') + head('Every home<br>pays twice.') + body('An air conditioner takes the heat out of your rooms and throws it into the street. Then a geyser burns more electricity to make heat all over again.<br><br>Two machines. Two bills. The same heat, paid for twice.', 'margin-top:26px'), 44, 60)}`,
  Rout: () => `${ground()}${strip('left:0;top:0;bottom:0', 5)}
   ${block(250, lab('The idea') + head('AVITOR keeps<br>the heat.') + body('One outdoor unit cools every room, and moves the heat it takes out of them into your hot water.<br><br>What used to be thrown away now comes out of your taps.', 'margin-top:26px'), 60, 40)}
   ${abs('left:60px;right:40px;bottom:60px', body('Patent applied for the design and the control method.', `color:${MUTE};font-size:11px`))}`,
  // inside: information on the two doors, the home in four photographs across the middle, the symbol where they meet
  Lin: () => `${ground()}${block(96, lab('What it does') + head('Everything,<br>from one machine.', 29) + `<div style="margin-top:24px">${rows([
    ['Cool air', 'In every room, down to 16 °C.'], ['Warm air', 'When the weather turns, up to 30 °C.'],
    ['Hot water', 'At every tap, up to 55 °C. About 570 liters an hour from a 5 TR unit.'], ['Chilled water', 'Down to 7 °C.'],
    ['Floors and pools', 'Underfloor heating and cooling. Pool heating and cooling.']], 104)}</div>
    <div style="font-family:F;font-style:italic;font-size:18px;color:${M.ink};margin-top:18px">All at the same time.</div>`)}
   ${block(560, lab('How it runs') + body('It runs 24×7 and switches by itself: cooling, heating and hot water, hour by hour, without anyone touching it. A standard VRF can only cool the air.', 'margin-top:10px'))}
   ${block(684, lab('Only water inside') + body('No gas inside your home. The refrigerant stays sealed in the outdoor unit; a leak is a wet patch you can see.', 'margin-top:10px'))}`,
  C1in: () => photos('left'),
  C2in: () => photos('right'),
  Rin: () => {
   const T = [['3 TR', '12.2', '16.0', '3.8', '7.4'], ['5 TR', '20.0', '26.4', '6.4', '7.3'], ['8 TR', '30.0', '39.0', '9.0', '7.7'], ['12 TR', '50.0', '65.5', '15.5', '7.5'], ['18 TR', '', '', '', ''], ['20 TR', '', '', '', '']];
   const cell = (t, w, c = BODY, a = 'right') => `<div style="${SF(400, 12, c, `width:${w}px;text-align:${a}`)}">${t}</div>`;
   return `${ground()}${block(96, lab('Specifications') + head('Six models,<br>3 to 20 TR.', 29) + `<div style="margin-top:24px">
    <div style="display:flex;padding-bottom:8px">${[['Model', 62, 'left'], ['Cooling<br>kW', 66], ['Hot water<br>kW', 70], ['Power<br>kW', 60], ['TER', 50]].map(([t, w, a = 'right']) => `<div style="${SF(500, 9.5, MUTE, `width:${w}px;text-align:${a};line-height:1.3;letter-spacing:.04em`)}">${t}</div>`).join('')}</div>
    ${T.map(r => `${hair()}<div style="display:flex;align-items:baseline;padding:9px 0">${cell(r[0], 62, IVORY, 'left')}${r[1] ? cell(r[1], 66) + cell(r[2], 70) + cell(r[3], 60) + cell(r[4], 50, M.ink) : `<div style="${SF(400, 11.5, MUTE, 'flex:1;text-align:right;font-style:italic')}">figures on request</div>`}</div>`).join('')}${hair()}</div>
    ${body('TER: cooling and hot water delivered together, per kW of power. Each kW returns over 7 kW. Up to 40% less power than a separate AC and geyser.*', `margin-top:14px;font-size:11px;color:${MUTE}`)}`)}
    ${block(560, lab('In every unit') + body('Twin built-in pumps · an anti-corrosive coil · alerts on your phone · safe mode, not breakdown.', 'margin-top:10px'))}
    ${block(684, lab('Made for') + body('Homes from 1,500 sq ft · hotels, resorts and spas · hospitals · offices · pharma, dairy and process plants · barracks and camps.', 'margin-top:10px'))}`},
  // back cover: B-view, between R-out and C1-out
  C2out: () => `${ground()}${block(120, lab('Our commitment') + head('A 3-year comprehensive<br>warranty on the<br>outdoor unit.*', 27) +
    body('If a part ever has a problem, AVITOR goes into safe mode instead of shutting the house down, and tells you on your phone. One fault never stops the home.', 'margin-top:22px'))}
   ${abs('left:44px;right:40px;top:560px;display:flex;gap:16px;align-items:center', `<div style="width:84px;height:84px;background:${IVORY};border-radius:6px;padding:7px;flex:0 0 auto"><img src="assets/qr_team.svg" style="width:100%;display:block"></div>
     ${body(`<span style="color:${IVORY}">See it work, or talk to us.</span><br>www.jivoscs.com`, 'font-size:12px')}`)}
   ${block(680, body('A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400077', `font-size:10.5px;color:${MUTE}`))}
   ${abs('left:44px;right:40px;bottom:36px', body('*Savings depend on how much cooling and hot water you use together. Warranty terms and conditions apply.', `font-size:9px;line-height:1.45;color:${MUTE}`))}
   ${abs('left:44px;right:40px;top:520px;height:1px;background:' + M.strip.replace('180deg', '90deg'))}`,
 });
 X.notes = `<b>The brief:</b> a sales brochure for the new product, built from the 12 October deck but written for paper, not a shrunk copy of the slides.
  Deepest navy that still reads blue (${NAVY}), a ${M.name} strip, and <b>no picture of the outdoor unit</b>: information only.<br><br>
  <b>How it opens:</b> the cover is the wordmark and one line, <i>“Cooling, heating and hot water. One machine.”</i>, with a ${M.name} foil strip on the opening edge.
  Open the book and the doors are the argument: <b>Every home pays twice</b> | <b>AVITOR keeps the heat</b>, meeting at a second foil strip.
  Part the doors and the middle is the home in <b>four photographs</b> (a 210 mm square of four 105 mm squares), the AVITOR delta where they meet:
  hot water at the kitchen tap under cool air · cool air in the living room · warm floors and warm air · a hot shower and jacuzzi with cool air above.
  The information sits on the two doors: <b>what it does</b> and how it runs on the left, <b>specifications</b> on the right. Back: the warranty, safe mode, and how to reach us.<br><br>
  <b>Numbers live in sentences and one quiet table</b>, never as big graphics. No family names.<br><br>
  <b>Making:</b> 350 gsm silk, soft-touch matt lamination both sides, ${M.name} hot-foil on the outside only (cover strip and door seam: one pass). Inside accents in metallic ink.
  3 creases, no die. Closed 105 × 210 mm.<br><br>
  <b>To confirm:</b> the 18 and 20 TR figures (the deck stops at 16 TR, now dropped), and the 12 TR model’s numbers after the range change.`;
 X.blurb = `Deep navy, ${M.name} foil where it opens. Doors: “Every home pays twice | AVITOR keeps the heat.” Inside: the home in four photographs around the AVITOR symbol, the facts on the doors. No machine picture.`;
 return X;
}
XS = {'18': sales('18', 'rose'), '19': sales('19', 'gold')};
POSES = {'18': GATE_POSES('18'), '19': GATE_POSES('19')};
for (const x of Object.values(XS)) {x.pick = 1; x.ovScale = .92; x.ovX = 100; x.ovY = 150}
SET = {title: 'AVITOR brochure', sub: 'Sales brochure · gatefold: the sides fold in to meet in the middle, then it closes like a book · deep navy, metal strip, information only · draft',
       line: '18 rose gold · 19 gold · same brochure, two metals', ovTitle: 'the sales brochure, opened at the doors', ovH: 1220, ovNoteY: 1090};
