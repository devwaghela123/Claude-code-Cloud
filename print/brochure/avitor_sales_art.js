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
const SFG = SF;      // SF Pro (drafts 18/19); draft 2 sets everything that isn't a heading in Jost instead
// draft 2 text face: EB Garamond (Jost bold read as cheap, SF Pro as off-theme). Garamond runs small, so sizes go up 12%;
// semibold and bold requests become medium: weight comes from the face, never from a heavy cut.
const GAR = (w, px, c, extra = '') => `font-family:EBG;font-weight:${w >= 500 ? 500 : 400};font-size:${(px * 1.12).toFixed(1)}px;color:${c};letter-spacing:.005em;${extra}`;
// Light (round 12i, current): Dev wants the thin SF Pro look of iOS 7–15, but visible. The brand pack only has SF Pro
// Display Light/Thin in italic, so until the upright file arrives this is Figtree Light (300), which draws almost the same.
// Readable on navy: pointers 4% larger and in full ivory, details brighter, nothing under 12 px goes below regular.
const THIN = (w, px, c, extra = '') => {
 const small = px < 12, wt = small ? 400 : 300, size = px * (w >= 500 && px >= 15 ? 1.04 : 1);
 const col = c == IVORY ? '#f6f1e7' : c == BODY ? '#d3dbea' : c;
 return `font-family:FIG;font-weight:${wt};font-size:${size.toFixed(1)}px;color:${col};letter-spacing:${small ? 0.01 : 0}em;${extra}`};
// Figtree (round 12h): the closest open face to SF Pro's calm, set in medium, never bold; SF Pro's 600 fell
// back to its bold cut, which is what read as heavy and off-theme before.
const FIG = (w, px, c, extra = '') => `font-family:FIG;font-weight:${w >= 500 ? 500 : 400};font-size:${(px * (px >= 18 ? 0.94 : 1)).toFixed(1)}px;color:${c};letter-spacing:0;${extra}`;
// Fahkwang (Dev's suggestion, round 12g; rejected): a timeless flared face with a real semibold for the pointers.
const FAHK = (w, px, c, extra = '') => `font-family:FK;font-weight:${w >= 600 ? 600 : w >= 500 ? 500 : 400};font-size:${(px * (px >= 18 ? 0.88 : 0.93)).toFixed(1)}px;color:${c};letter-spacing:.005em;${extra}`;
const JOST = (w, px, c, extra = '') => `font-family:Jost;font-weight:${w};font-size:${px}px;color:${c};letter-spacing:${px > 40 ? -0.01 : 0.01}em;${extra}`;
function sales(id, metal, draft = 1) {
 const SF = draft == 2 ? THIN : SFG;
 const M = METALS[metal];
 const ground = () => abs(`inset:0;background:linear-gradient(160deg,${NAVY},${NAVY_LO})`);
 const strip = (css, w = 10) => PRESS ? '' : abs(`${css};width:${w}px;background:${M.strip};box-shadow:0 0 6px rgba(0,0,0,.25)`);
 const lab = (t, extra = '') => `<div style="font-family:${draft == 2 ? 'FIG;font-weight:500;font-size:10.5px' : 'L;font-size:10.5px'};letter-spacing:.28em;text-transform:uppercase;color:${M.ink};${extra}">${t}</div>`;
 const head = (t, px = 31) => `<div style="font-family:F;font-variation-settings:'opsz' 72;font-weight:300;font-size:${px}px;line-height:1.14;color:${IVORY};margin-top:14px">${t}</div>`;
 const body = (t, extra = '') => `<div style="${SF(400, 12.5, BODY, 'line-height:1.6;' + extra)}">${t}</div>`;
 const hair = (extra = '') => `<div style="height:1px;background:${RULE};${extra}"></div>`;
 const block = (top, html, l = 44, r = 40) => abs(`left:${l}px;right:${r}px;top:${top}px`, html);
 const rows = (R, keyW = 112) => R.map(([a, b]) => `${hair()}<div style="display:flex;gap:14px;padding:11px 0">
   <div style="${SF(500, 12.5, IVORY, `flex:0 0 ${keyW}px`)}">${a}</div><div style="${SF(400, 12.5, BODY, 'line-height:1.5')}">${b}</div></div>`).join('') + hair();
 const yes = `<span style="display:inline-block;width:9px;height:9px;border-radius:50%;background:${M.ink}"></span>`;
 const no = `<span style="display:inline-block;width:10px;height:1px;background:${MUTE};vertical-align:middle"></span>`;

 // feature tiles (as on the deck's feature slide): col 0/1 and span 1/2 on a 2-column grid inside a door panel
 const TG = 22, TGAP = 12, TW2 = mm(GL) - 2 * TG, TW1 = (TW2 - TGAP) / 2;
 const tile = (col, y, span, h, bgc, html, tex) => abs(`left:${TG + col * (TW1 + TGAP)}px;top:${TG + y}px;width:${span == 2 ? TW2 : TW1}px;height:${h}px;border-radius:16px;overflow:hidden;
   background:${bgc || '#10224a'};box-shadow:inset 0 0 0 1px rgba(255,255,255,.07)`,
   (tex ? `<img src="assets/sales/tex/${tex}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">` + abs('inset:0;background:linear-gradient(180deg,rgba(8,16,40,.15),rgba(8,16,40,.35))') : '') +
   abs('inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 12px', html));
 // gradient-clipped text prints as a boxed rectangle from Chrome's PDF, so the printer file uses an SVG gradient fill instead
 const big = (t, px, c1, c2) => (PRESS || new URLSearchParams(location.search).get('v') == 'print') ? `<svg height="${px * 1.05}" width="${px * t.length * 0.62 + 8}" style="display:block;overflow:visible"><defs><linearGradient id="g${c1.slice(1)}${c2.slice(1)}"><stop offset="0" stop-color="${c1}"/><stop offset="1" stop-color="${c2}"/></linearGradient></defs>
   <text x="50%" y="${px * 0.86}" text-anchor="middle" fill="url(#g${c1.slice(1)}${c2.slice(1)})" style="${SF(700, px, c1, 'letter-spacing:-0.02em')}">${t}</text></svg>`
   : `<div style="${SF(700, px, c1, `line-height:1;background:linear-gradient(90deg,${c1},${c2});-webkit-background-clip:text;color:transparent;padding:0 2px`)}">${t}</div>`;
 const sub = (t, px = 15, w = 500) => `<div style="${SF(w, px, '#fff', 'line-height:1.25;margin-top:8px')}">${t}</div>`;
 const temp = (a, n, b, c1, c2) => `<div style="${SF(600, 16, '#fff')}">${a}</div>${big(n, 46, c1, c2)}<div style="${SF(700, 19, '#fff', 'margin-top:4px')}">${b}</div>`;
 const ICONS = {
  shield: '<path d="M12 3l7 3v5c0 4.5-3 8.2-7 10-4-1.8-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
  bell: '<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20a2 2 0 0 0 4 0"/><path d="M4 5.5 6 4M20 5.5 18 4"/>',
  bag: '<rect x="4.5" y="9" width="15" height="11" rx="2"/><path d="M8.5 9V7a3.5 3.5 0 0 1 7 0v2"/>',
  drop: '<path d="M12 3c3.5 4.5 6 7.6 6 11a6 6 0 0 1-12 0c0-3.4 2.5-6.5 6-11z"/>',
  bolt: '<path d="M13 2 5 13.5h6L10 22l9-12.5h-6z"/>',
  pumps: '<path d="M4 9a6 6 0 0 1 10-3.5"/><path d="M14.5 2.5v3.5H11"/><path d="M15 10a6 6 0 0 1-10 3.5"/><path d="M4.5 16.5V13H8"/>' +
         '<g transform="translate(13 9) scale(.75)"><path d="M4 9a6 6 0 0 1 10-3.5"/><path d="M14.5 2.5v3.5H11"/><path d="M15 10a6 6 0 0 1-10 3.5"/><path d="M4.5 16.5V13H8"/></g>'};
 const icon = (k, c, s = 34, mb = 'margin-bottom:6px') => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" style="display:block;${mb}">${ICONS[k]}</svg>`;
 // the middle two panels together are a 210 × 210 mm square: four 105 mm photographs, the delta where they meet
 const PH = [['kitchen', 'Hot tap, cool air'], ['living_cool', 'Cool air, every room'], ['floor_warm', 'Warm floors, warm air'], ['bath', 'Hot shower, cool air']];
 const BL = PRESS ? mm(3) : 0;     // printer file: the photographs run 3 mm past the top and bottom trim
 const photo = (n, top, label, side) => abs(`left:0;right:0;top:${top || -BL}px;height:${mm(GH / 2) + BL}px;overflow:hidden`,
   `<img src="assets/sales/${PH[n][0]}.jpg" style="width:100%;height:100%;object-fit:cover;display:block">` +
   abs(`${side}:22px;${top ? 'bottom' : 'top'}:${20 + BL}px;text-align:${side}`, `<div style="font-family:${draft == 2 ? 'FIG;font-weight:500;font-size:9px' : 'L;font-size:9px'};letter-spacing:.24em;text-transform:uppercase;color:#f3ede2;text-shadow:0 1px 6px rgba(0,0,0,.6)">${label}</div>`));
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
  // the two doors' insides: the features as tiles, the way the deck's feature slide sets them (the delta is in the middle of the spread)
  Lin: () => `${ground()}
   ${tile(0, 0, 2, 150, 'linear-gradient(135deg,#123b4a,#0f2447)', `${big('24×7', 64, '#5be3c9', '#59c8ff')}${sub('Cooling and hot water, together')}`)}
   ${tile(0, 162, 1, 140, 'linear-gradient(135deg,#17305e,#0f2146)', `${icon('shield', '#5aa2ff')}${sub('Anti-corrosive<br>coil', 16, 600)}`)}
   ${tile(1, 162, 1, 140, 'linear-gradient(135deg,#251f5a,#111d45)', `${icon('bell', '#a78bfa')}${sub('Alerts on<br>your phone', 16, 600)}`)}
   ${tile(0, 314, 2, 170, '', `<div style="${SF(700, 33, '#fff', 'line-height:1.1')}"><span style="color:#7fd8ff">Cooling</span> + <span style="color:#ffae55">heating</span></div>${sub('All simultaneously')}`, 'image-5-7.png')}
   ${tile(0, 496, 2, 170, '', `${big('3-year', 62, '#ffc56b', '#ff8a3d')}${sub('comprehensive warranty*')}`, 'image-5-12.png')}
   ${tile(0, 678, 1, 118, 'linear-gradient(135deg,#12404a,#0f2347)', `${icon('pumps', '#4fe0c8')}${sub('Twin built-in<br>pumps', 16, 600)}`)}
   ${tile(1, 678, 1, 118, 'linear-gradient(135deg,#3a1d3a,#121d44)', `${icon('bag', '#ff7a72')}${sub('Safe mode,<br>not breakdown', 16, 600)}`)}`,
  C1in: () => photos('left'),
  C2in: () => photos('right'),
  Rin: () => `${ground()}
   ${tile(0, 0, 2, 262, '', `${icon('bolt', '#4ade80', 30)}<div style="${SF(600, 21, '#fff', 'margin-top:6px')}">Up to</div>${big('40%', 96, '#57e389', '#2fc9a6')}<div style="${SF(700, 26, '#fff', 'margin-top:-2px')}">less power*</div>${sub('than a separate AC and geyser', 13)}`, 'image-5-3.png')}
   ${tile(0, 274, 1, 190, '', temp('Down to', '16 °C', 'cool air', '#e8f7ff', '#8fd3ff'), 'image-5-8.png')}
   ${tile(1, 274, 1, 190, '', temp('Up to', '30 °C', 'warm air', '#ffc56b', '#ff8a3d'), 'image-5-9.png')}
   ${tile(0, 476, 1, 190, '', temp('Down to', '7 °C', 'chilled water', '#e8f7ff', '#7fe0e6'), 'image-5-10.png')}
   ${tile(1, 476, 1, 190, '', temp('Up to', '55 °C', 'hot water', '#ffc56b', '#ff8a3d'), 'image-5-11.png')}
   ${tile(0, 678, 2, 104, 'linear-gradient(135deg,#17305e,#0f2146)', `<div style="display:flex;align-items:center;gap:16px;justify-content:center">${icon('drop', '#5aa2ff', 30, '')}<div style="${SF(600, 17, '#fff', 'text-align:left')}">Only water inside your home</div></div>`)}
   ${abs('left:22px;right:22px;bottom:20px', `<div style="${SF(400, 9.5, MUTE, 'line-height:1.45')}">*Savings depend on how much cooling and hot water you use together. Warranty terms and conditions apply.</div>`)}`,
  // back cover: B-view, between R-out and C1-out: the six models, who it's for, how to reach us
  C2out: () => {
   const T = [['3 TR', '12.2', '16.0', '3.8', '7.4'], ['5 TR', '20.0', '26.4', '6.4', '7.3'], ['8 TR', '30.0', '39.0', '9.0', '7.7'], ['12 TR', '50.0', '65.5', '15.5', '7.5'], ['18 TR', '', '', '', ''], ['20 TR', '', '', '', '']];
   const cell = (t, w, c = BODY, a = 'right') => `<div style="${SF(400, 12, c, `width:${w}px;text-align:${a}`)}">${t}</div>`;
   return `${ground()}${block(80, lab('Specifications') + head('Six models,<br>3 to 20 TR.', 27) + `<div style="margin-top:20px">
    <div style="display:flex;padding-bottom:8px">${[['Model', 62, 'left'], ['Cooling<br>kW', 66], ['Hot water<br>kW', 70], ['Power<br>kW', 60], ['TER', 50]].map(([t, w, a = 'right']) => `<div style="${SF(500, 9.5, MUTE, `width:${w}px;text-align:${a};line-height:1.3;letter-spacing:.04em`)}">${t}</div>`).join('')}</div>
    ${T.map(r => `${hair()}<div style="display:flex;align-items:baseline;padding:8px 0">${cell(r[0], 62, IVORY, 'left')}${r[1] ? cell(r[1], 66) + cell(r[2], 70) + cell(r[3], 60) + cell(r[4], 50, M.ink) : `<div style="${SF(400, 11.5, MUTE, 'flex:1;text-align:right;font-style:italic')}">figures on request</div>`}</div>`).join('')}${hair()}</div>
    ${body('TER: cooling and hot water delivered together, per kW of power. Each kW returns over 7 kW.', `margin-top:12px;font-size:10.5px;color:${MUTE}`)}`)}
    ${block(520, lab('Made for') + body('Homes from 1,500 sq ft · hotels, resorts and spas · hospitals · offices · pharma, dairy and process plants · barracks and camps.', 'margin-top:10px;font-size:12px'))}
    ${PRESS ? '' : abs('left:44px;right:40px;top:622px;height:1px;background:' + M.strip.replace('180deg', '90deg'))}
    ${abs('left:44px;right:40px;top:646px;display:flex;gap:16px;align-items:center', `<div style="width:80px;height:80px;background:${IVORY};border-radius:6px;padding:7px;flex:0 0 auto"><img src="assets/qr_team.svg" style="width:100%;display:block"></div>
      ${body(`<span style="color:${IVORY}">See it work, or talk to us.</span><br>www.jivoscs.com`, 'font-size:12px')}`)}
    ${block(752, body('A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400077', `font-size:10px;color:${MUTE}`))}`},
 });
 X.notes = `<b>The brief:</b> a sales brochure for the new product, built from the 12 October deck but written for paper, not a shrunk copy of the slides.
  Deepest navy that still reads blue (${NAVY}), a ${M.name} strip, and <b>no picture of the outdoor unit</b>: information only.<br><br>
  <b>How it opens:</b> the cover is the wordmark and one line, <i>“Cooling, heating and hot water. One machine.”</i>, with a ${M.name} foil strip on the opening edge.
  Open the book and the doors are the argument: <b>Every home needs two things</b> | <b>AVITOR keeps the heat</b>, meeting at a second foil strip.
  Part the doors and the middle is the home in <b>four photographs</b> (a 210 mm square of four 105 mm squares), the AVITOR delta where they meet:
  hot water at the kitchen tap under cool air · cool air in the living room · warm floors and warm air · a hot shower and jacuzzi with cool air above.
  On the two doors, the features as tiles, set the way the deck’s feature slide sets them (24×7, 40% less power, the four temperatures, the warranty, pumps, coil, alerts, safe mode, only water inside),
  so the whole inside reads like that slide with the home in the middle. Back: the six models, who it’s for, and how to reach us.<br><br>
  <b>Numbers:</b> as big tiles on the doors, by Dev’s call (this is the sales piece; the Diwali card stays number-free), and one quiet table on the back. No family names.<br><br>
  <b>Making:</b> 350 gsm silk, soft-touch matt lamination both sides, ${M.name} hot-foil on the outside only (cover strip and door seam: one pass). Inside accents in metallic ink.
  3 creases, no die. Closed 105 × 210 mm.<br><br>
  <b>To confirm:</b> the 18 and 20 TR figures (the deck stops at 16 TR, now dropped), and the 12 TR model’s numbers after the range change.`;
 X.blurb = `Deep navy, ${M.name} foil where it opens. Doors: “Every home needs two things | AVITOR keeps the heat.” Inside: the home in four photographs around the AVITOR symbol, the features as tiles on the doors (as on the deck). No machine picture.`;
 // draft 2 (Dev, round 12d): no tiles. The doors' insides become plain text pointers in a bolder sans (SF Pro, already
 // the body face, so it still looks like the same card): what it delivers on the left, where it's used on the right.
 // the outside doors' words (round 12e/12g), on every version: nothing negative, commas not "and … and"
 {
  const nR = X.root.kids[1].node.kids[0].node, nL = X.root.kids[0].node;
  nL.B = () => `${ground()}${strip('right:0;top:0;bottom:0', 5)}
   ${block(250, lab('The insight') + head('Every home needs<br>two things.') + `<div style="${SF(500, 15.5, IVORY, 'line-height:1.55;margin-top:26px')}">Cool air in the rooms, and hot water at the taps.</div>` +
     body('Cooling takes heat out of a room. Hot water needs heat put in. One can feed the other.', 'margin-top:14px'), 44, 60)}`;
  nR.B = () => `${ground()}${strip('left:0;top:0;bottom:0', 5)}
   ${block(250, lab('The idea') + head('AVITOR keeps<br>the heat.') + `<div style="${SF(500, 15.5, IVORY, 'line-height:1.55;margin-top:26px')}">AVITOR chills, heats and saves power, all at the same time, producing 570 liters of hot water every hour.</div>` +
     body('From a 5 TR machine.', `margin-top:8px;font-size:11px;color:${MUTE}`), 60, 40)}
   ${abs('left:60px;right:40px;bottom:60px', body('Patent applied for the design and the control method.', `color:${MUTE};font-size:11px`))}`;
 }
 // printer data, every version
 {
  X.bleed = NAVY;
  // foil, side B as printed (mm): the cover strip, the two door edges that meet at the seam, and the hairline on the back
  X.foil = [[GL + 2 * GC - 7.5 - 2.5, -3, 2.5, GH + 6], [-3, -3, 3 + 1.25, GH + 6], [SHEET_W - 1.25, -3, 1.25 + 3, GH + 6], [GL + 11, 155.5, GC - 21, 0.25]];
  X.spec = {
   title: `AVITOR sales brochure ${id} · printer specification`,
   sub: `Gatefold: the side panels fold in to meet in the middle, then it closes like a book · deep navy, ${M.name} foil`,
   panels: [[0, GL, 'Left door'], [GL, GC, 'Centre left'], [GL + GC, GC, 'Centre right'], [GL + 2 * GC, GL, 'Right door']],
   foldNote: 'all three creases fold towards the inside (valley on side A)',
   rows: [
    ['Size', `Flat ${SHEET_W} × ${GH} mm, closed ${GC} × ${GH} mm. Doors ${GL} mm, centre panels ${GC} mm each, so the doors stop 2 mm short of the middle.`],
    ['Stock', '350 gsm silk (or 400 gsm), soft-touch matt lamination on both sides after printing.'],
    ['Print', 'CMYK both sides. Navy background (approx. C100 M88 Y35 K45) runs 3 mm past every trim. Photographs bleed 3 mm at top and bottom.'],
    ['Foil', `${M.name} hot-foil, outside (side B) only, one pass: the cover strip, the two door edges that meet at the seam, and the hairline on the back. See the foil mask page. Foil over the laminate.`],
    ['Metal ink', `Inside labels, pointer dashes and the ring round the symbol: CMYK approximation of ${M.name} (or a metallic Pantone if budget allows).`],
    ['Imposition', 'One-up on SRA3. Side B backs up to side A: flip on the long edge.'],
    ['Cutting', 'Straight trims, no die.'],
    ['Creasing', `3 creases at ${GL}, ${GL + GC} and ${GL + 2 * GC} mm from the left edge of side A, all folding towards the inside. Crease before laminating if the laminate cracks.`],
    ['Folding', 'Fold the left and right doors in to meet at the centre, then fold in half on the centre crease, doors inside. Deliver folded.'],
    ['Quantity', 'To be confirmed.'],
    ['Proof', 'One hard proof on the real stock, laminated, foiled, creased and folded, before the run. Check the navy reads blue, not black.'],
    ['Contact', 'Dev Waghela · dev@jivoscs.com'],
   ],
   copy: `<b>Cover:</b> SMART HYDRONIC SYSTEM · AVITOR · Cooling, heating and hot water. One machine. · PATENT APPLIED<br>
    <b>Left door (outside):</b> THE INSIGHT · Every home needs two things. · Cool air in the rooms, and hot water at the taps. · Cooling takes heat out of a room. Hot water needs heat put in. One can feed the other.<br>
    <b>Right door (outside):</b> THE IDEA · AVITOR keeps the heat. · AVITOR chills, heats and saves power, all at the same time, producing 570 liters of hot water every hour. · From a 5 TR machine. · Patent applied for the design and the control method.<br>
${draft == 2 ? `<b>Inside left:</b> WHAT IT DELIVERS · One machine, all of this. · Cool air, down to 16 °C · Warm air, up to 30 °C · Chilled water, down to 7 °C · Hot water, up to 55 °C · Up to 40% less power* · Only water inside your home · 3-year comprehensive warranty* · footnote<br>` : `<b>Inside left (tiles):</b> 24×7 · Cooling and hot water, together · Anti-corrosive coil · Alerts on your phone · Cooling + heating, all simultaneously · 3-year comprehensive warranty* · Twin built-in pumps · Safe mode, not breakdown<br>`}

    <b>Inside centre:</b> four photographs (Hot tap, cool air · Cool air, every room · Warm floors, warm air · Hot shower, cool air) and the AVITOR symbol<br>
    ${draft == 2 ? `<b>Inside right:</b> MADE FOR · Wherever cooling and hot water meet. · Homes · Hotels, resorts and spas · Hospitals · Offices, and commercial buildings · Pharma, dairy and process plants · Barracks, messes and camps · Six models, 3 to 20 TR. Tonnage and figures on the back.<br>` : `<b>Inside right (tiles):</b> Up to 40% less power*, than a separate AC and geyser · Down to 16 °C cool air · Up to 30 °C warm air · Down to 7 °C chilled water · Up to 55 °C hot water · Only water inside your home · footnote<br>`}
    <b>Back:</b> SPECIFICATIONS · Six models, 3 to 20 TR. · table · TER note · MADE FOR · QR · www.jivoscs.com · address`,
   open: `1. <b>18 TR and 20 TR figures</b> are “on request” in the table until engineering sends them; confirm the 12 TR figures still hold.<br>
    2. <b>Photographs</b> are 1254 px, about 300 dpi at 105 mm: fine. Larger originals, if ChatGPT can give them, would be sharper still.<br>
    3. <b>QR</b> opens the team contacts page; switch to card.jivoscs.com when that domain is live.<br>
    4. <b>Quantity</b>, and a printer quote for lamination + one foil pass.`,
  };
 }
 if (draft == 2) {
  const nR = X.root.kids[1].node.kids[0].node, nL = X.root.kids[0].node;
  const tick = () => `<span style="flex:0 0 auto;width:14px;height:2px;margin-top:12px;background:${M.strip.replace('180deg', '90deg')}"></span>`;
  const point = (main, detail = '') => `<div style="display:flex;gap:16px;padding:15px 0;border-top:1px solid ${RULE}">${tick()}<div>
    <div style="${SF(600, 19, IVORY, 'line-height:1.3')}">${main}</div>${detail ? `<div style="${SF(400, 12.5, BODY, 'line-height:1.45;margin-top:4px')}">${detail}</div>` : ''}</div></div>`;
  nL.A = () => `${ground()}${block(90, lab('What it delivers') + head('One machine,<br>all of this.', 29) + `<div style="margin-top:28px">
    ${point('Cool air, down to 16 °C', 'In every room.')}${point('Warm air, up to 30 °C', 'When the weather turns.')}
    ${point('Chilled water, down to 7 °C')}${point('Hot water, up to 55 °C', 'About 570 liters an hour from a 5 TR machine.')}
    ${point('Up to 40% less power*', 'Than a separate AC and geyser.')}${point('Only water inside your home', 'The refrigerant stays sealed outside.')}
    ${point('3-year comprehensive warranty*', 'On the outdoor unit.')}<div style="border-top:1px solid ${RULE}"></div></div>`)}
   ${abs('left:44px;right:40px;bottom:30px', `<div style="${SF(400, 9.5, MUTE, 'line-height:1.45')}">*Savings depend on how much cooling and hot water you use together. Warranty terms and conditions apply.</div>`)}`;
  nR.A = () => `${ground()}${block(90, lab('Made for') + head('Wherever cooling<br>and hot water meet.', 29) + `<div style="margin-top:28px">
    ${point('Homes', 'Bungalows, villas and apartments, from 1,500&nbsp;sq&nbsp;ft.')}${point('Hotels, resorts and spas')}${point('Hospitals')}
    ${point('Offices', 'And commercial buildings.')}${point('Pharma, dairy and process plants')}${point('Barracks, messes and camps')}<div style="border-top:1px solid ${RULE}"></div></div>`)}
   ${abs('left:44px;right:40px;bottom:52px;display:flex;align-items:center;gap:14px', `<div style="${SF(600, 13, M.ink, 'letter-spacing:.02em')}">Six models, 3 to 20 TR.<br><span style="font-weight:400;color:${BODY}">Tonnage and figures on the back.</span></div>
     <svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="${M.ink}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" style="margin-left:auto"><path d="M4 12h15"/><path d="M14 6l6 6-6 6"/></svg>`)}`;
  X.name = `Draft 2, ${M.name}`;
  X.notes = `<b>Draft 2, from Dev’s notes:</b> the Apple-style tiles are gone. The doors’ insides are plain text pointers set light under the same serif headings.<br><br>
   <b>Far left, what it delivers:</b> cool air to 16 °C, warm air to 30 °C, chilled water to 7 °C, hot water to 55 °C (570 liters an hour from 5 TR), up to 40% less power, only water inside, and the 3-year warranty.<br><br>
   <b>Far right, made for:</b> homes, hotels, resorts and spas, hospitals, offices, plants, defence; and a pointer that the tonnage and figures for all six models are on the back.<br><br>
   <b>The idea door</b> now reads: <i>“AVITOR chills, heats and saves power, all at the same time, producing 570 liters of hot water every hour.”</i> with <i>“From a 5 TR machine.”</i> below.
   The middle (the four photographs and the delta), the cover and the back are unchanged.<br><br>
   <b>Flags:</b> the warranty was only in the removed tiles, so it is now a pointer on the left. The back still lists “Made for” too (Dev said leave the back as it is).`;
  X.notes += `<br><br><b>Round 12e:</b> the left door no longer says “The problem”: it opens on <i>“The insight · Every home needs two things. Cool air in the rooms, and hot water at the taps.”</i>
   (the keynote’s own first line), which leads straight into <i>“The idea · AVITOR keeps the heat.”</i> Everything that isn’t a heading is set <b>light</b>: the thin SF Pro look of iOS 7–15, kept visible (pointers slightly larger in full ivory,
   nothing tiny goes below regular). Set in Figtree Light until the upright SF Pro Display Light file arrives; the brand pack only has it in italic.
   (Tried and dropped: SF Pro’s bold cut, Jost bold, EB Garamond, Fahkwang, Figtree medium.)`;
  X.blurb = `Draft 2: no tiles. Text pointers on both doors, in a bolder sans: what it delivers on the left, where it’s used on the right, “tonnage on the back”. New idea-door copy.`;
 }
 return X;
}
XS = {'18': sales('18', 'rose'), '19': sales('19', 'gold'), '20': sales('20', 'rose', 2)};
POSES = {'18': GATE_POSES('18'), '19': GATE_POSES('19'), '20': GATE_POSES('20')};
for (const x of Object.values(XS)) {x.pick = 1; x.ovScale = .92; x.ovX = 100; x.ovY = 150}
SET = {title: 'AVITOR brochure', sub: 'Sales brochure · gatefold: the sides fold in to meet in the middle, then it closes like a book · deep navy, metal strip, information only · draft',
       line: '18 rose gold · 19 gold · same brochure, two metals', ovTitle: 'the sales brochure, opened at the doors', ovH: 1220, ovNoteY: 1090};
