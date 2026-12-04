const fs = require('fs'), path = require('path'); const { chromium } = require('playwright');
const SP = process.argv[2], OUT = process.argv[3], F = '/home/user/stk/print/catalogue/fonts/';
const T = {}; fs.readFileSync(SP + '/times.txt', 'utf8').trim().split('\n').forEach(l => { const [v, i, t] = l.split(' '); (T[v] = T[v] || [])[+i] = +t; });
const mmss = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const uri = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const films = [
  { k: 'spa', title: 'AVITOR for Spas', date: 'Delivered 3 Dec 2026', rows: [
    ['Length', '3:27.7 (207.7 s)'], ['Picture', '1920 × 1080, native 60 fps, H.264'], ['Sound', 'AAC stereo, 48 kHz, −16 LUFS (true peak −1.4 dBTP)'],
    ['Voice', 'Lily (ElevenLabs), music in parts, ambience under every scene'],
    ['For', 'Owners, operators and consultants of upper-mid to top-tier Indian spas'],
    ['Story', 'A spa needs heat and cold all day; two AVITOR 12 TR on the terrace replace AC, boiler and plunge chiller'],
    ['Sets', 'Welcome lounge, thermal suite, Ayurveda room, changing room, linen room, terrace plant court, back room, studio, line-up'],
    ['Render', '28 shots, 11,388 frames, Blender Cycles on Modal GPUs, 16 spp'], ['Spend', 'US$10.99, all on the free credit'],
    ['Files', 'Web copy 70.5 MB (≈2.7 Mbps) · master 180.3 MB'], ['Path', 'film/out/AVITOR_for_Spas_1080p60_web.mp4']] },
  { k: 'hotel', title: 'AVITOR for Hotels v4', date: 'Delivered 2 Dec 2026', rows: [
    ['Length', '4:41.5 (281.5 s)'], ['Picture', '1920 × 1080, native 60 fps, H.264'], ['Sound', 'AAC stereo, 48 kHz, −16 LUFS'],
    ['Voice', 'Lily (ElevenLabs), re-voiced; music in parts, level-matched ambience'],
    ['For', 'Indian upper-midscale to luxury full-service hotels'],
    ['Story', 'Lobby, rooms, banquet, gym, spa and pool; conversions, temperature panel, safe mode, size line-up'],
    ['Built', 'On v3: 8 new shots rendered (banquet, gym, spa suite with floor scans, winter floor, line-up); the rest recut from v3'],
    ['Render', 'Blender Cycles on Modal GPUs'], ['Spend', 'US$6.63 list, on the free credit'],
    ['Files', 'Web copy 89.9 MB (≈2.6 Mbps) · master 255.5 MB'], ['Path', 'film/out/AVITOR_for_Hotels_v4_1080p60_web.mp4']] },
];
const page = f => `<section><div class="hd"><h1>${f.title}</h1><span>${f.date}</span></div>
  <div class="body"><table>${f.rows.map(([a, b]) => `<tr><td>${a}</td><td>${b}</td></tr>`).join('')}</table>
  <div class="grid">${T[f.k].map((t, i) => `<figure><img src="${uri(`${SP}/${f.k}_${String(i).padStart(2, '0')}.jpg`)}"><span>${mmss(t)}</span></figure>`).join('')}</div></div></section>`;
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:I;src:url(file://${F}Inter-Regular.otf)}@font-face{font-family:IS;src:url(file://${F}Inter-SemiBold.otf)}@font-face{font-family:D;src:url(file://${F}InterDisplay-Light.otf)}
@page{size:420mm 297mm;margin:0}*{box-sizing:border-box;margin:0}body{font-family:I;color:#eef1f7}
section{width:420mm;height:297mm;background:#060b18;padding:16mm 18mm;page-break-after:always;overflow:hidden}
.hd{display:flex;align-items:baseline;gap:8mm}h1{font:300 32pt D;letter-spacing:-.02em}.hd span{font:10pt I;color:#8c98b4}
.body{display:grid;grid-template-columns:92mm 1fr;gap:9mm;margin-top:9mm}
table{border-collapse:collapse;align-self:start}td{font:9pt/1.45 I;padding:2.4mm 0;border-bottom:.2mm solid #1d2948;vertical-align:top}
td:first-child{color:#8c98b4;width:20mm;padding-right:4mm}td:last-child{color:#dfe4ee}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm}
figure{position:relative}figure img{width:100%;display:block;aspect-ratio:16/9;object-fit:cover}
figure span{position:absolute;left:1.5mm;top:1.5mm;font:600 7pt IS;background:rgba(6,11,24,.75);padding:.6mm 1.6mm;border-radius:1mm}
</style></head><body>${films.map(page).join('')}</body></html>`;
(async () => { const b = await chromium.launch(), p = await b.newPage(); fs.writeFileSync(SP + '/films.html', html);
  await p.goto('file://' + SP + '/films.html', { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: OUT, width: '420mm', height: '297mm', printBackground: true }); await b.close(); console.log(OUT); })();
