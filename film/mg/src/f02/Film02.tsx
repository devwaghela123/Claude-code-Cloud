/* Film 02 v3.1 composition: the 3D stage + a strict type layer.
   Type rules (Dev, 5 Nov; and the "AI slop" tells): one title at a time in one place (top centre), one subtitle under it,
   plain white SF Pro with at most one solid accent colour (no gradient text, no glow), nothing ever overlaps other text,
   labels on the world are small, kept on screen and out of the title zone, and every line appears on its spoken word. */
import React from "react";
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {Stage02, UNITS7_X, PLACES_X, TOKP} from "./Stage02";
import {Scene, appear, leave, clamp, EASE} from "../ui";
import {stateAt, project, TL2, LIFT, at, lineAt} from "./dir";
import {ROOMS, UNIT_AT, TANK_AT, YS} from "./spa";
import {setFont} from "../world/type3d";

const fontHandle = delayRender("fonts");
Promise.all([
  ...[["BOLD", 700], ["MEDIUM", 500], ["REGULAR", 400]].map(([w, n]) =>
    new FontFace("SF Pro Display", `url(${staticFile(`fonts/SFPRODISPLAY${w}.OTF`)})`, {weight: String(n)}).load().then((f) => (document as any).fonts.add(f))),
  fetch(staticFile("fonts/SFPRODISPLAYBOLD.OTF")).then((r) => r.arrayBuffer()).then(setFont),
]).then(() => continueRender(fontHandle));

const COOL = "#7DB8FF", HOT = "#FF7A4D", GREEN = "#4FD6A0", GREYT = "#B9BEC7";
const FONT = "SF Pro Display";
const C_ = (c: string, s: React.ReactNode) => <span style={{color: c}}>{s}</span>;
const textLen = (n: React.ReactNode): number => typeof n === "string" ? n.length : Array.isArray(n) ? n.reduce((a: number, b) => a + textLen(b), 0)
  : React.isValidElement(n) ? textLen((n.props as any).children) : 0;

/* a cue track: each cue shows from its t0 until just before the next one starts (or its own t1); never two at once */
export type Cue = {t0: number; t1?: number; title?: React.ReactNode; sub?: React.ReactNode};
export function Track({t, cues, end, y = 46, size = 40, x = 640, width = 1120, align = "center" as "center" | "left"}: {t: number; cues: Cue[]; end: number; y?: number; size?: number; x?: number; width?: number; align?: "center" | "left"}) {
  const cs = [...cues].sort((a, b) => a.t0 - b.t0);
  return <>{cs.map((c, i) => {
    const t1 = Math.min(c.t1 ?? 1e9, i + 1 < cs.length ? cs[i + 1].t0 - 0.05 : end + 0.35);
    const k = Math.min(appear(t, c.t0, 0.5), leave(t, t1, 0.35));
    if (k <= 0.002) return null;
    const sz = c.title ? Math.min(size, width / Math.max(1, textLen(c.title) * 0.5)) : size;
    return <div key={i} style={{position: "absolute", left: align === "center" ? x - width / 2 : x, top: y, width, textAlign: align, opacity: k,
      transform: `translateY(${(1 - appear(t, c.t0, 0.5)) * 10}px)`, fontFamily: FONT}}>
      {c.title && <div style={{fontWeight: 600, fontSize: sz, lineHeight: 1.1, color: "#F5F5F7", letterSpacing: "-0.015em", textShadow: "0 2px 16px rgba(0,0,0,0.45)"}}>{c.title}</div>}
      {c.sub && <div style={{fontWeight: 500, fontSize: Math.round(size * 0.5), lineHeight: 1.3, color: GREYT, marginTop: size * 0.28, textShadow: "0 2px 12px rgba(0,0,0,0.45)"}}>{c.sub}</div>}
    </div>;
  })}</>;
}
/* a small label on a point of the world: kept on screen and below the title zone */
export const Pin: React.FC<{cam: number[]; p: number[]; t: number; t0: number; t1?: number; dot?: string; size?: number; plain?: boolean; children: React.ReactNode}> =
  ({cam, p, t, t0, t1 = 1e9, dot, size = 16, plain, children}) => {
    const k = Math.min(appear(t, t0, 0.5), leave(t, t1, 0.35));
    if (k <= 0.002) return null;
    const [x0, y0] = project(cam, p[0], p[1], p[2]);
    const x = Math.min(1120, Math.max(160, x0)), y = Math.min(640, Math.max(178, y0));
    return <div style={{position: "absolute", left: x - 250, top: y - size, width: 500, textAlign: "center", opacity: k, fontFamily: FONT}}>
      <span style={{fontWeight: 600, fontSize: size, color: "#F5F5F7", ...(plain ? {textShadow: "0 1px 10px rgba(0,0,0,0.7)"} :
        {background: "rgba(20,22,28,0.78)", padding: `${size * 0.32}px ${size * 0.72}px`, borderRadius: 999})}}>
        {dot && <span style={{display: "inline-block", width: size * 0.42, height: size * 0.42, borderRadius: 99, background: dot, marginRight: size * 0.42, verticalAlign: "middle"}} />}
        {children}</span>
    </div>;
  };
export const Foot: React.FC<{t: number; t0: number; t1: number; children: React.ReactNode}> = ({t, t0, t1, children}) => {
  const k = Math.min(appear(t, t0, 0.5), leave(t, t1, 0.35));
  return k > 0.002 ? <div style={{position: "absolute", left: 140, width: 1000, top: 676, textAlign: "center", fontFamily: FONT, fontSize: 12, color: "#8E939C", opacity: k}}>{children}</div> : null;
};
/* the right-hand panel for numbers (the 3D lives in the left half while it shows) */
export const Panel: React.FC<{t: number; t0: number; t1: number; big: React.ReactNode; label: React.ReactNode; sub?: React.ReactNode; color?: string; extra?: React.ReactNode}> =
  ({t, t0, t1, big, label, sub, color = "#F5F5F7", extra}) => {
    const k = Math.min(appear(t, t0, 0.5), leave(t, t1, 0.35));
    if (k <= 0.002) return null;
    return <div style={{position: "absolute", left: 700, top: 190, width: 520, textAlign: "left", fontFamily: FONT, opacity: k, transform: `translateY(${(1 - appear(t, t0, 0.5)) * 10}px)`}}>
      <div style={{fontWeight: 700, fontSize: 112, lineHeight: 1, color, letterSpacing: "-0.03em", fontVariantNumeric: "tabular-nums"}}>{big}</div>
      <div style={{fontWeight: 600, fontSize: 28, color: "#F5F5F7", marginTop: 14}}>{label}</div>
      {sub && <div style={{fontWeight: 500, fontSize: 19, color: GREYT, marginTop: 8}}>{sub}</div>}
      {extra}
    </div>;
  };

const sc = Object.fromEntries(TL2.scenes.map((s) => [s.name, s]));
const roomTop = (i: number, st: any, h = 2.6) => {
  const d = ROOMS[i]; const L = LIFT(d.z0 > 0); const k = st.lift[i];
  return [(d.x0 + d.x1) / 2, h + k * L.y + st.venueY, (d.z0 + d.z1) / 2 + k * L.z];
};

function Overlay({s, lt, st}: {s: Scene; lt: number; st: any}) {
  const t = lt, cam = st.cam, end = s.end - s.start;
  const A = (w: string | string[], frac = 0, li = -1, n = 0) => at(s, w, frac, li, n);
  switch (s.name) {
    case "intro":
      return <Track t={t} end={end} cues={[
        {t0: A(["this", "averture"], 0, 0) - 0.05, title: "This is AVITOR."},
        {t0: A("one", 0, 1) - 0.05, title: <>{C_(COOL, "Cools your rooms.")} {C_(HOT, "Heats your water.")}</>},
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
            <div style={{fontWeight: 500, fontSize: 16, color: "#D5D9E0", marginTop: 60}}>{lab}</div>
          </div>;
        })}
        <Track t={t} end={end} cues={[{t0: off - 0.05, title: "It sits outside, and runs everything inside."}]} />
      </>;
    }
    case "venue":
      return <>
        <Track t={t} end={end} cues={[
          {t0: A("picture", 0.05, 0) - 0.1, title: "Picture a premium spa.", sub: "2,000 sq ft"},
          {t0: A("salon", 0.02, 1) - 0.1, title: "Salon. Treatment rooms. Gym. Showers."},
          {t0: A("cool", 0.7, 1) - 0.1, title: <>{C_(COOL, "Cool air")} and {C_(HOT, "hot water")}, at the same time.</>}]} />
        <Pin cam={cam} p={roomTop(1, st)} t={t} t0={A("salon", 0.02, 1)} t1={end}>Salon</Pin>
        <Pin cam={cam} p={roomTop(4, st)} t={t} t0={A("treatment", 0.12, 1)} t1={end}>Treatment rooms</Pin>
        <Pin cam={cam} p={roomTop(2, st)} t={t} t0={A("gym", 0.2, 1)} t1={end}>Gym</Pin>
        <Pin cam={cam} p={roomTop(6, st)} t={t} t0={A("showers", 0.28, 1)} t1={end}>Showers</Pin>
      </>;
    case "yard":
      return <>
        <Track t={t} end={end} cues={[{t0: A("back", 0.1) - 0.1, title: "Out back: one AVITOR and its hot-water tank."}, {t0: A("all", 0.8) - 0.1, title: "That's all it takes."}]} />
        <Pin cam={cam} p={[UNIT_AT.x, 1.5 * YS + 0.15 + st.venueY, UNIT_AT.z]} t={t} t0={A(["avitor", "avatar", "one"], 0.25)}>AVITOR</Pin>
        <Pin cam={cam} p={[TANK_AT.x, 1.3 * YS + 0.2 + st.venueY, TANK_AT.z]} t={t} t0={A("tank", 0.5)} dot={HOT}>Hot-water tank</Pin>
      </>;
    case "pipes":
      return <Track t={t} end={end} cues={[
        {t0: A("two", 0.1) - 0.1, title: "Two kinds of pipe."},
        {t0: A("chilled", 0.2) - 0.1, title: <>{C_(COOL, "Chilled water")} to every ceiling unit.</>, sub: "Out, and back."},
        {t0: A("hot", 0.62) - 0.1, title: <>{C_(HOT, "Hot water")} to every basin, shower and floor.</>}]} />;
    case "salon":
      return <>
        <Track t={t} end={end} cues={[{t0: A("cool", 0.25) - 0.1, title: <>{C_(COOL, "Cool air")} over every chair.</>}, {t0: A("hot", 0.7) - 0.1, title: <>{C_(HOT, "Hot water")} at every basin.</>}]} />
        <Pin cam={cam} p={[roomTop(1, st, 3.2)[0] + 1.0, roomTop(1, st, 3.2)[1], roomTop(1, st, 3.2)[2] + 0.9]} t={t} t0={A("cool", 0.25)} dot={COOL}>Ceiling unit</Pin>
        <Pin cam={cam} p={[roomTop(1, st)[0] - 2.4, roomTop(1, st)[1] - 1.5, roomTop(1, st)[2] - 1.9]} t={t} t0={A("hot", 0.7)} dot={HOT}>Basins</Pin>
      </>;
    case "liters": {
      const n = A(["570", "five", "hundred"], 0.3, 0), v2 = lineAt(s, 1), free = A("free", 0.9, 1);
      const count = Math.round(570 * clamp((t - n + 0.2) / 2.2) ** 0.8);
      const dots = clamp((t - v2 - 0.2) / 1.6);
      return <>
        <Track t={t} end={end} cues={[{t0: A("cools", 0.1, 0) - 0.1, title: "While it cools your spa…"}, {t0: v2 - 0.05, title: <>Hot water, {C_(GREEN, "for free")}.</>, t1: end}]} />
        <Panel t={t} t0={n - 0.1} t1={v2 - 0.1} big={C_(HOT, count)} label="liters of hot water, every hour" sub="from one 5-ton AVITOR, with heat a normal AC throws away" />
        <Panel t={t} t0={v2} t1={end + 0.3} big="≈ 50" label="hot hair washes, every hour" sub={t > free - 0.1 ? C_(GREEN, "For free.") : " "}
          extra={<div style={{display: "flex", flexWrap: "wrap", width: 10 * 30, marginTop: 22}}>{Array.from({length: 50}, (_, i) => { const k = clamp(dots * 50 - i);
            return <div key={i} style={{width: 16, height: 16, margin: 7, borderRadius: 99, background: `rgba(255,122,77,${0.18 + 0.82 * k})`}} />; })}</div>} />
        <Foot t={t} t0={v2 + 0.5} t1={end}>Hot water from the heat of cooling, while both run together. About 15 liters of warm water per wash.</Foot>
      </>;
    }
    case "treat":
      return <>
        <Track t={t} end={end} cues={[{t0: A("treatment", 0.05) - 0.1, title: "The treatment rooms.", sub: "Massages · Facials · Body therapies"},
          {t0: A("cool", 0.62) - 0.1, title: <>{C_(COOL, "Cool air")} above. {C_(HOT, "A warm floor")} below.</>}]} />
        <Pin cam={cam} p={[roomTop(4, st, 3.2)[0], roomTop(4, st, 3.2)[1], roomTop(4, st, 3.2)[2] - 0.3]} t={t} t0={A("cool", 0.62)} dot={COOL}>Ceiling unit</Pin>
        <Pin cam={cam} p={[roomTop(4, st)[0] + 0.2, roomTop(4, st)[1] - 2.5, roomTop(4, st)[2] + 0.8]} t={t} t0={A("floor", 0.85)} dot={HOT}>Heated floor</Pin>
      </>;
    case "gym":
      return <>
        <Track t={t} end={end} cues={[{t0: A("gym", 0.05) - 0.1, title: "A full class heats a room fast."}, {t0: A("cool", 0.55) - 0.1, title: <>AVITOR keeps it {C_(COOL, "cool")}.</>, sub: "From the first warm-up to the last set."}]} />
        <Pin cam={cam} p={[roomTop(2, st, 3.2)[0] - 1.2, roomTop(2, st, 3.2)[1], roomTop(2, st, 3.2)[2] - 0.4]} t={t} t0={A("cool", 0.55)} dot={COOL}>Ceiling units</Pin>
      </>;
    case "treadmill": {
      const tr = A("treadmill", 0.6), fifty = A(["50", "fifty"], 0.75), free = A("free", 0.95);
      const km = Math.round(50 * clamp((t - fifty + 0.3) / 1.8) ** 0.8);
      return <>
        <Track t={t} end={end} cues={[{t0: 0.3, title: "Less power, every hour it runs."}, {t0: free - 0.1, title: <>{C_(GREEN, "For free.")}</>}]} />
        <Panel t={t} t0={tr - 0.2} t1={end + 0.3} big={<>{C_(GREEN, km)}<span style={{fontSize: 52}}> km</span></>} label="on a treadmill, every hour" sub="with the power AVITOR saves" />
        <Foot t={t} t0={fifty} t1={end}>Illustration: one 5 TR AVITOR at full load saves up to ≈ 10 kWh an hour vs a VRF and electric water heaters doing the same work; a commercial treadmill uses ≈ 0.2 kWh per km.</Foot>
      </>;
    }
    case "showers":
      return <>
        <Track t={t} end={end} cues={[{t0: A("hot", 0.4) - 0.1, title: <>{C_(HOT, "Hot showers")}, ready for everyone.</>}]} />
        <Pin cam={cam} p={roomTop(6, st, 3.0)} t={t} t0={A("hot", 0.4)} dot={HOT}>Showers</Pin>
      </>;
    case "together":
      return <Track t={t} end={end} cues={[{t0: A("once", 0.3) - 0.2, title: "All of it, at once."}, {t0: A("one", 0.85, 0, 1) - 0.1, title: "Every room, all day, from one machine."}]} />;
    case "vrf": {
      const sec = A("second", 0.25, 2), pay = A("pay", 0.1, 3);
      const tags: [string, number][] = [["Two machines", A("machines", 0.4, 3)], ["Two bills", A("bills", 0.6, 3)], ["Separate warranties", A("warranties", 0.85, 3)]];
      return <>
        <Track t={t} end={end} cues={[
          {t0: 0.4, title: "Almost every gym, spa and salon does it the hard way.", sub: t > A("twin", 0.9, 0) - 0.1 ? "Twin systems." : " "},
          {t0: A("vrf", 0.05, 1) - 0.1, title: <>A VRF cools your rooms, and {C_(HOT, "throws the heat outside")}.</>, sub: t > A("energy", 0.75, 1) - 0.1 ? "Energy you paid for." : " "},
          {t0: sec - 0.1, title: "Then a second system makes heat all over again.", sub: "Heat pumps or geysers"},
          {t0: pay - 0.1, title: <>You {C_(HOT, "pay twice")}.</>, sub: <>{tags.map(([x, t0], i) => <span key={i} style={{opacity: appear(t, t0 - 0.1, 0.4)}}>{i ? " · " : ""}{x}</span>)}</>}]} />
        <Pin cam={cam} p={[-1.0, -0.3, 0.6]} t={t} t0={A("vrf", 0.05, 1)} plain size={15}>VRF</Pin>
        <Pin cam={cam} p={[1.5, -0.3, 0.5]} t={t} t0={sec} plain size={15}>Heat pumps / geysers</Pin>
      </>;
    }
    case "power": {
      const both = A("both", 0.3, 0), forty = A(["40", "forty"], 0.7, 0), v2 = lineAt(s, 1), cool = A("cool", 0.65, 1);
      return <>
        <Track t={t} end={end} cues={[{t0: both - 0.1, title: "AVITOR does both."}, {t0: forty - 0.1, title: <>Up to {C_(GREEN, "40% less power")}.*</>},
          {t0: v2 - 0.05, title: "Every shower, basin and heated floor, ready all day."}, {t0: cool - 0.1, title: <>Every room {C_(COOL, "cool")}. On far less power.</>}]} />
        <Pin cam={cam} p={[-1.3, -0.22, 0.6]} t={t} t0={0.4} t1={v2 - 0.5} plain size={15}>VRF + heat pumps / geysers</Pin>
        <Pin cam={cam} p={[1.3, -0.22, 0.6]} t={t} t0={both} t1={v2 - 0.5} plain size={15}>AVITOR</Pin>
        <Foot t={t} t0={forty + 0.3} t1={v2 - 0.5}>*vs a VRF and separate water heaters doing the same work. Savings depend on how much cooling and hot water you use together.</Foot>
      </>;
    }
    case "fault": {
      const att = A("attention", 0.45, 0), keeps = A("keeps", 0.85, 0), v2 = lineAt(s, 1);
      const nk = Math.min(appear(t, A("notified", 0.6, 1) - 0.2, 0.5), leave(t, end + 0.3, 0.35));
      return <>
        <Track t={t} end={end} cues={[{t0: att - 0.2, title: "If one room needs attention, only that room pauses."}, {t0: keeps - 0.1, title: "Every other room keeps running."},
          {t0: v2 - 0.05, title: "AVITOR flags it: safe mode, not breakdown."}]} />
        <Pin cam={cam} p={roomTop(4, st, 3.4)} t={t} t0={att} dot="#9AA0AA">Paused</Pin>
        {[1, 3, 5].map((i, j) => <Pin key={i} cam={cam} p={roomTop(i, st, 3.0)} t={t} t0={keeps + 0.1 * j} dot={GREEN} size={14}>Running</Pin>)}
        {nk > 0.01 && <div style={{position: "absolute", left: 640 - 250, top: 580, width: 500, padding: "14px 20px", borderRadius: 20, background: "rgba(28,31,38,0.9)",
          opacity: nk, fontFamily: FONT, display: "flex", alignItems: "center", gap: 16}}>
          <Img src={staticFile("AVITOR-symbol-white.svg")} style={{width: 34, height: 34}} />
          <div><div style={{color: "#F5F5F7", fontWeight: 600, fontSize: 16}}>Treatment room B needs attention</div>
            <div style={{color: "#9AA0AA", fontWeight: 500, fontSize: 13, marginTop: 3}}>Our team has been notified automatically.</div></div>
        </div>}
      </>;
    }
    case "service": {
      const diff = A("different", 0.3, 0), tap = A("tap", 0.45, 0), team = A("team", 0.85, 0), wa = lineAt(s, 1);
      const vendors: [string, string][] = [["VRF service", "Own warranty"], ["Water-heater service", "Own warranty"], ["Plumber", "Separate visit"]];
      const vk = Math.min(appear(t, diff - 0.1, 0.5), leave(t, tap - 0.7, 0.35));
      return <>
        <Track t={t} end={end} cues={[{t0: diff - 0.2, title: "Separate systems: different people to call."}, {t0: tap - 0.6, title: "With AVITOR: one tap in our app.", sub: t > team - 0.1 ? "One team, for all of it." : " "},
          {t0: wa - 0.05, title: <>{C_(GREEN, "3-year")} comprehensive warranty</>, sub: "on the outdoor unit."}]} />
        {vk > 0.01 && vendors.map(([v, n], i) => <div key={i} style={{position: "absolute", left: 640 - 150 + (i - 1) * 330, top: 320, width: 300, padding: "18px 22px", boxSizing: "border-box", borderRadius: 18,
          background: "rgba(28,31,38,0.85)", opacity: vk, fontFamily: FONT, textAlign: "center"}}>
          <div style={{color: "#F5F5F7", fontWeight: 600, fontSize: 20}}>{v}</div><div style={{color: "#8E939C", fontWeight: 500, fontSize: 14, marginTop: 6}}>{n}</div></div>)}
      </>;
    }
    case "fits": {
      const t7 = lineAt(s, 1);
      const names = ["Day spas", "Salons", "Gyms", "Hotel wellness floors"], ws = ["day", "salons", "gyms", "hotel"];
      return <>
        <Track t={t} end={end} cues={[{t0: A("day", 0, 0) - 0.1, title: "Made for wellness."}, {t0: t7 - 0.05, title: <>Seven models, {C_(COOL, "3 to 20 TR")}.</>, sub: "Sized to your space."}]} />
        {names.map((n, i) => <Pin key={i} cam={cam} p={[PLACES_X[i], -0.35, 1.3]} t={t} t0={A(ws[i], 0.2 * i, 0)} t1={t7 - 0.4} plain size={16}>{n}</Pin>)}
        {UNITS7_X.map(([x], i) => <Pin key={i} cam={cam} p={[x, -0.16, 0.5]} t={t} t0={t7 + 0.15 * i + 0.3} plain size={13}>{[3, 5, 8, 10, 12, 16, 20][i]} TR</Pin>)}
      </>;
    }
    case "omt": {
      const v2 = lineAt(s, 1);
      const k = Math.min(appear(t, 0.5, 0.6), leave(t, v2 - 0.4, 0.35));
      return <>
        {k > 0.01 && <div style={{position: "absolute", top: 330, width: 1280, textAlign: "center", fontFamily: FONT, fontWeight: 500, fontSize: 38, color: "#F5F5F7", opacity: k}}>One more thing…</div>}
        <Track t={t} end={end} cues={[{t0: v2 + 0.05, title: "No gas anywhere inside your spa.", sub: t > A("only", 0.8, 1) - 0.1 ? C_("#8FE3FF", "Only water.") : " "}]} />
      </>;
    }
    case "close": {
      const ch = A("changes", 0.3), dn = A(["doesnt", "doesn"], 0.75);
      const k1 = Math.min(appear(t, ch - 0.5, 0.5), leave(t, 3.4, 0.35)), k2 = Math.min(appear(t, dn - 0.4, 0.5), leave(t, 3.4, 0.35));
      const ek = appear(t, 3.8, 1.0);
      const line = (d: number) => clamp((t - 4.1 - d) / 0.7);
      return <AbsoluteFill style={{alignItems: "center", fontFamily: FONT}}>
        {k1 > 0.01 && <div style={{position: "absolute", top: 290, fontWeight: 600, fontSize: 50, color: "#F5F5F7", opacity: k1}}>Weather changes.</div>}
        {k2 > 0.01 && <div style={{position: "absolute", top: 356, fontWeight: 600, fontSize: 50, color: "#F5F5F7", opacity: k2}}>AVITOR doesn’t.</div>}
        {ek > 0.01 && <>
          <Img src={staticFile("AVITOR-wordmark-R-white.svg")} style={{position: "absolute", top: 220, width: 340, opacity: ek}} />
          <div style={{position: "absolute", top: 330, opacity: line(0), fontSize: 13, letterSpacing: "0.32em", color: "#C9CDD4", border: "1px solid rgba(201,205,212,0.5)", borderRadius: 99, padding: "6px 18px"}}>PATENT APPLIED</div>
          <div style={{position: "absolute", top: 392, opacity: line(0.3), fontSize: 26, fontWeight: 600, color: "#F5F5F7", letterSpacing: "0.02em"}}>+91 98201 12340 &nbsp;|&nbsp; +91 91526 13999</div>
          <div style={{position: "absolute", top: 446, width: 760, textAlign: "center", opacity: line(0.6), fontSize: 15, lineHeight: 1.5, color: "#9AA0AA"}}>
            A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400077</div>
        </>}
      </AbsoluteFill>;
    }
  }
  return null;
}

/* topic countdowns: a quiet ring, top right */
const CHAPTERS: [string, string[]][] = [["INTRODUCING", ["intro", "basics"]], ["THE SPA", ["venue", "yard", "pipes"]],
  ["ROOM BY ROOM", ["salon", "liters", "treat", "gym", "treadmill", "showers", "together"]], ["THE HARD WAY", ["vrf"]], ["THE NUMBERS", ["power"]],
  ["PEACE OF MIND", ["fault", "service"]], ["FITS EVERYWHERE", ["fits"]], ["ONE MORE THING", ["omt"]]];
const SPANS = CHAPTERS.map(([label, n]) => ({label, a: sc[n[0]].start, b: sc[n[n.length - 1]].end}));
const Timer: React.FC<{t: number}> = ({t}) => {
  const i = SPANS.findIndex((c) => t >= c.a && t < c.b);
  if (i < 0) return null;
  const c = SPANS[i], left = Math.max(0, c.b - t), dur = c.b - c.a, lt = t - c.a, n = Math.ceil(left - 1e-6);
  const prog = (left / dur) * (i === 0 ? 1 : EASE(clamp(lt / 0.55)));
  const R = 20, CC = 2 * Math.PI * R;
  return <svg width={110} height={110} viewBox="0 0 110 110" style={{position: "absolute", right: 10, top: 8, opacity: 0.85 * appear(t, 1.0, 1.0)}}>
    <circle cx={55} cy={46} r={R} fill="rgba(8,14,28,0.3)" stroke="rgba(255,255,255,0.14)" strokeWidth={2} />
    <circle cx={55} cy={46} r={R} fill="none" stroke="rgba(236,240,246,0.6)" strokeWidth={2} strokeLinecap="round" strokeDasharray={`${CC * prog} ${CC}`} transform="rotate(-90 55 46)" />
    <text x={55} y={46} textAnchor="middle" dominantBaseline="central" fontFamily={FONT} fontWeight={500} fontSize={16} fill="rgba(245,245,247,0.86)">{n}</text>
    <text x={55} y={84} textAnchor="middle" fontFamily={FONT} fontWeight={600} fontSize={8} letterSpacing={1.3} fill="rgba(225,230,238,0.6)">{c.label}</text>
  </svg>;
};

export const Film02: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const {st, s, lt} = stateAt(t);
  const fade = clamp(t / 1.0) * (1 - clamp((t - (TL2.total - 0.8)) / 0.8));
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <AbsoluteFill style={{opacity: fade}}>
        <Stage02 t={t} />
        <div style={{position: "absolute", left: 0, top: 0, width: 1280, height: 190, background: "linear-gradient(180deg, rgba(6,9,16,0.62) 0%, rgba(6,9,16,0.32) 55%, rgba(6,9,16,0) 100%)"}} />
        <Overlay s={s} lt={lt} st={st} />
        <Timer t={t} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
export const F02_TOTAL = TL2.total;
