// AVITOR experiments 12 / 13 / 14: four-panel pieces that are not rectangles, each with a surprise inside.
// Every piece is one sheet. Geometry in mm, artwork at 4 px per mm. Each piece is a tree of panels hinged
// to each other; avitor_x.html lays the tree out flat (die lines, print mock-ups) or folds it in 3D.
// A = the side printed first (as laid out flat), B = the other side, drawn as seen from side B.
const PX = 4;
const PRESS = new URLSearchParams(location.search).get('v') == 'press';   // printer file: paper colour and finishing are not printed
const C = {ivory: '#f6f0e4', ink: '#141210', gold: '#c9a25c', gold2: '#e7c88a', night: '#171936', red: '#8a1c19',
           mute: '#8b8378', rule: '#d9cfbf', blank: '#efe9dd'};
const abs = (css, html = '') => `<div style="position:absolute;${css}">${html}</div>`;
const k = (t, css = '') => `<div class="k" style="${css}">${t}</div>`;
const mid = (top, html, css = '') => abs(`left:0;right:0;top:${top}px;text-align:center;${css}`, html);
const bg = c => abs(`inset:0;background:${c}`);

// ---------------------------------------------------------------- drawn parts
// The outdoor unit seen straight on (for the pop-up's front face), w x h px.
function unitFront(w, h) {
 const cx = w * 0.5, cy = h * 0.33, r = w * 0.31;
 const rings = [1, .84, .68, .52, .36].map(f => `<circle cx="${cx}" cy="${cy}" r="${r * f}" fill="none" stroke="#9a9ea6" stroke-width="${f == 1 ? 2.2 : 1.4}"/>`).join('');
 const sp = [45, 135, 225, 315].map(a => `<line x1="${cx}" y1="${cy}" x2="${cx + Math.cos(a * Math.PI / 180) * r}" y2="${cy + Math.sin(a * Math.PI / 180) * r}" stroke="#9a9ea6" stroke-width="2"/>`).join('');
 return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" style="position:absolute;left:0;top:0;display:block">
  <defs><linearGradient id="uf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f1f0ec"/><stop offset="1" stop-color="#d9d7d1"/></linearGradient>
  <radialGradient id="ufan"><stop offset="0" stop-color="#5a5e66"/><stop offset="1" stop-color="#2f3238"/></radialGradient></defs>
  <rect x="0" y="0" width="${w}" height="${h}" fill="url(#uf)"/>
  <rect x="0" y="0" width="${w * 0.06}" height="${h}" fill="#000" opacity=".05"/><rect x="${w * 0.94}" y="0" width="${w * 0.06}" height="${h}" fill="#000" opacity=".08"/>
  <line x1="${w * 0.06}" y1="${h * 0.6}" x2="${w * 0.94}" y2="${h * 0.6}" stroke="#bdbab2" stroke-width="1.2"/>
  <circle cx="${cx}" cy="${cy}" r="${r * 1.04}" fill="url(#ufan)"/>${rings}${sp}<circle cx="${cx}" cy="${cy}" r="${r * 0.12}" fill="#b4b7bd"/>
  <image href="assets/logo_dark.svg" x="${w * 0.36}" y="${h * 0.72}" width="${w * 0.28}" height="${w * 0.06}"/>
  <rect x="${w * 0.1}" y="${h - 4}" width="${w * 0.14}" height="4" fill="#6f6c66"/><rect x="${w * 0.76}" y="${h - 4}" width="${w * 0.14}" height="4" fill="#6f6c66"/></svg>`}
const unitTop = (w, h) => abs('inset:0;background:linear-gradient(180deg,#e2e0db,#f4f3ef);box-shadow:inset 0 -2px 0 #cfccc5');
// A ₹1 coin, d px across.
const coin = d => `<svg width="${d}" height="${d}" viewBox="0 0 100 100" style="display:block">
 <defs><radialGradient id="cg" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#fbfbf9"/><stop offset=".55" stop-color="#c9c9c4"/><stop offset="1" stop-color="#8f8f8a"/></radialGradient></defs>
 <circle cx="50" cy="50" r="49" fill="url(#cg)" stroke="#86867f" stroke-width="1.5"/><circle cx="50" cy="50" r="41" fill="none" stroke="#a3a39d" stroke-width="1.2"/>
 <text x="50" y="66" text-anchor="middle" font-family="H" font-size="42" fill="#7c7c76">₹1</text><text x="50" y="65" text-anchor="middle" font-family="H" font-size="42" fill="#e9e9e5" opacity=".55">₹1</text></svg>`;
const machine = (h, bottom, glow = 'rgba(214,170,110,.32)') =>
  abs(`left:-60px;right:-60px;bottom:${bottom - 50}px;height:${h + 100}px;background:radial-gradient(ellipse 46% 48% at 50% 60%,${glow},rgba(0,0,0,0) 72%)`) +
  abs(`left:50%;bottom:${bottom - 12}px;width:${h * 0.6}px;height:22px;transform:translateX(-50%);border-radius:50%;background:radial-gradient(rgba(30,20,10,.45),rgba(30,20,10,0) 70%)`) +
  `<img src="assets/machine_closed.png" style="position:absolute;left:50%;bottom:${bottom}px;height:${h}px;transform:translateX(-50%)">`;
const qr = (s, b = '#fff') => `<div style="width:${s}px;height:${s}px;background:${b};border-radius:7px;padding:6px;flex:0 0 auto"><img src="assets/qr.svg" style="width:100%;display:block"></div>`;

// clip shapes: functions of (w, h) in px, returning an SVG path; m = mirrored (for side B)
const S = {
 arch: (w, h, hole) => {const r = w / 2; let d = `M0 ${h} L0 ${r} A${r} ${r} 0 0 1 ${w} ${r} L${w} ${h} Z`;
  if (hole) {const [hy, hr] = hole; d += ` M${r - hr} ${hy} A${hr} ${hr} 0 1 0 ${r + hr} ${hy} A${hr} ${hr} 0 1 0 ${r - hr} ${hy} Z`} return d},
 rectHole: (w, h, [x0, y0, x1, y1]) => `M0 0 H${w} V${h} H0 Z M${x0} ${y0} H${x1} V${y1} H${x0} Z`,
};
const mm = v => v * PX;
const sx = (d, f) => d.replace(/-?\d+(\.\d+)?/g, n => (+n * f).toFixed(1));     // scale a mm path to px
const edge = (d, w, h) => `<svg style="position:absolute;left:0;top:0" width="${w}" height="${h}"><path d="${d}" fill="none" stroke="rgba(231,200,138,.75)" stroke-width="5"/></svg>`;

// ============================================================ 12 · "Untie on Diwali night."
// A gift tag on the outside of the box: four arched panels folded like a fan, a cord through all four holes,
// so it can only be opened by untying it. Inside (side B), the four arches are four lit windows, and the
// strip stands on its own on a shelf for the rest of Diwali.
const TW = 72, TH = 150, HOLE = [16, 2.5];
const tagClip = (w, h) => S.arch(w, h, [mm(HOLE[0]), mm(HOLE[1])]);
const glowArch = (inner, label, big, line, dark = false) => `${bg(C.night)}
  ${abs(`left:32px;right:32px;top:96px;bottom:84px;border-radius:${(mm(TW) - 64) / 2}px ${(mm(TW) - 64) / 2}px 0 0;overflow:hidden;
     background:${dark ? 'radial-gradient(ellipse 80% 60% at 50% 78%,#2d3466,#14163a 75%)' : 'radial-gradient(ellipse 90% 70% at 50% 62%,#ffe2ad,#f6b768 52%,#d9772f 100%)'};
     box-shadow:0 0 40px rgba(255,180,90,${dark ? 0 : .35})`, inner)}
  ${abs('left:0;right:0;bottom:36px;text-align:center', k(label, `color:${C.gold2};font-size:10px`))}`;
const winText = (big, line) => `${mid(150, `<div style="font-family:H;font-size:62px;letter-spacing:-.03em;color:#4a2410">${big}</div>`)}
  ${mid(236, `<div style="font-family:F;font-style:italic;font-size:17px;line-height:1.35;color:#5a2e12">${line}</div>`)}`;
const X12 = {
 id: '12', name: 'Untie on Diwali night.', sheet: [288, 150],
 root: {id: 'T1', w: TW, h: TH, clip: tagClip,
  A: () => `${bg(C.ivory)}
   ${mid(118, k('To', `color:${C.mute};font-size:10px`))}
   ${mid(140, `<div style="font-family:F;font-style:italic;font-size:22px;color:${C.ink}">Rajesh ji<br>&amp; family</div>`)}
   ${abs('left:26px;right:26px;top:290px;text-align:center;border-top:1px solid ' + C.rule + ';padding-top:30px',
      `<div style="font-family:F;font-size:21px;line-height:1.35;color:#2f2822">Untie on<br>Diwali night,<br>once the lamps<br>are lit.</div>`)}
   ${mid(548, k('From all of us', `color:${C.gold};font-size:9.5px`))}`,
  B: () => glowArch(`${machine(250, 38, 'rgba(120,150,255,.28)')}
     ${mid(28, `<img src="assets/logo_white.svg" style="width:150px">`)}`, 'And outside', '', '', true) +
     mid(500, `<div style="font-size:11px;line-height:1.4;color:#cfd3ea">One machine doing all of it,<br>on up to 40% less power.</div>`),
  kids: [{hinge: 'left', node: {id: 'T2', w: TW, h: TH, clip: tagClip,
   A: () => `${bg(C.ivory)}${abs('left:30px;right:24px;top:250px', `<div style="font-family:F;font-size:23px;line-height:1.38;color:#2f2822">Every Diwali, every window in the house is lit.</div>`)}`,
   B: () => glowArch(winText('55°', 'Hot water<br>for the<br>morning snan'), 'Bathroom'),
   kids: [{hinge: 'left', node: {id: 'T3', w: TW, h: TH, clip: tagClip,
    A: () => `${bg(C.ivory)}${abs('left:30px;right:24px;top:250px', `<div style="font-family:F;font-size:23px;line-height:1.38;color:#2f2822">Behind each one, someone wants it a little different.</div>
      <div style="font-family:H;font-size:15px;color:${C.ink};margin-top:28px">Turn it over &nbsp;↻</div>`)}`,
    B: () => glowArch(winText('30°', 'Warm air,<br>because Dadi<br>is always cold'), 'Dadi’s room'),
    kids: [{hinge: 'left', node: {id: 'T4', w: TW, h: TH, clip: tagClip,
     A: () => `${bg(C.ivory)}
      ${mid(150, `<img src="assets/logo_dark.svg" style="width:170px">`)}
      ${mid(196, `<div style="font-family:F;font-style:italic;font-size:15px;color:#3a3129">Shubh Deepavali</div>`)}
      ${abs('left:28px;right:24px;top:380px', `<div style="display:flex;gap:10px;align-items:center">${qr(64)}<div style="font-size:10.5px;line-height:1.45;color:#5d564c">See it work<br><b style="font-family:L;color:${C.ink}">jivoscs.com</b></div></div>
        <div style="font-size:9.5px;line-height:1.5;color:${C.mute};margin-top:16px">Six models, 3–20 TR<br>Patent applied<br>3-year warranty, outdoor unit</div>`)}`,
     B: () => glowArch(winText('16°', 'Cool air,<br>for whoever<br>is boiling'), 'Bedroom')}}]}}]}}]},
 die: {cut: 'M0 150 L0 36 A36 36 0 0 1 72 36 A36 36 0 0 1 144 36 A36 36 0 0 1 216 36 A36 36 0 0 1 288 36 L288 150 Z',
       holes: [0, 1, 2, 3].map(i => [36 + 72 * i, HOLE[0], HOLE[1]]),
       fold: [[72, 36, 72, 150], [144, 36, 144, 150], [216, 36, 216, 150]]},
 notes: `<b>Where it lives:</b> not inside the box with thirty other things, but tied <b>on</b> it, on the ribbon. It’s the first thing anyone touches.<br><br>
  <b>The surprise:</b> four arched panels folded like a fan, a gold cotton cord through all four holes. It can’t be read until it’s untied, like the gift itself.
  The tag says <i>“Untie on Diwali night, once the lamps are lit.”</i> So it gets opened on the night, with the family around.<br><br>
  <b>Inside:</b> the four arches become <b>four lit windows</b> of one home. Bedroom 16°, Dadi’s room 30°, bathroom 55°, and outside, the machine doing all of it.
  Folded as a zig-zag, it <b>stands on its own</b>, so it stays on the shelf next to the diyas for the rest of Diwali.<br><br>
  <b>The Diwali hint</b> is light in windows and the moment of untying. No diya, no star, no pattern.<br><br>
  <b>Making:</b> one sheet, both sides printed, one die (outline, 4 holes, 3 creases), cord tied by hand. Closed 72 × 150 mm.`,
};

// ============================================================ 13 · "Shagun."
// A shagun lifafa folded from one sheet (four rounded flaps, no glue, the top flap tucks in), with a real
// ₹1 coin inside. You feel the coin before you open it. Every flap you open says one more thing.
const X13 = {
 id: '13', name: 'Shagun.', sheet: [158, 294],
 root: {id: 'Bd', w: 80, h: 140,
  A: () => `${bg(C.ivory)}
   ${mid(70, k('Shubh Deepavali', `color:${C.gold}`))}
   ${mid(120, `<div style="font-family:F;font-size:21px;line-height:1.3;color:${C.ink}">This one is<br>for luck.</div>`)}
   ${abs('left:50%;top:206px;transform:translateX(-50%);width:84px;height:84px;border-radius:50%;background:radial-gradient(rgba(0,0,0,.07),rgba(0,0,0,0) 70%);', '')}
   ${mid(330, `<div style="font-family:F;font-size:21px;line-height:1.3;color:${C.ink}">The rest, AVITOR<br>saves for you.<br>Every month.</div>`)}
   ${mid(436, `<div style="font-size:11px;line-height:1.45;color:#6f685e">Up to 40% less power than<br>a separate AC and geyser.</div>`)}
   ${mid(500, `<img src="assets/logo_dark.svg" style="width:120px">`)}`,
  B: () => `${bg(C.red)}${abs('inset:14px;border:1px solid rgba(231,200,138,.5)')}
   ${mid(214, `<div style="font-family:F;font-style:italic;font-size:34px;line-height:1.15;color:#f6ead6">Shubh<br>Deepavali</div>`)}
   ${mid(318, `<div style="width:26px;height:1px;background:${C.gold2};margin:0 auto 18px"></div><div style="font-family:F;font-size:15px;color:#f0dfc4">for Rajesh ji<br>&amp; family</div>`)}`,
  kids: [
   {hinge: 'bottom', node: {id: 'Tp', w: 80, h: 92, clip: (w, h) => sx('M2 92 C4 40 22 2 40 2 C58 2 76 40 78 92 Z', PX),
    A: () => `${bg(C.ivory)}${mid(150, `<div style="font-family:F;font-size:19px;line-height:1.38;color:#2f2822">Every lifafa<br>carries one rupee<br>more than it needs.</div>`)}`,
    B: () => `${bg(C.red)}${edge(sx('M2 92 C4 40 22 2 40 2 C58 2 76 40 78 92', PX), 320, 368)}${abs('left:50%;top:40px;transform:translateX(-50%) rotate(180deg);width:96px;height:96px;border-radius:50%;background:#f3e6cf;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:inset 0 0 0 3px #e2cfa9',
       `<div style="font-family:H;font-size:30px;color:${C.red};line-height:1">₹1</div><div style="font-family:L;font-size:8.5px;letter-spacing:.2em;color:${C.red};margin-top:5px">INSIDE</div>`)}`}},
   {hinge: 'top', node: {id: 'Bm', w: 80, h: 62, clip: (w, h) => sx('M2 0 C4 30 20 60 40 60 C60 60 76 30 78 0 Z', PX),
    A: () => `${bg(C.ivory)}${mid(26, `<div style="font-family:H;font-size:16px;color:${C.ink}">₹101 · ₹501 · ₹1,001</div>`)}
      ${mid(64, `<div style="font-family:F;font-style:italic;font-size:15px;line-height:1.35;color:#3a3129">The extra one is for luck,<br>so the giving never stops.</div>`)}`,
    B: () => bg(C.red) + edge(sx('M2 0 C4 30 20 60 40 60 C60 60 76 30 78 0', PX), 320, 248)}},
   {hinge: 'right', node: {id: 'Lf', w: 39, h: 140, clip: (w, h) => sx('M39 4 C22 6 2 24 2 70 C2 116 22 134 39 136 Z', PX), clipB: (w, h) => sx('M0 4 C17 6 37 24 37 70 C37 116 17 134 0 136 Z', PX),
    A: () => `${bg(C.ivory)}${abs('left:30px;right:10px;top:206px', `<div style="font-family:F;font-size:20px;line-height:1.2;color:${C.ink}">Cools<br>your<br>home.</div><div style="font-size:10px;line-height:1.4;color:${C.mute};margin-top:10px">Cool air,<br>down to 16 °C</div>`)}`,
    B: () => bg(C.red) + edge(sx('M0 4 C17 6 37 24 37 70 C37 116 17 134 0 136', PX), 156, 560)}},
   {hinge: 'left', node: {id: 'Rt', w: 39, h: 140, clip: (w, h) => sx('M0 4 C17 6 37 24 37 70 C37 116 17 134 0 136 Z', PX), clipB: (w, h) => sx('M39 4 C22 6 2 24 2 70 C2 116 22 134 39 136 Z', PX),
    A: () => `${bg(C.ivory)}${abs('left:14px;right:22px;top:206px;text-align:right', `<div style="font-family:F;font-size:20px;line-height:1.2;color:${C.ink}">Heats<br>your<br>water.</div><div style="font-size:10px;line-height:1.4;color:${C.mute};margin-top:10px">Hot water,<br>up to 55 °C</div>`)}`,
    B: () => bg(C.red) + edge(sx('M39 4 C22 6 2 24 2 70 C2 116 22 134 39 136', PX), 156, 560)}},
  ]},
 coin: {x: 40, y: 62, d: 20},            // mm, on the body's inside: a real ₹1 coin on a removable glue dot
 die: {cut: 'M39 92 L41 92 C43 40 61 2 79 2 C97 2 115 40 117 92 L119 92 L119 96 C136 98 156 116 156 162 C156 208 136 226 119 228 L119 232 L117 232 C115 262 99 292 79 292 C59 292 43 262 41 232 L39 232 L39 228 C22 226 2 208 2 162 C2 116 22 98 39 96 Z',
       fold: [[41, 92, 117, 92], [41, 232, 117, 232], [39, 96, 39, 228], [119, 96, 119, 228]]},
 notes: `<b>The Diwali hint is the object itself.</b> Everyone in India knows a shagun lifafa, and everyone knows the rule: ₹101, never ₹100. The extra rupee is for luck,
  so the giving never ends. So this one comes with <b>a real ₹1 coin</b> inside. You feel it through the paper before you open it, and the seal says <b>“₹1 inside”</b>.<br><br>
  <b>Out of the rectangle:</b> it’s one sheet with four rounded flaps (no triangles, no glue). The top flap tucks under the bottom one. Every flap you open says one more thing:
  <i>“Every lifafa carries one rupee more than it needs.”</i> → <i>“The extra one is for luck, so the giving never stops.”</i> → <i>Cools your home. Heats your water.</i> → the coin,
  <i>“This one is for luck. The rest, AVITOR saves for you. Every month.”</i><br><br>
  <b>Why it lands:</b> a shagun means a blessing that keeps growing. Up to 40% less power, every month, is exactly that. It’s a joke and a true claim at once.<br><br>
  <b>Making:</b> one sheet, both sides, one die. Coin on a removable glue dot, ₹1 + about ₹0.50 a piece. Closed 80 × 140 mm, a real lifafa size.`,
};

// ============================================================ 14 · "Lift slowly."
// One sheet, printed on one side only. Lift the cover and the machine stands up out of the fold (a cut-and-fold
// pop-up, no glue). The two outer panels fold behind and hide the cuts, and become the front and back covers.
const X14 = {
 id: '14', name: 'Lift slowly.', sheet: [100, 296], oneSided: true,
 root: {id: 'P2', w: 100, h: 74, clip: (w, h) => S.rectHole(w, h, [mm(30), mm(26), mm(70), h + 1]),
  A: () => `${bg('linear-gradient(180deg,#efe6d6,#f7f1e6)')}
   ${abs('left:0;right:0;bottom:-40px;height:260px;background:radial-gradient(ellipse 34% 60% at 50% 100%,rgba(240,170,90,.45),rgba(240,170,90,0) 75%)')}
   ${mid(30, k('Shubh Deepavali', `color:${C.gold};font-size:9.5px`))}
   ${mid(52, `<div style="font-family:F;font-size:17px;color:#3a3129">Every Diwali, something new comes home.</div>`)}`,
  B: () => bg(C.blank),
  kids: [
   {hinge: 'bottom', node: {id: 'P1', w: 100, h: 74,
    A: () => `${bg(C.night)}${abs('left:0;right:0;bottom:0;height:140px;background:radial-gradient(ellipse 60% 70% at 50% 100%,rgba(240,170,90,.32),rgba(0,0,0,0) 75%)')}
     ${mid(44, k('A Diwali surprise', `color:${C.gold2};font-size:9.5px`))}
     ${mid(108, `<div style="font-family:F;font-size:40px;color:#f3e9d8">Lift slowly.</div>`)}
     ${mid(178, `<div style="font-size:12px;color:#b9b3c6">Something new is coming home.</div>`)}
     ${mid(250, `<div style="font-family:H;font-size:18px;color:${C.gold2}">↑</div>`)}`,
    B: () => bg(C.blank)}},
   {hinge: 'top', x: 30, y: 26, node: {id: 'Bx', w: 40, h: 22, A: () => unitTop(), B: () => bg(C.blank),
    kids: [{hinge: 'top', node: {id: 'Fr', w: 40, h: 48, A: () => unitFront(mm(40), mm(48)), B: () => bg(C.blank)}}]}},
   {hinge: 'top', node: {id: 'P3', w: 100, h: 74, clip: (w, h) => S.rectHole(w, h, [mm(30), -1, mm(70), mm(22)]),
    A: () => `${bg('linear-gradient(180deg,#f3ead9,#f7f1e6)')}
     ${abs('left:0;right:0;top:-60px;height:240px;background:radial-gradient(ellipse 40% 50% at 50% 30%,rgba(240,170,90,.40),rgba(240,170,90,0) 75%)')}
     ${mid(140, `<div style="font-family:F;font-size:23px;color:${C.ink}">This year, it’s ours.</div>`)}
     ${mid(184, `<img src="assets/logo_dark.svg" style="width:170px">`)}
     ${mid(234, `<div style="font-size:12px;color:#5d564c">Cools your home. Heats your water.</div>`)}
     ${mid(260, `<div style="font-size:9.5px;color:${C.mute}">Up to 40% less power · Patent applied</div>`)}`,
    B: () => bg(C.blank),
    kids: [{hinge: 'top', node: {id: 'P4', w: 100, h: 74,
     A: () => `<div style="position:absolute;inset:0;transform:rotate(180deg)">${bg(C.ivory)}
       ${abs('left:36px;right:36px;top:46px', `<div style="font-family:F;font-style:italic;font-size:18px;line-height:1.4;color:#2f2822">May your home stay cool, your water warm, and your Diwali bright.</div>`)}
       ${abs('left:36px;right:36px;bottom:34px;display:flex;gap:12px;align-items:center', `${qr(62)}<div style="font-size:10.5px;line-height:1.45;color:#5d564c">See it work · <b style="font-family:L;color:${C.ink}">jivoscs.com</b><br>Six models, 3–20 TR · 3-year warranty<br>on the outdoor unit · From all of us</div>`)}</div>`,
     B: () => bg(C.blank)}}]}},
  ]},
 die: {cut: 'M0 0 H100 V296 H0 Z', slits: [[30, 100, 30, 170], [70, 100, 70, 170]],
       fold: [[0, 74, 100, 74], [0, 148, 30, 148], [70, 148, 100, 148], [0, 222, 100, 222], [30, 100, 70, 100], [30, 170, 70, 170]],
       mountain: [[30, 122, 70, 122]]},
 notes: `<b>The surprise is physical:</b> the cover says <i>“Lift slowly. Something new is coming home.”</i> Lift it, and the AVITOR unit <b>stands up out of the fold</b>, closed, in front of a warm glow.
  Floor: <i>“This year, it’s ours.”</i><br><br>
  <b>The Diwali hint</b> is a true one: Diwali (Dhanteras) is when every Indian family brings something new home. The line says it; the warm light says the rest.
  No diyas drawn, no stars, no pattern.<br><br>
  <b>Out of the rectangle:</b> it opens into a small 3D scene on the desk and stays standing. People leave pop-ups open.<br><br>
  <b>Cheapest of the three:</b> one sheet, <b>printed on one side only</b>, one die (2 slits, 7 creases), no glue. The two outer panels fold behind and hide the cuts, and they become the front and back covers.
  Closed 100 × 74 mm; the machine stands 48 mm tall.`,
};

var XS = {'12': X12, '13': X13, '14': X14};
var SET = {title: 'AVITOR experiments', sub: 'One sheet, four panels, not a rectangle · a surprise inside · draft',
             line: '12 a gift tag you untie · 13 a shagun lifafa with a real ₹1 coin · 14 a machine that stands up when you lift the cover'};
X12.blurb = 'Tied on the outside of the box. Untie it on Diwali night and it stands up as four lit windows: 16°, 30°, 55°, and the machine outside.';
X13.blurb = 'Every lifafa has one rupee more than it needs. This one has a real coin: “This one is for luck. The rest, AVITOR saves for you. Every month.”';
X14.blurb = '“Lift slowly. Something new is coming home.” The AVITOR unit stands up out of the fold. Printed on one side only: the cheapest of the three.';
X13.ovScale = .68;

// the three moments for each piece (folded in 3D by avitor_x.html; uses its helpers at call time)
var POSES = {
 '12': [
  {label: '① On the box, tied', two: () => {
    const T = X.root, w = mm(T.w), h = mm(T.h);
    return `<div style="position:absolute;left:0;top:0;width:860px;height:1000px;overflow:hidden">
     <div style="position:absolute;left:-40px;top:-40px;width:620px;height:520px;background:linear-gradient(135deg,#8a1c19,#5e1210);box-shadow:0 30px 60px rgba(0,0,0,.25)"></div>
     <div style="position:absolute;left:250px;top:-40px;width:56px;height:520px;background:linear-gradient(90deg,#b88a3e,#e7c88a 50%,#b88a3e)"></div>
     <svg style="position:absolute;left:0;top:0" width="860" height="1000"><path d="M278 380 C300 420, 360 430, 392 ${300 + mm(HOLE[0])}" fill="none" stroke="#d9b56a" stroke-width="5"/>
      <path d="M278 380 C250 430, 330 460, 404 ${300 + mm(HOLE[0])}" fill="none" stroke="#c9a25c" stroke-width="5"/></svg>
     <div style="position:absolute;left:${400 - w / 2}px;top:300px;width:${w}px;height:${h}px;transform:rotate(-6deg);transform-origin:50% ${mm(HOLE[0])}px;filter:drop-shadow(0 22px 30px rgba(0,0,0,.28))">
      <div style="position:absolute;inset:0;${clipCss(T.clip(w, h))}">${T.A()}</div></div>
     <svg style="position:absolute;left:0;top:0;filter:drop-shadow(0 2px 2px rgba(0,0,0,.35))" width="860" height="1000">
      <path d="M278 200 C300 250, 372 300, 398 ${300 + mm(HOLE[0]) - 6}" fill="none" stroke="#e2c27c" stroke-width="5" stroke-linecap="round"/>
      <path d="M278 200 C262 270, 330 330, 392 ${300 + mm(HOLE[0]) + 4}" fill="none" stroke="#c9a25c" stroke-width="5" stroke-linecap="round"/>
      <circle cx="278" cy="200" r="9" fill="#d9b56a"/></svg></div>`}},
  {label: '② Untied, opening', a: {T2: -100, T3: 100, T4: -100}, sh: {T2: .12, T3: .05, T4: .14}, x: 40, y: 170, rig: 'rotateX(8deg) rotateY(-14deg)', origin: '0 50%', sc: .9},
  {label: '③ Turned over: four lit windows, standing', a: {T2: -42, T3: 42, T4: -42}, shB: {T1: 0, T2: .1, T3: 0, T4: .1}, x: 1010, y: 230, rig: 'rotateX(6deg) rotateY(180deg)', origin: '0 50%', sc: .82},
 ],
 '13': [
  {label: '① In the box: the front, and the back with its seal', two: () => {
    const B = X.root;
    return `<div style="position:absolute;left:40px;top:150px;width:${mm(80)}px;height:${mm(140)}px;filter:drop-shadow(0 26px 34px rgba(0,0,0,.28))">${B.B()}</div>
     <div style="position:absolute;left:400px;top:80px;width:520px;height:800px">${fold3d({a: {Lf: 178.6, Rt: 178.8, Bm: 177.6, Tp: 176.4}, shB: {Lf: .22, Rt: .22, Bm: .1, Tp: 0}, x: 30, y: 70, rig: 'rotateZ(4deg)'}, 520, 800)}</div>`}},
  {label: '② The top flap: the first line', a: {Lf: 178.6, Rt: 178.8, Bm: 150, Tp: 8}, sh: {Bm: .08}, x: 300, y: 400, rig: 'rotateX(16deg) rotateZ(-3deg)'},
  {label: '③ All open: the coin', a: {Lf: 14, Rt: 14, Bm: 12, Tp: 10}, x: 330, y: 330, sc: .88, rig: 'rotateX(22deg) rotateZ(-4deg)', sh: {Lf: .05, Rt: .03}},
 ],
 '14': [
  {label: '① In the box', two: () => `<div style="position:absolute;left:30px;top:340px;width:${mm(100)}px;height:${mm(74)}px;transform:rotate(-3deg);box-shadow:0 26px 40px rgba(0,0,0,.28)">${X.root.kids[0].node.A()}</div>`},
  {label: '② Lift: it starts to stand', a: {P1: -180, P3: 45, Bx: 45, Fr: -45, P4: -180}, hide: ['P1', 'P4'], x: 170, y: 170, sc: 1.3, origin: '50% 100%', rig: 'rotateX(-14deg) rotateY(-24deg) rotateX(45deg)', sh: {Fr: .04, Bx: .0}, persp: 2200},
  {label: '③ Open: it stands on the desk', a: {P1: -180, P3: 90, Bx: 90, Fr: -90, P4: -180}, hide: ['P1', 'P4'], x: 170, y: 140, sc: 1.3, origin: '50% 100%', rig: 'rotateX(-20deg) rotateY(-24deg)', sh: {Fr: 0, Bx: 0, P3: 0}, persp: 2200},
 ],
};


