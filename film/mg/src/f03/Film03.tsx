/* Film 03 composition: the blueprint stage + the type layer. Same type rules as Film 02 (one title at a time, top centre,
   plain white with one solid accent, nothing overlaps), plus drafting devices: spec callouts with leader lines, numbered
   balloons, detail bubbles, hatched bars and a title-block spec table for the recap. */
import React from "react";
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {Stage03, S7_X, WALLG_X} from "./Stage03";
import {Scene, appear, leave, clamp, EASE} from "../ui";
import {stateAt, TL3, at, lineAt} from "./dir03";
import {project} from "../f02/dir";
import {Track, Pin, Foot, Panel} from "../f02/Film02";
import {setFont} from "../world/type3d";

const fh = delayRender("f03 fonts");
Promise.all([
  ...[["BOLD", 700], ["MEDIUM", 500], ["REGULAR", 400]].map(([w, n]) =>
    new FontFace("SF Pro Display", `url(${staticFile(`fonts/SFPRODISPLAY${w}.OTF`)})`, {weight: String(n)}).load().then((f) => (document as any).fonts.add(f))),
  fetch(staticFile("fonts/SFPRODISPLAYBOLD.OTF")).then((r) => r.arrayBuffer()).then(setFont),
]).then(() => continueRender(fh));

const COOL = "#7DB8FF", HOT = "#FF7A4D", GREEN = "#4FD6A0", INK = "#CFE6FF", FONT = "SF Pro Display";
const C_ = (c: string, s: React.ReactNode) => <span style={{color: c}}>{s}</span>;
const kOf = (t: number, t0: number, t1 = 1e9) => Math.min(appear(t, t0, 0.5), leave(t, t1, 0.35));

/* a drafting label: small caps, no pill, a thin underline */
const Draft: React.FC<{cam: number[]; p: number[]; t: number; t0: number; t1?: number; children: React.ReactNode; color?: string}> = ({cam, p, t, t0, t1 = 1e9, children, color = INK}) => {
  const k = kOf(t, t0, t1); if (k < 0.003) return null;
  const [x, y] = project(cam, p[0], p[1], p[2]);
  return <div style={{position: "absolute", left: x - 150, top: y - 10, width: 300, textAlign: "center", opacity: k, fontFamily: FONT, fontWeight: 600, fontSize: 12.5, letterSpacing: "0.16em", color}}>
    <span style={{borderBottom: `1px solid ${color}`, paddingBottom: 2}}>{children}</span></div>;
};
/* a spec callout: a leader line from a point on the model to a label at the side */
const Callout: React.FC<{cam: number[]; p: number[]; to: [number, number]; t: number; t0: number; t1?: number; big: string; label: string; color: string; side: "l" | "r"}> =
  ({cam, p, to, t, t0, t1 = 1e9, big, label, color, side}) => {
    const k = kOf(t, t0, t1); if (k < 0.003) return null;
    const [x, y] = project(cam, p[0], p[1], p[2]);
    const draw = clamp((t - t0) / 0.6);
    const ex = x + (to[0] - x) * draw, ey = y + (to[1] - y) * draw;
    return <>
      <svg width={1280} height={720} style={{position: "absolute", left: 0, top: 0, opacity: k}}>
        <circle cx={x} cy={y} r={4} fill="none" stroke={INK} strokeWidth={1.4} />
        <polyline points={`${x},${y} ${ex},${ey} ${ex + (side === "l" ? -40 : 40) * draw},${ey}`} fill="none" stroke={INK} strokeWidth={1.2} />
      </svg>
      <div style={{position: "absolute", left: side === "l" ? to[0] - 300 : to[0] + 50, top: to[1] - 30, width: 250, textAlign: side === "l" ? "right" : "left", fontFamily: FONT, opacity: k * draw}}>
        <div style={{fontWeight: 700, fontSize: 34, color}}>{big}</div>
        <div style={{fontWeight: 500, fontSize: 15, color: "#C9D6E6", marginTop: 2}}>{label}</div>
      </div>
    </>;
  };
/* a numbered balloon, as on a drawing */
const Balloon: React.FC<{cam: number[]; p: number[]; t: number; t0: number; t1?: number; n: number; label?: string}> = ({cam, p, t, t0, t1 = 1e9, n, label}) => {
  const k = kOf(t, t0, t1); if (k < 0.003) return null;
  const [x0, y0] = project(cam, p[0], p[1], p[2]); const x = Math.min(1180, Math.max(100, x0)), y = Math.min(640, Math.max(190, y0));
  return <div style={{position: "absolute", left: x - 17, top: y - 17, opacity: k, transform: `scale(${0.8 + 0.2 * k})`, fontFamily: FONT}}>
    <div style={{width: 34, height: 34, borderRadius: 99, border: "1.5px solid #F5F5F7", background: "rgba(10,20,36,0.85)", color: "#F5F5F7", fontWeight: 700, fontSize: 16, display: "flex", alignItems: "center", justifyContent: "center"}}>{n}</div>
    {label && <div style={{position: "absolute", left: 42, top: 7, whiteSpace: "nowrap", fontWeight: 600, fontSize: 13, color: "#E6EDF5", textShadow: "0 1px 8px rgba(0,0,0,0.8)"}}>{label}</div>}
  </div>;
};
/* simple line icons (drawing style) */
const Shower = ({on}: {on: number}) => <svg width={34} height={44} viewBox="0 0 34 44"><path d="M8 4 h10 v4" stroke={INK} strokeWidth={1.6} fill="none" /><path d="M10 8 h16 l-2 4 h-12z" stroke={on ? HOT : INK} strokeWidth={1.6} fill="none" />
  {[0, 1, 2, 3].map((i) => <line key={i} x1={13 + i * 3.5} y1={15} x2={12 + i * 3.5} y2={38} stroke={on ? HOT : "#4E6A8A"} strokeWidth={1.4} strokeDasharray="3 3" />)}</svg>;
const Tub = ({on}: {on: number}) => <svg width={56} height={34} viewBox="0 0 56 34"><path d="M4 12 h48 v6 a12 12 0 0 1 -12 12 h-24 a12 12 0 0 1 -12 -12z" stroke={on ? HOT : INK} strokeWidth={1.6} fill={on ? "rgba(255,122,77,0.18)" : "none"} /><path d="M10 12 v-6 a3 3 0 0 1 6 0" stroke={INK} strokeWidth={1.4} fill="none" /></svg>;
const Car = () => <svg width={150} height={56} viewBox="0 0 150 56"><path d="M8 40 h134 v-10 l-14 -4 l-18 -16 h-56 l-20 18 l-24 4z" stroke={INK} strokeWidth={1.8} fill="none" /><circle cx={38} cy={42} r={9} stroke={INK} strokeWidth={1.8} fill="#0D2546" /><circle cx={112} cy={42} r={9} stroke={INK} strokeWidth={1.8} fill="#0D2546" /><path d="M56 12 v14 M88 12 v14" stroke={INK} strokeWidth={1.2} /></svg>;

const sc = Object.fromEntries(TL3.scenes.map((s) => [s.name, s]));

function Overlay({s, lt, st}: {s: Scene; lt: number; st: any}) {
  const t = lt, cam = st.cam, end = s.end - s.start;
  const A = (w: string | string[], frac = 0, li = -1, n = 0) => at(s, w, frac, li, n);
  switch (s.name) {
    case "intro": {
      const v2 = lineAt(s, 1), v3 = lineAt(s, 2);
      return <>
        <Track t={t} end={end} cues={[{t0: A(["meet"], 0, 0) - 0.05, title: "Meet AVITOR."}, {t0: v2 - 0.05, title: <>One machine. {C_(COOL, "Cool rooms")} and {C_(HOT, "hot water")}, together.</>, t1: v3 - 0.3}]} />
        <Callout cam={cam} p={[-0.3, 0.86, 0.25]} to={[300, 330]} side="l" t={t} t0={A("cool", 0.05, 2)} big="16°C" label="Cool air" color={COOL} />
        <Callout cam={cam} p={[0.3, 0.4, 0.25]} to={[960, 470]} side="r" t={t} t0={A("hot", 0.3, 2)} big="55°C" label="Hot water" color={HOT} />
        <Callout cam={cam} p={[0.3, 1.1, 0.25]} to={[960, 290]} side="r" t={t} t0={A("winter", 0.65, 2)} big="30°C" label="Warm air, in winter" color="#FFC46B" />
      </>;
    }
    case "plan": {
      const v2 = lineAt(s, 1);
      const rooms: [number[], string, string | string[], number][] = [[[-2.9, 4.1, -0.9], "BEDROOM 1", "four", 0], [[1.3, 4.1, -0.9], "BEDROOM 2", "four", 0.2], [[5.45, 4.1, -0.9], "BEDROOM 3", "four", 0.4],
        [[-6.3, 0.5, -3.3], "BEDROOM 4", "four", 0.6], [[-4.4, 0.5, 1.6], "LIVING", "living", 0], [[2.6, 0.5, 1.2], "KITCHEN · DINING", "kitchen", 0], [[3.5, 0.5, -4.2], "BATH", "bathrooms", 0], [[-4.2, 0.5, -4.9], "POOJA", "bathrooms", 0.3],
        [[-1.5, 0.5, 7.2], "POOL", "pool", 0], [[9.6, 1.6, -2.6], "AVITOR + TANK", "pool", 0.5], [[6.9, 3.2, -7.9], "STAFF ROOM · UTILITY", "pool", 0.8], [[8.4, 3.2, 6.5], "CAR PORCH", "pool", 1.0]];
      return <>
        <Track t={t} end={end} cues={[{t0: A(["picture", "villa"], 0.2, 0) - 0.2, title: "Picture a four-bedroom villa."}, {t0: A("each", 0.6, 1) - 0.1, title: "Every room wants something different. All at once."}]} />
        {rooms.map(([p, n, w, d], i) => <Pin key={i} cam={cam} p={[p[0], p[1] + (p[1] > 3 ? 3.2 : 0.4), p[2]]} t={t} t0={A(w, 0.2, 1) + d} t1={end + 0.3} size={13}>{n.charAt(0) + n.slice(1).toLowerCase()}</Pin>)}
        {void v2}
      </>;
    }
    case "rise":
      return <>
        <Track t={t} end={end} cues={[{t0: A("side", 0.25) - 0.2, title: "In the side yard, looking after every room."}]} />
        <Pin cam={cam} p={[9.9, 1.9, -3.6]} t={t} t0={A("avitor", 0.05) + 0.6} plain size={15}>AVITOR + hot-water tank</Pin>
      </>;
    case "pipes": {
      const blue = A("blue", 0.05, 1), red = A("red", 0.55, 1), v3 = lineAt(s, 2);
      return <>
        <Track t={t} end={end} cues={[{t0: 0.3, title: "Inside, just two kinds of pipe."}, {t0: blue - 0.1, title: <>{C_(COOL, "Blue:")} chilled water to every ceiling unit, and back.</>},
          {t0: red - 0.1, title: <>{C_(HOT, "Red:")} hot water to baths, kitchen, floors and pool.</>}, {t0: v3 - 0.05, title: "No gas in your home. Only water."}]} />
      </>;
    }
    case "liters": {
      const n = A(["570", "five", "hundred"], 0.3, 0), v2 = lineAt(s, 1), showers = A("showers", 0.2, 1), tubs = A("bathtubs", 0.4, 1), cost = A("costs", 0.8, 1);
      const count = Math.round(570 * clamp((t - n + 0.2) / 2.2) ** 0.8);
      return <>
        <Track t={t} end={end} cues={[{t0: A("heat", 0.5, 0) - 0.1, title: "From heat an ordinary AC throws away…", t1: v2 - 0.2}, {t0: cost - 0.1, title: <>…hot water at {C_(GREEN, "no extra cost")} while it cools.</>}]} />
        <Panel t={t} t0={n - 0.1} t1={v2 - 0.1} big={C_(HOT, count)} label="liters of hot water, every hour" sub="from one 5-ton AVITOR" />
        {kOf(t, v2, end + 0.3) > 0.01 && <div style={{position: "absolute", left: 690, top: 200, width: 540, fontFamily: FONT, opacity: kOf(t, v2, end + 0.3)}}>
          <div style={{fontWeight: 700, fontSize: 30, color: "#F5F5F7"}}>≈ 10 hot showers</div>
          <div style={{display: "flex", gap: 10, marginTop: 12, transform: "scale(1.35)", transformOrigin: "0 0", height: 64}}>{Array.from({length: 10}, (_, i) => <Shower key={i} on={t > showers + 0.12 * i ? 1 : 0} />)}</div>
          <div style={{fontWeight: 600, fontSize: 18, color: "#C9D6E6", margin: "18px 0 8px"}}>or ≈ 6 full bathtubs, every hour</div>
          <div style={{display: "flex", gap: 12, transform: "scale(1.35)", transformOrigin: "0 0", height: 50}}>{Array.from({length: 6}, (_, i) => <Tub key={i} on={t > tubs + 0.15 * i ? 1 : 0} />)}</div>
        </div>}
        <Foot t={t} t0={v2 + 0.5} t1={end}>570 L at 55 °C mixed to 40 °C ≈ 1,140 L of warm water; a shower ≈ 100 L, a bath ≈ 180 L. "No extra cost" while cooling and hot water run together.</Foot>
      </>;
    }
    case "usual": {
      const v2 = lineAt(s, 1), six = lineAt(s, 2);
      const G = [[3.4, 3.3, -4.72], [-3.8, 6.8, -5.12], [0.8, 6.8, -5.12], [5.0, 6.8, -5.12]];
      const gt = A(["geyser", "geezer"], 0.4, 1);
      return <>
        <Track t={t} end={end} cues={[{t0: 0.4, title: "Now, the way most villas are built today."}, {t0: six - 0.05, title: <>Six machines, {C_(HOT, "for one home.")}</>}]} />
        <Balloon cam={cam} p={[6.9, 10.4, -3.6]} t={t} t0={A("vrf", 0.1, 1)} n={1} label="VRF on the roof" />
        {G.map((p, i) => <Balloon key={i} cam={cam} p={p} t={t} t0={gt + 0.15 * i} n={2 + i} label={i === 0 ? "Geysers" : undefined} />)}
        <Balloon cam={cam} p={[5.7, 1.5, 7.2]} t={t} t0={A("heater", 0.85, 1)} n={6} label="Pool heater" />
        {void v2}
      </>;
    }
    case "twice": {
      const v2 = lineAt(s, 1), pay = A("pay", 0.8, 0);
      const tags: [string, string | string[]][] = [["6 machines to service", "service"], ["6 warranties", "warranties"], ["3 people to call", "call"]];
      const G2 = [[3.4, 3.4, -4.72], [-3.8, 6.9, -5.12], [0.8, 6.9, -5.12], [5.0, 6.9, -5.12]];
      const burn = A(["geezers", "geysers", "then"], 0.35, 0);
      return <>
        <Pin cam={cam} p={[6.4, 12.4, -3.6]} t={t} t0={A("sky", 0.25, 0) - 0.3} t1={burn - 0.2} dot={HOT} size={15}>Heat, thrown away</Pin>
        {G2.map((p, i) => <Pin key={i} cam={cam} p={p} t={t} t0={burn + 0.1 * i} t1={v2 - 0.3} dot={HOT} size={13}>Geyser</Pin>)}
        <Pin cam={cam} p={[5.7, 1.6, 7.2]} t={t} t0={burn + 0.5} t1={v2 - 0.3} dot={HOT} size={13}>Pool heater</Pin>
        <Track t={t} end={end} cues={[{t0: 0.2, title: <>The VRF {C_(HOT, "throws its heat into the sky.")}</>}, {t0: A(["geezers", "geysers", "then"], 0.35, 0) - 0.1, title: "Then three more heaters burn power to make it again."},
          {t0: pay - 0.1, title: <>You pay for the same heat {C_(HOT, "twice.")}</>}, {t0: v2 - 0.05, title: <>Copper {C_("#E39A55", "gas lines")} through every ceiling.</>,
            sub: <>{tags.map(([x, w], i) => <span key={i} style={{opacity: appear(t, A(w, 0.5 + 0.2 * i, 1) - 0.1, 0.4)}}>{i ? "  ·  " : ""}{x}</span>)}</>}]} />
      </>;
    }
    case "morning": {
      const v2 = lineAt(s, 1);
      const wait = clamp((t - 0.6) / 3.0);
      const bubble = (x: number, label: string, k: number, inner: React.ReactNode) => <div style={{position: "absolute", left: x - 170, top: 210, width: 340, height: 340, opacity: k, fontFamily: FONT}}>
        <svg width={340} height={340} style={{position: "absolute"}}><circle cx={170} cy={170} r={166} fill="rgba(8,22,44,0.55)" stroke={INK} strokeWidth={1.4} strokeDasharray="6 5" /></svg>
        <div style={{position: "absolute", top: 18, width: 340, textAlign: "center", fontSize: 11, letterSpacing: "0.2em", color: "#8FB6DD"}}>{label}</div>{inner}</div>;
      return <>
        <Track t={t} end={end} cues={[{t0: 0.3, title: "Every morning: switch the geyser on, then wait."}, {t0: v2 - 0.05, title: <>With AVITOR, the hot water is {C_(GREEN, "already waiting.")}</>}]} />
        {kOf(t, 0.4, end + 0.3) > 0.01 && <div style={{position: "absolute", left: 160, top: 470, width: 400, textAlign: "center", fontFamily: FONT, opacity: kOf(t, 0.4, end + 0.3)}}>
          <div style={{fontSize: 14, fontWeight: 600, letterSpacing: "0.12em", color: "#9AA6B6"}}>A GEYSER</div>
          <div style={{fontWeight: 700, fontSize: 64, color: HOT, fontVariantNumeric: "tabular-nums", lineHeight: 1.1}}>{`${String(Math.floor(15 * (1 - wait))).padStart(2, "0")}:${String(Math.floor((15 * (1 - wait) * 60) % 60)).padStart(2, "0")}`}</div>
          <div style={{fontWeight: 500, fontSize: 18, color: "#C9D6E6"}}>switched on, still not hot</div></div>}
        {kOf(t, v2 - 0.1, end + 0.3) > 0.01 && <div style={{position: "absolute", left: 760, top: 470, width: 400, textAlign: "center", fontFamily: FONT, opacity: kOf(t, v2 - 0.1, end + 0.3)}}>
          <div style={{fontSize: 14, fontWeight: 600, letterSpacing: "0.12em", color: "#9AA6B6"}}>AVITOR'S TANK</div>
          <div style={{fontWeight: 700, fontSize: 64, color: GREEN, lineHeight: 1.1}}>Ready</div>
          <div style={{fontWeight: 500, fontSize: 18, color: "#C9D6E6"}}>hot water, all day</div></div>}
        {void bubble}
      </>;
    }
    case "pool": {
      const v2 = lineAt(s, 1), warm = A("warm", 0.5, 1), cools = A(["cools", "cool"], 0.85, 1);
      return <>
        <Track t={t} end={end} cues={[{t0: 0.3, title: "The usual pool: its own heat pump, its own pipes."}, {t0: A("heat", 0.9, 0) - 0.2, title: <>And it {C_(HOT, "only heats.")}</>},
          {t0: v2 - 0.05, title: "AVITOR connects straight to the pool."}, {t0: warm - 0.1, title: <>{C_(HOT, "Warm")} in winter. {C_(COOL, "Cool")} at the peak of summer.</>}]} />
        <Pin cam={cam} p={[5.7, 1.35, 7.2]} t={t} t0={0.8} t1={v2 - 0.5} plain size={15}>Pool heat pump · heating only</Pin>
        <Pin cam={cam} p={[-1.5, 0.6, 7.2]} t={t} t0={cools} dot={COOL} size={15}>Pool cooled in summer</Pin>
        <Pin cam={cam} p={[-1.5, 0.6, 7.2]} t={t} t0={warm} t1={cools - 0.3} dot={HOT} size={15}>Pool warmed in winter</Pin>
      </>;
    }
    case "power": {
      const v2 = lineAt(s, 1), v3 = lineAt(s, 2), forty = A(["40", "forty"], 0.7, 0), eight = A(["eight", "8"], 0.6, 2);
      const km = Math.round(60 * clamp((t - v2 - 0.4) / 3.2) ** 0.8);
      const bars = kOf(t, 0.3, v2 - 0.2), grow = clamp((t - 0.4) / 1.2), ghost = clamp((t - forty + 0.2) / 0.6);
      return <>
        <Track t={t} end={end} cues={[{t0: forty - 0.2, title: <>One machine, on up to {C_(GREEN, "40% less power.")}*</>, t1: v2 - 0.2}, {t0: v2 - 0.05, title: "For every full hour it runs…"},
          {t0: v3 - 0.05, title: <>…and the geysers come {C_(GREEN, "off the walls.")}</>}]} />
        {bars > 0.01 && <svg width={1280} height={720} style={{position: "absolute", left: 0, top: 0, opacity: bars}}>
          <rect x={680} y={560 - 300 * grow} width={120} height={300 * grow} rx={8} fill="#E07A4A" />
          <rect x={900} y={560 - 180 * grow} width={120} height={180 * grow} rx={8} fill={GREEN} />
          <rect x={900} y={260} width={120} height={120} rx={8} fill="rgba(79,214,160,0.10)" stroke={GREEN} strokeWidth={1.4} strokeDasharray="6 5" opacity={ghost} />
          <text x={960} y={330} textAnchor="middle" fill={GREEN} fontFamily={FONT} fontWeight={700} fontSize={22} opacity={ghost}>−40%</text>
          <text x={740} y={592} textAnchor="middle" fill="#C9D6E6" fontFamily={FONT} fontSize={14}>VRF + geysers + pool heater</text>
          <text x={960} y={592} textAnchor="middle" fill="#C9D6E6" fontFamily={FONT} fontSize={14}>AVITOR</text></svg>}
        {kOf(t, v2, v3 - 0.2) > 0.01 && <div style={{position: "absolute", left: 640, top: 230, width: 560, fontFamily: FONT, opacity: kOf(t, v2, v3 - 0.2)}}>
          <Car /><div style={{fontWeight: 700, fontSize: 96, color: GREEN, lineHeight: 1, marginTop: 10}}>{km}<span style={{fontSize: 40}}> km</span></div>
          <div style={{fontWeight: 600, fontSize: 24, color: "#F5F5F7", marginTop: 10}}>in an electric car, from the energy it saves</div></div>}
        {kOf(t, v3, end + 0.3) > 0.01 && <div style={{position: "absolute", left: 0, top: 470, width: 1280, textAlign: "center", fontFamily: FONT, opacity: kOf(t, v3, end + 0.3)}}>
          <div style={{fontWeight: 700, fontSize: 44, color: GREEN, marginTop: 70, opacity: clamp((t - eight + 0.1) / 0.6)}}>8 kW of heaters, gone</div></div>}
        {WALLG_X.map((x, i) => <Pin key={i} cam={cam} p={[x * 1.25 + 0.6, 0.45, 0]} t={t} t0={v3 + 0.3 + 0.1 * i} t1={eight + 0.4} plain size={16}>2 kW</Pin>)}
        <Foot t={t} t0={forty + 0.2} t1={end}>*vs a VRF and separate water heaters doing the same work; savings depend on use. EV: ≈ 10 kWh saved per full-load hour (5 TR) ÷ ≈ 0.15 kWh/km. 8 kW: four geysers in a typical 4BHK load sheet.</Foot>
      </>;
    }
    case "safe": {
      const att = A("attention", 0.4, 0), v2 = lineAt(s, 1), v3 = lineAt(s, 2);
      const nk = kOf(t, A("alerts", 0.3, 1) - 0.2, v3 - 0.3);
      return <>
        <Track t={t} end={end} cues={[{t0: att - 0.3, title: "One room pauses. The rest of the house carries on."}, {t0: v2 - 0.05, title: "Safe mode, an alert, one tap, one team."},
          {t0: v3 - 0.05, title: <>{C_(GREEN, "3-year")} comprehensive warranty</>, sub: "on the outdoor unit"}]} />
        <Pin cam={cam} p={[1.3, 7.6, -1.5]} t={t} t0={att} dot="#9AA0AA">Paused</Pin>
        {[[-2.9, 7.6, -1.5], [5.45, 7.6, -1.5], [-4.6, 4.0, 0.8]].map((p, i) => <Pin key={i} cam={cam} p={p} t={t} t0={att + 0.8 + 0.12 * i} dot={GREEN} size={14}>Running</Pin>)}
        {nk > 0.01 && <div style={{position: "absolute", left: 640 - 250, top: 580, width: 500, padding: "14px 20px", boxSizing: "border-box", borderRadius: 20, background: "rgba(28,31,38,0.9)", opacity: nk, fontFamily: FONT, display: "flex", alignItems: "center", gap: 16}}>
          <Img src={staticFile("AVITOR-symbol-white.svg")} style={{width: 34, height: 34}} />
          <div><div style={{color: "#F5F5F7", fontWeight: 600, fontSize: 16}}>Bedroom 2 needs attention</div><div style={{color: "#9AA0AA", fontWeight: 500, fontSize: 13, marginTop: 3}}>Our team is on it · visit booked in one tap</div></div></div>}
      </>;
    }
    case "town": {
      const v2 = lineAt(s, 1), v3 = lineAt(s, 2), v4 = lineAt(s, 3), v5 = lineAt(s, 4);
      const lab: [number[], string, string][] = [[[-28, 0.5, 2], "VILLAS", "villas"], [[-4, 0.5, -64], "ROW HOUSES", "row"], [[72, 0.5, 44], "APARTMENT TOWERS", "towers"], [[0, 0.5, -11], "CLUBHOUSE", "clubhouse"]];
      const n600 = Math.round(600 * clamp((t - v4 - 0.6) / 1.6)), n100 = Math.round(100 * clamp((t - A(["avitor", "with"], 0.75, 3) - 0.1) / 0.8));
      return <>
        <Track t={t} end={end} cues={[{t0: 0.2, title: "Now, scale it up."}, {t0: v2 - 0.05, title: "A whole township."}, {t0: v3 - 0.05, title: "Every home gets its own AVITOR. So does the clubhouse."},
          {t0: v5 + 1.7, title: <>No refrigerant in a single home. {C_(GREEN, "No geyser on a single wall.")}</>}]} />
        {lab.map(([p, n, w], i) => <Pin key={i} cam={cam} p={[p[0], 9, p[2]]} t={t} t0={A(w, 0.3 + 0.15 * i, 1) - 0.1} t1={v3 + 0.6} size={15}>{n.charAt(0) + n.slice(1).toLowerCase()}</Pin>)}
        {kOf(t, v4 - 0.05, v5 + 1.6) > 0.01 && <div style={{position: "absolute", left: 0, top: 210, width: 1280, display: "flex", justifyContent: "center", gap: 60, fontFamily: FONT, opacity: kOf(t, v4 - 0.05, v5 + 1.6)}}>
          {[["The usual way", n600, HOT, "machines for 100 villas"], ["With AVITOR", n100, GREEN, "machines for 100 villas"]].map(([h, n, c, l], i) =>
            <div key={i} style={{width: 340, padding: "24px 28px", boxSizing: "border-box", borderRadius: 22, background: "rgba(10,16,28,0.84)", textAlign: "center"}}>
              <div style={{fontSize: 15, fontWeight: 600, letterSpacing: "0.12em", color: "#9AB3CF"}}>{String(h).toUpperCase()}</div>
              <div style={{fontSize: 92, fontWeight: 700, color: String(c), lineHeight: 1.05}}>{i === 0 ? "≈ " : ""}{n as number}</div>
              <div style={{fontSize: 16, color: "#C9D6E6"}}>{l}</div></div>)}</div>}
        <Foot t={t} t0={v4} t1={v5 + 1.6}>Illustration: one VRF, four geysers and a pool heater per villa, vs one AVITOR per villa. Towers: one AVITOR per flat, in the shaft.</Foot>
      </>;
    }
    case "range":
      return <>
        <Track t={t} end={end} cues={[{t0: 0.2, title: <>Seven models, {C_(COOL, "3 to 20 TR.")}</>, sub: "The right size for every home."}]} />
        {S7_X.map(([x], i) => <Pin key={i} cam={cam} p={[x, -0.16, 0.5]} t={t} t0={1.2 + 0.18 * i} plain size={13}>{[3, 5, 8, 10, 12, 16, 20][i]} TR</Pin>)}
      </>;
    case "recap": {
      const cells: [string, string, string][] = [["16°C", "Cool air", COOL], ["55°C", "Hot water", HOT], ["30°C", "Warm air in winter", "#FFC46B"],
        ["570 L/hr", "Hot water from a 5 TR", HOT], ["≈ 10 / 6", "Hot showers / bathtubs an hour", HOT], ["No extra cost", "Hot water while it cools", GREEN],
        ["Up to 40%", "Less power", GREEN], ["≈ 60 km", "EV driving per hour saved", GREEN], ["8 kW", "Of geysers off the walls", GREEN],
        ["Pool", "Warmed in winter, cooled in summer", COOL], ["Only water", "No gas inside, no geysers", "#8FE3FF"], ["Safe mode", "One tap, one team", "#F5F5F7"],
        ["3 years", "Comprehensive warranty, outdoor unit", "#F5F5F7"], ["1 per home", "Villas, row houses, towers, clubhouse", "#F5F5F7"], ["7 models", "3 to 20 TR", "#F5F5F7"]];
      const k = kOf(t, 0.2, end + 0.3);
      return <div style={{position: "absolute", left: 70, top: 96, width: 1140, opacity: k, fontFamily: FONT}}>
        <div style={{textAlign: "center", fontWeight: 600, fontSize: 34, color: "#F5F5F7", marginBottom: 6}}>Everything, on one page.</div>
        <div style={{textAlign: "center", fontWeight: 500, fontSize: 16, color: "#B9BEC7", marginBottom: 18}}>AVITOR for villas and townships · Patent applied</div>
        <div style={{display: "grid", gridTemplateColumns: "repeat(5, 1fr)", gap: 10}}>
          {cells.map(([bb, l, c], i) => <div key={i} style={{padding: "12px 14px", borderRadius: 14, background: "rgba(22,25,32,0.86)", height: 84, boxSizing: "border-box", opacity: appear(t, 0.5 + 0.22 * i, 0.4)}}>
            <div style={{fontSize: 23, fontWeight: 700, color: c, letterSpacing: "-0.01em"}}>{bb}</div><div style={{fontSize: 13.5, fontWeight: 500, color: "#C3C8D0", marginTop: 4, lineHeight: 1.25}}>{l}</div></div>)}</div>
        <div style={{marginTop: 14, textAlign: "center", fontSize: 12, color: "#8E939C"}}>Figures for a 5 TR AVITOR. Savings depend on how much cooling and hot water you use together.</div>
      </div>;
    }
    case "close": {
      const ch = A("changes", 0.3), dn = A(["doesnt", "doesn"], 0.75);
      const k1 = kOf(t, ch - 0.5, 3.4), k2 = kOf(t, dn - 0.4, 3.4), ek = appear(t, 3.8, 1.0), line = (d: number) => clamp((t - 4.1 - d) / 0.7);
      return <AbsoluteFill style={{alignItems: "center", fontFamily: FONT}}>
        {k1 > 0.01 && <div style={{position: "absolute", top: 46, width: 1280, textAlign: "center", fontWeight: 600, fontSize: 44, color: "#F5F5F7", opacity: k1}}>Weather changes. <span style={{opacity: k2}}>AVITOR doesn’t.</span></div>}
        {ek > 0.01 && <>
          <Img src={staticFile("AVITOR-wordmark-R-white.svg")} style={{position: "absolute", top: 220, width: 340, opacity: ek}} />
          <div style={{position: "absolute", top: 330, opacity: line(0), fontSize: 13, letterSpacing: "0.32em", color: "#C9CDD4", border: "1px solid rgba(201,205,212,0.5)", borderRadius: 99, padding: "6px 18px"}}>PATENT APPLIED</div>
          <div style={{position: "absolute", top: 392, opacity: line(0.3), fontSize: 26, fontWeight: 600, color: "#F5F5F7", letterSpacing: "0.02em"}}>+91 98201 12340 &nbsp;|&nbsp; +91 91526 13999</div>
          <div style={{position: "absolute", top: 446, width: 760, textAlign: "center", opacity: line(0.6), fontSize: 15, lineHeight: 1.5, color: "#9AA0AA"}}>
            A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400077</div></>}
      </AbsoluteFill>;
    }
  }
  return null;
}

const CHAPTERS: [string, string[]][] = [["MEET AVITOR", ["intro"]], ["THE VILLA", ["plan", "rise", "pipes", "liters"]], ["THE USUAL WAY", ["usual", "twice"]],
  ["THE DIFFERENCE", ["morning", "pool", "power"]], ["PEACE OF MIND", ["safe"]], ["THE TOWNSHIP", ["town", "range"]]];
const SPANS = CHAPTERS.map(([label, n]) => ({label, a: sc[n[0]]?.start ?? 0, b: sc[n[n.length - 1]]?.end ?? 0}));
const Timer: React.FC<{t: number}> = ({t}) => {
  const i = SPANS.findIndex((c) => t >= c.a && t < c.b); if (i < 0) return null;
  const c = SPANS[i], left = Math.max(0, c.b - t), dur = c.b - c.a, lt = t - c.a, n = Math.ceil(left - 1e-6);
  const prog = (left / dur) * (i === 0 ? 1 : EASE(clamp(lt / 0.55))), R = 20, CC = 2 * Math.PI * R;
  return <svg width={110} height={110} viewBox="0 0 110 110" style={{position: "absolute", right: 10, top: 8, opacity: 0.85 * appear(t, 1.0, 1.0)}}>
    <circle cx={55} cy={46} r={R} fill="rgba(8,14,28,0.3)" stroke="rgba(255,255,255,0.14)" strokeWidth={2} />
    <circle cx={55} cy={46} r={R} fill="none" stroke="rgba(236,240,246,0.6)" strokeWidth={2} strokeLinecap="round" strokeDasharray={`${CC * prog} ${CC}`} transform="rotate(-90 55 46)" />
    <text x={55} y={46} textAnchor="middle" dominantBaseline="central" fontFamily={FONT} fontWeight={500} fontSize={16} fill="rgba(245,245,247,0.86)">{n}</text>
    <text x={55} y={84} textAnchor="middle" fontFamily={FONT} fontWeight={600} fontSize={8} letterSpacing={1.3} fill="rgba(225,230,238,0.6)">{c.label}</text></svg>;
};

export const Film03: React.FC = () => {
  const frame = useCurrentFrame(); const {fps} = useVideoConfig(); const t = frame / fps;
  const {st, s, lt} = stateAt(t);
  const fade = clamp(t / 1.0) * (1 - clamp((t - (TL3.total - 0.8)) / 0.8));
  return <AbsoluteFill style={{backgroundColor: "#000"}}><AbsoluteFill style={{opacity: fade}}>
    <Stage03 t={t} />
    <div style={{position: "absolute", left: 0, top: 0, width: 1280, height: 190, background: "linear-gradient(180deg, rgba(6,9,16,0.55) 0%, rgba(6,9,16,0.28) 55%, rgba(6,9,16,0) 100%)"}} />
    <Overlay s={s} lt={lt} st={st} />
    <Timer t={t} />
  </AbsoluteFill></AbsoluteFill>;
};
export const F03_TOTAL = TL3.total;
