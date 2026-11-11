/* Film 05 composition, "A day at Enrich": the 3D stage + the type layer. One title at a time, top centre, on its spoken word;
   a small kicker in Enrich's colour; the day's clock top right; world labels never in the title zone; every number footnoted. */
import React from "react";
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import P5 from "./pins05v2.json";
import {appear, leave, clamp} from "../ui";
import {Scene} from "../ui";
import {stateAt, TL5, at, lineAt, lineEnd} from "./dir05";
const MODELS7 = [0, 1, 2, 3, 4, 5, 6].map((i) => [i]);

const fontHandle = delayRender("fonts");
Promise.all([["BOLD", 700], ["MEDIUM", 500], ["REGULAR", 400], ["SEMIBOLD", 600]].map(([w, n]) =>
  new FontFace("SF Pro Display", `url(${staticFile(`fonts/SFPRODISPLAY${w}.OTF`)})`, {weight: String(n)}).load().then((f) => (document as any).fonts.add(f)).catch(() => undefined)))
  .then(() => continueRender(fontHandle)).catch(() => continueRender(fontHandle));

const COOL = "#7CC4FF", HOT = "#FF7A45", PINK = "#F82148", GOLD = "#E8C27A", GREYT = "#B9BEC2", WARM = "#FFB25C";
const FONT = "SF Pro Display";
const C_ = (c: string, s: React.ReactNode) => <span style={{color: c}}>{s}</span>;
const textLen = (n: React.ReactNode): number => typeof n === "string" ? n.length : Array.isArray(n) ? n.reduce((a: number, b) => a + textLen(b), 0)
  : React.isValidElement(n) ? textLen((n.props as any).children) : 0;

type Cue = {t0: number; t1?: number; title?: React.ReactNode; sub?: React.ReactNode};
function Track({t, cues, end, kicker}: {t: number; cues: Cue[]; end: number; kicker?: string}) {
  const cs = [...cues].sort((a, b) => a.t0 - b.t0);
  const kk = kicker ? Math.min(appear(t, (cs[0]?.t0 ?? 0) - 0.2, 0.5), leave(t, end + 0.35, 0.35)) : 0;
  return <>
    {kk > 0.01 && <div style={{position: "absolute", top: 32, width: 1280, textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 12.5, letterSpacing: "0.34em", color: PINK, opacity: kk}}>{kicker}</div>}
    {cs.map((c, i) => {
      const t1 = Math.min(c.t1 ?? 1e9, i + 1 < cs.length ? cs[i + 1].t0 - 0.05 : end + 0.35);
      const k = Math.min(appear(t, c.t0, 0.5), leave(t, t1, 0.35));
      if (k <= 0.002) return null;
      const sz = c.title ? Math.min(40, 1120 / Math.max(1, textLen(c.title) * 0.5)) : 40;
      return <div key={i} style={{position: "absolute", left: 80, top: 52, width: 1120, textAlign: "center", opacity: k, transform: `translateY(${(1 - appear(t, c.t0, 0.5)) * 10}px)`, fontFamily: FONT}}>
        {c.title && <div style={{fontWeight: 600, fontSize: sz, lineHeight: 1.1, color: "#F5F5F7", letterSpacing: "-0.015em", textShadow: "0 2px 16px rgba(0,0,0,0.55)"}}>{c.title}</div>}
        {c.sub && <div style={{fontWeight: 500, fontSize: 20, lineHeight: 1.3, color: GREYT, marginTop: 10, textShadow: "0 2px 12px rgba(0,0,0,0.55)"}}>{c.sub}</div>}
      </div>;
    })}
  </>;
}
const PINS = (P5 as any).pins as Record<string, number[][]>;
let GT = 0;                                              // the film time of the frame being drawn
const pinAt = (n: string): [number, number, number] => { const a = PINS[n]; if (!a) return [-999, -999, -1];
  const i = Math.min(a.length - 1, Math.max(0, Math.round((GT * 60) / 2))); return [a[i][0], a[i][1], a[i][2]]; };
const Pin: React.FC<{cam?: number[]; n: string; t: number; t0: number; t1?: number; dot?: string; children: React.ReactNode}> = ({n, t, t0, t1 = 1e9, dot, children}) => {
  const k0 = Math.min(appear(t, t0, 0.5), leave(t, t1, 0.35));
  const [x0, y0, z0] = pinAt(n); const k = z0 > 0 && x0 > 40 && x0 < 1240 && y0 > 60 && y0 < 700 ? k0 : 0;
  if (k <= 0.002) return null;
  const x = Math.min(1150, Math.max(130, x0)), y = Math.min(650, Math.max(185, y0));
  return <div style={{position: "absolute", left: x - 200, top: y - 16, width: 400, textAlign: "center", opacity: k, fontFamily: FONT}}>
    <span style={{fontWeight: 600, fontSize: 15, color: "#F5F5F7", background: "rgba(14,16,19,0.82)", padding: "5px 12px", borderRadius: 999}}>
      {dot && <span style={{display: "inline-block", width: 7, height: 7, borderRadius: 9, background: dot, marginRight: 8, verticalAlign: "middle"}} />}{children}</span>
  </div>;
};
const Foot: React.FC<{t: number; t0: number; t1: number; children: React.ReactNode}> = ({t, t0, t1, children}) => {
  const k = Math.min(appear(t, t0, 0.6), leave(t, t1, 0.4)); if (k <= 0.002) return null;
  return <div style={{position: "absolute", left: 120, bottom: 22, width: 1040, textAlign: "center", fontFamily: FONT, fontSize: 12.5, color: "rgba(230,232,235,0.72)", opacity: k, lineHeight: 1.35}}>{children}</div>;
};
/* the day's clock, top right: a brass dial and the time under it */
const CLOCK: Record<string, [number, number, string] | null> = {open: [9, 58, "Saturday"], day: [10, 30, "Saturday"], oldway: [11, 0, "Saturday"], twice: [11, 15, "Saturday"],
  fit: [12, 30, "Saturday"], rush: [16, 0, "Saturday"], winter: [10, 0, "December"], safe: [19, 30, "Saturday"], close: [21, 58, "Saturday"]};
const Clock: React.FC<{s: Scene; lt: number}> = ({s, lt}) => {
  const c = CLOCK[s.name]; if (!c) return null;
  const end = s.end - s.start, k = Math.min(appear(lt, 0.3, 0.6), leave(lt, end, 0.5));
  let mins = c[0] * 60 + c[1] + (s.name === "open" || s.name === "close" ? Math.min(2, lt / 3) : lt * 0.4);
  const h = Math.floor(mins / 60) % 24, m = Math.floor(mins % 60);
  const h12 = ((h + 11) % 12) + 1, ap = h < 12 ? "AM" : "PM";
  const ha = ((h % 12) + m / 60) * 30, ma = m * 6;
  return <div style={{position: "absolute", right: 34, top: 26, width: 92, textAlign: "center", opacity: k, fontFamily: FONT}}>
    <svg width={54} height={54} viewBox="-27 -27 54 54"><circle r={24} fill="rgba(10,12,14,0.55)" stroke={GOLD} strokeWidth={1.6} />
      {Array.from({length: 12}, (_, i) => <line key={i} x1={0} y1={-20} x2={0} y2={i % 3 ? -18.5 : -17} stroke={GOLD} strokeWidth={1.2} transform={`rotate(${i * 30})`} />)}
      <line x1={0} y1={2} x2={0} y2={-11} stroke="#F5F5F7" strokeWidth={2.2} strokeLinecap="round" transform={`rotate(${ha})`} />
      <line x1={0} y1={3} x2={0} y2={-17} stroke="#F5F5F7" strokeWidth={1.4} strokeLinecap="round" transform={`rotate(${ma})`} />
      <circle r={1.8} fill={PINK} /></svg>
    <div style={{fontSize: 13, fontWeight: 600, color: "#F5F5F7", marginTop: 2, fontVariantNumeric: "tabular-nums"}}>{h12}:{String(m).padStart(2, "0")} {ap}</div>
    <div style={{fontSize: 10.5, fontWeight: 500, color: GREYT, letterSpacing: "0.12em"}}>{c[2].toUpperCase()}</div>
  </div>;
};
const Ring: React.FC<{t: number; t0: number; x: number; y: number; c: string; v: string; label: string}> = ({t, t0, x, y, c, v, label}) => {
  const k = appear(t, t0, 0.8); if (k <= 0.002) return null;
  return <div style={{position: "absolute", left: x - 70, top: y - 70, width: 140, height: 140, opacity: k, transform: `scale(${0.85 + 0.15 * k})`, fontFamily: FONT, textAlign: "center"}}>
    <svg width={140} height={140} style={{position: "absolute", left: 0, top: 0}}><circle cx={70} cy={70} r={60} fill="rgba(10,12,14,0.45)" stroke={c} strokeOpacity={0.25} strokeWidth={5} />
      <circle cx={70} cy={70} r={60} fill="none" stroke={c} strokeWidth={5} strokeLinecap="round" pathLength={1} strokeDasharray={`${k} 1`} transform="rotate(-90 70 70)" style={{filter: `drop-shadow(0 0 8px ${c})`}} /></svg>
    <div style={{position: "absolute", top: 40, width: 140, fontSize: 38, fontWeight: 700, color: "#F5F5F7"}}>{v}<span style={{fontSize: 20, color: c}}>°C</span></div>
    <div style={{position: "absolute", top: 86, width: 140, fontSize: 13, fontWeight: 600, color: c}}>{label}</div>
  </div>;
};
const Phone: React.FC<{cam: number[]; t: number; t0: number; t1: number; booked: number}> = ({cam, t, t0, t1, booked}) => {
  const k = Math.min(appear(t, t0, 0.6), leave(t, t1, 0.4)); if (k <= 0.002) return null;
  void cam; const hpx = 500, w = 232, x = 760 - w / 2, yt = 168 + (1 - k) * 30;
  const rows: [string, string][] = [["Reception", "Cool · 22°"], ["Styling floor", "Cool · 21°"], ["Wash", "Hot water · 52°"], ["Nail & pedicure", "Cool · 22°"], ["Skin room 1", "Cool · 23°"]];
  return <div style={{position: "absolute", left: x - 9, top: yt - 9, width: w + 18, height: hpx + 18, borderRadius: 46, opacity: k,
    background: "linear-gradient(135deg,#C9CACC,#7E8084 40%,#D8D9DB 60%,#8A8C90)", boxShadow: "0 30px 60px rgba(0,0,0,0.6)"}}>
  <div style={{position: "absolute", left: 9, top: 9, width: w, height: hpx, borderRadius: 38, overflow: "hidden",
    background: "linear-gradient(180deg,#14171C,#0B0D10)", fontFamily: FONT, color: "#F5F5F7", padding: w * 0.07, boxSizing: "border-box"}}>
    <div style={{position: "absolute", left: w / 2 - 42, top: 11, width: 84, height: 24, borderRadius: 14, background: "#000"}} />
    <div style={{display: "flex", justifyContent: "space-between", fontSize: 12, fontWeight: 600, marginTop: 2}}><span>8:12</span><span>●●● ▮</span></div>
    <div style={{fontSize: w * 0.05, color: GREYT, marginTop: w * 0.12}}>AVITOR</div>
    <div style={{fontSize: w * 0.085, fontWeight: 700, marginTop: w * 0.01}}>Enrich · Andheri W</div>
    <div style={{fontSize: w * 0.05, color: "#2BE89C", marginTop: w * 0.02}}>● All running · 16° / 55°</div>
    {rows.map(([a, b], i) => <div key={i} style={{display: "flex", justifyContent: "space-between", fontSize: w * 0.052, padding: `${w * 0.035}px 0`, borderBottom: "1px solid rgba(255,255,255,0.08)"}}><span>{a}</span><span style={{color: i === 2 ? HOT : COOL}}>{b}</span></div>)}
    <div style={{marginTop: w * 0.07, background: booked > 0.5 ? "rgba(43,232,156,0.16)" : "#F5F5F7", color: booked > 0.5 ? "#2BE89C" : "#0B0D10", borderRadius: w * 0.06, textAlign: "center", padding: `${w * 0.05}px 0`, fontSize: w * 0.058, fontWeight: 700}}>
      {booked > 0.5 ? "✓ Technician booked · today, 8:15 PM" : "Book service"}</div>
  </div></div>;
};
const CITIES = ["Mumbai", "Pune", "Ahmedabad", "Bengaluru", "Vadodara", "Surat", "Indore"];

function Overlay({s, lt, st}: {s: Scene; lt: number; st: ReturnType<typeof stateAt>["st"]}) {
  const t = lt, end = s.end - s.start, A = (w: string | string[], f = 0, li = -1, n = 0) => at(s, w, f, li, n), cam = st.cam;
  switch (s.name) {
    case "open": return <>
      <Track t={t} end={end} cues={[{t0: A("seven", 0) - 0.1, title: "Over 100 salons. 7 cities.", sub: CITIES.join(" · ")}, {t0: A("twelve", 0, 1) - 0.1, title: "Twelve hours a day."}]} /></>;
    case "day": return <>
      <Track t={t} end={end} kicker="EVERY DAY" cues={[{t0: A("chair", 0) - 0.1, title: <>Every chair needs {C_(COOL, "cool air")}.</>}, {t0: A("basin", 0) - 0.1, title: <>Every basin needs {C_(HOT, "warm water")}.</>}, {t0: A("same", 0) - 0.1, title: "At the same time. All day."}]} />
      <Pin cam={cam} n="styling" t={t} t0={1.2} t1={end - 0.3} dot={COOL}>Styling floor</Pin>
      <Pin cam={cam} n="wash" t={t} t0={1.6} t1={end - 0.3} dot={HOT}>Wash</Pin>
      <Pin cam={cam} n="nail" t={t} t0={2.0} t1={end - 0.3} dot={HOT}>Nail & pedicure</Pin>
      <Pin cam={cam} n="reception" t={t} t0={2.8} t1={end - 0.3} dot={COOL}>Reception</Pin></>;
    case "oldway": { const b = A("water", 0.2, 2);
      return <>
      <Track t={t} end={end} kicker="TODAY" cues={[{t0: lineAt(s, 0) - 0.1, title: "Today, it takes two systems."}, {t0: A("cools", 0, 1) - 0.1, title: <>A regular AC {C_(HOT, "throws its heat outside")}.</>}, {t0: b - 0.2, title: <>Water heaters {C_(HOT, "make heat again")}.</>}]} />
      <Pin cam={cam} n="odu" t={t} t0={A("regular", 0.3, 1)} t1={b - 0.4} dot={HOT}>Regular AC outdoor unit</Pin>
      <Pin cam={cam} n="heaters" t={t} t0={b + 0.3} t1={end} dot={HOT}>Water heaters</Pin></>; }
    case "twice": return <Track t={t} end={end} cues={[{t0: lineAt(s, 0) - 0.1, title: "Two machines. Two bills.", sub: "The same heat, paid for twice."}]} />;
    case "meet": return <>
      <div style={{position: "absolute", left: 0, top: 70, width: 1280, textAlign: "center", opacity: Math.min(appear(t, A("meet", 0) - 0.1, 0.8), leave(t, A("one", 0, 1) - 0.1, 0.4))}}>
        <Img src={staticFile("AVITOR-wordmark-R-white.svg")} style={{width: 300}} /></div>
      <Track t={t} end={end} cues={[{t0: A("one", 0, 1) - 0.1, title: <>One machine. {C_(COOL, "Cools")} your salon. {C_(HOT, "Heats")} its water.</>, sub: "At the same time."}]} /></>;
    case "numbers": return <>
      <Track t={t} end={end} kicker="AVITOR" cues={[{t0: lineAt(s, 0) - 0.2, title: "Four things, from one machine."}]} />
      <Ring t={t} t0={A("sixteen", 0) - 0.1} x={170} y={260} c={COOL} v="16" label="Cool air" />
      <Ring t={t} t0={A("fifty", 0) - 0.1} x={170} y={430} c={HOT} v="55" label="Hot water, up to" />
      <Ring t={t} t0={A("seven", 0) - 0.1} x={340} y={345} c="#4F8BFF" v="7" label="Chilled water" />
      <Ring t={t} t0={A("thirty", 0) - 0.1} x={340} y={515} c={WARM} v="30" label="Warm air in winter" /></>;
    case "gas": return <Track t={t} end={end} cues={[{t0: lineAt(s, 0) - 0.1, title: "Its gas never leaves the machine.", sub: "Only water comes inside."}]} />;
    case "fit": return <>
      <Track t={t} end={end} kicker="IN YOUR SALON" cues={[{t0: lineAt(s, 0) - 0.1, title: "At the back, with its tank."}, {t0: A("blue", 0, 1) - 0.1, title: <>{C_(COOL, "Two blue")}: chilled water to every ceiling unit.</>, sub: "Out, and back."}, {t0: A("red", 0, 2) - 0.1, title: <>{C_(HOT, "Two red")}: hot water to every basin.</>, sub: "The pedicure bar. The staff washroom."}]} />
      <Pin cam={cam} n="avitor_yard" t={t} t0={lineAt(s, 0) + 0.4} t1={lineAt(s, 1) + 0.6} dot={GOLD}>AVITOR + tank</Pin></>;
    case "rush": return <>
      <Track t={t} end={end} kicker="SATURDAY, 4 PM" cues={[{t0: lineAt(s, 0) - 0.1, title: "Every chair taken. Every dryer on."}, {t0: A("harder", 0, 1) - 0.1, title: <>The harder it cools, the more {C_(HOT, "hot water")} it makes.</>},
        {t0: A("five", 0, 2) - 0.1, title: <>Up to {C_(HOT, "570 liters")} an hour.*</>, sub: "About 70 hair washes. From a 5 TR AVITOR."}, {t0: lineAt(s, 3) - 0.1, title: "From heat a regular AC throws away."}]} />
      <Foot t={t} t0={A("five", 0, 2)} t1={end}>*5 TR model: 570 L/hr at 55 °C, mixed to 40 °C ≈ 1,140 L of warm water; about 15 L per hair wash. Hot water comes from the heat of cooling, while both run together.</Foot></>;
    case "winter": return <Track t={t} end={end} kicker="DECEMBER, 10 AM" cues={[{t0: lineAt(s, 0) - 0.1, title: <>Cold morning? {C_(WARM, "Warm air")}, up to 30 °C.</>, sub: "Same machine. Same ceiling units."}]} />;
    case "per1000": { const l1 = lineAt(s, 1), l2 = lineAt(s, 2);
      return <>
      <Track t={t} end={end} kicker="THE NUMBERS" cues={[{t0: lineAt(s, 0) - 0.1, title: "For every 1,000 sq ft of salon."}, {t0: l1 - 0.1, title: "The regular way.", sub: "Gas pipes above the ceiling. Water heaters at the basins, each on its own power point."},
        {t0: l2 - 0.1, title: <>With AVITOR: {C_(HOT, "no water heaters")} to buy, wire or mount.</>, sub: "Only water pipes inside. The gas work stays at the machine, outside."}]} />
      <Pin cam={cam} n="plate_old" t={t} t0={l1} t1={end} dot={HOT}>The regular way</Pin>
      <Pin cam={cam} n="plate_new" t={t} t0={l2} t1={end} dot={COOL}>AVITOR</Pin></>; }
    case "power": { const l1 = lineAt(s, 1), kb = appear(t, A("forty", 0) - 0.2, 1.2);
      return <>
      <Track t={t} end={end} kicker="THE NUMBERS" cues={[{t0: lineAt(s, 0) - 0.1, title: <>Up to {C_("#2BE89C", "40% less power")}.*</>}, {t0: A("nine", 0, 1) - 0.1, title: <>Up to {C_("#2BE89C", "₹9,800 a month")}, per 1,000 sq ft.*</>, sub: "About ₹1.2 lakh a year."}]} />
      <div style={{position: "absolute", left: 300, top: 520, width: 680, fontFamily: FONT, opacity: kb}}>
        {[["Regular AC + water heaters", 1, "#9AA3AD", "≈ 2,460 units a month"], ["AVITOR", 1 - 0.4 * kb, "#2BE89C", "up to 40% less"]].map(([lab, f, c, v], i) =>
          <div key={i} style={{display: "flex", alignItems: "center", margin: "9px 0"}}><div style={{width: 210, fontSize: 15, fontWeight: 600, color: "#F5F5F7"}}>{lab as string}</div>
            <div style={{height: 14, width: 330 * (f as number), background: c as string, borderRadius: 8}} /><div style={{marginLeft: 12, fontSize: 14, color: GREYT}}>{v as string}</div></div>)}
      </div>
      <Foot t={t} t0={lineAt(s, 0)} t1={end}>*Illustration per 1,000 sq ft: 8 TR, 12 h a day, ~40 hair washes a day, ~₹10 a unit (commercial, Maharashtra). Up to 40% vs a separate AC and water heaters; savings depend on use.</Foot></>; }
    case "safe": return <>
      <Track t={t} end={end} kicker="7:30 PM" cues={[{t0: lineAt(s, 0) - 0.1, title: "Safe mode, not a breakdown."}, {t0: A("everything", 0) - 0.1, title: "Only that station pauses.", sub: "Everything else keeps running."}]} />
      <Pin cam={cam} n="paused" t={t} t0={A("attention", 0.3)} t1={end} dot="#FFA640">Paused</Pin></>;
    case "app": return <>
      <Phone cam={cam} t={t} t0={0.3} t1={end} booked={appear(t, A("books", 0.2), 0.3)} />
      <Track t={t} end={end} cues={[{t0: lineAt(s, 0) - 0.1, title: "One tap books our team."}, {t0: lineAt(s, 1) - 0.1, title: "One machine. One team. One warranty.", sub: "3-year comprehensive warranty on the outdoor unit."}]} /></>;
    case "sizes": { const tr = [3, 5, 8, 10, 12, 16, 20];
      return <>
      <Track t={t} end={end} cues={[{t0: lineAt(s, 0) - 0.1, title: <>Seven models, {C_(COOL, "3 to 20 TR")}.</>, sub: "One for every Enrich, from the mall salon to the flagship."}]} />
      {MODELS7.map((_, i) => <Pin key={i} cam={cam} n={`tr${i}`} t={t} t0={A("seven", 0.1) + i * 0.22 + 0.4} t1={end}>{tr[i]} TR</Pin>)}</>; }
    case "close": { const w = A("weather", 0);
      const ek = appear(t, lineEnd(s, 0) + 0.9, 1.0), line = (d: number) => appear(t, lineEnd(s, 0) + 1.2 + d, 0.8);
      return <>
      <Track t={t} end={lineEnd(s, 0) + 0.6} cues={[{t0: w - 0.1, title: "Weather changes. AVITOR doesn't."}]} />
      {ek > 0.01 && <div style={{position: "absolute", inset: 0, background: `rgba(6,7,9,${0.86 * ek})`, display: "flex", flexDirection: "column", alignItems: "center", fontFamily: FONT}}>
        <div style={{position: "absolute", top: 196, width: 1280, display: "flex", justifyContent: "center", alignItems: "center", gap: 46, opacity: ek}}>
          <Img src={staticFile("AVITOR-wordmark-R-white.svg")} style={{width: 300}} />
          <div style={{width: 1, height: 70, background: "rgba(255,255,255,0.35)"}} />
          <Img src={staticFile("enrich-ink.svg")} style={{width: 190, filter: "invert(1)"}} /></div>
        <div style={{position: "absolute", top: 330, opacity: line(0), fontSize: 15, fontWeight: 600, color: GREYT, letterSpacing: "0.24em"}}>MADE FOR ENRICH</div>
        <div style={{position: "absolute", top: 376, opacity: line(0.3), fontSize: 15, color: GREYT}}>Patent applied · Seven models, 3 to 20 TR · 3-year comprehensive warranty on the outdoor unit</div>
        <div style={{position: "absolute", top: 420, opacity: line(0.5), fontSize: 24, fontWeight: 600, color: "#F5F5F7"}}>+91 98201 12340 &nbsp;|&nbsp; +91 91526 13999</div>
        <div style={{position: "absolute", top: 462, opacity: line(0.7), fontSize: 13.5, color: GREYT, width: 900, textAlign: "center"}}>A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400077</div>
      </div>}</>; }
  }
  return null;
}

export const Film05T: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const {st, s, lt} = stateAt(t); GT = t;
  const fade = clamp(t / 1.0) * (1 - clamp((t - (TL5.total - 0.8)) / 0.8));
  return <AbsoluteFill style={{backgroundColor: "transparent"}}>
    <AbsoluteFill style={{opacity: fade}}>
      <div style={{position: "absolute", left: 0, top: 0, width: 1280, height: 190, background: "linear-gradient(180deg, rgba(4,6,8,0.6) 0%, rgba(4,6,8,0.28) 55%, rgba(4,6,8,0) 100%)"}} />
      <div style={{position: "absolute", left: 0, bottom: 0, width: 1280, height: 70, background: "linear-gradient(0deg, rgba(4,6,8,0.45), rgba(4,6,8,0))"}} />
      <Clock s={s} lt={lt} />
      <Overlay s={s} lt={lt} st={st} />
    </AbsoluteFill>
  </AbsoluteFill>;
};
export const F05T_TOTAL = TL5.total;
