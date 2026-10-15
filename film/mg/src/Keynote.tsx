import React, {useEffect, useState} from "react";
import {AbsoluteFill, Audio, Img, Sequence, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {Stage} from "./Stage";
import {TL, Scene, Line, Grad, G, beat, appear, leave, clamp, EASE} from "./ui";

const fontHandle = delayRender("fonts");
Promise.all(
  [["BOLD", 700], ["MEDIUM", 500], ["REGULAR", 400]].map(([w, n]) =>
    new FontFace("SF Pro Display", `url(${staticFile(`fonts/SFPRODISPLAY${w}.OTF`)})`, {weight: String(n)}).load().then((f) => (document as any).fonts.add(f)))
).then(() => continueRender(fontHandle));

const Small: React.FC<{t: number; t0: number; t1?: number; y: number; children: React.ReactNode; size?: number}> = ({t, t0, t1, y, children, size = 20}) => (
  <Line t={t} t0={t0} t1={t1} y={y} size={size} weight={400} color="#8E939C">{children}</Line>
);

/* ten drops that light up one by one: "about ten hot showers" */
const Drops: React.FC<{t: number; t0: number}> = ({t, t0}) => (
  <div style={{position: "absolute", top: 470, left: 0, width: 1280, display: "flex", justifyContent: "center", gap: 26}}>
    {Array.from({length: 10}).map((_, i) => {
      const k = appear(t, t0 + i * 0.12, 0.6);
      return (
        <svg key={i} width="34" height="46" viewBox="0 0 34 46" style={{opacity: 0.18 + 0.82 * k, transform: `translateY(${(1 - k) * 12}px)`}}>
          <defs><linearGradient id={`d${i}`} x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#FFD27A" /><stop offset="1" stopColor="#FF7A3D" /></linearGradient></defs>
          <path d="M17 2 C22 12 32 22 32 30 A15 15 0 0 1 2 30 C2 22 12 12 17 2Z" fill={`url(#d${i})`} />
        </svg>
      );
    })}
  </div>
);

const Bars: React.FC<{t: number; t0: number}> = ({t, t0}) => {
  const k = EASE(clamp((t - t0) / 1.6));
  const row = (label: string, w: number, grad: string, y: number, delay: number) => {
    const a = appear(t, t0 + delay, 0.8);
    return (
      <div style={{position: "absolute", top: y, left: 290, width: 700, opacity: a}}>
        <div style={{fontFamily: "SF Pro Display", fontWeight: 500, fontSize: 20, color: "#B8BDC6", marginBottom: 10}}>{label}</div>
        <div style={{height: 18, borderRadius: 9, background: "#1B1F27"}}>
          <div style={{height: 18, borderRadius: 9, width: `${w * a * 100}%`, backgroundImage: grad}} />
        </div>
      </div>
    );
  };
  return <>{row("A separate AC and geyser", 1.0, "linear-gradient(90deg,#6B717C,#9AA0AA)", 470, 0)}{row("AVITOR", 1.0 - 0.4 * k, G.green, 550, 0.25)}</>;
};

const Compare: React.FC<{t: number; s: Scene}> = ({t, s}) => {
  const rows = ["Cool air", "Warm air", "Hot water", "Chilled water", "Floor heating", "Pool heating"];
  const head = appear(t, beat(s, 0.0));
  return (
    <div style={{position: "absolute", top: 150, left: 290, width: 700, fontFamily: "SF Pro Display", opacity: Math.min(head, leave(t, s.end - s.start))}}>
      <div style={{display: "flex", fontWeight: 600, fontSize: 22, color: "#8E939C", marginBottom: 18}}>
        <div style={{flex: 1}} /><div style={{width: 170, textAlign: "center"}}>Standard VRF</div><div style={{width: 170, textAlign: "center", color: "#F5F5F7"}}>AVITOR</div>
      </div>
      {rows.map((r, i) => {
        const ra = appear(t, beat(s, 0.02 + i * 0.03));
        const ok = appear(t, beat(s, i === 0 ? 0.05 : 0.32 + (i - 1) * 0.12), 0.5);
        return (
          <div key={r} style={{display: "flex", alignItems: "center", height: 58, borderTop: "1px solid #22262E", opacity: ra}}>
            <div style={{flex: 1, fontSize: 30, fontWeight: 600, color: "#F5F5F7"}}>{r}</div>
            <div style={{width: 170, textAlign: "center", fontSize: 30, color: i === 0 ? "#8E939C" : "#3A3F48"}}>{i === 0 ? "✓" : "—"}</div>
            <div style={{width: 170, textAlign: "center", fontSize: 34, fontWeight: 700, transform: `scale(${0.6 + 0.4 * ok})`, opacity: ok}}><Grad g={i % 2 ? G.hot : G.cool}>✓</Grad></div>
          </div>
        );
      })}
    </div>
  );
};

const Models: React.FC<{t: number; t0: number}> = ({t, t0}) => (
  <div style={{position: "absolute", top: 380, left: 0, width: 1280, display: "flex", justifyContent: "center", alignItems: "flex-end", gap: 54, height: 190}}>
    {[3, 5, 8, 12, 16].map((tr, i) => {
      const k = appear(t, t0 + i * 0.14, 0.9);
      const h = 60 + i * 30;
      return (
        <div key={tr} style={{display: "flex", flexDirection: "column", alignItems: "center", opacity: k}}>
          <div style={{width: h * 0.62, height: h * k, borderRadius: 10, background: "linear-gradient(180deg,#E9E7E2,#9FA3AA)", position: "relative", overflow: "hidden"}}>
            <div style={{position: "absolute", left: "18%", top: "10%", width: "64%", aspectRatio: "1", borderRadius: "50%", border: "2px solid #4A4F58"}} />
          </div>
          <div style={{fontFamily: "SF Pro Display", fontWeight: 500, fontSize: 20, color: "#B8BDC6", marginTop: 12}}>{tr} TR</div>
        </div>
      );
    })}
  </div>
);

function Overlay({s, lt}: {s: Scene; lt: number}) {
  const t = lt;
  const end = s.end - s.start;
  const b = (f: number) => beat(s, f);
  switch (s.name) {
    case "intro":
      return <>
        <Line t={t} t0={b(0)} t1={b(0.5) + 0.3} y={300} size={64}>Every home needs two things.</Line>
        <Line t={t} t0={b(0.52)} x={420} y={250} size={84} width={600}><Grad g={G.cool}>Cool air.</Grad></Line>
        <Line t={t} t0={b(0.72)} x={860} y={385} size={84} width={600}><Grad g={G.hot}>Hot water.</Grad></Line>
      </>;
    case "waste":
      return <>
        <Line t={t} t0={b(0)} t1={b(0.45)} y={300} size={64}>Two separate machines.</Line>
        <Line t={t} t0={b(0.5)} y={560} size={56}>Heat, <Grad g={G.hot}>thrown away.</Grad></Line>
      </>;
    case "twice":
      return <>
        <Line t={t} t0={b(0)} t1={b(0.7)} y={560} size={56}>Then made <Grad g={G.hot}>again.</Grad></Line>
        <Line t={t} t0={b(0.76)} y={290} size={110}>You pay <Grad g={G.hot}>twice.</Grad></Line>
      </>;
    case "three":
      return <>
        <Line t={t} t0={b(0)} t1={b(0.4)} y={300} size={64}>Today, three things.</Line>
        <Line t={t} t0={b(0.41)} x={373} y={520} size={30} width={420} weight={600}>A cooling system.</Line>
        <Line t={t} t0={b(0.58)} x={640} y={520} size={30} width={420} weight={600}>A water heater.</Line>
        <Line t={t} t0={b(0.74)} x={907} y={520} size={30} width={420} weight={600}>An energy saver.</Line>
      </>;
    case "again": {
      const labels = ["A cooling system.", "A water heater.", "An energy saver."];
      const i = Math.min(2, Math.floor(clamp(t / b(0.72)) * 3));
      return <>
        {t < b(0.72) && <Line key={i} t={t} t0={b(i * 0.24)} t1={b((i + 1) * 0.24) + 0.25} y={540} size={44}>{labels[i]}</Line>}
        <Line t={t} t0={b(0.76)} y={540} size={52}>Are you getting it?</Line>
      </>;
    }
    case "one":
      return <>
        <Line t={t} t0={b(0)} t1={b(0.42)} y={560} size={48}>Not three machines.</Line>
        <Line t={t} t0={b(0.45)} t1={b(0.7)} y={560} size={56}>One.</Line>
        {(() => { const k = appear(t, b(0.74), 1.2); return k > 0 &&
          <Img src={staticFile("AVITOR-wordmark-R-white.svg")} style={{position: "absolute", left: 640 - 210, top: 600, width: 420, opacity: k, filter: `blur(${(1 - k) * 10}px)`}} />; })()}
      </>;
    case "how1":
      return <>
        <Line t={t} t0={b(0)} t1={b(0.45)} y={70} size={40} weight={500} color="#B8BDC6">Here is how it works.</Line>
        <Line t={t} t0={b(0.5)} y={60} size={64}><Grad g={G.cool}>1.</Grad> It cools your rooms.</Line>
      </>;
    case "how2":
      return <Line t={t} t0={b(0.05)} y={60} size={60}><Grad g={G.hot}>2.</Grad> It catches the heat.</Line>;
    case "how3":
      return <Line t={t} t0={b(0.05)} y={60} size={60}><Grad g={G.hot}>3.</Grad> It makes <Grad g={G.hot}>hot water.</Grad></Line>;
    case "liters": {
      const n = Math.round(570 * EASE(clamp((t - b(0.15)) / 2.2)));
      return <>
        <Line t={t} t0={b(0.1)} t1={b(0.6)} y={170} size={190} track={-0.04}><Grad g={G.hot}>{n}</Grad></Line>
        <Line t={t} t0={b(0.3)} t1={b(0.6)} y={395} size={40} weight={500}>liters of hot water, every hour.</Line>
        <Small t={t} t0={b(0.4)} t1={b(0.6)} y={455}>From a 5 TR AVITOR</Small>
        <Line t={t} t0={b(0.63)} y={300} size={72}>About <Grad g={G.hot}>ten hot showers.</Grad></Line>
        <Drops t={t} t0={b(0.66)} />
        <Line t={t} t0={b(0.82)} y={560} size={34} weight={500} color="#B8BDC6">Every single hour.</Line>
      </>;
    }
    case "power":
      return <>
        <Line t={t} t0={b(0)} y={150} size={40} weight={500} color="#B8BDC6">Up to</Line>
        <Line t={t} t0={b(0.05)} y={200} size={170} track={-0.04}><Grad g={G.green}>40%</Grad></Line>
        <Line t={t} t0={b(0.2)} y={385} size={44}>less power.*</Line>
        <Bars t={t} t0={b(0.45)} />
        <Small t={t} t0={b(0.6)} y={660} size={15}>*Savings depend on how much cooling and hot water you use together.</Small>
      </>;
    case "temps": {
      const col = (x: number, t0: number, num: string, g: string, label: string) => <>
        <Line t={t} t0={t0} t1={b(0.66)} x={x} y={230} size={120} width={380} track={-0.03}><Grad g={g}>{num}</Grad></Line>
        <Line t={t} t0={t0 + 0.2} t1={b(0.66)} x={x} y={380} size={26} width={380} weight={500} color="#B8BDC6">{label}</Line>
      </>;
      return <>
        {col(330, b(0), "16°", G.cool, "Cool air, down to")}
        {col(640, b(0.25), "30°", G.hot, "Warm air, up to")}
        {col(950, b(0.46), "55°", G.hot, "Hot water, up to")}
        <Line t={t} t0={b(0.68)} y={210} size={150} track={-0.03}><Grad g={G.cool}>24×7</Grad></Line>
        <Line t={t} t0={b(0.78)} y={400} size={48}>It switches by itself.</Line>
      </>;
    }
    case "compare":
      return <>
        <Compare t={t} s={s} />
        <Line t={t} t0={b(0.18)} t1={b(0.32)} y={620} size={40} weight={600} color="#B8BDC6">That's it.</Line>
      </>;
    case "who": {
      const words = ["Homes.", "Hotels.", "Hospitals.", "Offices.", "Industry.", "Defence."];
      const fr = [0, 0.09, 0.19, 0.3, 0.39, 0.49];
      return <>
        {words.map((w, i) => {
          const k = appear(t, b(fr[i]), 0.7);
          const lift = clamp((t - b(fr[i] + 0.085)) / 0.35);
          return k > 0 && t < b(0.6) + 0.5 ? (
            <div key={w} style={{position: "absolute", top: 300 - lift * 70, width: 1280, textAlign: "center", fontFamily: "SF Pro Display", fontWeight: 700,
              fontSize: 96, color: "#F5F5F7", opacity: k * (1 - lift) * leave(t, b(0.6) + 0.5), filter: `blur(${(1 - k) * 12 + lift * 6}px)`}}>{w}</div>
          ) : null;
        })}
        <Line t={t} t0={b(0.62)} y={200} size={72}>Five models. <Grad g={G.cool}>3 to 16 TR.</Grad></Line>
        <Models t={t} t0={b(0.68)} />
      </>;
    }
    case "recap":
      return <>
        <Line t={t} t0={b(0)} t1={b(0.76)} y={90} size={52}>Three things.</Line>
        <Line t={t} t0={b(0.28)} t1={b(0.78)} x={373} y={540} size={40} width={420}><Grad g={G.cool}>Cool air.</Grad></Line>
        <Line t={t} t0={b(0.44)} t1={b(0.78)} x={640} y={540} size={40} width={420}><Grad g={G.hot}>Hot water.</Grad></Line>
        <Line t={t} t0={b(0.6)} t1={b(0.78)} x={907} y={540} size={40} width={420}><Grad g={G.green}>Less power.</Grad></Line>
        <Line t={t} t0={b(0.82)} y={540} size={84}>One machine.</Line>
      </>;
    case "omt":
      return <Line t={t} t0={b(0.15)} y={320} size={44} weight={500}>One more thing…</Line>;
    case "promise":
      return <>
        <Line t={t} t0={b(0)} y={170} size={56}>No gas inside. <Grad g={G.cool}>Only water.</Grad></Line>
        <Line t={t} t0={b(0.26)} y={290} size={56}>Safe mode, <Grad g={G.hot}>not breakdown.</Grad></Line>
        <Line t={t} t0={b(0.64)} y={410} size={56}><Grad g={G.hot}>3-year</Grad> comprehensive warranty.*</Line>
        <Small t={t} t0={b(0.8)} y={660} size={15}>*Terms and conditions apply.</Small>
      </>;
    case "close": {
      const k = appear(t, b(0.0) + 0.6, 1.4);
      return <>
        <Img src={staticFile("AVITOR-lockup-white.svg")} style={{position: "absolute", left: 640 - 150, top: 70, width: 300, opacity: k, filter: `blur(${(1 - k) * 10}px)`}} />
        <Line t={t} t0={b(0.05)} y={578} size={46}>Weather changes. AVITOR doesn't.</Line>
        <Small t={t} t0={end - 3.2} y={648} size={16}>Jivo Smart Climtech Solutions Pvt. Ltd.</Small>
        <Small t={t} t0={end - 3.0} y={686} size={12}>Music: “Inspiring Ambient Motivation” by Soundrider, CC BY 3.0</Small>
      </>;
    }
  }
  return null;
}

export const Keynote: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const s = TL.scenes.find((x) => t >= x.start && t < x.end) ?? TL.scenes[TL.scenes.length - 1];
  const vos = TL.scenes.flatMap((x) => x.vo);
  const speaking = (tt: number) => vos.some((v) => tt > v.start - 0.25 && tt < v.start + v.dur + 0.35);
  const music = (f: number) => {
    const tt = f / fps;
    const fadeIn = clamp(tt / 2.5), fadeOut = 1 - clamp((tt - (TL.total - 3.5)) / 3.5);
    return (speaking(tt) ? 0.12 : 0.32) * fadeIn * fadeOut;
  };
  const fadeAll = 1 - clamp((t - (TL.total - 1.2)) / 1.2);
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <AbsoluteFill style={{opacity: fadeAll}}>
        <Stage t={t} />
        <AbsoluteFill><Overlay s={s} lt={t - s.start} /></AbsoluteFill>
        <AbsoluteFill style={{background: "radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)"}} />
      </AbsoluteFill>
      {vos.map((v) => (
        <Sequence key={v.key} from={Math.round(v.start * fps)} durationInFrames={Math.ceil((v.dur + 0.4) * fps)}>
          <Audio src={staticFile(`vo/${v.key}.wav`)} />
        </Sequence>
      ))}
      <Audio src={staticFile("music.mp3")} volume={music} />
    </AbsoluteFill>
  );
};
