// AVITOR gatefold drafts 15 / 16 / 17. Loaded after avitor_x_art.js (uses its helpers) and replaces its set.
// One sheet, four tall panels, three vertical folds: the left and right panels fold in to meet in the middle
// (a gate), then the whole thing closes like a book. Opening it is three moments: the cover, the two doors
// meeting at a seam, then the whole inside. Panels 103 / 105 / 105 / 103 mm × 210 mm; closed 105 × 210 mm.
// Side A = the inside (L-in | C1-in | C2-in | R-in). Side B as seen from the back: R-out | C2-out | C1-out | L-out.
// Closed, the front cover is C1-out and the back cover is C2-out; with the book open, the doors read L-out | R-out.
const GL = 103, GC = 105, GH = 210, SHEET_W = GL * 2 + GC * 2;
const WM_W = '../../materials/08_brand/logos_white/AVITOR-wordmark-R-white.svg', WM_B = '../../materials/08_brand/logos_black/AVITOR-wordmark-R-black.svg';
const SF = (w, px, c, extra = '') => `font-family:SF;font-weight:${w};font-size:${px}px;color:${c};letter-spacing:${px > 40 ? -0.02 : -0.005}em;${extra}`;
// one light for the whole inside sheet, centred on the middle fold; each panel shows its own slice of it
const sheetGlow = (xmm, glow) => abs(`inset:0;background:radial-gradient(ellipse ${mm(150)}px ${mm(120)}px at ${mm(SHEET_W / 2 - xmm)}px 58%,${glow})`);
function gate(id, name, faces) {     // faces: {C1in, C1out, Lin, Lout, C2in, C2out, Rin, Rout}
 return {id, name, gate: true, sheet: [SHEET_W, GH],
  root: {id: 'C1', w: GC, h: GH, A: faces.C1in, B: faces.C1out, kids: [
   {hinge: 'right', node: {id: 'L', w: GL, h: GH, A: faces.Lin, B: faces.Lout}},
   {hinge: 'left', node: {id: 'C2', w: GC, h: GH, A: faces.C2in, B: faces.C2out,
    kids: [{hinge: 'left', node: {id: 'R', w: GL, h: GH, A: faces.Rin, B: faces.Rout}}]}}]},
  die: {cut: `M0 0 H${SHEET_W} V${GH} H0 Z`, fold: [[GL, 0, GL, GH], [GL + GC, 0, GL + GC, GH], [GL + 2 * GC, 0, GL + 2 * GC, GH]]}}}

// ============================================================ 15 · "Introducing"
// Apple-keynote black. The only Diwali in it is light, and it grows with every fold: a thread of light at the
// cover's edge, a line of light where the two doors meet, and then the whole inside lit.
const K15 = '#0b0b0c', LIGHT = 'rgba(255,186,96,.55),rgba(255,150,60,.16) 45%,rgba(11,11,12,0) 75%';
const seam = side => abs(`${side}:0;top:0;bottom:0;width:90px;background:linear-gradient(${side == 'right' ? 90 : 270}deg,rgba(255,160,70,0),rgba(255,170,80,.30))`) +
  abs(`${side}:0;top:0;bottom:0;width:3px;background:linear-gradient(180deg,rgba(255,214,150,.2),#ffd496 30%,#ffe6bf 50%,#ffd496 70%,rgba(255,214,150,.2));box-shadow:0 0 18px 4px rgba(255,170,80,.55)`);
const big15 = (n, l1, l2) => `${mid(300, `<div style="${SF(700, 118, '#f5f5f7')}">${n}</div>`)}${mid(450, `<div style="${SF(500, 21, '#f5f5f7')}">${l1}</div><div style="${SF(400, 15, '#a1a1a6', 'margin-top:8px')}">${l2}</div>`)}`;
const X15 = gate('15', 'Introducing', {
 C1out: () => `${bg(K15)}${abs('right:0;top:0;bottom:0;width:60px;background:linear-gradient(90deg,rgba(255,160,70,0),rgba(255,170,80,.16))')}
   ${abs('right:0;top:0;bottom:0;width:2px;background:#ffcf8f;box-shadow:0 0 12px 2px rgba(255,170,80,.5)')}
   ${mid(398, `<div style="${SF(500, 30, '#f5f5f7')}">Introducing</div>`)}
   ${mid(770, `<div style="${SF(400, 13, '#6e6e73')}">Diwali 2026</div>`)}`,
 Lout: () => `${bg(K15)}${seam('right')}${abs('right:44px;top:398px;text-align:right', `<div style="${SF(500, 25, '#f5f5f7')}">Cools your home.</div>`)}`,
 Rout: () => `${bg(K15)}${seam('left')}${abs('left:44px;top:398px', `<div style="${SF(500, 25, '#f5f5f7')}">Heats your water.</div>`)}`,
 Lin: () => `${bg(K15)}${sheetGlow(0, LIGHT)}${big15('16°', 'Cool air in every room.', 'Warm air too, up to 30°.')}`,
 C1in: () => `${bg(K15)}${sheetGlow(GL, LIGHT)}
   ${mid(262, `<div style="${SF(400, 17, '#a1a1a6')}">Introducing</div>`)}
   ${mid(300, `<img src="${WM_W}" style="width:270px">`)}
   ${mid(420, `<div style="${SF(500, 22, '#f5f5f7', 'line-height:1.35')}">One machine.<br>Both at the same time.</div>`)}
   ${mid(736, `<div style="${SF(400, 13.5, '#a1a1a6', 'line-height:1.45')}">Up to 40% less power than<br>a separate AC and geyser.</div>`)}`,
 C2in: () => `${bg(K15)}${sheetGlow(GL + GC, LIGHT)}${machine(560, 150, 'rgba(255,190,110,.18)')}`,
 Rin: () => `${bg(K15)}${sheetGlow(GL + 2 * GC, LIGHT)}${big15('55°', 'Hot water at every tap.', 'About 570 liters an hour, 5 TR.')}`,
 C2out: () => `${bg(K15)}${mid(372, `<img src="${WM_W}" style="width:120px;opacity:.9">`)}
   ${mid(424, `<div style="${SF(400, 14, '#ffc27a')}">Shubh Deepavali</div>`)}
   ${abs('left:40px;right:40px;bottom:40px;display:flex;gap:14px;align-items:center', `${qr(62, '#f5f5f7')}<div style="${SF(400, 11.5, '#86868b', 'line-height:1.5')}">See it work · <span style="color:#f5f5f7">jivoscs.com</span><br>Six models, 3–20 TR · Patent applied<br>3-year warranty on the outdoor unit</div>`)}`,
});
X15.notes = `<b>The idea:</b> an Apple keynote invitation. One word on the cover, <i>“Introducing”</i>, and nothing else, so you have to open it.<br><br>
 <b>The Diwali, the way Apple would do it:</b> no motif at all, only light, and it grows with every fold. The cover has a thread of warm light along its opening edge.
 Open it like a book and the two doors meet at a <b>line of light</b>, with the machine’s own line split across them: <i>“Cools your home. | Heats your water.”</i>
 Open the doors and the whole inside is lit: 16°, the name, the machine, 55°. Diwali is literally light over dark; this says it without a single diya.<br><br>
 <b>Look:</b> black, SF Pro, the product alone on light, specs as big numbers. The only colour is the warm light.<br><br>
 <b>Making:</b> one sheet, both sides, 3 creases, no die (straight cuts). On a dense black, a soft-touch or matte finish makes it feel like the box an iPhone comes in.`;
X15.blurb = 'Apple-keynote black. Cover: “Introducing”. The doors meet at a line of warm light, “Cools your home. | Heats your water.” Inside, the light fills everything. Diwali as light, nothing else.';

// ============================================================ 16 · "An introduction"
// If the Roys sent it: heavy cream cotton, engraved type, a family announcement, gilt edges. The only gold is the edge.
const P16 = '#f2ede3', I16 = '#1c1b19';
const paper16 = () => PRESS ? '' : bg(P16);     // the cream is the cotton stock itself: no ink
const gilt = () => PRESS ? '' : abs('left:0;right:0;top:0;height:3px;background:linear-gradient(90deg,#a9853d,#e3c37c,#a9853d)') + abs('left:0;right:0;bottom:0;height:3px;background:linear-gradient(90deg,#a9853d,#e3c37c,#a9853d)');
const sc16 = (t, px = 12.5, c = I16, extra = '') => `<div style="font-family:F;font-variation-settings:'opsz' 9;font-size:${px}px;letter-spacing:.34em;text-transform:uppercase;color:${c};${extra}">${t}</div>`;
const it16 = (t, px, extra = '') => `<div style="font-family:F;font-style:italic;font-variation-settings:'opsz' 72;font-size:${px}px;line-height:1.38;color:${I16};${extra}">${t}</div>`;
const X16 = gate('16', 'An introduction', {
 C1out: () => `${paper16()}${gilt()}${mid(392, sc16('An introduction', 14) + `<div style="width:36px;height:1px;background:${I16};margin:22px auto 0;opacity:.6"></div>`)}
   ${mid(770, sc16('Diwali · MMXXVI', 10, '#6b665d'))}`,
 Lout: () => `${paper16()}${gilt()}${abs('right:40px;top:398px;text-align:right', it16('It is our pleasure', 29))}`,
 Rout: () => `${paper16()}${gilt()}${abs('left:40px;top:398px', it16('to introduce', 29))}`,
 Lin: () => `${paper16()}${gilt()}${mid(150, sc16('The machine', 12))}
   ${abs('left:44px;right:40px;top:226px;text-align:center', it16('It cools every room<br>in the house,<br>and warms them<br>when the weather turns.<br><br>It heats the water<br>for every tap.<br><br>It does all of it at once,<br>from one quiet machine<br>outside the house,<br>with only water inside.', 18.5, 'line-height:1.55'))}
   ${mid(770, sc16('Patent applied', 10, '#6b665d'))}`,
 C1in: () => `${paper16()}${gilt()}${mid(300, `<img src="${WM_B}" style="width:250px;filter:brightness(0)">`)}
   ${mid(400, it16('a machine that cools the home<br>and heats its water,<br>at the same time', 20))}
   ${mid(560, `<div style="width:36px;height:1px;background:${I16};margin:0 auto;opacity:.5"></div>`)}
   ${mid(592, sc16('Mumbai · Diwali MMXXVI', 10.5, '#4a463f'))}`,
 C2in: () => `${paper16()}${gilt()}${abs(`left:52px;right:52px;top:150px;height:520px;border:1px solid #cfc6b5;background:${PRESS ? 'transparent' : '#efe9de'}`, machine(420, 50, 'rgba(0,0,0,0)'))}
   ${mid(700, it16('Plate I. &nbsp;AVITOR', 15, 'color:#4a463f'))}`,
 Rin: () => `${paper16()}${gilt()}${mid(150, sc16('Viewings', 12))}
   ${abs('left:48px;right:44px;top:214px;text-align:center', it16('Private viewings,<br>by appointment,<br>from Diwali.', 21))}
   ${mid(420, sc16('R.S.V.P.', 11.5))}
   ${abs('left:50%;top:460px;transform:translateX(-50%);width:96px;height:96px;padding:6px', '<img src="assets/qr_team.svg" style="width:100%;display:block">')}
   ${mid(580, it16('or call any of us', 15, 'color:#4a463f'))}
   ${mid(770, sc16('Shubh Deepavali', 10, '#6b665d'))}`,
 C2out: () => `${paper16()}${gilt()}${mid(740, `<img src="${WM_B}" style="width:84px;filter:brightness(0);opacity:.75">`)}`,
});
X16.notes = `<b>The idea:</b> if the Roys sent it. Not a brochure, an <b>announcement</b>, the way old money announces a wedding: heavy cream cotton, engraved type, nothing loud.<br><br>
 <b>How it reads:</b> the cover says only <i>“An introduction”</i>. Open it and the sentence runs across the two doors: <i>“It is our pleasure | to introduce”</i>.
 Part the doors and the name is in the middle, set like a wedding card, <i>“a machine that cools the home and heats its water, at the same time. Mumbai · Diwali MMXXVI”</i>,
 next to a catalogue plate of the machine. Left door: what it does, in sentences. Right door: private viewings, R.S.V.P.<br><br>
 <b>No names, no numbers.</b> No family names anywhere, and no spec figures: on a piece like this, 16° and 40% read like a bumper sticker on a Maybach.
 The figures belong on the website the QR opens, not on the card.<br><br>
 <b>The Diwali, Succession-style:</b> it’s only in the date line, and in <b>gilt edges</b>: the edges of the card painted gold, so it glints when it’s picked up. No gold anywhere else.<br><br>
 <b>Making:</b> 600 gsm cotton (or two sheets duplexed), letterpress or blind-engraved black, gilt edge painting. Wordmark in plain black for this one.`;
X16.spec = {
 title: 'AVITOR 16 · “An introduction” · printer specification',
 sub: 'Diwali 2026 gift-box insert · gatefold: the side panels fold in to meet in the middle, then it closes like a book',
 panels: [[0, GL, 'Left door'], [GL, GC, 'Centre left'], [GL + GC, GC, 'Centre right'], [GL + 2 * GC, GL, 'Right door']],
 foldNote: 'all three creases fold towards the inside (valley on side A)',
 rows: [
  ['Size', `Flat ${SHEET_W} × ${GH} mm, closed ${GC} × ${GH} mm. Doors ${GL} mm, centre panels ${GC} mm each, so the doors stop 2 mm short of the middle and don’t buckle.`],
  ['Stock', 'Cream / ecru 100% cotton board, 400–450 gsm (Lettra-type, soft and uncoated). The cream is the paper: there is no ink on any background.'],
  ['Print', 'Both sides. Type in black only (100% K). The machine plate on the centre-right panel in 4-colour. Digital (HP Indigo or similar) is fine; letterpress for the type, with a light impression, if the budget allows.'],
  ['Imposition', 'One-up on SRA3. Side B (outside) backs up to side A (inside): flip on the long edge. Pages 1–2 of this file.'],
  ['Cutting', 'Straight trims only, no die.'],
  ['Creasing', '3 creases on a creasing matrix at 103, 208 and 313 mm from the left edge of side A. All fold towards the inside.'],
  ['Edges', 'Gilt edges: gold edge-painting on all four edges after trimming, so it glints when picked up. The only gold on the piece.'],
  ['Folding', 'Fold the left and right doors in to meet at the centre, then fold in half on the centre crease, doors inside. Deliver folded.'],
  ['Fits', 'The Diwali gift box (120 × 228 mm inside, to be confirmed).'],
  ['Quantity', 'To be confirmed.'],
  ['Proof', 'One hard proof on the real stock, creased, folded and gilded, before the run.'],
  ['Contact', 'Dev Waghela · dev@jivoscs.com'],
 ],
 copy: `<b>Cover:</b> AN INTRODUCTION · DIWALI · MMXXVI &nbsp; <b>Doors:</b> It is our pleasure | to introduce<br>
  <b>Left:</b> THE MACHINE · It cools every room in the house, and warms them when the weather turns. It heats the water for every tap.
  It does all of it at once, from one quiet machine outside the house, with only water inside. · PATENT APPLIED<br>
  <b>Centre left:</b> AVITOR (wordmark) · a machine that cools the home and heats its water, at the same time · MUMBAI · DIWALI MMXXVI<br>
  <b>Centre right:</b> the machine · Plate I. AVITOR &nbsp; <b>Right:</b> VIEWINGS · Private viewings, by appointment, from Diwali. · R.S.V.P. · QR · or call any of us · SHUBH DEEPAVALI<br>
  <b>Back:</b> AVITOR (wordmark, small)`,
 open: `1. <b>The machine picture:</b> the current file is upscaled from a 471 px render. The plate needs a closed-machine render at least 1,300 px tall (300 dpi) before press.<br>
  2. <b>QR:</b> opens the team contacts page (contacts-page-rho.vercel.app). Switch it to card.jivoscs.com once that domain is live.<br>
  3. <b>Wordmark</b> printed in plain black, without the red and blue bars: confirm this is acceptable for the brand.<br>
  4. <b>Quantity</b> and the box’s inside size.`,
};
X16.blurb = 'If the Roys sent it: cream cotton, engraved type, gilt edges. Cover: “An introduction”. Doors: “It is our pleasure | to introduce”. Inside: AVITOR, set like a wedding card. No names, no numbers.';

// ============================================================ 17 · "Hello"
// White Apple product page, in the machine's own voice. The only Diwali: the full stop after "Hello" is a small warm glow.
const W17 = '#fbfbfa', I17 = '#1d1d1f', G17 = '#6e6e73';
const dot = s => `<span style="display:inline-block;width:${s}px;height:${s}px;border-radius:50%;background:radial-gradient(circle at 40% 40%,#ffd08a,#ff9f0a 60%,#e8700a);box-shadow:0 0 ${s}px ${s * 0.35}px rgba(255,159,10,.45);margin-left:${s * 0.25}px;vertical-align:baseline"></span>`;
const big17 = (n, l1, l2) => `${mid(250, `<div style="${SF(700, 112, I17)}">${n}</div>`)}${abs('left:44px;right:40px;top:400px;text-align:center', `<div style="${SF(500, 23, I17, 'line-height:1.3')}">${l1}</div><div style="${SF(400, 15, G17, 'line-height:1.45;margin-top:12px')}">${l2}</div>`)}`;
const X17 = gate('17', 'Hello', {
 C1out: () => `${bg(W17)}${mid(372, `<div style="${SF(700, 64, I17)}">Hello${dot(13)}</div>`)}`,
 Lout: () => `${bg(W17)}${abs('right:40px;top:398px;text-align:right', `<div style="${SF(500, 25, I17)}">I’m new around here.</div>`)}`,
 Rout: () => `${bg(W17)}${abs('left:40px;top:398px', `<div style="${SF(500, 25, I17)}">Let me show you<br>what I do.</div>`)}`,
 Lin: () => `${bg(W17)}${big17('16°', 'I cool every room.', 'Down to 16°. And when it’s cold,<br>I warm them, up to 30°.')}`,
 C1in: () => `${bg(W17)}${big17('55°', 'I heat your water.', 'With the heat I take out<br>of your rooms. About 570 liters<br>an hour from a 5 TR unit.')}`,
 C2in: () => `${bg('linear-gradient(180deg,#fbfbfa,#f0efec)')}${machine(540, 190, 'rgba(0,0,0,.05)')}
   ${mid(700, `<div style="${SF(500, 23, I17)}">At the same time.</div>`)}`,
 Rin: () => `${bg(W17)}${big17('40%', 'And I use less power.', 'Up to 40% less than a separate<br>AC and geyser.')}
   ${mid(640, `<div style="${SF(500, 21, I17)}">I’m</div>`)}${mid(676, `<img src="${WM_B}" style="width:200px">`)}`,
 C2out: () => `${bg(W17)}${mid(356, `<div style="${SF(500, 26, I17)}">Happy Diwali${dot(8)}</div>`)}
   ${mid(404, `<div style="${SF(400, 15, G17)}">From me, and the family that made me.</div>`)}
   ${abs('left:40px;right:40px;bottom:40px;display:flex;gap:14px;align-items:center', `${qr(62)}<div style="${SF(400, 11.5, G17, 'line-height:1.5')}">See me work · <span style="color:${I17}">jivoscs.com</span><br>Six models, 3–20 TR · Patent applied<br>3-year warranty on the outdoor unit</div>`)}`,
});
X17.notes = `<b>The idea:</b> the machine introduces itself, in its own voice, on a white Apple product page.<br><br>
 <b>How it reads:</b> the cover says <i>“Hello.”</i>. Who’s talking? Open it: <i>“I’m new around here. | Let me show you what I do.”</i> across the two doors.
 Part them: <b>16°</b> <i>I cool every room.</i> · <b>55°</b> <i>I heat your water.</i> · the machine, <i>At the same time.</i> · <b>40%</b> <i>And I use less power. I’m AVITOR.</i>
 Back: <i>“Happy Diwali. From me, and the family that made me.”</i><br><br>
 <b>The Diwali, Apple-style:</b> one detail. The full stop after <i>Hello</i> (and after <i>Happy Diwali</i>) is a small warm glow, a diya reduced to a dot.<br><br>
 <b>Making:</b> one sheet, white, both sides, 3 creases, no die. The glowing dot can be a single spot of fluorescent orange ink.`;
X17.blurb = 'White Apple, in the machine’s own voice. Cover: “Hello.” (the full stop is a small warm glow). Doors: “I’m new around here. | Let me show you what I do.” Inside: 16°, 55°, the machine, 40%.';

const GATE_POSES = id => [
 {label: '① In the box', two: () => `<div style="position:absolute;left:220px;top:70px;width:${mm(GC)}px;height:${mm(GH)}px;transform:rotate(-2deg);box-shadow:0 30px 60px rgba(0,0,0,.30),0 4px 10px rgba(0,0,0,.15)">${XS[id].root.B()}</div>`},
 {label: '② Open it like a book: the doors', a: {C2: 10, L: 178.6, R: 178.6}, shB: {L: .03, R: .0}, sh: {C2: .02}, x: 10, y: 120, sc: .98, rig: 'rotateX(12deg)'},
 {label: '③ Part the doors', a: {C2: 6, L: 58, R: 58}, sh: {L: .10, R: .08}, x: 222, y: 230, sc: .62, rig: 'rotateX(10deg)'},
];
XS = {'15': X15, '16': X16, '17': X17};
POSES = {'15': GATE_POSES('15'), '16': GATE_POSES('16'), '17': GATE_POSES('17')};
for (const x of Object.values(XS)) {x.pick = 2; x.ovScale = .9; x.ovX = 100; x.ovY = 210}
SET = {title: 'AVITOR gatefold', sub: 'One sheet, four tall panels, three vertical folds: the sides fold in to meet in the middle, then it closes like a book · draft',
       line: '15 Introducing (Apple keynote, light) · 16 An introduction (Succession, engraved) · 17 Hello (Apple white, the machine speaks)',
       ovTitle: 'three gatefolds, opened at the doors', ovH: 1020, ovNoteY: 880};
