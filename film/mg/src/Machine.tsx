import React from "react";
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame} from "remotion";
import data from "./machine_anchors.json";

/* The machine film's 2D layer (transparent, laid over the Blender render): call-outs pinned to the real parts
   (technical line + a plain-words line), a cycle tracker, live temperature readouts, intro and end titles.
   Anchor positions come from the Blender camera, per frame (build_scene.py -> anchors.json). */
const fontHandle = delayRender("machine-fonts");
Promise.all([["BOLD", 700], ["MEDIUM", 500], ["REGULAR", 400]].map(([w, n]) =>
  new FontFace("SF Pro Display", `url(${staticFile(`fonts/SFPRODISPLAY${w}.OTF`)})`, {weight: String(n)}).load().then((f) => (document as any).fonts.add(f))))
  .then(() => continueRender(fontHandle));

type A = {fps: number; frames: number; sections: Record<string, [number, number]>; anchors: Record<string, Record<string, [number, number, number]>>};
const D = data as unknown as A;
const clamp = (x: number) => Math.min(1, Math.max(0, x));
const ease = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const win = (f: number, a: number, b: number, fi = 12, fo = 10) => Math.min(ease((f - a) / fi), ease((b - f) / fo));
const at = (f: number, k: string) => D.anchors[String(Math.max(1, Math.min(D.frames, Math.round(f))))][k];

const HOT = "#FF8A3D", COLD = "#5FC3FF", INK = "#F2F5F8", SUB = "rgba(226,232,240,0.78)";
const F = "SF Pro Display";

/* a call-out: pulsing dot on the part, elbow leader, card */
const Callout: React.FC<{f: number; k: string; a: number; b: number; n: string; title: string; tech: string; plain: string;
  accent: string; side?: "left" | "right"; dy?: number}> = ({f, k, a, b, n, title, tech, plain, accent, side, dy = -150}) => {
  const o = win(f, a, b, 14, 12);
  if (o <= 0.001) return null;
  const [x, y] = at(f, k);
  const s = side ?? (x > 960 ? "left" : "right");
  const cardW = 470;
  const ex = s === "right" ? x + 90 : x - 90, ey = y + dy;
  const cx = s === "right" ? ex + 24 : ex - 24 - cardW;
  const draw = ease((f - a) / 16);
  const pulse = 0.5 + 0.5 * Math.sin(f / 5);
  return (
    <div style={{position: "absolute", inset: 0, opacity: o}}>
      <svg width={1920} height={1080} style={{position: "absolute", inset: 0}}>
        <circle cx={x} cy={y} r={7 + 6 * pulse} fill="none" stroke={accent} strokeOpacity={0.5 * (1 - pulse)} strokeWidth={2} />
        <circle cx={x} cy={y} r={5} fill={accent} />
        <polyline points={`${x},${y} ${x + (ex - x) * draw},${y + (ey - y) * draw} ${draw >= 1 ? ex + (s === "right" ? 24 : -24) : ex},${ey}`}
          fill="none" stroke={accent} strokeWidth={1.6} strokeOpacity={0.9} />
      </svg>
      <div style={{position: "absolute", left: cx, top: ey - 40, width: cardW, padding: "14px 18px 15px 18px", borderRadius: 14,
        background: "linear-gradient(180deg, rgba(10,16,28,0.78), rgba(10,16,28,0.62))", border: `1px solid ${accent}55`,
        boxShadow: "0 10px 40px rgba(0,0,0,0.35)", transform: `translateY(${(1 - ease((f - a - 4) / 14)) * 12}px)`, fontFamily: F}}>
        <div style={{display: "flex", alignItems: "center", gap: 10}}>
          <span style={{fontSize: 13, fontWeight: 700, color: "#0A1020", background: accent, borderRadius: 999, padding: "3px 9px", letterSpacing: "0.04em"}}>{n}</span>
          <span style={{fontSize: 19, fontWeight: 700, color: INK, letterSpacing: "0.08em"}}>{title}</span>
        </div>
        <div style={{fontSize: 16.5, fontWeight: 500, color: SUB, marginTop: 9, lineHeight: 1.35}}>{tech}</div>
        <div style={{fontSize: 18, fontWeight: 600, color: accent, marginTop: 8, lineHeight: 1.3}}>{plain}</div>
      </div>
    </div>
  );
};

const Tag: React.FC<{f: number; k: string; a: number; b: number; text: string; accent: string; dx?: number; dy?: number}> = ({f, k, a, b, text, accent, dx = 0, dy = -24}) => {
  const [x, y] = at(f, k);
  const inside = Math.min(clamp((x - 150) / 80), clamp((1770 - x) / 80), clamp((y - 90) / 60), clamp((1000 - y) / 60));
  const o = win(f, a, b) * inside;                  // a tag whose part is off-screen never peeks in at the edge
  if (o <= 0.001) return null;
  return <div style={{position: "absolute", left: x + dx - 200, top: y + dy, width: 400, textAlign: "center", opacity: o}}>
    <span style={{fontFamily: F, fontSize: 16, fontWeight: 700, letterSpacing: "0.1em", color: INK, background: "rgba(10,16,28,0.7)",
      border: `1px solid ${accent}66`, borderRadius: 999, padding: "6px 14px"}}><span style={{color: accent}}>●</span>&nbsp; {text}</span>
  </div>;
};

const STEPS: [string, string, string][] = [["COMPRESS", "compressor", HOT], ["CONDENSE", "condenser", HOT], ["EXPAND", "eev", COLD], ["EVAPORATE", "evaporator", COLD]];
const Cycle: React.FC<{f: number}> = ({f}) => {
  const o = win(f, 130, 790, 20, 20);
  if (o <= 0.001) return null;
  const sec = Object.entries(D.sections).find(([, [a, b]]) => f >= a && f < b)?.[0];
  return <div style={{position: "absolute", left: 56, bottom: 48, opacity: o, fontFamily: F}}>
    <div style={{fontSize: 13, fontWeight: 700, letterSpacing: "0.16em", color: "rgba(226,232,240,0.6)", marginBottom: 10}}>REFRIGERANT CYCLE</div>
    <div style={{display: "flex", alignItems: "center", gap: 10}}>
      {STEPS.map(([name, key, col], i) => {
        const on = sec === key || (sec === "balance" && i === 1);
        return <React.Fragment key={name}>
          <span style={{fontSize: 15, fontWeight: 700, letterSpacing: "0.08em", padding: "7px 12px", borderRadius: 999,
            color: on ? "#0A1020" : "rgba(226,232,240,0.75)", background: on ? col : "rgba(10,16,28,0.6)", border: `1px solid ${col}66`}}>{name}</span>
          {i < 3 && <span style={{color: "rgba(226,232,240,0.5)", fontSize: 16}}>→</span>}
        </React.Fragment>;
      })}
      <span style={{color: "rgba(226,232,240,0.5)", fontSize: 16}}>↺</span>
    </div>
  </div>;
};

const Readout: React.FC<{f: number}> = ({f}) => {
  const o = win(f, 140, 790, 20, 20);
  if (o <= 0.001) return null;
  const t2 = 48 + 7 * ease((f - 300) / 260), t1 = 12 - 5 * ease((f - 560) / 200);
  const mode = f >= 690 && f < 785 ? "COOLING CONTINUATION · AIR COIL CONDENSING" : "SIMULTANEOUS HEATING + COOLING";
  const row = (label: string, v: string, col: string) => <div style={{display: "flex", justifyContent: "space-between", gap: 28, marginTop: 6}}>
    <span style={{fontSize: 15, fontWeight: 600, letterSpacing: "0.08em", color: "rgba(226,232,240,0.7)"}}>{label}</span>
    <span style={{fontSize: 22, fontWeight: 700, color: col, fontVariantNumeric: "tabular-nums"}}>{v}</span></div>;
  return <div style={{position: "absolute", right: 56, bottom: 44, width: 430, opacity: o, fontFamily: F, padding: "14px 18px", borderRadius: 14,
    background: "rgba(10,16,28,0.62)", border: "1px solid rgba(255,255,255,0.12)"}}>
    <div style={{fontSize: 12.5, fontWeight: 700, letterSpacing: "0.14em", color: f >= 690 && f < 785 ? HOT : "rgba(226,232,240,0.6)"}}>{mode}</div>
    {row("T2 · HOT WATER", `${t2.toFixed(1)} °C`, HOT)}
    {row("T1 · CHILLED WATER", `${t1.toFixed(1)} °C`, COLD)}
  </div>;
};

export const Machine: React.FC = () => {
  const f = useCurrentFrame() + 1;                 // Blender frames start at 1
  const S = D.sections;
  const intro = win(f, 14, 112, 18, 14), outro = ease((f - 818) / 22);
  return (
    <AbsoluteFill style={{backgroundColor: "transparent"}}>
      {intro > 0.001 && <div style={{position: "absolute", left: 64, top: 56, opacity: intro, fontFamily: F, transform: `translateY(${(1 - intro) * 10}px)`}}>
        <Img src={staticFile("AVITOR-wordmark-R-white.svg")} style={{width: 300}} />
        <div style={{fontSize: 17, fontWeight: 600, letterSpacing: "0.22em", color: "rgba(226,232,240,0.8)", marginTop: 12}}>SMART HYDRONIC SYSTEM · TEST CELL 01</div>
        <div style={{fontSize: 22, fontWeight: 500, color: INK, marginTop: 14}}>One machine. Chilled water and hot water, at the same time.</div>
      </div>}
      <Callout f={f} k="compressor" a={S.compressor[0] + 20} b={S.compressor[1] - 4} n="01" title="COMPRESSOR" accent={HOT}
        tech="Raises refrigerant vapour to high pressure and high temperature."
        plain="In plain words: it squeezes the gas until it's hot." />
      <Tag f={f} k="fourway" a={S.compressor[0] + 60} b={S.compressor[1] - 4} text="4-WAY REVERSING VALVE" accent={HOT} dy={-46} />
      <Callout f={f} k="condenser" a={S.condenser[0] + 26} b={S.condenser[1] - 4} n="02" title="SHELL & TUBE CONDENSER" accent={HOT} dy={-230}
        tech="Hot gas condenses to liquid and hands its heat to the water."
        plain="In plain words: the heat becomes your hot water, up to 55 °C." />
      <Tag f={f} k="hot_tank" a={S.condenser[0] + 60} b={S.eev[1]} text="HOT WATER TANK · 55 °C" accent={HOT} />
      <Callout f={f} k="eev" a={S.eev[0] + 22} b={S.eev[1] - 4} n="03" title="ELECTRONIC EXPANSION VALVE" accent={COLD} dy={-200}
        tech="The liquid receiver buffers the charge; the EEV drops the pressure."
        plain="In plain words: squeezed through a tiny gap, the liquid turns ice-cold." />
      <Tag f={f} k="receiver" a={S.eev[0] + 50} b={S.eev[1] - 4} text="LIQUID RECEIVER" accent={COLD} dy={20} />
      <Callout f={f} k="evaporator" a={S.evaporator[0] + 22} b={S.evaporator[1] - 4} n="04" title="SHELL & TUBE EVAPORATOR" accent={COLD} dy={-240}
        tech="Refrigerant evaporates, absorbing heat from the water; vapour returns to the compressor."
        plain="In plain words: it pulls heat out of the water. Chilled water at 7 °C." />
      <Tag f={f} k="indoor" a={S.evaporator[0] + 50} b={S.balance[0] + 40} text="CHILLED WATER → INDOOR UNITS · 7 °C" accent={COLD} />
      <Callout f={f} k="fan" a={S.balance[0] + 26} b={S.balance[1] - 4} n="05" title="FINNED AIR COIL + AXIAL FAN" accent={HOT} side="right" dy={-180}
        tech="Hot tank satisfied: the PLC switches SV1/SV2 and the air coil becomes the condenser."
        plain="In plain words: spare heat goes to the air. Need more hot water? It pulls heat from the air instead." />
      <Tag f={f} k="plc" a={S.balance[0] + 50} b={S.balance[1] - 4} text="PLC · AUTO MODE SWITCHING" accent={"#3DE0A8"} dy={24} />
      <Cycle f={f} />
      <Readout f={f} />
      {outro > 0.001 && <div style={{position: "absolute", left: 0, right: 0, top: 70, textAlign: "center", opacity: outro, fontFamily: F}}>
        <div style={{fontSize: 46, fontWeight: 700, color: INK, letterSpacing: "-0.01em"}}>
          <span style={{color: COLD}}>Chilled water.</span> <span style={{color: HOT}}>Hot water.</span> One machine.</div>
        <div style={{fontSize: 18, fontWeight: 600, letterSpacing: "0.24em", color: "rgba(226,232,240,0.75)", marginTop: 16}}>AVITOR · SMART HYDRONIC SYSTEM · PATENT APPLIED</div>
      </div>}
    </AbsoluteFill>
  );
};
