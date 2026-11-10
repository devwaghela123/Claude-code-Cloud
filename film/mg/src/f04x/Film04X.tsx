/* Film 04 composition, "See the heat" (factories): the 3D stage + the type layer.
   Type: one title at a time, top centre, on its spoken word, with a small safety-yellow kicker naming the part of the story
   (no chapter timer this time); world labels never in the title zone; every number footnoted with its source.
   The thermal camera gets its own HUD: corner marks, the palette scale, spot readings in °C. */
import React from "react";
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {Stage04X as Stage04} from "./Stage04X";
import {Scene, appear, leave, clamp} from "../ui";
import {stateAt, project, TL4, at, lineAt, STUDIO, ESTATE_Z, METER_AT, GENSET_AT, CAR_AT, MODELS7, FRIDGE_AT} from "../f04/dir04";
import {YARD, YS, HERO, SECTORS, ESTATE_X, HEAVY_X} from "../f04/plant";

const fontHandle = delayRender("fonts");
Promise.all([["BOLD", 700], ["MEDIUM", 500], ["REGULAR", 400]].map(([w, n]) =>
  new FontFace("SF Pro Display", `url(${staticFile(`fonts/SFPRODISPLAY${w}.OTF`)})`, {weight: String(n)}).load().then((f) => (document as any).fonts.add(f))))
  .then(() => continueRender(fontHandle)).catch(() => continueRender(fontHandle));

const COOL = "#7CC4FF", HOT = "#FF7A45", YEL = "#F2B705", SAVE = "#F2C46D", GREYT = "#B9BEC2";
const FONT = "SF Pro Display";
const C_ = (c: string, s: React.ReactNode) => <span style={{color: c}}>{s}</span>;
const textLen = (n: React.ReactNode): number => typeof n === "string" ? n.length : Array.isArray(n) ? n.reduce((a: number, b) => a + textLen(b), 0)
  : React.isValidElement(n) ? textLen((n.props as any).children) : 0;

type Cue = {t0: number; t1?: number; title?: React.ReactNode; sub?: React.ReactNode};
function Track({t, cues, end, kicker}: {t: number; cues: Cue[]; end: number; kicker?: string}) {
  const cs = [...cues].sort((a, b) => a.t0 - b.t0);
  const kk = kicker ? Math.min(appear(t, (cs[0]?.t0 ?? 0) - 0.2, 0.5), leave(t, end + 0.35, 0.35)) : 0;
  return <>
    {kk > 0.01 && <div style={{position: "absolute", top: 34, width: 1280, textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 12.5, letterSpacing: "0.34em", color: YEL, opacity: kk}}>{kicker}</div>}
    {cs.map((c, i) => {
      const t1 = Math.min(c.t1 ?? 1e9, i + 1 < cs.length ? cs[i + 1].t0 - 0.05 : end + 0.35);
      const k = Math.min(appear(t, c.t0, 0.5), leave(t, t1, 0.35));
      if (k <= 0.002) return null;
      const size = 40, sz = c.title ? Math.min(size, 1120 / Math.max(1, textLen(c.title) * 0.5)) : size;
      return <div key={i} style={{position: "absolute", left: 80, top: 56, width: 1120, textAlign: "center", opacity: k, transform: `translateY(${(1 - appear(t, c.t0, 0.5)) * 10}px)`, fontFamily: FONT}}>
        {c.title && <div style={{fontWeight: 600, fontSize: sz, lineHeight: 1.1, color: "#F5F5F7", letterSpacing: "-0.015em", textShadow: "0 2px 16px rgba(0,0,0,0.5)"}}>{c.title}</div>}
        {c.sub && <div style={{fontWeight: 500, fontSize: 20, lineHeight: 1.3, color: GREYT, marginTop: 11, textShadow: "0 2px 12px rgba(0,0,0,0.5)"}}>{c.sub}</div>}
      </div>;
    })}
  </>;
}
const Pin: React.FC<{cam: number[]; p: number[]; t: number; t0: number; t1?: number; dot?: string; size?: number; plain?: boolean; children: React.ReactNode}> =
  ({cam, p, t, t0, t1 = 1e9, dot, size = 16, plain, children}) => {
    const k = Math.min(appear(t, t0, 0.5), leave(t, t1, 0.35));
    if (k <= 0.002) return null;
    const [x0, y0] = project(cam, p[0], p[1], p[2]);
    const x = Math.min(1120, Math.max(160, x0)), y = Math.min(640, Math.max(190, y0));
    return <div style={{position: "absolute", left: x - 250, top: y - size, width: 500, textAlign: "center", opacity: k, fontFamily: FONT}}>
      <span style={{fontWeight: 600, fontSize: size, color: "#F5F5F7", ...(plain ? {textShadow: "0 1px 10px rgba(0,0,0,0.8)"} :
        {background: "rgba(14,17,19,0.8)", padding: `${size * 0.32}px ${size * 0.72}px`, borderRadius: 999})}}>
        {dot && <span style={{display: "inline-block", width: size * 0.42, height: size * 0.42, borderRadius: 99, background: dot, marginRight: size * 0.42, verticalAlign: "middle"}} />}
        {children}</span>
    </div>;
  };
/* a spot reading on the thermal image: a small reticle and the temperature */
const Spot: React.FC<{cam: number[]; p: number[]; t: number; t0: number; t1?: number; c: string; children: React.ReactNode}> = ({cam, p, t, t0, t1 = 1e9, c, children}) => {
  const k = Math.min(appear(t, t0, 0.4), leave(t, t1, 0.3));
  if (k <= 0.002) return null;
  const [x0, y0] = project(cam, p[0], p[1], p[2]);
  const x = Math.min(1180, Math.max(100, x0)), y = Math.min(650, Math.max(190, y0));
  return <div style={{position: "absolute", left: x - 14, top: y - 14, opacity: k, fontFamily: FONT}}>
    <svg width={28} height={28} style={{position: "absolute"}}><circle cx={14} cy={14} r={9} fill="none" stroke="#fff" strokeWidth={1.5} /><path d="M14 0v8M14 20v8M0 14h8M20 14h8" stroke="#fff" strokeWidth={1.5} /></svg>
    <div style={{position: "absolute", left: 34, top: 2, whiteSpace: "nowrap", fontWeight: 700, fontSize: 19, color: c, textShadow: "0 1px 8px rgba(0,0,0,0.9)", fontVariantNumeric: "tabular-nums"}}>{children}</div>
  </div>;
};
const Foot: React.FC<{t: number; t0: number; t1: number; children: React.ReactNode}> = ({t, t0, t1, children}) => {
  const k = Math.min(appear(t, t0, 0.5), leave(t, t1, 0.35));
  return k > 0.002 ? <div style={{position: "absolute", left: 120, width: 1040, top: 676, textAlign: "center", fontFamily: FONT, fontSize: 12.5, lineHeight: 1.4, color: "#959A98", opacity: k}}>{children}</div> : null;
};
/* left-aligned pointers: a heading and items that land on their words */
const Points: React.FC<{t: number; t0: number; t1: number; head?: React.ReactNode; items: [React.ReactNode, number, string?][]; top?: number}> = ({t, t0, t1, head, items, top = 230}) => {
  const k0 = Math.min(appear(t, t0, 0.5), leave(t, t1, 0.35));
  if (k0 <= 0.002) return null;
  return <div style={{position: "absolute", left: 64, top: top - 30, padding: "30px 40px", fontFamily: FONT, opacity: k0, width: 760,
    background: "linear-gradient(90deg, rgba(5,7,9,0.72) 0%, rgba(5,7,9,0.5) 60%, rgba(5,7,9,0) 100%)", borderRadius: 18}}>
    {head && <div style={{fontWeight: 700, fontSize: 46, lineHeight: 1.08, color: "#F5F5F7", letterSpacing: "-0.02em", marginBottom: 24}}>{head}</div>}
    {items.map(([x, ti, col], i) => { const k = appear(t, ti - 0.15, 0.4);
      return <div key={i} style={{display: "flex", alignItems: "center", gap: 16, marginTop: i ? 16 : 0, opacity: k, transform: `translateX(${(1 - k) * -14}px)`}}>
        <span style={{width: 10, height: 10, borderRadius: 2, background: col ?? YEL, flex: "none"}} />
        <span style={{fontWeight: 600, fontSize: 25, color: "#E9ECEE", lineHeight: 1.25}}>{x}</span></div>; })}
  </div>;
};
const Panel: React.FC<{t: number; t0: number; t1: number; big: React.ReactNode; label: React.ReactNode; sub?: React.ReactNode; left?: number; top?: number}> = ({t, t0, t1, big, label, sub, left = 700, top = 210}) => {
  const k = Math.min(appear(t, t0, 0.5), leave(t, t1, 0.35));
  if (k <= 0.002) return null;
  return <div style={{position: "absolute", left, top, width: 540, textAlign: "left", fontFamily: FONT, opacity: k}}>
    <div style={{fontWeight: 700, fontSize: 96, lineHeight: 1, color: SAVE, letterSpacing: "-0.03em", fontVariantNumeric: "tabular-nums"}}>{big}</div>
    <div style={{fontWeight: 600, fontSize: 26, color: "#F5F5F7", marginTop: 14}}>{label}</div>
    {sub && <div style={{fontWeight: 500, fontSize: 18, color: GREYT, marginTop: 8}}>{sub}</div>}
  </div>;
};
/* the thermal camera's own frame: corner marks, the mode, the palette scale */
const Hud: React.FC<{k: number}> = ({k}) => {
  if (k < 0.02) return null;
  const c = "rgba(255,255,255,0.75)";
  return <div style={{position: "absolute", inset: 0, opacity: Math.min(1, k * 1.4), fontFamily: FONT}}>
    <svg width={1280} height={720} style={{position: "absolute"}}>
      {[[40, 40, 1, 1], [1240, 40, -1, 1], [40, 680, 1, -1], [1240, 680, -1, -1]].map(([x, y, sx, sy], i) =>
        <path key={i} d={`M${x} ${y + sy * 34}V${y}H${x + sx * 34}`} fill="none" stroke={c} strokeWidth={2} />)}
      <defs><linearGradient id="iron" x1="0" y1="1" x2="0" y2="0">
        {[["0", "#020010"], ["0.2", "#2B086B"], ["0.4", "#8C0F7A"], ["0.6", "#E03824"], ["0.8", "#FC9E14"], ["1", "#FFF7D6"]].map(([o, s]) => <stop key={o} offset={o} stopColor={s} />)}</linearGradient></defs>
      <rect x={1214} y={250} width={10} height={220} fill="url(#iron)" rx={2} />
    </svg>
    <div style={{position: "absolute", left: 1150, top: 238, width: 56, textAlign: "right", fontSize: 12, fontWeight: 600, color: c}}>70 °C</div>
    <div style={{position: "absolute", left: 1150, top: 462, width: 56, textAlign: "right", fontSize: 12, fontWeight: 600, color: c}}>0 °C</div>
    <div style={{position: "absolute", left: 58, top: 652, fontSize: 12, fontWeight: 600, letterSpacing: "0.3em", color: c}}>THERMAL · IRONBOW</div>
  </div>;
};

const sc = Object.fromEntries(TL4.scenes.map((s) => [s.name, s]));
void sc;
const UY = (h: number) => [YARD.unit.x, h * YS, YARD.unit.z] as number[];

function Overlay({s, lt, st}: {s: Scene; lt: number; st: any}) {
  const t = lt, cam = st.cam, end = s.end - s.start;
  const A = (w: string | string[], frac = 0, li = -1, n = 0) => at(s, w, frac, li, n);
  switch (s.name) {
    case "open":
      return <Track t={t} end={end} cues={[
        {t0: A("built", 0) - 0.15, title: "You built this."},
        {t0: A("every", 0, 0) - 0.1, title: "Every machine here, you chose.", sub: t > A("rupee", 0.3, 0) - 0.1 ? "Every rupee it costs, you know." : " "},
        {t0: lineAt(s, 1) - 0.05, title: "So here's one cost you've never seen."}]} />;
    case "thermal":
      return <Track t={t} end={end} kicker="THE HIDDEN COST" cues={[{t0: A("thermal", 0) - 0.3, title: "Look at your factory through a thermal camera."}]} />;
    case "heatout":
      return <>
        <Track t={t} end={end} kicker="THE HIDDEN COST" cues={[{t0: A("chiller", 0) - 0.2, title: <>Your chiller throws your process heat {C_(HOT, "into the sky")}.</>, sub: t > A("day", 0) - 0.1 ? "All day." : " "}]} />
        <Spot cam={cam} p={[YARD.chiller.x, 4.4, YARD.chiller.z]} t={t} t0={A("throws", 0.2)} c="#FFF2C8">46 °C</Spot>
        <Spot cam={cam} p={[13.0, HERO.H + 0.4, 3.0]} t={t} t0={A("sky", 0.2)} c="#FFB36B">35 °C roof</Spot>
        <Pin cam={cam} p={[YARD.chiller.x, -0.4, YARD.chiller.z + 1]} t={t} t0={0.6} plain size={15}>Chiller</Pin>
      </>;
    case "boiler":
      return <>
        <Track t={t} end={end} kicker="THE HIDDEN COST" cues={[{t0: A("boiler", 0) - 0.3, title: "Then your boiler burns fuel and power to make heat again.", sub: t > A("washing", 0) - 0.1 ? "For washing, cleaning, and your people." : " "}]} />
        <Spot cam={cam} p={[YARD.boiler.x + 1.5, 9.6, YARD.boiler.z - 1.2]} t={t} t0={A("burns", 0.2)} c="#FFF7DE">180 °C</Spot>
        <Pin cam={cam} p={[YARD.boiler.x, -0.4, YARD.boiler.z + 2.6]} t={t} t0={0.6} plain size={15}>Boiler</Pin>
      </>;
    case "twice":
      return <Track t={t} end={end} kicker="THE HIDDEN COST" cues={[{t0: A("same", 0) - 0.2, title: <>The same heat. {C_(HOT, "Paid for twice.")}</>}]} />;
    case "meet":
      return <Track t={t} end={end} kicker="THE MACHINE" cues={[{t0: 0.2, title: "Meet AVITOR."}]} />;
    case "fridge":
      return <>
        <Track t={t} end={end} kicker="HOW IT WORKS" cues={[{t0: 0.2, title: "Think of the fridge in your canteen."},
          {t0: A("keeps", 0) - 0.2, title: <>It keeps the inside {C_(COOL, "cold")} by pushing the {C_(HOT, "heat")} out of the back.</>},
          {t0: A("touch", 0) - 0.2, title: <>Touch the back of a fridge: it's {C_(HOT, "warm")}.</>}]} />
        <Spot cam={cam} p={[FRIDGE_AT[0], 1.1, FRIDGE_AT[2]]} t={t} t0={A("cold", 0.4)} t1={A("touch", 0.3)} c="#B9A5FF">4 °C inside</Spot>
        <Spot cam={cam} p={[FRIDGE_AT[0], 1.2, FRIDGE_AT[2] - 0.45]} t={t} t0={A("touch", 1.0) + 1.2} c="#FFD27A">45 °C at the back</Spot>
      </>;
    case "idea":
      return <>
        <Track t={t} end={end} kicker="HOW IT WORKS" cues={[{t0: 0.2, title: "AVITOR works on the same idea, at factory scale."},
          {t0: A("takes", 0) - 0.2, title: <>It takes heat from where you {C_(COOL, "don't want it")}, and puts it where you {C_(HOT, "do")}.</>}]} />
        <Pin cam={cam} p={[STUDIO.x - 3.4, 2.5, STUDIO.z - 1.4]} t={t} t0={A("takes", 0.3)} dot={COOL}>Your process</Pin>
        <Pin cam={cam} p={[STUDIO.x - 2.6, 1.95, STUDIO.z + 1.3]} t={t} t0={A("puts", 0.3)} dot={HOT}>Hot water</Pin>
      </>;
    case "four":
      return <>
        <Track t={t} end={end} kicker="THE MACHINE" cues={[{t0: 0.2, title: "One outdoor machine. Four things."}]} />
        <Points t={t} t0={A("chilled", 0) - 0.4} t1={end} top={230} items={[
          [<>{C_(COOL, "7 °C")} chilled water · your process</>, A("chilled", 0), COOL],
          [<>{C_(COOL, "16 °C")} cool air · your people</>, A("cool", 0, 0, 0), COOL],
          [<>{C_(HOT, "55 °C")} hot water · washing, canteen, showers</>, A("hot", 0), HOT],
          [<>{C_("#FFC46B", "30 °C")} warm air · in winter</>, A("winter", 0), "#FFC46B"]]} />
      </>;
    case "inside": {
      const P = (x: number, y: number, z: number) => [STUDIO.x + x, y, STUDIO.z + z];
      return <>
        <Track t={t} end={end} kicker="THE SCIENCE" cues={[
          {t0: 0.2, title: "Inside, it's simple physics."},
          {t0: A("cold", 0) - 0.2, title: <>The {C_(COOL, "cold side")} pulls heat out of your water.</>},
          {t0: A("compressor", 0) - 0.2, title: "A compressor lifts that heat,", sub: "the way a pump lifts water to a tank."},
          {t0: A("hot", 0, 0, 0) - 0.2, title: <>The {C_(HOT, "hot side")} puts it into your hot water.</>}]} />
        <Pin cam={cam} p={P(-1.6, 2.35, 0)} t={t} t0={A("cold", 0.2)} t1={end} plain size={15}>Cold side</Pin>
        <Pin cam={cam} p={P(0, 0.05, -0.9)} t={t} t0={A("compressor", 0.2)} t1={end} plain size={15}>Compressor</Pin>
        <Pin cam={cam} p={P(1.6, 2.35, 0)} t={t} t0={A("hot", 0.2, 0, 0)} t1={end} plain size={15}>Hot side</Pin>
        <Spot cam={cam} p={P(-0.8, 2.2, -0.45)} t={t} t0={A("compressor", 0.6)} c="#C9B8FF">2 °C gas</Spot>
        <Spot cam={cam} p={P(0.8, 2.2, -0.45)} t={t} t0={A("lifts", 0.6)} c="#FFF2C8">58 °C gas</Spot>
        <Spot cam={cam} p={P(-3.2, 0.8, 0)} t={t} t0={A("water", 0.5, 0, 0)} c="#B9A5FF">7 °C</Spot>
        <Spot cam={cam} p={P(3.2, 1.5, 0)} t={t} t0={A("hot", 0.6, 0, 0)} c="#FFD27A">55 °C</Spot>
      </>;
    }
    case "gas": {
      const v2 = lineAt(s, 1);
      return <>
        <Track t={t} end={end} kicker="THE MACHINE" cues={[{t0: 0.2, title: "The gas never leaves the machine.", sub: t > A("water", 0.2, 0) - 0.1 ? "Only water goes into your plant." : " "},
          {t0: v2 - 0.05, title: <>Seven models, {C_(COOL, "3 to 20 TR")}.</>, sub: t > A("patent", 0, 1) - 0.1 ? <>Patent applied{t > A("warranty", 0, 1) - 0.1 ? " · 3-year comprehensive warranty on the outdoor unit" : ""}</> : " "}]} />
        {MODELS7.map(([x], i) => <Pin key={i} cam={cam} p={[STUDIO.x + x, -0.16, STUDIO.z + 0.5]} t={t} t0={v2 + 0.5 + 0.14 * i} plain size={13}>{[3, 5, 8, 10, 12, 16, 20][i]} TR</Pin>)}
      </>;
    }
    case "plant":
      return <>
        <Track t={t} end={end} kicker="YOUR FACTORY" cues={[{t0: A("chilled", 0, 0) - 0.3, title: <>{C_(COOL, "Chilled water")} to your process and your air handlers.</>, sub: t > A("heat", 0, 0) - 0.1 ? "The heat it picks up comes back to the machine." : " "}]} />
        <Pin cam={cam} p={UY(1.6)} t={t} t0={1.2}>AVITOR</Pin>
        <Pin cam={cam} p={[-6.8, 5.6, -4.4]} t={t} t0={A("process", 0.3, 0)} dot={COOL}>Process</Pin>
        <Pin cam={cam} p={[0.8, 3.0, -6.9]} t={t} t0={A("handlers", 0.3, 0)} dot={COOL}>Air handler</Pin>
      </>;
    case "tank":
      return <>
        <Track t={t} end={end} kicker="YOUR FACTORY" cues={[{t0: A("instead", 0) - 0.2, title: <>Instead of the sky, the heat goes {C_(HOT, "into the tank")}.</>},
          {t0: A("every", 0) - 0.2, title: <>For every 5 TR of cooling, up to {C_(HOT, "570 liters")} of hot water an hour.*</>}]} />
        <Spot cam={cam} p={[YARD.tank.x, 2.0, YARD.tank.z]} t={t} t0={A("tank", 0.5)} c="#FFF2C8">55 °C</Spot>
        <Spot cam={cam} p={[15.2, 3.4, YARD.unit.z + 0.13]} t={t} t0={A("instead", 0.6)} c="#B9A5FF">7 °C</Spot>
        <Foot t={t} t0={A("every", 0.2)} t1={end}>*570 L/hr at 55 °C is the 5 TR model's figure, while cooling; bigger models scale with their cooling (estimate).</Foot>
      </>;
    case "uses":
      return <>
        <Track t={t} end={end} kicker="YOUR FACTORY" cues={[{t0: A("hot", 0) - 0.2, title: "Hot, from heat you've already paid for."}]} />
        <Pin cam={cam} p={[8.5, 2.9, -5.2]} t={t} t0={A("wash", 0.2)} dot={HOT}>Wash bay</Pin>
        <Pin cam={cam} p={[-4.1, 4.8, -4.4]} t={t} t0={A("clean", 0.2)} dot={HOT}>CIP rinse</Pin>
        <Pin cam={cam} p={[-11.2, 1.6, 3.4]} t={t} t0={A("canteen", 0.2)} dot={HOT}>Canteen</Pin>
        <Pin cam={cam} p={[-11.6, 3.0, -1.9]} t={t} t0={A("showers", 0.2)} dot={HOT}>Showers</Pin>
      </>;
    case "reheat":
      return <>
        <Track t={t} end={end} kicker="THE SCIENCE" cues={[{t0: 0.2, title: "Clean rooms get a bonus."}, {t0: A("dry", 0) - 0.2, title: <>To dry the air, you {C_(COOL, "over-cool")} it, then {C_(HOT, "heat it back up")}.</>},
          {t0: A("reheat", 0) - 0.2, title: "That reheat now comes from the same hot water."}]} />
        <Spot cam={cam} p={[0.0, 1.6, -6.2]} t={t} t0={A("over", 0.5)} c="#B9A5FF">9 °C air</Spot>
        <Spot cam={cam} p={[2.4, 1.6, -6.2]} t={t} t0={A("heat", 0.4)} c="#FFC48A">22 °C air</Spot>
      </>;
    case "bill": {
      const v2 = lineAt(s, 1);
      return <>
        <Track t={t} end={end} kicker="THE BILL" cues={[{t0: 0.1, title: "A factory pays for two things."}, {t0: v2 - 0.05, title: <>Up to {C_(SAVE, "40% less power")}. So both come down.*</>}]} />
        <Points t={t} t0={A("units", 0, 0) - 0.4} t1={end} top={250} items={[
          [<>The units you use <span style={{color: GREYT, fontWeight: 500}}>(kVAh)</span></>, A("units", 0, 0)],
          [<>The peak you pull <span style={{color: GREYT, fontWeight: 500}}>(kVA)</span></>, A("peak", 0, 0)]]} />
        <Meter cam={cam} t={t} k={1} rate={1} />
        <Foot t={t} t0={v2 + 0.4} t1={end}>*vs a separate chiller and electric water heating doing the same work; depends on how much cooling and hot water run together.</Foot>
      </>;
    }
    case "numbers": {
      const k30 = A(["30", "thirty"], 0, 0), k12 = A(["12", "twelve"], 0, 0), kr = A(["85", "eighty"], 0, 0);
      const big = t < k12 - 0.2 ? "30,000" : t < kr - 0.2 ? "12,000" : "~₹85,000";
      const lab = t < k12 - 0.2 ? "units a month on cooling and hot water" : t < kr - 0.2 ? "units saved, every month" : "saved every month*";
      return <>
        <Track t={t} end={end} kicker="THE BILL" cues={[{t0: k30 - 0.6, title: "Take a plant like yours."}, {t0: A("seven", 0) - 0.3, title: <>At {C_(SAVE, "~₹7 a unit")}, anywhere in India.*</>}]} />
        <Panel t={t} t0={k30 - 0.3} t1={end + 0.3} left={92} top={250} big={big} label={lab} sub={t > kr ? "That's over ₹10 lakh a year. On diesel days, each saved unit is worth ~3×." : undefined} />
        <Meter cam={cam} t={t} k={1} rate={t > k12 ? 0.6 : 1} />
        <Foot t={t} t0={k12} t1={end}>*Illustration: 30,000 units/month on cooling + hot water, up to 40% saved = 12,000 units × ~₹7 (HT industrial energy charge, ~₹5–7.5 a unit across states, e.g. MSEDCL ₹7.11/kVAh FY 2026-27; demand, wheeling and duty not counted). Diesel ≈ ₹25–30 a unit.</Foot>
      </>;
    }
    case "travel": {
      const v2 = lineAt(s, 1), dr = A("drive", 0.5, 1), tm = A(["30", "thirty"], 0, 1);
      return <>
        <Track t={t} end={end} kicker="THE BILL" cues={[{t0: 0.3, title: "You travel more than anyone in your company."}, {t0: v2 - 0.05, title: <>12,000 units: Mumbai to Delhi and back, {C_(SAVE, "30 times")}.*</>, sub: t > tm + 0.4 ? "Every month. In an electric car." : " "}]} />
        <MapCard t={t} t0={dr - 0.6} t1={end} trips={Math.max(1, Math.round(30 * clamp((t - tm + 0.6) / 1.6)))} />
        <Foot t={t} t0={v2 + 0.4} t1={end}>*An electric car covers about 7 km per unit; 12,000 units ≈ 84,000 km; Mumbai–Delhi–Mumbai is about 2,800 km by road.</Foot>
      </>;
    }
    case "data": {
      const v2 = lineAt(s, 1);
      return <>
        <Track t={t} end={end} kicker="WHO IT'S FOR" cues={[{t0: 0.3, title: "India is building factories faster than ever."},
          {t0: v2 - 0.05, title: <>Almost all of them need two things: something {C_(COOL, "cooled")}, something {C_(HOT, "washed")}.</>}]} />
        <Points t={t} t0={A("most", 0, 0) - 0.3} t1={v2 - 0.3} top={230} items={[
          [<>{C_(SAVE, "2,42,395 → 2,60,061")} factories, 2018-19 → 2023-24</>, A("faster", 0.4, 0)],
          [<>Most new ones: food · textiles · garments · metal parts · machines</>, A("most", 0.3, 0)],
          [<>Biggest growth: cars · chemicals · food · medicines</>, A("growth", 0.3, 0)]]} />
        <Foot t={t} t0={A("faster", 0.4, 0)} t1={v2 - 0.3}>Sources: Annual Survey of Industries (MoSPI) via RBI Handbook T116; Udyam registrations by NIC, Jul 2020 – Jul 2024 (Lok Sabha); ASI 2023-24 GVA.</Foot>
      </>;
    }
    case "proof":
      return <>
        <Track t={t} end={end} kicker="THE PROOF" cues={[{t0: 0.2, title: "Here's the proof."}, {t0: A("place", 0, 0) - 0.4, title: "What each kind of factory needs, on one scale."},
          {t0: A("every", 0, 1) - 0.3, title: <>Every one lands {C_(SAVE, "inside the range")}.</>}]} />
        <Ruler s={s} t={t} />
        <Foot t={t} t0={A("food", 0, 1)} t1={end}>Typical temperatures for each need; above 55 °C, AVITOR pre-heats. Your plant's own numbers decide the model and the size.</Foot>
      </>;
    case "people":
      return <>
        <Track t={t} end={end} kicker="THE PROOF" cues={[{t0: 0.2, title: "And every factory, whatever it makes, has people."}]} />
        <Pin cam={cam} p={[-2, 2.2, 0.4]} t={t} t0={A("floor", 0.2)} dot={COOL}>Cool air on the floor · 16 °C</Pin>
        <Pin cam={cam} p={[-11.2, 1.6, 3.4]} t={t} t0={A("canteen", 0.2)} dot={HOT}>Canteen · hot water</Pin>
        <Pin cam={cam} p={[-11.6, 3.0, -1.9]} t={t} t0={A("showers", 0.2)} dot={HOT}>Showers · hot water</Pin>
        <Pin cam={cam} p={[-6, 2.4, -2]} t={t} t0={A("winter", 0.2)} dot="#FFC46B">Warm air in winter · 30 °C</Pin>
      </>;
    case "notfit":
      return <>
        <Track t={t} end={end} kicker="THE PROOF" cues={[{t0: 0.2, title: "Steel, cement and glass furnaces need far more than 55 °C.", sub: t > A("rather", 0) - 0.1 ? "We'd rather tell you that up front." : " "}]} />
        {["Steel", "Cement", "Glass"].map((n, i) => <Pin key={i} cam={cam} p={[HEAVY_X[i], -0.6, ESTATE_Z + 5]} t={t} t0={A(["steel", "cement", "glass"][i], 0.2)} plain size={15}>{n}</Pin>)}
        <Spot cam={cam} p={[HEAVY_X[1] - 1.6, 12, ESTATE_Z]} t={t} t0={A("heat", 0.3)} c="#FFF7DE">far above 55 °C</Spot>
      </>;
    case "fits":
      return <Track t={t} end={end} kicker="WHO IT'S FOR" cues={[{t0: 0.2, title: <>If your factory {C_(COOL, "cools")} something and {C_(HOT, "washes")} something,</>, sub: t > A("fits", 0) - 0.15 ? "AVITOR fits." : " "}]} />;
    case "sectors": {
      const names = ["food", "bakeries", "beverages", ["pharma", "farmer"], "electronics", "auto", "plastics", "textiles", "cosmetics", "seafood", "specialty", "leather"];
      return <>
        <Track t={t} end={end} kicker="WHO IT'S FOR" cues={[{t0: 0.2, title: <>In {C_(SAVE, "12 industries")}, AVITOR is the best fit.</>, sub: "For the heating and cooling they need."}]} />
        {SECTORS.map((n, i) => { const t0 = at(s, names[i] as any, 0.08 * i, 1), t1 = i < 11 ? at(s, names[i + 1] as any, 0.08 * (i + 1), 1) + 0.25 : end;
          return <Pin key={i} cam={cam} p={[ESTATE_X[i] + 1.2, 6.4, ESTATE_Z + 2]} t={t} t0={t0 - 0.12} t1={t1} size={19}>
            <span style={{color: YEL, marginRight: 10, fontVariantNumeric: "tabular-nums"}}>{String(i + 1).padStart(2, "0")}</span>{n}</Pin>; })}
      </>;
    }
    case "list": {
      const v2 = lineAt(s, 1);
      return <>
        <Track t={t} end={end} kicker="WHO IT'S FOR" cues={[{t0: 0.2, title: <>If your plant {C_(COOL, "cools")} something and {C_(HOT, "washes")} something,</>, sub: "you belong on this list."},
          {t0: v2 - 0.05, title: "Steel, cement and glass furnaces need far more than 55 °C.", sub: t > A("rather", 0, 1) - 0.1 ? "We'd rather tell you that up front." : " "}]} />
        {["Steel", "Cement", "Glass"].map((n, i) => <Pin key={i} cam={cam} p={[HEAVY_X[i], -0.6, ESTATE_Z + 5]} t={t} t0={A(["steel", "cement", "glass"][i], 0.2, 1)} plain size={15}>{n}</Pin>)}
        <Spot cam={cam} p={[HEAVY_X[1] - 1.6, 12, ESTATE_Z]} t={t} t0={A("heat", 0.3, 1)} c="#FFF7DE">far above 55 °C</Spot>
      </>;
    }
    case "win": {
      const nk = Math.min(appear(t, A("notified", 0.5) - 0.2, 0.5), leave(t, end + 0.3, 0.35));
      return <>
        <Track t={t} end={end} kicker="PEACE OF MIND" cues={[{t0: A("attention", 0) - 0.3, title: "If a unit needs attention, it goes into safe mode."}, {t0: A("one", 0.1, 0, 1) - 0.2, title: "One team. One app. For all of it."}]} />
        {nk > 0.01 && <div style={{position: "absolute", left: 640 - 250, top: 580, width: 500, padding: "14px 20px", borderRadius: 18, background: "rgba(14,17,19,0.92)", opacity: nk, fontFamily: FONT, display: "flex", alignItems: "center", gap: 16}}>
          <Img src={staticFile("AVITOR-symbol-white.svg")} style={{width: 34, height: 34}} />
          <div><div style={{color: "#F5F5F7", fontWeight: 600, fontSize: 16}}>Unit 1 needs attention · safe mode</div>
            <div style={{color: "#9AA0AA", fontWeight: 500, fontSize: 13, marginTop: 3}}>Our team has been notified automatically.</div></div></div>}
      </>;
    }
    case "close": {
      const v2 = lineAt(s, 1);
      const ch = A("changes", 0.3, 1), dn = A(["doesnt", "doesn"], 0.75, 1);
      const k1 = Math.min(appear(t, ch - 0.5, 0.5), leave(t, v2 + 2.6, 0.35)), k2 = Math.min(appear(t, dn - 0.4, 0.5), leave(t, v2 + 2.6, 0.35));
      const ek = appear(t, v2 + 3.0, 1.0), line = (d: number) => clamp((t - v2 - 3.3 - d) / 0.7);
      return <AbsoluteFill style={{alignItems: "center", fontFamily: FONT}}>
        <Track t={t} end={v2 - 0.3} cues={[{t0: A("best", 0) - 0.2, title: "The best factories don't waste anything.", sub: t > A("heat", 0, 0) - 0.1 ? "Not even heat." : " "}]} />
        {k1 > 0.01 && <div style={{position: "absolute", top: 290, fontWeight: 600, fontSize: 50, color: "#F5F5F7", opacity: k1}}>Weather changes.</div>}
        {k2 > 0.01 && <div style={{position: "absolute", top: 356, fontWeight: 600, fontSize: 50, color: "#F5F5F7", opacity: k2}}>AVITOR doesn’t.</div>}
        {ek > 0.01 && <>
          <div style={{position: "absolute", inset: 0, background: "#07090B", opacity: 0.9 * ek}} />
          <Img src={staticFile("AVITOR-wordmark-R-white.svg")} style={{position: "absolute", top: 220, width: 340, opacity: ek}} />
          <div style={{position: "absolute", top: 330, opacity: line(0), fontSize: 13, letterSpacing: "0.32em", color: "#C9CDD0", border: "1px solid rgba(201,205,208,0.5)", borderRadius: 99, padding: "6px 18px"}}>PATENT APPLIED</div>
          <div style={{position: "absolute", top: 392, opacity: line(0.3), fontSize: 26, fontWeight: 600, color: "#F5F5F7", letterSpacing: "0.02em"}}>+91 98201 12340 &nbsp;|&nbsp; +91 91526 13999</div>
          <div style={{position: "absolute", top: 446, width: 760, textAlign: "center", opacity: line(0.6), fontSize: 15, lineHeight: 1.5, color: "#9AA09E"}}>
            A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400077</div>
        </>}
      </AbsoluteFill>;
    }
  }
  return null;
}

/* the proof: one temperature scale, AVITOR's band from 7 to 55 °C, and what each kind of factory needs, row by row */
const NEEDS: [string, string | string[], [number, number, string], [number, number, string] | null][] = [
  ["Food processing", "food", [7, 10, "process water"], [45, 55, "line washing"]],
  ["Pharma", ["pharma", "farmer"], [7, 12, "clean-room coils"], [35, 45, "reheat"]],
  ["Car parts", "car", [18, 25, "coolant"], [50, 55, "parts washing"]],
  ["Plastics", "plastics", [10, 15, "mould cooling"], null],
  ["Textiles & garments", "textiles", [16, 26, "floor air"], [40, 50, "wash water"]],
  ["Beverages", "beverages", [7, 10, "process cooling"], [45, 55, "bottle rinse"]],
  ["Bakeries", "bakeries", [7, 12, "dough water"], [40, 50, "washing"]],
  ["Electronics", "electronics", [16, 22, "clean rooms"], [35, 45, "reheat"]],
  ["Cosmetics", "cosmetics", [10, 15, "vessel cooling"], [45, 55, "vessel heating"]],
  ["Chemicals", "chemicals", [10, 15, "reactor cooling"], [40, 55, "jacket heating"]],
  ["Leather", "leather", [16, 26, "floor air"], [35, 45, "drum water"]],
];
const Ruler: React.FC<{s: Scene; t: number}> = ({s, t}) => {
  const X0 = 330, X1 = 1180, Tm = (c: number) => X0 + (c / 60) * (X1 - X0), top = 190;
  const kb = appear(t, at(s, "seven", 0.0, 0) - 0.4, 0.6);
  return <div style={{position: "absolute", inset: 0, fontFamily: FONT}}>
    <svg width={1280} height={720} style={{position: "absolute", opacity: kb}}>
      <defs><linearGradient id="band" x1="0" x2="1"><stop offset="0" stopColor={COOL} stopOpacity={0.28} /><stop offset="1" stopColor={HOT} stopOpacity={0.28} /></linearGradient></defs>
      <rect x={Tm(7)} y={top} width={Tm(55) - Tm(7)} height={NEEDS.length * 37 + 26} rx={8} fill="url(#band)" />
      <line x1={X0} x2={X1} y1={top} y2={top} stroke="rgba(255,255,255,0.35)" />
      {[0, 10, 20, 30, 40, 50, 60].map((c) => <g key={c}><line x1={Tm(c)} x2={Tm(c)} y1={top - 6} y2={top} stroke="rgba(255,255,255,0.5)" />
        <text x={Tm(c)} y={top - 12} textAnchor="middle" fill="rgba(255,255,255,0.7)" fontSize={12} fontWeight={600}>{c} °C</text></g>)}
      <text x={Tm(7)} y={top + NEEDS.length * 37 + 46} textAnchor="middle" fill={COOL} fontSize={15} fontWeight={700}>7 °C</text>
      <text x={Tm(55)} y={top + NEEDS.length * 37 + 46} textAnchor="middle" fill={HOT} fontSize={15} fontWeight={700}>55 °C</text>
      <text x={(Tm(7) + Tm(55)) / 2} y={top + NEEDS.length * 37 + 46} textAnchor="middle" fill="#F5F5F7" fontSize={15} fontWeight={700}>AVITOR's range</text>
    </svg>
    {NEEDS.map(([name, w, c, h], i) => {
      const t0 = at(s, w as any, 0.0, 1) - 0.15, k = appear(t, t0, 0.45), y = top + 18 + i * 37;
      if (k < 0.01) return null;
      const seg = (r: [number, number, string], col: string) => <div style={{position: "absolute", left: Tm(r[0]), top: y + 4, width: Math.max(8, Tm(r[1]) - Tm(r[0])), height: 12, borderRadius: 6, background: col}} />;
      return <div key={i} style={{opacity: k}}>
        <div style={{position: "absolute", left: 92, top: y - 2, width: 220, textAlign: "right", color: "#F5F5F7", fontWeight: 600, fontSize: 17}}>{name}</div>
        {seg(c, COOL)}{h && seg(h, HOT)}
        {(!h || Tm(h[0]) - Tm(c[1]) > 7.2 * (c[2].length + h[2].length) + 34) && <div style={{position: "absolute", left: Tm(c[1]) + 8, top: y + 1, color: "#C9DDF0", fontSize: 12.5, fontWeight: 500, whiteSpace: "nowrap"}}>{c[2]}</div>}
        {h && <div style={{position: "absolute", left: Tm(h[0]) - 8, top: y + 1, transform: "translateX(-100%)", color: "#F3CDB8", fontSize: 12.5, fontWeight: 500, whiteSpace: "nowrap"}}>{h[2]}</div>}
        <div style={{position: "absolute", left: X1 + 12, top: y - 1, color: SAVE, fontWeight: 700, fontSize: 16}}>✓</div>
      </div>;
    })}
  </div>;
};

/* the HT meter's display: kVAh ticking (slower once AVITOR saves) */
const Meter: React.FC<{cam: number[]; t: number; k: number; rate: number}> = ({cam, t, k, rate}) => {
  if (k < 0.01) return null;
  const [x, y] = project(cam, METER_AT[0], 1.78, METER_AT[2] + 0.28);
  const [x2] = project(cam, METER_AT[0] + 0.45, 1.78, METER_AT[2] + 0.28);
  const w = Math.max(40, (x2 - x) * 2), v = Math.floor(482316 + t * 37 * rate);
  return <div style={{position: "absolute", left: x - w / 2, top: y - w * 0.16, width: w, textAlign: "center", opacity: k, fontFamily: "monospace", fontWeight: 700, fontSize: w * 0.15, color: "#7CF0A8", letterSpacing: "0.06em", textShadow: "0 0 6px rgba(124,240,168,0.6)"}}>
    {v.toLocaleString("en-IN")}<div style={{fontSize: w * 0.075, opacity: 0.8}}>kVAh</div></div>;
};

/* Mumbai -> Delhi -> Mumbai on a simple map card, with two postcards (India Gate, the Gateway of India) and the trip count */
const MapCard: React.FC<{t: number; t0: number; t1: number; trips: number}> = ({t, t0, t1, trips}) => {
  const k = Math.min(appear(t, t0, 0.6), leave(t, t1, 0.35));
  if (k <= 0.002) return null;
  const pr = clamp((t - t0 - 0.3) / 2.2);
  const M_ = [118, 300], D_ = [222, 92];
  const path = `M${M_[0]} ${M_[1]} C 120 210, 170 130, ${D_[0]} ${D_[1]}`;
  return <div style={{position: "absolute", left: 760, top: 170, width: 440, height: 440, opacity: k, fontFamily: FONT}}>
    <div style={{position: "absolute", inset: 0, borderRadius: 22, background: "rgba(12,15,17,0.86)", border: "1px solid rgba(255,255,255,0.08)"}} />
    <svg width={440} height={440} style={{position: "absolute"}}>
      <path d={path} fill="none" stroke="rgba(242,196,109,0.25)" strokeWidth={3} strokeDasharray="2 7" strokeLinecap="round" />
      <path d={path} fill="none" stroke={SAVE} strokeWidth={3.5} strokeLinecap="round" pathLength={1} strokeDasharray={`${Math.min(1, pr * 2)} 1`} />
      <path d={path} fill="none" stroke="#FFFFFF" strokeOpacity={0.9} strokeWidth={2} strokeLinecap="round" pathLength={1} strokeDasharray={`${Math.max(0, pr * 2 - 1)} 1`} transform="translate(6,4)" />
      {[M_, D_].map(([x, y], i) => <g key={i}><circle cx={x} cy={y} r={7} fill={SAVE} /><circle cx={x} cy={y} r={14} fill="none" stroke={SAVE} strokeOpacity={0.4} strokeWidth={2} /></g>)}
    </svg>
    <div style={{position: "absolute", left: M_[0] + 18, top: M_[1] - 12, color: "#F5F5F7", fontWeight: 600, fontSize: 18}}>Mumbai</div>
    <div style={{position: "absolute", left: D_[0] + 18, top: D_[1] - 12, color: "#F5F5F7", fontWeight: 600, fontSize: 18}}>Delhi</div>
    <Postcard x={268} y={150} rot={4} label="Delhi" kind="gate" />
    <Postcard x={190} y={300} rot={-5} label="Mumbai" kind="gateway" />
    <div style={{position: "absolute", left: 26, top: 382, color: SAVE, fontWeight: 700, fontSize: 40, fontVariantNumeric: "tabular-nums"}}>× {trips}<span style={{color: GREYT, fontSize: 17, fontWeight: 500, marginLeft: 12}}>round trips a month</span></div>
  </div>;
};
const Postcard: React.FC<{x: number; y: number; rot: number; label: string; kind: "gate" | "gateway"}> = ({x, y, rot, label, kind}) =>
  <div style={{position: "absolute", left: x, top: y, width: 150, height: 104, transform: `rotate(${rot}deg)`, background: "#EDE6D6", borderRadius: 4, boxShadow: "0 6px 18px rgba(0,0,0,0.5)", padding: 7}}>
    <svg width={136} height={70} viewBox="0 0 136 70">
      <rect width={136} height={70} fill={kind === "gate" ? "#E9B98A" : "#9FC3D6"} />
      <rect y={54} width={136} height={16} fill={kind === "gate" ? "#8FA66B" : "#5E8BA3"} />
      {kind === "gate" ? <g fill="#B9876A"><rect x={46} y={14} width={44} height={42} /><rect x={42} y={10} width={52} height={7} /><rect x={58} y={28} width={20} height={28} fill="#E9B98A" /><path d="M58 28 a10 10 0 0 1 20 0" fill="#E9B98A" /></g>
        : <g fill="#D8C8A8"><rect x={36} y={18} width={64} height={38} /><rect x={33} y={10} width={10} height={14} /><rect x={93} y={10} width={10} height={14} /><rect x={58} y={8} width={20} height={12} /><rect x={58} y={32} width={20} height={24} fill="#9FC3D6" /><path d="M58 32 a10 10 0 0 1 20 0" fill="#9FC3D6" /></g>}
    </svg>
    <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 12, color: "#3A332A", marginTop: 4, letterSpacing: "0.12em"}}>{label.toUpperCase()}</div>
  </div>;

export const Film04X: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const {st, s, lt} = stateAt(t);
  const fade = clamp(t / 1.0) * (1 - clamp((t - (TL4.total - 0.8)) / 0.8));
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <AbsoluteFill style={{opacity: fade}}>
        <Stage04 t={t} />
        <div style={{position: "absolute", left: 0, top: 0, width: 1280, height: 200, background: "linear-gradient(180deg, rgba(4,6,8,0.62) 0%, rgba(4,6,8,0.3) 55%, rgba(4,6,8,0) 100%)"}} />
        <Hud k={st.therm > 0.98 ? 1 : st.therm * 0.6} />
        <Overlay s={s} lt={lt} st={st} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
export const F04X_TOTAL = TL4.total;
void METER_AT; void CAR_AT; void UY;
