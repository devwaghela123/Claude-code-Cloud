/* Film 02 v3 composition: the 3D stage + the type layer (Apple-style lines, pins on the world, numbers, end card, timers). */
import React from "react";
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {Stage02, UNITS7_X, PLACES_X} from "./Stage02";
import {Scene, Line, Grad, G, wt, beat, appear, leave, clamp, EASE} from "../ui";
import {stateAt, project, TL2, LIFT} from "./dir";
import {ROOMS, UNIT_AT, TANK_AT, Y} from "./spa";
import {setFont} from "../world/type3d";

const fontHandle = delayRender("fonts");
Promise.all([
  ...[["BOLD", 700], ["MEDIUM", 500], ["REGULAR", 400]].map(([w, n]) =>
    new FontFace("SF Pro Display", `url(${staticFile(`fonts/SFPRODISPLAY${w}.OTF`)})`, {weight: String(n)}).load().then((f) => (document as any).fonts.add(f))),
  fetch(staticFile("fonts/SFPRODISPLAYBOLD.OTF")).then((r) => r.arrayBuffer()).then(setFont),
]).then(() => continueRender(fontHandle));

const PILL = "rgba(22,25,32,0.74)";
const Pin: React.FC<{cam: number[]; p: number[]; t: number; t0: number; t1?: number; dy?: number; size?: number; weight?: number; color?: string; pill?: boolean; dot?: string;
  children: React.ReactNode}> = ({cam, p, t, t0, t1 = 1e9, dy = 0, size = 19, weight = 600, color = "#F5F5F7", pill = true, dot, children}) => {
  const k = Math.min(appear(t, t0, 0.7), leave(t, t1, 0.5));
  if (k <= 0.002) return null;
  const [x, y] = project(cam, p[0], p[1], p[2]);
  return (
    <div style={{position: "absolute", left: x - 300, top: y + dy - size * 0.6, width: 600, textAlign: "center", opacity: k,
      filter: `blur(${(1 - k) * 8}px)`, transform: `translateY(${(1 - k) * 10}px)`}}>
      <span style={{fontFamily: "SF Pro Display", fontWeight: weight, fontSize: size, color, letterSpacing: "-0.01em",
        ...(pill ? {background: PILL, padding: `${size * 0.3}px ${size * 0.75}px`, borderRadius: 999, boxShadow: "0 4px 18px rgba(0,0,0,0.35)"} : {textShadow: "0 2px 12px rgba(0,0,0,0.7)"})}}>
        {dot && <span style={{display: "inline-block", width: size * 0.45, height: size * 0.45, borderRadius: 99, background: dot, marginRight: size * 0.4, verticalAlign: "middle", boxShadow: `0 0 10px ${dot}`}} />}
        {children}</span>
    </div>
  );
};
const Small: React.FC<{t: number; t0: number; t1?: number; y: number; children: React.ReactNode; size?: number; x?: number; width?: number}> = ({t, t0, t1, y, children, size = 14, x, width}) => (
  <Line t={t} t0={t0} t1={t1} y={y} x={x} width={width} size={size} weight={400} color="#8E939C">{children}</Line>
);
const COOL = "#8FC2FF", HOT = "#FFA24D", GREEN = "#3DE0A8";
const sc = Object.fromEntries(TL2.scenes.map((s) => [s.name, s]));
const roomTop = (i: number, st: any, h = 2.6) => {
  const d = ROOMS[i]; const front = d.z0 > 0; const L = LIFT(front); const k = st.lift[i];
  return [(d.x0 + d.x1) / 2, h + k * L.y + st.venueY, (d.z0 + d.z1) / 2 + k * L.z];
};

function Overlay({s, lt, st}: {s: Scene; lt: number; st: any}) {
  const t = lt, cam = st.cam, end = s.end - s.start;
  const W = (w: string | string[], fb: number, n = 0) => wt(s, w, fb, n);
  switch (s.name) {
    case "intro": {
      const one = W("one", 0.0, 0), both = W("both", 0.72);
      return <>
        <Line t={t} t0={W(["this", "averture"], 0.0) - 0.05} t1={one - 0.3} y={560} size={56}>This is AVITOR.</Line>
        <Line t={t} t0={one - 0.1} t1={both - 0.25} y={64} size={44}><Grad g={G.cool}>Cools your rooms.</Grad> <Grad g={G.hot}>Heats your water.</Grad></Line>
        <Line t={t} t0={both - 0.1} t1={end + 0.4} y={64} size={48}><Grad g={G.both}>Both at the same time.</Grad></Line>
      </>;
    }
    case "basics": {
      const [a, b, c] = [W("cool", 0.05), W("hot", 0.3), W("winter", 0.6)];
      const off = beat(s, 0.1, 1);
      const items: [number, string, string, string, number][] = [[a, "16°", "Cool air, down to", COOL, 0], [b, "55°", "Hot water, up to", HOT, 1], [c, "30°", "Warm air, up to", "#FFD27A", 2]];
      return <>
        {items.map(([t0, n, lab, col, i]) => {
          const ang = st.tokA + (i - 1) * 1.05;
          const p = [Math.sin(ang) * 1.25, 1.0 + (i === 1 ? 0.55 : 0), 0.35 + Math.cos(ang) * 0.5];
          const k = Math.min(appear(t, t0, 0.7), leave(t, off + 0.4, 0.6));
          if (k < 0.01) return null;
          const [x, y] = project(cam, p[0], p[1], p[2]);
          return <div key={i} style={{position: "absolute", left: x - 120, top: y - 24, width: 240, textAlign: "center", opacity: k, filter: `blur(${(1 - k) * 8}px)`}}>
            <div style={{fontFamily: "SF Pro Display", fontWeight: 700, fontSize: 34, color: col, letterSpacing: "-0.02em"}}>{n}</div>
            <div style={{fontFamily: "SF Pro Display", fontWeight: 500, fontSize: 13, color: "#B8BDC6", marginTop: 34}}>{lab}</div>
          </div>;
        })}
        <Line t={t} t0={off - 0.1} t1={end + 0.3} y={70} size={46}>Outside. Running everything inside.</Line>
      </>;
    }
    case "venue": {
      const two = W("two", 0.25), sal = W("salon", 0.02), tr = W("treatment", 0.12), gy = W("gym", 0.2), sh = W("showers", 0.28), same = W("same", 0.85);
      return <>
        <Line t={t} t0={W("picture", 0.05) - 0.1} t1={sal - 0.3} y={60} size={46}>Picture a premium spa.</Line>
        <Line t={t} t0={two - 0.1} t1={sal - 0.3} y={118} size={24} weight={500} color="#C9CDD4">2,000 sq ft</Line>
        <Pin cam={cam} p={roomTop(1, st)} t={t} t0={sal} t1={end + 0.3}>Salon</Pin>
        <Pin cam={cam} p={roomTop(4, st)} t={t} t0={tr} t1={end + 0.3}>Treatment rooms</Pin>
        <Pin cam={cam} p={roomTop(2, st)} t={t} t0={gy} t1={end + 0.3}>Gym</Pin>
        <Pin cam={cam} p={roomTop(6, st)} t={t} t0={sh} t1={end + 0.3}>Showers</Pin>
        <Line t={t} t0={same - 0.6} t1={end + 0.4} y={60} size={46}><Grad g={G.cool}>Cool air</Grad> and <Grad g={G.hot}>hot water.</Grad> At the same time.</Line>
      </>;
    }
    case "yard": {
      const av = W(["avitor", "avatar", "one"], 0.25), tk = W("tank", 0.5), all = W("all", 0.8);
      return <>
        <Pin cam={cam} p={[UNIT_AT.x, 1.75 + st.venueY, UNIT_AT.z]} t={t} t0={av}>AVITOR</Pin>
        <Pin cam={cam} p={[TANK_AT.x, 1.55 + st.venueY, TANK_AT.z]} t={t} t0={tk} dot={HOT}>Hot-water tank</Pin>
        <Line t={t} t0={all - 0.2} t1={end + 0.4} y={60} size={46}>That's all it takes.</Line>
      </>;
    }
    case "pipes": {
      const ch = W("chilled", 0.2), back = W("back", 0.5), ho = W("hot", 0.62);
      return <>
        <Line t={t} t0={W("two", 0.1) - 0.1} t1={ch - 0.3} y={56} size={46}>Two kinds of pipe.</Line>
        <Line t={t} t0={ch - 0.1} t1={ho - 0.3} y={56} size={44}><Grad g={G.cool}>Chilled water</Grad>, to every ceiling unit.</Line>
        <Small t={t} t0={back - 0.2} t1={ho - 0.3} y={112} size={18}>Out and back, in a closed loop.</Small>
        <Line t={t} t0={ho - 0.1} t1={end + 0.4} y={56} size={44}><Grad g={G.hot}>Hot water</Grad>, to every basin, shower and floor.</Line>
      </>;
    }
    case "salon": {
      const cool = W("cool", 0.25), hot = W("hot", 0.7), n = beat(s, 0.0, 1), washes = W("washes", 0.75);
      const c = roomTop(1, st, 3.2);
      const dots = clamp((t - washes + 0.4) / 1.6);
      return <>
        <Pin cam={cam} p={[c[0] + 1.0 - 0.0, c[1], c[2] + 0.9]} t={t} t0={cool} t1={n - 0.3} dot={COOL}>Cool air over every chair</Pin>
        <Pin cam={cam} p={[c[0] - 2.4, c[1] - 1.6, c[2] - 1.9]} t={t} t0={hot} t1={n - 0.3} dot={HOT}>Hot water at every basin</Pin>
        {t > n - 0.4 && <div style={{position: "absolute", inset: 0, background: `rgba(5,7,12,${0.55 * appear(t, n - 0.4, 0.8)})`}} />}
        <Line t={t} t0={n - 0.1} t1={end + 0.4} y={150} size={120}><Grad g={G.hot}>570</Grad></Line>
        <Line t={t} t0={n + 0.3} t1={washes - 0.3} y={290} size={30} weight={600}>liters of hot water, every hour</Line>
        <Line t={t} t0={washes - 0.2} t1={end + 0.4} y={290} size={34} weight={600}>At least <Grad g={G.hot}>50 hair washes</Grad>, every hour.</Line>
        {dots > 0 && <div style={{position: "absolute", left: 640 - 5 * 38, top: 370, width: 10 * 38, display: "flex", flexWrap: "wrap", opacity: Math.min(1, leave(t, end + 0.4))}}>
          {Array.from({length: 50}, (_, i) => { const k = clamp(dots * 50 - i); return <div key={i} style={{width: 22, height: 22, margin: 8, borderRadius: 99,
            background: `rgba(255,170,90,${0.15 + 0.75 * k})`, boxShadow: k > 0.5 ? "0 0 10px rgba(255,150,70,0.8)" : "none", transform: `scale(${0.6 + 0.4 * k})`}} />; })}
        </div>}
        <Small t={t} t0={washes + 0.6} t1={end + 0.4} y={650} size={13}>From one 5 TR AVITOR. About 15 liters of warm water per wash.</Small>
      </>;
    }
    case "treat": {
      const cool = W("cool", 0.35), floor = W("floor", 0.75);
      const c = roomTop(4, st, 3.2);
      return <>
        <Pin cam={cam} p={[c[0], c[1], c[2] - 0.3]} t={t} t0={cool} dot={COOL}>Cool air above</Pin>
        <Pin cam={cam} p={[c[0] + 0.2, c[1] - 3.0, c[2] + 0.8]} t={t} t0={floor} dot={HOT}>A warm floor</Pin>
      </>;
    }
    case "gym": {
      const cool = W("cool", 0.2), sh = W("shower", 0.75);
      const g = roomTop(2, st, 3.2), h = roomTop(6, st, 3.2);
      return <>
        <Pin cam={cam} p={[g[0], g[1], g[2]]} t={t} t0={cool} dot={COOL}>A cool gym, at its busiest</Pin>
        <Pin cam={cam} p={[h[0], h[1], h[2]]} t={t} t0={sh} dot={HOT}>Hot water for every shower</Pin>
      </>;
    }
    case "together": {
      const once = W("once", 0.3), one = W("one", 0.85, 1);
      return <>
        <Line t={t} t0={once - 0.3} t1={one - 0.3} y={60} size={50}>All of it. <Grad g={G.both}>All at once.</Grad></Line>
        <Line t={t} t0={one - 0.2} t1={end + 0.4} y={60} size={50}>From <Grad g={G.both}>one machine.</Grad></Line>
      </>;
    }
    case "vrf": {
      const v = W("vrf", 0.5, 0), h = W("heaters", 0.7), heats = W("heats", 0.4, 0), burn = W("burn", 0.7), two = beat(s, 0.0, 2);
      const tags = [["2 machines", W("machines", 0.2)], ["2 bills", W("bills", 0.45)], ["Separate warranties", W("warranties", 0.8)]] as [string, number][];
      return <>
        <Line t={t} t0={0.4} t1={heats - 0.4} y={56} size={44}>The usual way: <span style={{color: "#C9CDD4"}}>two systems.</span></Line>
        <Pin cam={cam} p={[-1.0, 2.05, 0]} t={t} t0={v} t1={two - 0.2}>VRF, for the air</Pin>
        <Pin cam={cam} p={[1.5, 1.8, -0.1]} t={t} t0={h} t1={two - 0.2}>Water heaters</Pin>
        <Line t={t} t0={heats - 0.2} t1={burn - 0.3} y={56} size={44}>Cools inside. <Grad g={G.hot}>Heats the air outside.</Grad></Line>
        <Line t={t} t0={burn - 0.2} t1={two - 0.3} y={56} size={44}>Then pays to make heat <Grad g={G.hot}>again.</Grad></Line>
        {tags.map(([txt, t0], i) => <Line key={i} t={t} t0={t0 - 0.15} t1={end + 0.4} x={640 + (i - 1) * 330} y={590} size={28} width={330} weight={600}>{txt}</Line>)}
      </>;
    }
    case "power": {
      const both = W("both", 0.3), forty = W("forty", 0.6), v2 = beat(s, 0.0, 1), five = W("five", 0.55, 0), cost = W("cost", 0.9);
      return <>
        <Line t={t} t0={forty - 0.3} t1={v2 - 0.3} y={58} size={22} weight={500} color="#C9CDD4">Up to</Line>
        <Line t={t} t0={forty - 0.2} t1={v2 - 0.3} y={84} size={86}><Grad g={G.green}>40%</Grad></Line>
        <Line t={t} t0={forty + 0.1} t1={v2 - 0.3} y={178} size={26} weight={600}>less power.*</Line>
        <Pin cam={cam} p={[-1.3, -0.25, 0.6]} t={t} t0={0.5} t1={v2 - 0.3} pill={false} size={16} weight={500} color="#B8BDC6">VRF + water heaters</Pin>
        <Pin cam={cam} p={[1.3, -0.25, 0.6]} t={t} t0={both} t1={v2 - 0.3} pill={false} size={16} weight={500} color="#B8BDC6">AVITOR</Pin>
        <Line t={t} t0={v2 + 0.2} t1={five - 0.3} y={70} size={44}>The power you save, in a busy hour…</Line>
        <Line t={t} t0={five - 0.2} t1={end + 0.4} y={70} size={46}>…could run <Grad g={G.green}>up to 5 hair dryers.</Grad></Line>
        <Line t={t} t0={cost - 0.2} t1={end + 0.4} y={560} size={30} weight={600}>At no extra cost.</Line>
        <Small t={t} t0={forty + 0.4} t1={end + 0.4} y={668} size={12} width={1100}>*Illustration: one 5 TR AVITOR at full load vs a VRF and electric water heaters doing the same work; a salon dryer ≈ 2 kW. Savings depend on how much cooling and hot water you use together.</Small>
      </>;
    }
    case "fault": {
      const att = W("attention", 0.45), keeps = W("keeps", 0.85), flags = W("flags", 0.2, 0), team = W("team", 0.6);
      const r = roomTop(4, st, 3.4);
      const nk = Math.min(appear(t, team - 0.2, 0.7), leave(t, end + 0.4));
      return <>
        <Pin cam={cam} p={r} t={t} t0={att} dot="#FFB347">Paused</Pin>
        {[0, 1, 2, 3, 5, 6].map((i, j) => <Pin key={i} cam={cam} p={roomTop(i, st, 3.0)} t={t} t0={keeps + 0.08 * j} dot={GREEN} size={15}>Running</Pin>)}
        <Pin cam={cam} p={[UNIT_AT.x, 1.9 + st.venueY, UNIT_AT.z]} t={t} t0={flags} dot="#FFB347" size={16}>Safe mode, not breakdown</Pin>
        {nk > 0.01 && <div style={{position: "absolute", left: 640 - 230, top: 40 + (1 - nk) * -20, width: 460, padding: "16px 20px", borderRadius: 22, background: "rgba(30,33,40,0.86)",
          opacity: nk, boxShadow: "0 12px 40px rgba(0,0,0,0.45)", fontFamily: "SF Pro Display", display: "flex", alignItems: "center", gap: 16}}>
          <div style={{width: 44, height: 44, borderRadius: 11, background: "linear-gradient(135deg,#2A2F3A,#141820)", display: "flex", alignItems: "center", justifyContent: "center", color: "#fff", fontWeight: 700, fontSize: 13}}>AV</div>
          <div><div style={{color: "#F5F5F7", fontWeight: 600, fontSize: 17}}>Treatment room B needs attention</div>
            <div style={{color: "#9AA0AA", fontWeight: 500, fontSize: 14, marginTop: 3}}>Our team has been notified automatically.</div></div>
        </div>}
      </>;
    }
    case "service": {
      const diff = W("different", 0.3), tap = W("tap", 0.45), team = W("team", 0.85), wa = beat(s, 0.0, 1);
      const vendors = ["VRF service", "Water-heater service", "Plumber"];
      const vk = Math.min(appear(t, diff - 0.2, 0.7), leave(t, tap - 0.6, 0.6));
      return <>
        {vk > 0.01 && vendors.map((v, i) => <div key={i} style={{position: "absolute", left: 640 - 160 + (i - 1) * 330, top: 300 + (1 - vk) * 20, width: 300, padding: "18px 22px", borderRadius: 20,
          background: "rgba(30,33,40,0.82)", opacity: vk * (1 - 0.0 * i), fontFamily: "SF Pro Display", boxShadow: "0 10px 30px rgba(0,0,0,0.4)"}}>
          <div style={{color: "#F5F5F7", fontWeight: 600, fontSize: 20}}>{v}</div>
          <div style={{color: "#8E939C", fontWeight: 500, fontSize: 14, marginTop: 6}}>{["Call · own warranty", "Call · own warranty", "Call · separate visit"][i]}</div></div>)}
        <Line t={t} t0={diff - 0.3} t1={tap - 0.6} y={190} size={40}>Separate systems. <span style={{color: "#9AA0AA"}}>Different people to call.</span></Line>
        <Line t={t} t0={tap - 0.4} t1={wa - 0.4} x={300} y={300} size={44} width={460}>One tap.</Line>
        <Line t={t} t0={team - 0.2} t1={wa - 0.4} x={300} y={360} size={30} width={460} weight={600}><span style={{color: "#C9CDD4"}}>One team, for all of it.</span></Line>
        <Line t={t} t0={wa - 0.1} t1={end + 0.4} y={64} size={46}><Grad g={G.green}>3-year</Grad> comprehensive warranty</Line>
        <Line t={t} t0={wa + 0.4} t1={end + 0.4} y={122} size={24} weight={500} color="#C9CDD4">on the outdoor unit.</Line>
      </>;
    }
    case "fits": {
      const t7 = beat(s, 0.0, 1);
      const names = ["Day spas", "Salons", "Gyms", "Hotel wellness floors"]; const ws = ["day", "salons", "gyms", "hotel"];
      return <>
        {names.map((n, i) => <Pin key={i} cam={cam} p={[PLACES_X[i], -0.45, 1.2]} t={t} t0={W(ws[i], 0.2 * i)} t1={t7 - 0.4} pill={false} size={18} weight={600}>{n}</Pin>)}
        <Line t={t} t0={t7 - 0.1} t1={end + 0.4} y={64} size={46}>Seven models. <Grad g={G.cool}>3 to 20 TR.</Grad></Line>
        <Line t={t} t0={t7 + 0.6} t1={end + 0.4} y={122} size={24} weight={500} color="#C9CDD4">Sized to your space.</Line>
        {UNITS7_X.map(([x, sz], i) => <Pin key={i} cam={cam} p={[x, -0.18, 0.5]} t={t} t0={t7 + 0.15 * i + 0.3} pill={false} size={14} weight={600} color="#B8BDC6">{[3, 5, 8, 10, 12, 16, 20][i]} TR</Pin>)}
      </>;
    }
    case "omt": {
      const v2 = beat(s, 0.0, 1), only = W("only", 0.8);
      return <>
        <Line t={t} t0={0.5} t1={v2 - 0.5} y={330} size={40} weight={500}>One more thing…</Line>
        <Line t={t} t0={v2 + 0.1} t1={end + 0.4} y={56} size={46}>No gas anywhere inside.</Line>
        <Line t={t} t0={only - 0.1} t1={end + 0.4} y={114} size={46}><Grad g={"linear-gradient(90deg,#BFF3FF,#5FD3FF)"}>Only water.</Grad></Line>
      </>;
    }
    case "close": {
      const ch = W("changes", 0.3), doesnt = W(["doesnt", "doesn't"], 0.75);
      const ek = appear(t, 3.9, 1.2);
      const line = (d: number) => clamp((t - 4.2 - d) / 0.8);
      return <>
        <Line t={t} t0={ch - 0.6} t1={3.6} y={300} size={52}>Weather changes.</Line>
        <Line t={t} t0={doesnt - 0.5} t1={3.6} y={370} size={52}><Grad g={G.both}>AVITOR doesn’t.</Grad></Line>
        {ek > 0.01 && <AbsoluteFill style={{alignItems: "center", fontFamily: "SF Pro Display"}}>
          <Img src={staticFile("AVITOR-wordmark-R-white.svg")} style={{position: "absolute", top: 210, width: 340, opacity: ek, filter: `blur(${(1 - ek) * 10}px)`}} />
          <div style={{position: "absolute", top: 330, opacity: line(0), fontSize: 13, letterSpacing: "0.32em", color: "#C9CDD4", border: "1px solid rgba(201,205,212,0.5)", borderRadius: 99, padding: "6px 18px"}}>PATENT APPLIED</div>
          <div style={{position: "absolute", top: 392, opacity: line(0.3), fontSize: 26, fontWeight: 600, color: "#F5F5F7", letterSpacing: "0.02em"}}>+91 98201 12340 &nbsp;|&nbsp; +91 91526 13999</div>
          <div style={{position: "absolute", top: 446, width: 760, textAlign: "center", opacity: line(0.6), fontSize: 15, lineHeight: 1.5, color: "#9AA0AA"}}>
            A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400077</div>
        </AbsoluteFill>}
      </>;
    }
  }
  return null;
}

/* topic countdowns: a quiet ring, top right */
const CHAPTERS: [string, string[]][] = [["INTRODUCING", ["intro", "basics"]], ["THE SPA", ["venue", "yard", "pipes"]], ["ROOM BY ROOM", ["salon", "treat", "gym", "together"]],
  ["THE USUAL WAY", ["vrf"]], ["THE NUMBERS", ["power"]], ["PEACE OF MIND", ["fault", "service"]], ["FITS EVERYWHERE", ["fits"]], ["ONE MORE THING", ["omt"]]];
const SPANS = CHAPTERS.map(([label, n]) => ({label, a: sc[n[0]].start, b: sc[n[n.length - 1]].end}));
const Timer: React.FC<{t: number}> = ({t}) => {
  const i = SPANS.findIndex((c) => t >= c.a && t < c.b);
  if (i < 0) return null;
  const c = SPANS[i], left = Math.max(0, c.b - t), dur = c.b - c.a, lt = t - c.a, n = Math.ceil(left - 1e-6);
  const o = appear(t, 1.0, 1.0);
  const prog = (left / dur) * (i === 0 ? 1 : EASE(clamp(lt / 0.55)));
  const R = 22, CC = 2 * Math.PI * R;
  return <svg width={120} height={120} viewBox="0 0 120 120" style={{position: "absolute", right: 8, top: 6, opacity: o * 0.9}}>
    <circle cx={60} cy={52} r={R + 5} fill="rgba(8,14,28,0.34)" />
    <circle cx={60} cy={52} r={R} fill="none" stroke="rgba(255,255,255,0.14)" strokeWidth={2.2} />
    <circle cx={60} cy={52} r={R} fill="none" stroke={n <= 3 ? "rgba(255,196,140,0.78)" : "rgba(236,240,246,0.62)"} strokeWidth={2.2} strokeLinecap="round"
      strokeDasharray={`${CC * prog} ${CC}`} transform="rotate(-90 60 52)" />
    <text x={60} y={52} textAnchor="middle" dominantBaseline="central" fontFamily="SF Pro Display" fontWeight={500} fontSize={18} fill="rgba(245,245,247,0.86)">{n}</text>
    <text x={60} y={94} textAnchor="middle" fontFamily="SF Pro Display" fontWeight={700} fontSize={8.5} letterSpacing={1.4} fill="rgba(225,230,238,0.6)">{c.label}</text>
  </svg>;
};

export const Film02: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const {st, s, lt} = stateAt(t);
  const fadeIn = clamp(t / 1.0), fadeOut = 1 - clamp((t - (TL2.total - 0.8)) / 0.8);
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <AbsoluteFill style={{opacity: fadeIn * fadeOut}}>
        <Stage02 t={t} />
        <Overlay s={s} lt={lt} st={st} />
        <Timer t={t} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
export const F02_TOTAL = TL2.total;
void Y;
