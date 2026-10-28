// Shared artwork for the AVITOR pull card: used by the review board (avitor_pull_reveal.html)
// and the printer file (avitor_pull_print.html). Drawn at 4 px per mm.
// ---------------- the card (front): a flap on top to pull, then read top to bottom as it comes out
const FLAP=`<div style="position:absolute;top:0;left:149px;width:150px;height:58px;background:var(--ivory);border-radius:14px 14px 0 0;display:flex;align-items:center;justify-content:center;box-shadow:0 -2px 8px rgba(0,0,0,.08)">
  <span style="font-family:H;font-size:34px;line-height:1;color:var(--ink)">↑</span></div>`;
function cardBody(){return `
 <div class="band" style="top:26px"><div class="word"><i style="background:var(--hot)"></i>Heats.</div><div class="what">Hot water to 55 °C.<br>Warm air to 30 °C.</div></div>
 <div class="band" style="top:122px"><div class="word"><i style="background:var(--cool)"></i>Chills.</div><div class="what">Cool air in every<br>room, to 16 °C.</div></div>
 <div class="band" style="top:218px;border-bottom:1px solid #d9cfbf"><div class="word"><i style="background:var(--gold)"></i>Saves power.</div><div class="what">Up to<br>40% less.</div></div>
 <div style="position:absolute;left:0;right:0;top:340px;text-align:center"><div style="font-family:H;font-size:30px;letter-spacing:-.01em">That’s one machine.</div></div>
 <div style="position:absolute;left:0;right:0;top:398px;text-align:center"><img src="assets/logo_dark.svg" style="width:280px"></div>
 <div style="position:absolute;left:0;right:0;top:470px;height:430px;overflow:hidden">
  <div style="position:absolute;left:-60px;right:-60px;top:0;height:430px;background:radial-gradient(ellipse 50% 52% at 50% 58%,rgba(214,170,110,.30),rgba(214,170,110,0) 72%)"></div>
  <div style="position:absolute;left:50px;right:50px;bottom:10px;height:30px;border-radius:50%;background:radial-gradient(rgba(60,40,20,.45),rgba(60,40,20,0) 70%)"></div>
  <img src="assets/machine_closed.png" style="position:absolute;left:50%;bottom:20px;height:400px;transform:translateX(-50%)"></div>`}
function cardFront(){return FLAP+`<div style="position:absolute;left:0;top:58px;width:448px;height:900px;background:var(--ivory);overflow:hidden">${cardBody()}</div>`}

// ---------------- the sleeve (front): dark, soft-touch, warm light at the opening, the opening line, nothing else
function sleeveFront(){return `
 <div style="position:absolute;inset:0;background:radial-gradient(ellipse 72% 34% at 50% 0%,rgba(231,170,90,.36),rgba(231,170,90,.07) 55%,rgba(0,0,0,0) 75%)"></div>
 <div style="position:absolute;left:0;right:0;top:44px;text-align:center;font-family:L;font-size:19px;letter-spacing:.01em;color:#f1e8d8">We are introducing a machine which</div>
 <div style="position:absolute;left:0;right:0;top:380px;text-align:center">
  <div style="font-family:F;font-size:30px;line-height:1.3;color:#efe6d6">This Diwali,<br>we made something.</div>
  <div style="width:28px;height:1px;background:var(--gold);margin:28px auto 0"></div></div>
 <div class="k" style="position:absolute;left:0;right:0;bottom:56px;text-align:center;color:var(--gold)">Shubh Deepavali</div>`}

// ---------------- the sleeve (back): the specs, Apple-style
function sleeveBack(){
 const S=[['16 °C','Cool air, down to'],['30 °C','Warm air, up to'],['55 °C','Hot water, up to'],['7 °C','Chilled water'],
          ['570 L','Hot water an hour, 5 TR'],['40%','Less power, up to'],['6','Models, 3 to 20 TR'],['3 yrs','Warranty, outdoor unit']];
 return `<div style="position:absolute;inset:0;background:var(--sleeve)"></div>
 <div style="position:absolute;left:40px;right:40px;top:56px;color:#efe6d6">
  <img src="assets/logo_white.svg" style="width:130px">
  <div class="k" style="color:var(--gold);margin-top:34px">The numbers</div>
  <div style="display:grid;grid-template-columns:1fr 1fr;column-gap:24px;margin-top:10px">${S.map(([a,b])=>`
   <div style="border-top:1px solid #3a3229;padding:16px 0 18px"><div style="font-family:H;font-size:34px;letter-spacing:-.01em">${a}</div><div style="font-size:12.5px;color:#a69c8d;margin-top:4px">${b}</div></div>`).join('')}</div>
  <div style="border-top:1px solid #3a3229;padding-top:16px;font-size:12.5px;line-height:1.7;color:#a69c8d">Cooling, heating and hot water at the same time · Only water inside your home · Patent applied</div>
 </div>
 <div style="position:absolute;left:40px;right:40px;bottom:40px;display:flex;gap:16px;align-items:center">
  <div style="width:74px;height:74px;background:#efe6d6;border-radius:8px;padding:7px"><img src="assets/qr.svg" style="width:100%"></div>
  <div style="font-size:12.5px;line-height:1.55;color:#cfc4b2">See it work<br><span style="font-family:L;letter-spacing:.05em;color:#efe6d6">www.jivoscs.com</span></div></div>`}

// ---------------- the card (back): one warm line
function cardBack(){return `
 <div style="position:absolute;left:40px;right:40px;top:330px;text-align:center">
  <div style="font-family:F;font-size:26px;line-height:1.4;font-style:italic;color:#3a3129">May your home stay cool,<br>your water warm,<br>and your Diwali bright.</div>
  <div style="width:28px;height:1px;background:var(--gold);margin:30px auto 18px"></div>
  <div class="k" style="color:#8b7a5e;font-size:10.5px">With warm wishes, from all of us</div></div>
 <div style="position:absolute;left:0;right:0;bottom:46px;text-align:center"><img src="assets/logo_dark.svg" style="width:96px;opacity:.75"></div>`}

