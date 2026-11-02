// AVITOR tri-fold drafts 09 / 10 / 11: artwork for every face, drawn at 4 px per mm (210 mm tall = 840 px).
// One A4 sheet (297 x 210 mm), letter fold: L folds over R, R tucks in over M. Faces are drawn as printed, so
// the outside sheet reads R-out | M-out | L-out and the inside sheet L-in | M-in | R-in.
// Used by avitor_trifold.html (review boards, 3D views, print-at-home A4 mock-ups).
const PX = 4, HMM = 210, HP = HMM * PX;
const C = {ivory: '#f5f0e6', paper: '#f7f2e9', ink: '#141210', night: '#16120e', gold: '#c9a25c', hot: '#e0782f',
           cool: '#3d8fd6', green: '#2fa37a', mute: '#8b8378', rule: '#d9cfbf'};
const k = (t, css = '') => `<div class="k" style="${css}">${t}</div>`;
const abs = (css, html) => `<div style="position:absolute;${css}">${html}</div>`;
const center = (top, html, css = '') => abs(`left:0;right:0;top:${top}px;text-align:center;${css}`, html);
const machine = (h, bottom, glow = true) =>
  (glow ? abs(`left:-80px;right:-80px;bottom:${bottom - 60}px;height:${h + 120}px;background:radial-gradient(ellipse 48% 50% at 50% 60%,rgba(214,170,110,.32),rgba(214,170,110,0) 72%)`, '') : '') +
  abs(`left:50%;bottom:${bottom - 14}px;width:${h * 0.62}px;height:26px;transform:translateX(-50%);border-radius:50%;background:radial-gradient(rgba(60,40,20,.42),rgba(60,40,20,0) 70%)`, '') +
  `<img src="assets/machine_closed.png" style="position:absolute;left:50%;bottom:${bottom}px;height:${h}px;transform:translateX(-50%)">`;
const qr = (s, bg = '#fff') => `<div style="width:${s}px;height:${s}px;background:${bg};border-radius:7px;padding:6px;flex:0 0 auto"><img src="assets/qr.svg" style="width:100%;display:block"></div>`;
const FACTS = 'Six models, 3–20 TR · Patent applied<br>3-year warranty on the outdoor unit · Only water inside your home';

// ============================================================ 09 · "One machine. One sheet."
// Concept 08's story (the chosen one) without the sleeve: the cover is 15 mm short, so the
// tucked panel shows as a thin ivory edge with three dots, the way the pull card's flap did.
const D09 = {
 id: '09', name: 'One machine. One sheet.', W: {L: 90, M: 105, R: 102},
 Lout: () => `<div style="position:absolute;inset:0;background:${C.night}"></div>
  ${abs('inset:0;background:radial-gradient(ellipse 30% 60% at 104% 50%,rgba(231,170,90,.30),rgba(231,170,90,.06) 60%,rgba(0,0,0,0) 80%)', '')}
  ${center(52, `<div style="font-family:L;font-size:18px;line-height:1.45;color:#f1e8d8">We are introducing<br>a machine which</div>`)}
  ${center(370, `<div style="font-family:F;font-size:29px;line-height:1.3;color:#efe6d6">This Diwali,<br>we made<br>something.</div>
     <div style="width:28px;height:1px;background:${C.gold};margin:26px auto 0"></div>`)}
  ${center(770, k('Shubh Deepavali', `color:${C.gold}`))}`,
 Rout: () => `<div style="position:absolute;inset:0;background:${C.ivory}"></div>
  ${abs('left:0;width:340px;top:300px;text-align:center', `<div style="font-family:H;font-size:34px;line-height:1.12;letter-spacing:-.02em;color:${C.ink}">Are you<br>getting it?</div>
     <div style="font-size:13px;color:${C.mute};margin-top:22px">Open the last fold &nbsp;→</div>`)}
  ${abs('right:0;width:60px;top:0;bottom:0;border-left:1px solid #e6dccb;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px',
     [C.hot, C.cool, C.gold].map(c => `<i style="display:block;width:10px;height:10px;border-radius:50%;background:${c}"></i>`).join(''))}`,
 Lin: () => {
  const B = [['Heats.', C.hot, 'Hot water to 55 °C.<br>Warm air to 30 °C.'], ['Chills.', C.cool, 'Cool air in every room,<br>down to 16 °C.'], ['Saves power.', C.gold, 'Up to 40% less than a<br>separate AC and geyser.']];
  return `<div style="position:absolute;inset:0;background:${C.ivory}"></div>
  ${abs('left:30px;right:26px;top:226px', B.map(([w, c, t]) => `<div style="border-top:1px solid ${C.rule};padding:20px 0 22px">
     <div style="font-family:H;font-size:34px;letter-spacing:-.02em;color:${C.ink};display:flex;align-items:center;gap:12px"><i style="display:block;width:9px;height:9px;border-radius:50%;background:${c}"></i>${w}</div>
     <div style="font-size:12.5px;line-height:1.45;color:#6f685e;margin:8px 0 0 21px">${t}</div></div>`).join('') + `<div style="border-top:1px solid ${C.rule}"></div>`)}`},
 Min: () => `<div style="position:absolute;inset:0;background:${C.ivory}"></div>
  ${center(262, `<div style="font-family:H;font-size:30px;letter-spacing:-.01em;color:${C.ink}">That’s one machine.</div>`)}
  ${center(330, `<img src="assets/logo_dark.svg" style="width:300px">`)}
  ${abs('left:52px;right:52px;top:452px;text-align:center', `<div style="font-family:F;font-size:17px;line-height:1.55;color:#3a3129">It cools every room and heats your water, at the same time, on up to 40% less power.</div>`)}
  ${center(770, k('Patent applied', `color:${C.mute};font-size:10px`))}`,
 Rin: () => `<div style="position:absolute;inset:0;background:${C.ivory};overflow:hidden">${machine(520, 150)}</div>`,
 Mout: () => {
  const S = [['16 °C', 'Cool air, down to'], ['30 °C', 'Warm air, up to'], ['55 °C', 'Hot water, up to'], ['7 °C', 'Chilled water'],
             ['570 L', 'Hot water an hour, 5 TR'], ['40%', 'Less power, up to'], ['6', 'Models, 3 to 20 TR'], ['3 yrs', 'Warranty, outdoor unit']];
  return `<div style="position:absolute;inset:0;background:${C.night}"></div>
  ${abs('left:40px;right:40px;top:58px;color:#efe6d6', `<div style="font-family:F;font-style:italic;font-size:21px;line-height:1.42">May your home stay cool,<br>your water warm,<br>and your Diwali bright.</div>
    <div class="k" style="color:${C.gold};margin-top:40px">The numbers</div>
    <div style="display:grid;grid-template-columns:1fr 1fr;column-gap:22px;margin-top:8px">${S.map(([a, b]) => `
     <div style="border-top:1px solid #3a3229;padding:12px 0 13px"><div style="font-family:H;font-size:28px;letter-spacing:-.01em">${a}</div><div style="font-size:11.5px;color:#a69c8d;margin-top:3px">${b}</div></div>`).join('')}</div>`)}
  ${abs('left:40px;right:40px;bottom:40px;display:flex;gap:14px;align-items:center', qr(70, '#efe6d6') + `<div style="font-size:12px;line-height:1.55;color:#cfc4b2">See it work<br><span style="font-family:L;letter-spacing:.05em;color:#efe6d6">www.jivoscs.com</span></div>
    <img src="assets/logo_white.svg" style="width:92px;margin-left:auto;opacity:.9">`)}`},
};

// ============================================================ 10 · "Who changed the AC?"
// The four locked numbers are four people in one home. Each opening is the next voice.
const voice = (who, num, color, line, aside = '') => `<div style="padding:0 34px">
  ${k(who, `color:${C.mute};font-size:10.5px`)}
  <div style="font-family:H;font-size:112px;line-height:1;letter-spacing:-.04em;margin-top:6px;background:linear-gradient(90deg,${color[0]},${color[1]});-webkit-background-clip:text;color:transparent">${num}</div>
  <div style="font-family:F;font-style:italic;font-size:20px;line-height:1.4;color:#2f2822;margin-top:12px">${line}</div>
  ${aside ? `<div style="font-size:12.5px;color:${C.mute};margin-top:10px">${aside}</div>` : ''}</div>`;
const COOL2 = ['#7cc0ff', '#2f74d0'], WARM2 = ['#f2b25a', '#e07a2f'], HOT2 = ['#f08a3c', '#d4472c'], GREEN2 = ['#3fbf8f', '#1f8f6b'];
const D10 = {
 id: '10', name: 'Who changed the AC?', W: {L: 100, M: 100, R: 97},
 Lout: () => `<div style="position:absolute;inset:0;background:${C.paper}"></div>
  ${center(56, k('A Diwali at home', `color:${C.mute}`))}
  ${abs('left:64px;top:262px;width:272px;height:272px;background:linear-gradient(160deg,#f7e9a8,#efd987);transform:rotate(-3.5deg);box-shadow:0 14px 22px rgba(60,45,10,.16),0 2px 4px rgba(60,45,10,.12)',
     abs('left:26px;right:20px;top:46px', `<div style="font-family:HW;font-size:25px;line-height:1.62;color:#1d2a52">Nobody touch<br>the AC.</div><div style="font-family:HW;font-size:21px;color:#1d2a52;margin-top:22px;text-align:right">— Papa</div>`))}
  ${center(770, k('Shubh Deepavali', `color:${C.gold}`))}`,
 Lin: () => `<div style="position:absolute;inset:0;background:${C.ivory}"></div>
  ${abs('left:0;right:0;top:92px', voice('Riya, 15', '16°', COOL2, '“It’s boiling in here.<br>Sixteen, please.”'))}
  ${abs('left:34px;right:34px;top:418px;border-top:1px solid ' + C.rule, '')}
  ${abs('left:0;right:0;top:470px', voice('Dadi, 78', '30°', WARM2, '“I’m freezing. Someone<br>make my room warm.”'))}`,
 Rout: () => `<div style="position:absolute;inset:0;background:${C.ivory}"></div>
  ${abs('left:0;right:0;top:92px', voice('Mummy', '55°', HOT2, '“The Diwali snan is at six.<br>Who is switching on<br>the geyser?”', '(She has asked four times.)'))}
  ${abs('left:34px;right:34px;bottom:96px', `<div style="border-top:1px solid ${C.rule};padding-top:26px;display:flex;justify-content:space-between;align-items:baseline">
     <span style="font-family:F;font-size:30px;color:${C.ink}">And Papa?</span><span style="font-family:H;font-size:26px;color:${C.ink}">→</span></div>`)}`,
 Min: () => `<div style="position:absolute;inset:0;background:${C.ivory}"></div>
  ${abs('left:0;right:0;top:92px', voice('Papa', '40%', GREEN2, '“I just want the bill<br>to come down.”', '(And nobody touches the remote.)'))}
  ${abs('left:34px;right:34px;top:470px;border-top:1px solid ' + C.rule, '')}
  ${abs('left:34px;right:30px;top:506px', `<div style="font-family:F;font-size:19px;line-height:1.55;color:#3a3129">Four people.<br>Four temperatures.<br>One home.</div><div style="font-family:F;font-style:italic;font-size:19px;color:#3a3129;margin-top:16px">Every Diwali, someone loses.</div>`)}`,
 Rin: () => `<div style="position:absolute;inset:0;background:${C.ivory};overflow:hidden">
  ${center(96, `<div style="font-family:F;font-size:31px;line-height:1.25;color:${C.ink}">This Diwali,<br>everyone’s right.</div>`)}
  ${center(222, `<img src="assets/logo_dark.svg" style="width:220px">`)}
  ${machine(330, 200)}
  ${abs('left:30px;right:30px;bottom:52px;text-align:center', `<div style="font-size:12.5px;line-height:1.55;color:#5d564c">Cool air in one room. Warm air in another.<br>Hot water in the bathroom. All at the same time,<br>on up to 40% less power.</div>`)}</div>`,
 Mout: () => `<div style="position:absolute;inset:0;background:${C.paper}"></div>
  ${center(250, `<div class="k" style="color:${C.gold}">From our family to yours</div>
    <div style="font-family:F;font-style:italic;font-size:23px;line-height:1.45;color:#2f2822;margin-top:22px">May your home stay cool,<br>your water warm,<br>and your Diwali bright.</div>`)}
  ${abs('left:40px;right:40px;bottom:44px', `<div style="display:flex;gap:14px;align-items:center;border-top:1px solid ${C.rule};padding-top:22px">${qr(66)}
     <div style="font-size:11.5px;line-height:1.55;color:#6f685e">See it work · <span style="font-family:L;letter-spacing:.04em;color:${C.ink}">www.jivoscs.com</span><br>${FACTS}</div></div>
     <div style="margin-top:20px"><img src="assets/logo_dark.svg" style="width:92px;opacity:.85"></div>`)}`,
};

// ============================================================ 11 · "Before anyone else."
// Digital print with variable data: every card carries its reader's name and its own number.
const NAME = 'Rajesh ji', NO = '027', OF = '300';
const D11 = {
 id: '11', name: 'Before anyone else.', W: {L: 100, M: 100, R: 97}, NAME, NO, OF,
 Lout: () => `<div style="position:absolute;inset:0;background:#7d1f1c"></div>
  ${abs('inset:0;background:radial-gradient(ellipse 80% 50% at 30% 46%,rgba(255,170,90,.16),rgba(0,0,0,0) 70%)', '')}
  ${abs('inset:18px;border:1px solid rgba(231,200,138,.55)', '')}
  ${abs('right:40px;top:44px;text-align:right', `<div style="font-family:L;font-size:11px;letter-spacing:.24em;color:#e7c88a">NO. ${NO} / ${OF}</div>`)}
  ${abs('left:44px;right:30px;top:330px', `<div style="font-family:F;font-style:italic;font-size:46px;line-height:1.1;color:#f6ead6">${NAME},</div>
     <div style="font-family:F;font-size:27px;line-height:1.3;color:#f0dfc4;margin-top:14px">before anyone else.</div>`)}
  ${abs('left:44px;bottom:56px', k('Shubh Deepavali · 2026', 'color:#e7c88a'))}`,
 Lin: () => `<div style="position:absolute;inset:0;background:${C.paper}"></div>
  ${abs('left:44px;right:36px;top:120px', `<div style="font-family:F;font-style:italic;font-size:22px;color:${C.ink}">Dear ${NAME},</div>
   <div style="font-family:F;font-size:16.5px;line-height:1.66;color:#2f2822;margin-top:22px">
   Every Diwali we write to say thank you. This year we also have news.<br><br>
   In our family, good news goes to family first. Before the papers, before the website, before anyone.<br><br>
   For a few years now, some of us have been quietly building a machine. It is finally&nbsp;ready.</div>
   <div style="font-family:F;font-size:16.5px;line-height:1.66;color:#2f2822;margin-top:22px">You are one of the first ${OF} people to&nbsp;know.</div>`)}`,
 Rout: () => `<div style="position:absolute;inset:0;background:${C.paper}"></div>
  ${abs('left:0;right:0;top:360px;text-align:center', `<div style="font-family:F;font-size:38px;color:${C.ink}">Here it is.</div>
     <div style="font-family:H;font-size:26px;color:${C.ink};margin-top:18px">→</div>`)}`,
 Min: () => `<div style="position:absolute;inset:0;background:${C.ivory}"></div>
  ${center(250, `<div style="font-family:F;font-style:italic;font-size:20px;color:#3a3129">We call it</div>`)}
  ${center(298, `<img src="assets/logo_dark.svg" style="width:300px">`)}
  ${abs('left:44px;right:44px;top:424px;text-align:center', `<div style="font-family:F;font-size:17px;line-height:1.6;color:#3a3129">One quiet machine outside your home. It cools every room and heats your water, at the same time, on up to 40% less power.</div>`)}
  ${center(770, k('Patent applied', `color:${C.mute};font-size:10px`))}`,
 Rin: () => `<div style="position:absolute;inset:0;background:${C.ivory};overflow:hidden">${machine(500, 170)}
  ${center(730, `<div style="font-family:F;font-style:italic;font-size:15px;color:${C.mute}">Diwali 2026. Our newest.</div>`)}</div>`,
 Mout: () => `<div style="position:absolute;inset:0;background:${C.paper}"></div>
  ${abs('left:44px;right:40px;top:96px', `${k('Your private preview', `color:${C.gold}`)}
    <div style="font-family:F;font-size:24px;line-height:1.4;color:${C.ink};margin-top:20px">${NAME}, come and see it run, with your family, before the launch.</div>
    <div style="display:flex;gap:16px;align-items:center;margin-top:28px">${qr(84)}<div style="font-size:12.5px;line-height:1.55;color:#5d564c">Scan to pick a day.<br>The chai is on us.</div></div>`)}
  ${abs('left:44px;right:40px;top:520px', `<div style="font-size:12.5px;color:#5d564c">With love, and a little pride,</div>
    <div style="display:flex;gap:34px;margin-top:4px">
     <div><div style="font-family:SIG;font-size:46px;color:#1d2a52;line-height:1.2">Jayesh</div><div style="font-size:10.5px;color:${C.mute}">Jayesh Dharamshi</div></div>
     <div><div style="font-family:SIG;font-size:46px;color:#1d2a52;line-height:1.2">Smeet</div><div style="font-size:10.5px;color:${C.mute}">Smeet Dharamshi</div></div></div>
    <div style="font-size:11px;color:${C.mute};margin-top:10px">and all of us at AVITOR</div>`)}
  ${abs('left:44px;right:40px;bottom:44px;border-top:1px solid ' + C.rule + ';padding-top:16px;display:flex;justify-content:space-between;align-items:flex-end',
     `<div style="font-size:10.5px;line-height:1.55;color:${C.mute}">Card no. ${NO} of ${OF}<br>${FACTS.replace('<br>', ' · ').replace(' · Only water inside your home', '')}</div><img src="assets/logo_dark.svg" style="width:84px;opacity:.85">`)}`,
};

const DRAFTS = {'09': D09, '10': D10, '11': D11};
