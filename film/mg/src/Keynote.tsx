import React from "react";
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {Stage} from "./Stage";
import {TL, Scene, Line, Grad, G, wt, appear, leave, clamp, EASE, clockAt} from "./ui";
import {stateAt, project, HOME_X} from "./world/director";
import {POOL} from "./world/models";
const POOL_C = [(POOL.x0 + POOL.x1) / 2, (POOL.z0 + POOL.z1) / 2];
import {setFont} from "./world/type3d";

const fontHandle = delayRender("fonts");
Promise.all([
  ...[["BOLD", 700], ["MEDIUM", 500], ["REGULAR", 400]].map(([w, n]) =>
    new FontFace("SF Pro Display", `url(${staticFile(`fonts/SFPRODISPLAY${w}.OTF`)})`, {weight: String(n)}).load().then((f) => (document as any).fonts.add(f))),
  fetch(staticFile("fonts/SFPRODISPLAYBOLD.OTF")).then((r) => r.arrayBuffer()).then(setFont),
]).then(() => continueRender(fontHandle));

/* a label pinned to a point in the 3D world */
const Pin: React.FC<{cam: number[]; p: [number, number, number]; t: number; t0: number; t1?: number; dy?: number; size?: number; weight?: number;
  color?: string; children: React.ReactNode; pill?: string}> = ({cam, p, t, t0, t1 = 1e9, dy = 0, size = 22, weight = 600, color = "#F5F5F7", children, pill}) => {
  const k = Math.min(appear(t, t0, 0.7), leave(t, t1, 0.5));
  if (k <= 0.002) return null;
  const [x, y] = project(cam, p[0], p[1], p[2]);
  return (
    <div style={{position: "absolute", left: x - 300, top: y + dy - size * 0.6, width: 600, textAlign: "center", opacity: k,
      filter: `blur(${(1 - k) * 8}px)${pill ? "" : " drop-shadow(0 2px 10px rgba(0,0,0,0.75))"}`, transform: `translateY(${(1 - k) * 10}px)`}}>
      <span style={{fontFamily: "SF Pro Display", fontWeight: weight, fontSize: size, color, letterSpacing: "-0.01em",
        ...(pill ? {background: pill, padding: `${size * 0.28}px ${size * 0.7}px`, borderRadius: 999, backdropFilter: "blur(8px)"} : {}),
        }}>{children}</span>
    </div>
  );
};
const Small: React.FC<{t: number; t0: number; t1?: number; y: number; children: React.ReactNode; size?: number}> = ({t, t0, t1, y, children, size = 15}) => (
  <Line t={t} t0={t0} t1={t1} y={y} size={size} weight={400} color="#8E939C">{children}</Line>
);
const PILL = "rgba(28,30,36,0.72)";

function Overlay({s, lt, cam}: {s: Scene; lt: number; cam: number[]}) {
  const t = lt;
  const end = s.end - s.start;
  const W = (w: string | string[], fb: number, n = 0) => wt(s, w, fb, n);
  switch (s.name) {
    case "intro": {
      const c = W("cool", 0.5), h = W("hot", 0.75);
      return <>
        <Line t={t} t0={W("every", 0.0) - 0.1} t1={end + 0.3} y={58} size={52}>Every home needs two things.</Line>
        <Pin cam={cam} p={[-6.5, 1.5, 0.6]} t={t} t0={c - 0.1} t1={end + 0.3} size={46} weight={700}><Grad g={G.cool}>Cool air.</Grad></Pin>
        <Pin cam={cam} p={[6.3, 4.5, 0.6]} t={t} t0={h - 0.1} t1={end + 0.3} size={46} weight={700}><Grad g={G.hot}>Hot water.</Grad></Pin>
      </>;
    }
    case "waste": {
      const two = W("two", 0.15), cool = W("cools", 0.46), heats = W("heats", 0.79);
      return <>
        <Line t={t} t0={two - 0.2} t1={cool - 0.4} y={58} size={50}>Two separate machines.</Line>
        <Pin cam={cam} p={[3.35, 5.15, 0.85]} t={t} t0={two + 0.1} size={20} pill={PILL}>AC</Pin>
        <Pin cam={cam} p={[0.42, 5.45, -0.95]} t={t} t0={W("separate", 0.2) + 0.1} size={20} pill={PILL}>Geyser</Pin>
        <Line t={t} t0={cool - 0.3} t1={end + 0.3} y={58} size={50}><Grad g={G.cool}>Cools inside.</Grad>{" "}<span style={{opacity: appear(t, heats - 0.3, 0.6)}}><Grad g={G.hot}>Heats outside.</Grad></span></Line>
      </>;
    }
    case "twice": {
      const burn = W("burns", 0.22), pay = W("pay", 0.85);
      return <>
        <Line t={t} t0={burn - 0.1} t1={pay - 0.4} y={58} size={50}>Then made <Grad g={G.hot}>again.</Grad></Line>
        <Pin cam={cam} p={[3.16, 2.05, 1.7]} t={t} t0={burn + 0.2} size={18} pill={PILL}>Electricity</Pin>
        <Line t={t} t0={pay - 0.35} t1={end + 0.4} y={50} size={88}>You pay <Grad g={G.hot}>twice.</Grad></Line>
      </>;
    }
    case "three": {
      const lab = [["A cooling system.", W("cooling", 0.41)], ["A water heater.", W("heater", 0.58)], ["An energy saver.", W(["energy", "saver"], 0.74)]] as [string, number][];
      return <>
        <Line t={t} t0={0.2} t1={end + 0.6} y={70} size={52}>Introducing three things.</Line>
        {lab.map(([txt, t0], i) => <Line key={i} t={t} t0={t0} t1={end + 0.6} x={640 + (i - 1) * 380} y={545} size={28} width={380} weight={600}>{txt}</Line>)}
      </>;
    }
    case "again": {
      const labels = ["A cooling system.", "A water heater.", "An energy saver."];
      const ts = [W("cooling", 0.0), W("heater", 0.24), W(["energy", "saver"], 0.48)];
      const q = W("are", 0.76);
      return <>
        <Line t={t} t0={-1} t1={0.6} y={70} size={52}>Introducing three things.</Line>
        {labels.map((l, i) => <Line key={i} t={t} t0={ts[i] - 0.1} t1={(i < 2 ? ts[i + 1] : q) - 0.05} y={560} size={40}>{l}</Line>)}
        <Line t={t} t0={q - 0.1} t1={end + 0.4} y={560} size={48}>Are you getting it?</Line>
      </>;
    }
    case "one": {
      const one = W("one", 0.55), call = W(["avitor", "avatar", "aviator"], 0.92);
      const k = appear(t, call - 0.05, 1.2);
      return <>
        <Line t={t} t0={0.1} t1={one - 0.3} y={590} size={46}>Not three machines.</Line>
        <Line t={t} t0={one - 0.2} t1={call - 0.4} y={590} size={52}>One machine.</Line>
        {k > 0 && <Img src={staticFile("AVITOR-wordmark-R-white.svg")} style={{position: "absolute", left: 640 - 200, top: 598, width: 400, opacity: k, filter: `blur(${(1 - k) * 10}px)`,
          transform: `scale(${0.96 + 0.04 * k})`}} />}
      </>;
    }
    case "both": {
      const c0 = W("cools", 0.07), h0 = W("water", 0.4) - 0.35, b0 = W("both", 0.6), eff = W(["effortlessly"], 0.76);
      const k = appear(t, b0 - 0.05, 1.1);
      return <>
        <Pin cam={cam} p={[-6.6, 3.2, 0.6]} t={t} t0={c0 + 0.3} t1={b0 - 0.2} size={46} weight={700}><Grad g={G.cool}>Cool rooms.</Grad></Pin>
        <Pin cam={cam} p={[6.6, 4.6, 0.6]} t={t} t0={h0 + 0.3} t1={b0 - 0.2} size={46} weight={700}><Grad g={G.hot}>Hot water.</Grad></Pin>
        <Line t={t} t0={W("cooling", 0.42) - 0.1} t1={b0 - 0.15} y={50} size={50}><Grad g={G.cool}>Cooling</Grad> and <Grad g={G.hot}>heating.</Grad></Line>
        {k > 0.001 && <div style={{position: "absolute", left: 640 - 420, top: 22, width: 840, height: 130, opacity: k * leave(t, end + 0.3),
          background: "radial-gradient(ellipse at 50% 50%, rgba(255,170,110,0.16) 0%, rgba(110,160,255,0.10) 40%, rgba(0,0,0,0) 70%)"}} />}
        <Line t={t} t0={b0 - 0.05} t1={end + 0.3} y={38} size={72} track={-0.035}><Grad g={G.both}>Both at the same time.</Grad></Line>
        <Line t={t} t0={eff + 0.2} t1={end + 0.3} y={124} size={28} weight={500} color="#D8DCE3">Effortlessly. It’s what it was built for.</Line>
      </>;
    }
    case "liters": {
      const ten = W(["10", "ten"], 0.6), every = W("every", 0.82, 1);
      const n = Math.round(570 * EASE(clamp((t - 1.1) / 2.8)));
      return <>
        <Line t={t} t0={1.1} t1={ten - 0.5} x={900} y={170} size={170} width={620} track={-0.04}><Grad g={G.hot}>{n}</Grad></Line>
        <Line t={t} t0={1.4} t1={ten - 0.5} x={900} y={370} size={38} width={620} weight={600}>liters of hot water</Line>
        <Line t={t} t0={1.7} t1={ten - 0.5} x={900} y={420} size={38} width={620} weight={600} color="#B8BDC6">every hour.</Line>
        <Line t={t} t0={2.0} t1={ten - 0.5} x={900} y={488} size={18} width={620} weight={500} color="#8E939C">From a 5 TR AVITOR</Line>
        <Line t={t} t0={ten - 0.3} t1={end + 0.3} y={58} size={52}>About <Grad g={G.hot}>ten hot showers.</Grad></Line>
        <Line t={t} t0={every - 0.1} t1={end + 0.3} y={628} size={34} weight={600} color="#D8DCE3">Every single hour.</Line>
      </>;
    }
    case "heater": {
      const wm = W("warms", 0.26), ht = W("heater", 0.62), d30 = W("30", 0.8);
      return <>
        <Line t={t} t0={wm - 0.1} t1={end + 0.3} y={50} size={52}>In winter, <Grad g={G.hot}>a heater.</Grad></Line>
        <Pin cam={cam} p={[-6.9, 3.3, 1.0]} t={t} t0={d30 - 0.15} t1={end + 0.3} size={64} weight={700}><Grad g={G.hot}>30°C</Grad></Pin>
        <Pin cam={cam} p={[-6.9, 4.15, 1.0]} t={t} t0={ht} t1={end + 0.3} size={22} weight={500} color="#E6E9EE">Warm air, up to</Pin>
      </>;
    }
    case "property": {
      const bed = W("chilled", 0.1), liv = W("living", 0.22), shw = W("shower", 0.39), kit = W("kitchen", 0.53), tap = W("tap", 0.64),
        pl = W("pool", 0.72), all = W("all", 0.83), any = W("anywhere", 0.9);
      const off = all + 0.5;                                           // room labels give way to the wide shot
      const Tag = ({p, t0, c, children}: {p: [number, number, number]; t0: number; c: string; children: React.ReactNode}) =>
        <Pin cam={cam} p={p} t={t} t0={t0} t1={off} size={18} pill={PILL}><span style={{color: c}}>●</span>&nbsp; {children}</Pin>;
      const COOL = "#8FC2FF", WARM = "#FFA95A";
      return <>
        <Line t={t} t0={0.25} t1={bed - 0.4} y={50} size={50}>Picture it at home.</Line>
        <Tag p={[-1.5, 4.5, 2.3]} t0={bed} c={COOL}>Chilled bedroom</Tag>
        <Tag p={[-1.5, 1.45, 2.3]} t0={liv} c={WARM}>Warm floors</Tag>
        <Tag p={[1.5, 4.5, 2.3]} t0={shw} c={WARM}>Hot shower</Tag>
        <Tag p={[1.5, 1.45, 2.3]} t0={kit} c={COOL}>Cool kitchen</Tag>
        <Tag p={[1.5, 0.45, 2.3]} t0={tap} c={WARM}>Hot water at the tap</Tag>
        <Pin cam={cam} p={[POOL_C[0], 0.9, POOL_C[1]]} t={t} t0={pl + 0.1} t1={end + 0.3} size={18} pill={PILL}><span style={{color: WARM}}>●</span>&nbsp; Warm pool</Pin>
        <Line t={t} t0={all - 0.1} t1={end + 0.3} y={44} size={56}><Grad g={G.both}>All at the same time.</Grad></Line>
        <Line t={t} t0={any - 0.1} t1={end + 0.3} y={112} size={28} weight={500} color="#D8DCE3">Hot water, anywhere across your property.</Line>
        <Pin cam={cam} p={[-3.0, 2.7, 4.8]} t={t} t0={any + 0.6} t1={end + 0.3} size={18} pill={PILL}>Outdoor shower</Pin>
        <Pin cam={cam} p={[-5.3, 2.5, 0.4]} t={t} t0={any + 1.0} t1={end + 0.3} size={18} pill={PILL}>Guest house</Pin>
      </>;
    }
    case "fits": {
      const words = [["flats"], ["bungalows"], ["villas"], ["row"], ["penthouses"]];
      const fbs = [0.0, 0.14, 0.27, 0.41, 0.55];
      const labels = ["Flats", "Bungalows", "Villas", "Row houses", "Penthouses"];
      const av = W(["avitor", "avatar"], 0.73);
      return <>
        {labels.map((l, i) => <Pin key={i} cam={cam} p={[HOME_X[i], -0.05, 1.5]} t={t} t0={W(words[i], fbs[i]) - 0.05} t1={end + 0.3} dy={26} size={av < t ? 22 : 26} weight={700}>{l}</Pin>)}
        <Line t={t} t0={av - 0.1} t1={end + 0.3} y={52} size={52}>Tailored to <Grad g={G.both}>every home.</Grad></Line>
        <Line t={t} t0={av + 0.6} t1={end + 0.3} y={118} size={26} weight={500} color="#D8DCE3">Six models, 3 to 20 TR, sized to your space.</Line>
      </>;
    }
    case "power": {
      const f = W(["40", "forty"], 0.3);
      return <>
        <Line t={t} t0={0.0} y={52} size={30} weight={500} color="#B8BDC6">Up to</Line>
        <Line t={t} t0={f - 0.15} y={84} size={120} track={-0.04}><Grad g={G.green}>40%</Grad></Line>
        <Line t={t} t0={f + 0.25} y={226} size={38}>less power.*</Line>
        <Pin cam={cam} p={[-1.6, -0.05, 0.7]} t={t} t0={0.6} dy={30} size={22}>AC + geyser</Pin>
        <Pin cam={cam} p={[1.6, -0.05, 0.7]} t={t} t0={f} dy={30} size={22}>AVITOR</Pin>
        <Small t={t} t0={f + 0.8} y={686} size={14}>*Savings depend on how much cooling and hot water you use together.</Small>
      </>;
    }
    case "temps": {
      const night = W("night", 0.72);
      const nums: [string, string, string, number][] = [["16°", G.cool, "Cool air, down to", W("16", 0.15)], ["30°", G.hot, "Warm air, up to", W("30", 0.42)], ["55°", G.hot, "Hot water, up to", W("55", 0.62)]];
      return <>
        {nums.map(([n, g, cap, t0], i) => <React.Fragment key={i}>
          <Pin cam={cam} p={[-3.3 + i * 3.3, 1.95, 0]} t={t} t0={t0 + 0.2} t1={night - 0.6} size={64} weight={700}><Grad g={g}>{n}</Grad></Pin>
          <Pin cam={cam} p={[-3.3 + i * 3.3, 0.55, 0]} t={t} t0={t0 - 0.2} t1={night - 0.6} size={22} weight={500} color="#B8BDC6">{cap}</Pin>
        </React.Fragment>)}
        <Line t={t} t0={night - 0.4} t1={end + 0.3} y={52} size={52}>Day and night.</Line>
        <Line t={t} t0={W("switches", 0.84) - 0.2} t1={end + 0.3} y={118} size={30} weight={500} color="#D8DCE3">It switches by itself.</Line>
      </>;
    }
    case "compare": {
      const its = W(["that's", "thats"], 0.3);
      const labs = ["Cool air", "Warm air", "Hot water", "Chilled water", "Floor heating", "Pool heating"];
      const ts = [[["avitor", "avatar"], 0.38], ["warms", 0.45], ["heats", 0.55], ["chills", 0.64], ["floors", 0.85], ["pool", 0.95]] as [string | string[], number][];
      return <>
        <Pin cam={cam} p={[-2.8, -0.05, 0.6]} t={t} t0={0.2} dy={28} size={22} color="#B8BDC6">Standard VRF</Pin>
        <Pin cam={cam} p={[-2.8, 2.6, 0.3]} t={t} t0={its - 0.1} t1={its + 1.6} size={26} weight={700}>That’s it.</Pin>
        <Pin cam={cam} p={[2.0, -0.05, 0.6]} t={t} t0={W(["avitor", "avatar"], 0.38) - 0.3} dy={28} size={22}>AVITOR</Pin>
        {labs.map((l, i) => {
          const a = Math.PI * (0.93 - i * 0.172);
          const t0 = W(ts[i][0], ts[i][1]) + (i === 0 ? 0.3 : -0.1);
          return <Pin key={i} cam={cam} p={[2.0 + Math.cos(a) * 2.6, 1.25 + Math.sin(a) * 2.35 - 0.48, 0.2]} t={t} t0={t0} size={18} weight={600} color="#D8DCE3">{l}</Pin>;
        })}
      </>;
    }
    case "who": {
      const words = [["homes"], ["hotels", "tells"], ["hospitals"], ["offices"], ["industry"], ["defence", "defense"]];
      const fbs = [0.0, 0.09, 0.19, 0.3, 0.39, 0.49];
      const labels = ["Homes", "Hotels", "Hospitals", "Offices", "Industry", "Defence"];
      const five = W(["six", "6"], 0.72);
      return <>
        {labels.map((l, i) => <Pin key={i} cam={cam} p={[-8.75 + i * 3.5, -0.05, 1.2]} t={t} t0={W(words[i], fbs[i]) - 0.05} t1={five - 0.2} dy={26} size={26} weight={700}>{l}</Pin>)}
        <Line t={t} t0={five - 0.1} t1={end + 0.3} y={58} size={52}>Six models. <Grad g={G.cool}>3 to 20 TR.</Grad></Line>
        {["3", "5", "8", "12", "18", "20"].map((n, i) => <Pin key={n} cam={cam} p={[-6.75 + i * 2.7, -0.05, 0.9]} t={t} t0={five + 0.3 + i * 0.16} dy={24} size={20} weight={600} color="#B8BDC6">{n} TR</Pin>)}
      </>;
    }
    case "recap": {
      const one = W("one", 0.82);
      const lab = [["Cool air.", G.cool, W("cool", 0.28)], ["Hot water.", G.hot, W("hot", 0.44)], ["Less power.", G.green, W("less", 0.6)]] as [string, string, number][];
      return <>
        <Line t={t} t0={0.1} t1={one - 0.3} y={70} size={52}>Three things.</Line>
        {lab.map(([txt, g, t0], i) => <Line key={i} t={t} t0={t0 - 0.1} t1={one - 0.2} x={640 + (i - 1) * 380} y={545} size={36} width={380}><Grad g={g}>{txt}</Grad></Line>)}
        <Line t={t} t0={one - 0.1} t1={end + 0.3} y={58} size={56}>One machine.</Line>
      </>;
    }
    case "omt":
      return <Line t={t} t0={W("one", 0.3) - 0.2} t1={end + 0.2} y={318} size={46} weight={500}>One more thing…</Line>;
    case "promise": {
      const every = W("every", 0.5), war = W(["three", "3"], 0.63);
      return <>
        <Line t={t} t0={0.1} t1={every - 0.3} y={58} size={50}>No gas inside. <Grad g={G.cool}>Only water.</Grad></Line>
        <Line t={t} t0={war - 0.1} t1={end + 0.4} y={548} size={40} weight={600}>year comprehensive warranty</Line>
        <Line t={t} t0={W("outdoor", 0.9) - 0.15} t1={end + 0.4} y={602} size={30} weight={500} color="#D8DCE3">on the outdoor unit.*</Line>
        <Small t={t} t0={war + 0.6} t1={end + 0.4} y={686} size={14}>*Terms and conditions apply.</Small>
      </>;
    }
    case "close": {
      const doesnt = W(["doesn't", "doesnt"], 0.75), e0 = doesnt + 1.8, k = appear(t, e0, 1.4);
      const lineK = (d: number) => appear(t, e0 + d, 1.0);
      return <>
        <Line t={t} t0={0.25} t1={e0 - 0.2} y={40} size={48}>Weather changes.</Line>
        <Line t={t} t0={doesnt - 0.35} t1={e0 - 0.2} y={96} size={48}>AVITOR doesn’t.</Line>
        {k > 0 && <Img src={staticFile("AVITOR-lockup-white.svg")} style={{position: "absolute", left: 640 - 165, top: 130, width: 330, opacity: k, filter: `blur(${(1 - k) * 10}px)`}} />}
        <div style={{position: "absolute", top: 352, width: 1280, textAlign: "center", opacity: lineK(0.5)}}>
          <span style={{fontFamily: "SF Pro Display", fontWeight: 600, fontSize: 17, letterSpacing: "0.3em", color: "#F3D6B8",
            border: "1px solid rgba(243,214,184,0.55)", borderRadius: 999, padding: "9px 20px 9px 26px", background: "rgba(243,214,184,0.06)"}}>PATENT APPLIED</span>
        </div>
        <div style={{position: "absolute", top: 428, width: 1280, textAlign: "center", fontFamily: "SF Pro Display", fontWeight: 600, fontSize: 34,
          color: "#F5F5F7", letterSpacing: "0.02em", opacity: lineK(0.8)}}>+91 98201 12340 &nbsp;|&nbsp; +91 91526 13999</div>
        <div style={{position: "absolute", top: 494, width: 1280, textAlign: "center", fontFamily: "SF Pro Display", fontWeight: 400, fontSize: 19,
          lineHeight: 1.6, color: "#B9C2D0", opacity: lineK(1.0)}}>
          A701, 7th Floor, Integrated Arcade (Karma Siddhi), Above Laxmi Farsan,<br />
          Near Natural Ice Creams, RB Mehta Marg, Patel Chowk,<br />
          Ghatkopar (E), Mumbai 400 077
        </div>
      </>;
    }
  }
  return null;
}

export const Keynote: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  /* audio (voice + music, ducked) is mixed separately with ffmpeg and muxed after the render */
  const t = frame / fps;
  const {st, s, lt} = stateAt(t);
  const fadeAll = 1 - clamp((t - (TL.total - 1.0)) / 1.0);
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <AbsoluteFill style={{opacity: fadeAll}}>
        <Stage t={t} clk={clockAt(t)} />
        <AbsoluteFill><Overlay s={s} lt={lt} cam={st.cam} /></AbsoluteFill>
        <AbsoluteFill style={{background: "radial-gradient(ellipse at 50% 50%, rgba(4,9,20,0) 58%, rgba(4,9,20,0.5) 100%)"}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
