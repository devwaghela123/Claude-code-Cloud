/* Film 01 v12 composition, "At home with AVITOR": the 3D stage + a strict type layer.
   Type rules (Dev, 5 Nov; the AI-slop tells): one title at a time in one place (top centre), one subtitle under it,
   plain white SF Pro with at most one solid accent colour (no gradient text, no glow), nothing overlaps other text,
   small labels on the world are kept on screen and out of the title zone, every line appears on its spoken word,
   and every number says where it comes from. */
import React from "react";
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {Stage01, UNITS7_X, PLACES_X, TOKP, BIG_AT} from "../f01/Stage01";
import {Scene, appear, leave, clamp, EASE} from "../ui";
import {stateAt, project, TL1, LIFT, at, lineAt, PAUSED, STUDIO_TANK} from "../f01/dir01";
import {ROOMS, UNIT_AT, TANK_AT, YS, IDX} from "../f01/home";
import {setFont} from "../world/type3d";

const fontHandle = delayRender("fonts");
Promise.all([
  ...[["BOLD", 700], ["MEDIUM", 500], ["REGULAR", 400]].map(([w, n]) =>
    new FontFace("SF Pro Display", `url(${staticFile(`fonts/SFPRODISPLAY${w}.OTF`)})`, {weight: String(n)}).load().then((f) => (document as any).fonts.add(f))),
  fetch(staticFile("fonts/SFPRODISPLAYBOLD.OTF")).then((r) => r.arrayBuffer()).then(setFont),
]).then(() => continueRender(fontHandle));

const COOL = "#7CC4FF", HOT = "#FF6B4A", SAVE = "#F2C46D", GREYT = "#B9BEC2";
const FONT = "SF Pro Display";
const C_ = (c: string, s: React.ReactNode) => <span style={{color: c}}>{s}</span>;
const textLen = (n: React.ReactNode): number => typeof n === "string" ? n.length : Array.isArray(n) ? n.reduce((a: number, b) => a + textLen(b), 0)
  : React.isValidElement(n) ? textLen((n.props as any).children) : 0;

type Cue = {t0: number; t1?: number; title?: React.ReactNode; sub?: React.ReactNode};
function Track({t, cues, end, y = 46, size = 40, x = 640, width = 1120}: {t: number; cues: Cue[]; end: number; y?: number; size?: number; x?: number; width?: number}) {
  const cs = [...cues].sort((a, b) => a.t0 - b.t0);
  return <>{cs.map((c, i) => {
    const t1 = Math.min(c.t1 ?? 1e9, i + 1 < cs.length ? cs[i + 1].t0 - 0.05 : end + 0.35);
    const k = Math.min(appear(t, c.t0, 0.5), leave(t, t1, 0.35));
    if (k <= 0.002) return null;
    const sz = c.title ? Math.min(size, width / Math.max(1, textLen(c.title) * 0.5)) : size;
    return <div key={i} style={{position: "absolute", left: x - width / 2, top: y, width, textAlign: "center", opacity: k,
      transform: `translateY(${(1 - appear(t, c.t0, 0.5)) * 10}px)`, fontFamily: FONT}}>
      {c.title && <div style={{fontWeight: 600, fontSize: sz, lineHeight: 1.1, color: "#F5F5F7", letterSpacing: "-0.015em", textShadow: "0 2px 16px rgba(0,0,0,0.45)"}}>{c.title}</div>}
      {c.sub && <div style={{fontWeight: 500, fontSize: Math.round(size * 0.5), lineHeight: 1.3, color: GREYT, marginTop: size * 0.28, textShadow: "0 2px 12px rgba(0,0,0,0.45)"}}>{c.sub}</div>}
    </div>;
  })}</>;
}
const Pin: React.FC<{cam: number[]; p: number[]; t: number; t0: number; t1?: number; dot?: string; size?: number; plain?: boolean; children: React.ReactNode}> =
  ({cam, p, t, t0, t1 = 1e9, dot, size = 16, plain, children}) => {
    const k = Math.min(appear(t, t0, 0.5), leave(t, t1, 0.35));
    if (k <= 0.002) return null;
    const [x0, y0] = project(cam, p[0], p[1], p[2]);
    const x = Math.min(1120, Math.max(160, x0)), y = Math.min(640, Math.max(178, y0));
    return <div style={{position: "absolute", left: x - 250, top: y - size, width: 500, textAlign: "center", opacity: k, fontFamily: FONT}}>
      <span style={{fontWeight: 600, fontSize: size, color: "#F5F5F7", ...(plain ? {textShadow: "0 1px 10px rgba(0,0,0,0.7)"} :
        {background: "rgba(16,22,24,0.78)", padding: `${size * 0.32}px ${size * 0.72}px`, borderRadius: 999})}}>
        {dot && <span style={{display: "inline-block", width: size * 0.42, height: size * 0.42, borderRadius: 99, background: dot, marginRight: size * 0.42, verticalAlign: "middle"}} />}
        {children}</span>
    </div>;
  };
const Foot: React.FC<{t: number; t0: number; t1: number; children: React.ReactNode}> = ({t, t0, t1, children}) => {
  const k = Math.min(appear(t, t0, 0.5), leave(t, t1, 0.35));
  return k > 0.002 ? <div style={{position: "absolute", left: 120, width: 1040, top: 672, textAlign: "center", fontFamily: FONT, fontSize: 12.5, lineHeight: 1.4, color: "#959A98", opacity: k}}>{children}</div> : null;
};
const Panel: React.FC<{t: number; t0: number; t1: number; big: React.ReactNode; label: React.ReactNode; sub?: React.ReactNode; color?: string; extra?: React.ReactNode}> =
  ({t, t0, t1, big, label, sub, color = "#F5F5F7", extra}) => {
    const k = Math.min(appear(t, t0, 0.5), leave(t, t1, 0.35));
    if (k <= 0.002) return null;
    return <div style={{position: "absolute", left: 700, top: 200, width: 520, textAlign: "left", fontFamily: FONT, opacity: k, transform: `translateY(${(1 - appear(t, t0, 0.5)) * 10}px)`}}>
      <div style={{fontWeight: 700, fontSize: 108, lineHeight: 1, color, letterSpacing: "-0.03em", fontVariantNumeric: "tabular-nums"}}>{big}</div>
      <div style={{fontWeight: 600, fontSize: 27, color: "#F5F5F7", marginTop: 14}}>{label}</div>
      {sub && <div style={{fontWeight: 500, fontSize: 19, color: GREYT, marginTop: 8}}>{sub}</div>}
      {extra}
    </div>;
  };

const sc = Object.fromEntries(TL1.scenes.map((s) => [s.name, s]));
const roomTop = (i: number, st: any, h = 2.6) => {
  const d = ROOMS[i]; const L = LIFT(d.z0 > 0); const k = st.lift[i];
  return [(d.x0 + d.x1) / 2, h + k * L.y + st.homeY, (d.z0 + d.z1) / 2 + k * L.z];
};

function Overlay({s, lt, st}: {s: Scene; lt: number; st: any}) {
  const t = lt, cam = st.cam, end = s.end - s.start;
  const A = (w: string | string[], frac = 0, li = -1, n = 0) => at(s, w, frac, li, n);
  switch (s.name) {
    case "intro":
      return <Track t={t} end={end} cues={[
        {t0: A(["this"], 0, 0) - 0.05, title: "This is AVITOR."},
        {t0: A("one", 0, 1) - 0.05, title: <>{C_(COOL, "Cools your home.")} {C_(HOT, "Heats your water.")}</>},
        {t0: A("both", 0.72, 1) - 0.05, title: "Both, at the same time."}]} />;
    case "basics": {
      const off = lineAt(s, 1);
      const items: [number, string, string, string][] = [[A("cool", 0.05, 0), "16°", "Cool air", COOL], [A("hot", 0.3, 0), "55°", "Hot water", HOT], [A("winter", 0.6, 0), "30°", "Warm air in winter", "#FFC46B"]];
      return <>
        {items.map(([t0, n, lab, col], i) => {
          const k = Math.min(appear(t, t0, 0.5), leave(t, off - 0.2, 0.4));
          if (k < 0.01) return null;
          const [x, y] = project(cam, TOKP[i][0], TOKP[i][1], TOKP[i][2]);
          return <div key={i} style={{position: "absolute", left: x - 120, top: y - 22, width: 240, textAlign: "center", opacity: k, fontFamily: FONT}}>
            <div style={{fontWeight: 700, fontSize: 32, color: col}}>{n}</div>
            <div style={{fontWeight: 500, fontSize: 16, color: "#D5D9DA", marginTop: 60}}>{lab}</div>
          </div>;
        })}
        <Track t={t} end={end} cues={[{t0: off - 0.05, title: "It sits outside, and runs everything inside."}]} />
      </>;
    }
    case "home":
      return <>
        <Track t={t} end={end} cues={[
          {t0: A("picture", 0.05, 0) - 0.1, title: "Picture a three-bedroom home.", sub: "About 1,700 sq ft"},
          {t0: A("living", 0.02, 1) - 0.1, title: "A living room, a kitchen, three bedrooms, two bathrooms."},
          {t0: A("cool", 0.7, 1) - 0.1, title: <>{C_(COOL, "Cool air")} or {C_(HOT, "hot water")}, often both at once.</>}]} />
        <Pin cam={cam} p={roomTop(IDX.living, st)} t={t} t0={A("living", 0.02, 1)} t1={end}>Living room</Pin>
        <Pin cam={cam} p={roomTop(IDX.kitchen, st)} t={t} t0={A("kitchen", 0.1, 1)} t1={end}>Kitchen</Pin>
        <Pin cam={cam} p={roomTop(IDX.master, st)} t={t} t0={A("bedrooms", 0.2, 1)} t1={end}>Bedroom</Pin>
        <Pin cam={cam} p={roomTop(IDX.bath, st)} t={t} t0={A("bathrooms", 0.3, 1)} t1={end}>Bathroom</Pin>
      </>;
    case "yard":
      return <>
        <Track t={t} end={end} cues={[{t0: A("back", 0.1) - 0.1, title: "Out back: the machine and its hot-water tank."}, {t0: A("whole", 0.8) - 0.3, title: "That's the whole system."}]} />
        <Pin cam={cam} p={[UNIT_AT.x, 1.5 * YS + 0.15 + st.homeY, UNIT_AT.z]} t={t} t0={A("machine", 0.35)}>AVITOR</Pin>
        <Pin cam={cam} p={[TANK_AT.x, 1.3 * YS + 0.25 + st.homeY, TANK_AT.z]} t={t} t0={A("tank", 0.5)} dot={HOT}>Hot-water tank</Pin>
      </>;
    case "pipes":
      return <Track t={t} end={end} cues={[
        {t0: A("two", 0.1) - 0.1, title: "Two kinds of pipe."},
        {t0: A("blue", 0.2) - 0.1, title: <>Two {C_(COOL, "blue")}: chilled water to every ceiling unit.</>, sub: "Out, and back."},
        {t0: A("red", 0.6) - 0.1, title: <>Two {C_(HOT, "red")}: hot water to every tap, shower and warm floor.</>, sub: "Out, and back."}]} />;
    case "bedroom":
      return <>
        <Track t={t} end={end} cues={[{t0: A("cool", 0.2) - 0.1, title: <>{C_(COOL, "Cool air")}, all night.</>, sub: "From a slim unit in the ceiling."},
          {t0: A("nothing", 0.7) - 0.1, title: "Nothing on the wall. Nothing on your balcony."}]} />
        <Pin cam={cam} p={[roomTop(IDX.master, st, 3.2)[0], roomTop(IDX.master, st, 3.2)[1], roomTop(IDX.master, st, 3.2)[2] - 0.8]} t={t} t0={A("slim", 0.4)} dot={COOL}>Ceiling unit</Pin>
      </>;
    case "liters": {
      const n = A(["570", "five", "hundred"], 0.3, 0), v2 = lineAt(s, 1), free = A("free", 0.9, 1);
      const count = Math.round(570 * clamp((t - n + 0.2) / 2.2) ** 0.8);
      const dots = clamp((t - v2 - 0.2) / 1.6);
      return <>
        <Track t={t} end={end} cues={[{t0: A("cools", 0.1, 0) - 0.1, title: "While it cools your home…"}, {t0: v2 - 0.05, title: <>Hot water, {C_(SAVE, "for free")}.</>, t1: end}]} />
        <Panel t={t} t0={n - 0.1} t1={v2 - 0.1} big={C_(HOT, count)} label="liters of hot water, every hour" sub="from the 5-ton AVITOR, with heat a normal AC throws away" />
        <Panel t={t} t0={v2} t1={end + 0.3} big="≈ 10" label="long, hot showers, every hour" sub={t > free - 0.1 ? C_(SAVE, "For free.") : " "}
          extra={<div style={{display: "flex", flexWrap: "wrap", width: 5 * 46, marginTop: 22}}>{Array.from({length: 10}, (_, i) => { const k = clamp(dots * 10 - i);
            return <div key={i} style={{width: 26, height: 26, margin: 10, borderRadius: 99, background: `rgba(255,107,74,${0.18 + 0.82 * k})`}} />; })}</div>} />
        <Foot t={t} t0={v2 + 0.5} t1={end}>Hot water from the heat of cooling, while both run together. 570 L at 55 °C mixes to about 1,140 L at shower temperature (40 °C); a 10-minute shower uses about 100 L.</Foot>
      </>;
    }
    case "bath":
      return <>
        <Track t={t} end={end} cues={[{t0: A("hot", 0.3) - 0.1, title: <>{C_(HOT, "Hot water")} at every shower and basin.</>}, {t0: A(["geezer", "geyser"], 0.8) - 0.4, title: "And no geyser on the wall."}]} />
        <Pin cam={cam} p={[roomTop(IDX.bath, st, 2.4)[0] - 0.4, roomTop(IDX.bath, st, 2.4)[1], roomTop(IDX.bath, st, 2.4)[2] - 1.6]} t={t} t0={A("shower", 0.45)} dot={HOT}>Shower</Pin>
      </>;
    case "kitchen":
      return <Track t={t} end={end} cues={[{t0: A("hot", 0.3) - 0.1, title: <>{C_(HOT, "Hot water")} at the sink.</>}, {t0: A("cool", 0.85) - 0.3, title: <>And the kitchen stays {C_(COOL, "cool")}.</>}]} />;
    case "floor":
      return <>
        <Track t={t} end={end} cues={[{t0: A("winter", 0.2) - 0.1, title: <>In winter, a {C_(HOT, "warm floor")}.</>, sub: "From the same hot water."}]} />
        <Pin cam={cam} p={[roomTop(IDX.living, st, 0.4)[0], roomTop(IDX.living, st, 0.4)[1], roomTop(IDX.living, st, 0.4)[2] + 0.6]} t={t} t0={A("floor", 0.8)} dot={HOT}>Warm floor</Pin>
      </>;
    case "together":
      return <Track t={t} end={end} cues={[{t0: A("once", 0.3) - 0.2, title: "All of it, at once."}, {t0: A("every", 0.5) - 0.1, title: "Every room, all day, from one machine."}]} />;
    case "hard":
      return <>
        <Track t={t} end={end} cues={[{t0: 0.3, title: "Most premium homes do it the hard way.", sub: t > A("two", 0.2) - 0.1 ? "With two systems." : " "}]} />
        <Pin cam={cam} p={[-1.0, -0.3, 0.6]} t={t} t0={0.6} plain size={15}>VRF</Pin>
        <Pin cam={cam} p={[1.75, -0.3, 0.2]} t={t} t0={A("two", 0.2)} plain size={15}>A geyser per bathroom</Pin>
      </>;
    case "vrfheat":
      return <Track t={t} end={end} cues={[{t0: A("vrf", 0.05) - 0.1, title: <>A VRF cools your rooms, and {C_(HOT, "throws their heat outside")}.</>},
        {t0: A("energy", 0.1) - 0.1, title: <>{C_(HOT, "Heat")} you already paid for.</>}]} />;
    case "geysers":
      return <Track t={t} end={end} cues={[{t0: A(["geezer", "geyser"], 0.2) - 0.3, title: "Then a geyser in every bathroom", sub: t > A("burns", 0.2) - 0.1 ? "burns more power, to make heat all over again." : " "}]} />;
    case "twice": {
      const items: [string, number][] = [["Two machines", A("machines", 0.3)], ["Two bills", A("bills", 0.5)], ["Separate warranties", A("warranties", 0.8)]];
      const k0 = Math.min(appear(t, A("pay", 0.1) - 0.2, 0.5), leave(t, end + 0.3, 0.35));
      return k0 > 0.002 ? <div style={{position: "absolute", left: 112, top: 214, fontFamily: FONT, opacity: k0}}>
        <div style={{fontWeight: 700, fontSize: 62, lineHeight: 1.05, color: "#F5F5F7", letterSpacing: "-0.02em"}}>You {C_(HOT, "pay twice")}.</div>
        <div style={{marginTop: 30}}>{items.map(([x, t0], i) => { const k = appear(t, t0 - 0.15, 0.4);
          return <div key={i} style={{display: "flex", alignItems: "center", gap: 16, marginTop: i ? 18 : 0, opacity: k, transform: `translateX(${(1 - k) * -14}px)`}}>
            <span style={{width: 10, height: 10, borderRadius: 99, background: HOT, flex: "none"}} />
            <span style={{fontWeight: 600, fontSize: 30, color: "#E9ECEE"}}>{x}</span></div>; })}</div>
      </div> : null;
    }
    case "capture": {
      const cap = A("captures", 0.2), wat = A("water", 0.2, 0, 0), n = A(["570", "five"], 0.2, 0, 0);
      return <>
        <Track t={t} end={end} cues={[{t0: 0.3, title: <>AVITOR doesn't throw that {C_(HOT, "heat")} away.</>},
          {t0: cap - 0.15, title: <>It {C_(HOT, "captures")} it, and puts it into your water.</>},
          {t0: n - 0.3, title: <>Up to {C_(HOT, "570 liters")} of hot water, every hour.*</>, sub: "5 TR model, while it cools your home."}]} />
        <Pin cam={cam} p={[STUDIO_TANK[0], 1.32, STUDIO_TANK[2]]} t={t} t0={wat} t1={n - 0.4} dot={HOT}>Hot-water tank</Pin>
        <Foot t={t} t0={n + 0.3} t1={end}>*Hot water from the heat of cooling, while both run together. 570 L at 55 °C.</Foot>
      </>;
    }
    case "power": {
      const both = A("both", 0.3, 0), forty = A(["40", "forty"], 0.7, 0);
      return <>
        <Track t={t} end={end} cues={[{t0: 0.2, title: "AVITOR does both."}, {t0: forty - 0.1, title: <>With up to {C_(SAVE, "40% less power")}.*</>}]} />
        <Pin cam={cam} p={[-2.9, -0.25, 0.6]} t={t} t0={0.4} plain size={15}>VRF + geysers</Pin>
        <Pin cam={cam} p={[2.8, -0.25, 0.6]} t={t} t0={both} plain size={15}>AVITOR</Pin>
        <Foot t={t} t0={forty + 0.3} t1={end}>*vs a separate AC and geysers doing the same work. Savings depend on how much cooling and hot water you use together.</Foot>
      </>;
    }
    case "drive": {
      const four = A(["400", "four", "hundred"], 0.2), dr = A("drive", 0.5), free = A("free", 0.95);
      const km = Math.round(2800 * clamp((t - dr + 0.2) / 2.6) ** 0.8);
      return <>
        <Track t={t} end={end} cues={[{t0: four - 0.6, title: <>In a home like this, AVITOR saves up to {C_(SAVE, "400 units")} every month!*</>}, {t0: free - 0.1, title: <>{C_(SAVE, "For free.")}</>}]} />
        <Panel t={t} t0={dr - 0.3} t1={end + 0.3} big={<>{C_(SAVE, km.toLocaleString("en-IN"))}<span style={{fontSize: 50}}> km</span></>} label="Mumbai to Delhi, and back" sub="in an electric car, on the power AVITOR saves" />
        <Foot t={t} t0={four} t1={end}>*Illustration: a home like this using about 1,000 kWh (units) a month on AC and geysers; up to 40% saved ≈ 400 kWh. An electric car covers about 7 km per kWh; Mumbai–Delhi is about 1,400 km by road.</Foot>
      </>;
    }
    case "fault": {
      const att = A("attention", 0.45, 0), keeps = A("cool", 0.7, 0), v2 = lineAt(s, 1);
      const nk = Math.min(appear(t, A("notified", 0.6, 1) - 0.2, 0.5), leave(t, end + 0.3, 0.35));
      return <>
        <Track t={t} end={end} cues={[{t0: att - 0.2, title: "If one room needs attention, only that room pauses."}, {t0: keeps - 0.3, title: <>Every other room stays {C_(COOL, "cool")}. The {C_(HOT, "hot water")} keeps flowing.</>},
          {t0: v2 - 0.05, title: "AVITOR flags it: safe mode, not breakdown."}]} />
        <Pin cam={cam} p={roomTop(PAUSED, st, 3.4)} t={t} t0={att} dot="#9AA0AA">Paused</Pin>
        {[IDX.bed2, IDX.master, IDX.living].map((i, j) => <Pin key={i} cam={cam} p={roomTop(i, st, 3.0)} t={t} t0={keeps + 0.1 * j} dot="#5FD3A5" size={14}>Running</Pin>)}
        {nk > 0.01 && <div style={{position: "absolute", left: 640 - 250, top: 580, width: 500, padding: "14px 20px", borderRadius: 20, background: "rgba(18,24,26,0.9)",
          opacity: nk, fontFamily: FONT, display: "flex", alignItems: "center", gap: 16}}>
          <Img src={staticFile("AVITOR-symbol-white.svg")} style={{width: 34, height: 34}} />
          <div><div style={{color: "#F5F5F7", fontWeight: 600, fontSize: 16}}>Bedroom 3 needs attention</div>
            <div style={{color: "#9AA0AA", fontWeight: 500, fontSize: 13, marginTop: 3}}>Our team has been notified automatically.</div></div>
        </div>}
      </>;
    }
    case "service": {
      const sep = A("separate", 0.2, 0), tap = A("tap", 0.45, 0), team = A("team", 0.85, 0), wa = lineAt(s, 1);
      const vendors: [string, string][] = [["AC company", "Own warranty"], ["Geyser brand", "Own warranty"], ["Plumber", "Separate visit"]];
      const vk = Math.min(appear(t, sep, 0.5), leave(t, tap - 0.7, 0.35));
      return <>
        <Track t={t} end={end} cues={[{t0: sep - 0.2, title: "Separate systems: different people to call."}, {t0: tap - 0.6, title: "With AVITOR: one tap in our app.", sub: t > team - 0.1 ? "One team, for all of it." : " "},
          {t0: wa - 0.05, title: <>{C_(SAVE, "3-year")} comprehensive warranty</>, sub: "on the outdoor unit."}]} />
        {vk > 0.01 && vendors.map(([v, n], i) => <div key={i} style={{position: "absolute", left: 640 - 150 + (i - 1) * 330, top: 320, width: 300, padding: "18px 22px", boxSizing: "border-box", borderRadius: 18,
          background: "rgba(18,24,26,0.85)", opacity: vk, fontFamily: FONT, textAlign: "center"}}>
          <div style={{color: "#F5F5F7", fontWeight: 600, fontSize: 20}}>{v}</div><div style={{color: "#8E939C", fontWeight: 500, fontSize: 14, marginTop: 6}}>{n}</div></div>)}
      </>;
    }
    case "office": {
      const v2 = lineAt(s, 1);
      return <>
        <Track t={t} end={end} cues={[{t0: 0.3, title: "And it's not just homes."}, {t0: v2 - 0.05, title: "Picture an office floor.", sub: "Open desks · a meeting room · a pantry · washrooms"},
          {t0: A("cool", 0.55, 1) - 0.1, title: <>{C_(COOL, "Cool air")} for everyone, all day.</>}, {t0: A("hot", 0.75, 1) - 0.1, title: <>{C_(HOT, "Hot water")} in the pantry and washrooms.</>, sub: "From the same machine."}]} />
        <Pin cam={cam} p={[6.2, 2.4 + st.officeY, 2.9]} t={t} t0={A("meeting", 0.3, 1)} t1={end}>Meeting room</Pin>
        <Pin cam={cam} p={[-6.1, 2.2 + st.officeY, -4.6]} t={t} t0={A("pantry", 0.4, 1)} t1={end} dot={HOT}>Pantry</Pin>
        <Pin cam={cam} p={[-0.3, 2.2 + st.officeY, -4.8]} t={t} t0={A("washrooms", 0.5, 1)} t1={end} dot={HOT}>Washrooms</Pin>
      </>;
    }
    case "big":
      return <>
        <Track t={t} end={end} cues={[{t0: A("bigger", 0.1) - 0.1, title: "Bigger buildings, bigger machines."}, {t0: A("customised", 0.1) - 0.2, title: "Each one customised to fit the architecture."}]} />
        <Pin cam={cam} p={[BIG_AT[0], BIG_AT[1] + 0.2, BIG_AT[2]]} t={t} t0={A("machines", 0.3)} t1={A("customised", 0.1) - 0.3}>AVITOR</Pin>
        <Pin cam={cam} p={[-1.1, 2.45, 0.3]} t={t} t0={A("machines", 0.3) + 0.3} t1={A("customised", 0.1) - 0.3} dot={HOT}>One tank</Pin>
      </>;
    case "fits": {
      const t7 = lineAt(s, 1);
      const names = ["Flats", "Penthouses", "Row houses", "Bungalows", "Offices · clinics · shops"], ws = ["flats", "penthouses", "row", "bungalows", "offices"];
      return <>
        <Track t={t} end={end} cues={[{t0: A("flats", 0, 0) - 0.1, title: "Made for the way India lives, and works."}, {t0: t7 - 0.05, title: <>Seven models, {C_(COOL, "3 to 20 TR")}.</>, sub: "Sized to your home."}]} />
        {names.map((n, i) => { const t0 = A(ws[i], 0.15 * i, 0), t1 = i < 4 ? A(ws[i + 1], 0.15 * (i + 1), 0) - 0.35 : t7 - 0.4;
          return <Pin key={i} cam={cam} p={[PLACES_X[i], -0.35, 1.4]} t={t} t0={t0 - 0.1} t1={t1} plain size={18}>{n}</Pin>; })}
        {UNITS7_X.map(([x], i) => <Pin key={i} cam={cam} p={[x, -0.16, 0.5]} t={t} t0={t7 + 0.15 * i + 0.3} plain size={13}>{[3, 5, 8, 10, 12, 16, 20][i]} TR</Pin>)}
      </>;
    }
    case "omt": {
      const v2 = lineAt(s, 0);
      return <Track t={t} end={end} cues={[{t0: v2 + 0.05, title: "No gas anywhere inside your home.", sub: t > A("only", 0.8, 0) - 0.1 ? C_("#8FE3FF", "Only water.") : " "}]} />;
    }
    case "close": {
      const ch = A("changes", 0.3), dn = A(["doesnt", "doesn"], 0.75);
      const k1 = Math.min(appear(t, ch - 0.5, 0.5), leave(t, 3.2, 0.35)), k2 = Math.min(appear(t, dn - 0.4, 0.5), leave(t, 3.2, 0.35));
      const ek = appear(t, 3.6, 1.0);
      const line = (d: number) => clamp((t - 3.9 - d) / 0.7);
      return <AbsoluteFill style={{alignItems: "center", fontFamily: FONT}}>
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

const CHAPTERS: [string, string[]][] = [["INTRODUCING", ["intro", "basics"]], ["YOUR HOME", ["home", "yard", "pipes"]],
  ["ROOM BY ROOM", ["bedroom", "liters", "bath", "kitchen", "floor", "together"]], ["THE HARD WAY", ["hard", "vrfheat", "geysers", "twice"]], ["THE NUMBERS", ["capture", "power", "drive"]],
  ["PEACE OF MIND", ["fault", "service"]], ["AT WORK", ["office", "big"]], ["FITS EVERYWHERE", ["fits"]], ["ONLY WATER", ["omt"]]];
const SPANS = CHAPTERS.map(([label, n]) => ({label, a: sc[n[0]].start, b: sc[n[n.length - 1]].end}));
const Timer: React.FC<{t: number}> = ({t}) => {
  const i = SPANS.findIndex((c) => t >= c.a && t < c.b);
  if (i < 0) return null;
  const c = SPANS[i], left = Math.max(0, c.b - t), dur = c.b - c.a, lt = t - c.a, n = Math.ceil(left - 1e-6);
  const prog = (left / dur) * (i === 0 ? 1 : EASE(clamp(lt / 0.55)));
  const R = 20, CC = 2 * Math.PI * R;
  return <svg width={110} height={110} viewBox="0 0 110 110" style={{position: "absolute", right: 10, top: 8, opacity: 0.85 * appear(t, 1.0, 1.0)}}>
    <circle cx={55} cy={46} r={R} fill="rgba(8,18,20,0.3)" stroke="rgba(255,255,255,0.14)" strokeWidth={2} />
    <circle cx={55} cy={46} r={R} fill="none" stroke="rgba(242,196,109,0.7)" strokeWidth={2} strokeLinecap="round" strokeDasharray={`${CC * prog} ${CC}`} transform="rotate(-90 55 46)" />
    <text x={55} y={46} textAnchor="middle" dominantBaseline="central" fontFamily={FONT} fontWeight={500} fontSize={16} fill="rgba(245,245,247,0.86)">{n}</text>
    <text x={55} y={84} textAnchor="middle" fontFamily={FONT} fontWeight={600} fontSize={8} letterSpacing={1.3} fill="rgba(225,230,232,0.6)">{c.label}</text>
  </svg>;
};

export const Film01X: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const {st, s, lt} = stateAt(t);
  const fade = clamp(t / 1.0) * (1 - clamp((t - (TL1.total - 0.8)) / 0.8));
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <AbsoluteFill style={{opacity: fade}}>
        <Stage01 t={t} />
        <div style={{position: "absolute", left: 0, top: 0, width: 1280, height: 190, background: "linear-gradient(180deg, rgba(5,12,14,0.62) 0%, rgba(5,12,14,0.32) 55%, rgba(5,12,14,0) 100%)"}} />
        <Overlay s={s} lt={lt} st={st} />
        <Timer t={t} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
export const F01X_TOTAL = TL1.total;
