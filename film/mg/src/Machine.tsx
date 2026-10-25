import React from "react";
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame} from "remotion";
import data from "./machine_anchors.json";

/* The machine film's 2D layer (transparent, laid over the Blender render): only part-name tags pinned to the real
   parts, a short two-line caption per step at the top, and the wordmark at the start and the end. The longer
   explanation lives outside the video (film/machine/INFO.md, machine_info.srt).
   Anchor positions come from the Blender camera, per frame (build_scene.py -> anchors.json), in 1920x1080 space. */
const fontHandle = delayRender("machine-fonts");
Promise.all([["BOLD", 700], ["MEDIUM", 500]].map(([w, n]) =>
  new FontFace("SF Pro Display", `url(${staticFile(`fonts/SFPRODISPLAY${w}.OTF`)})`, {weight: String(n)}).load().then((f) => (document as any).fonts.add(f))))
  .then(() => continueRender(fontHandle));

type A = {fps: number; frames: number; sections: Record<string, [number, number]>; anchors: Record<string, Record<string, [number, number, number]>>};
const D = data as unknown as A;
const clamp = (x: number) => Math.min(1, Math.max(0, x));
const ease = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const win = (f: number, a: number, b: number, fi = 12, fo = 10) => Math.min(ease((f - a) / fi), ease((b - f) / fo));
const at = (f: number, k: string) => D.anchors[String(Math.max(1, Math.min(D.frames, Math.round(f))))][k];
const HOT = "#FF8A3D", COLD = "#5FC3FF", GREEN = "#3DE0A8";

/* a tag: dot on the part, a short leader, the part's name. 38 px bold in 1080p space (= 25 px in the 720p film):
   readable on a phone held sideways, small enough never to cover the machine. */
const Tag: React.FC<{f: number; k: string; a: number; b: number; text: string; accent: string; dx?: number; dy?: number}> =
  ({f, k, a, b, text, accent, dx = 70, dy = -70}) => {
    const [x, y] = at(f, k);
    const inside = Math.min(clamp((x - 150) / 80), clamp((1770 - x) / 80), clamp((y - 90) / 60), clamp((1000 - y) / 60));
    const o = win(f, a, b) * inside;
    if (o <= 0.001) return null;
    const left = x + dx < 1920 * 0.72 ? dx >= 0 : false;          // keep the pill on screen: flip to the left near the right edge
    const lx = left ? x + Math.abs(dx) : x - Math.abs(dx), ly = y + dy;
    const draw = ease((f - a) / 12);
    const w = text.length * 21 + 44;                                 // pill width (38 px SF Pro Bold), kept fully on screen
    return <div style={{position: "absolute", inset: 0, opacity: o}}>
      <svg width={1920} height={1080} style={{position: "absolute", inset: 0}}>
        <circle cx={x} cy={y} r={7} fill={accent} />
        <circle cx={x} cy={y} r={13} fill="none" stroke={accent} strokeOpacity={0.45} strokeWidth={2} />
        <line x1={x} y1={y} x2={x + (lx - x) * draw} y2={y + (ly - y) * draw} stroke={accent} strokeWidth={2.2} />
      </svg>
      <div style={{position: "absolute", top: ly - 27, left: Math.min(1890 - w, Math.max(30, left ? lx : lx - w)), whiteSpace: "nowrap",
        fontFamily: "SF Pro Display", fontWeight: 700, fontSize: 38, letterSpacing: "0.02em", color: "#F4F7FA",
        background: "rgba(8,12,22,0.72)", border: `2px solid ${accent}`, borderRadius: 999, padding: "4px 20px 6px 20px",
        transform: `scale(${0.92 + 0.08 * draw})`, transformOrigin: left ? "0% 50%" : "100% 50%"}}>{text}</div>
    </div>;
  };

/* one short caption per step, top centre: a headline and one plain line. 46/34 px in 1080p space (= 31/23 px in the
   720p film), over a soft dark fade so it reads on any shot without boxing the picture in. */
const STEPS: [string, number, number, string, string, string][] = [
  ["intro", 18, 116, "AVITOR on the test bench", "One machine that chills water and heats water at the same time.", "#F4F7FA"],
  ["compressor", 0, 0, "1 · Compress", "The compressor squeezes the refrigerant gas until it's hot.", HOT],
  ["condenser", 0, 0, "2 · Condense", "That heat goes into the water: hot water up to 55 °C.", HOT],
  ["eev", 0, 0, "3 · Expand", "Through the expansion valve, the liquid turns ice-cold.", COLD],
  ["evaporator", 0, 0, "4 · Evaporate", "It pulls heat out of the water: chilled water at 7 °C. Then back to step 1.", COLD],
  ["balance", 0, 0, "Hot tank full?", "The finned air coil and fan send the spare heat outside.", HOT],
  ["outro", 0, 0, "Chilled water and hot water. One machine.", "", "#F4F7FA"],
];
const Caption: React.FC<{f: number}> = ({f}) => {
  const S = D.sections;
  return <>{STEPS.map(([key, a0, b0, head, line, col]) => {
    const a = a0 || S[key][0] + 8, b = b0 || (key === "outro" ? 905 : S[key][1] - 2);
    const o = win(f, a, b, 12, 10);
    if (o <= 0.001) return null;
    return <div key={key} style={{position: "absolute", left: 0, right: 0, top: 0, height: 250, opacity: o,
      background: "linear-gradient(180deg, rgba(5,8,15,0.62) 0%, rgba(5,8,15,0.35) 55%, rgba(5,8,15,0) 100%)"}}>
      <div style={{position: "absolute", left: 0, right: 0, top: 46, textAlign: "center", fontFamily: "SF Pro Display",
        transform: `translateY(${(1 - ease((f - a) / 12)) * 10}px)`}}>
        <div style={{fontSize: 46, fontWeight: 700, color: col, letterSpacing: "0.005em", textShadow: "0 2px 12px rgba(0,0,0,0.5)"}}>{head}</div>
        {line && <div style={{fontSize: 34, fontWeight: 500, color: "#EEF2F6", letterSpacing: "0.012em", marginTop: 8, textShadow: "0 2px 12px rgba(0,0,0,0.5)"}}>{line}</div>}
      </div>
    </div>;
  })}</>;
};

export const Machine: React.FC = () => {
  const f = useCurrentFrame() + 1;                 // Blender frames start at 1
  const S = D.sections;
  const intro = win(f, 14, 112, 18, 14), outro = ease((f - 818) / 22);
  return (
    <AbsoluteFill style={{backgroundColor: "transparent"}}>
      <Caption f={f} />
      {intro > 0.001 && <Img src={staticFile("AVITOR-wordmark-R-white.svg")} style={{position: "absolute", left: 64, bottom: 56, width: 240, opacity: intro}} />}
      <Tag f={f} k="compressor" a={S.compressor[0] + 20} b={S.compressor[1] - 4} text="Compressor" accent={HOT} />
      <Tag f={f} k="fourway" a={S.compressor[0] + 55} b={S.compressor[1] - 4} text="4-way valve" accent={HOT} dx={-70} dy={-60} />
      <Tag f={f} k="condenser" a={S.condenser[0] + 24} b={S.condenser[1] - 4} text="Condenser" accent={HOT} dy={-110} />
      <Tag f={f} k="hot_tank" a={S.condenser[0] + 60} b={S.eev[1]} text="Hot water tank" accent={HOT} dx={70} dy={-60} />
      <Tag f={f} k="receiver" a={S.eev[0] + 20} b={S.eev[1] - 4} text="Liquid receiver" accent={COLD} dx={70} dy={60} />
      <Tag f={f} k="eev" a={S.eev[0] + 40} b={S.eev[1] - 4} text="Expansion valve" accent={COLD} dx={-70} dy={-90} />
      <Tag f={f} k="evaporator" a={S.evaporator[0] + 22} b={S.evaporator[1] - 4} text="Evaporator" accent={COLD} dy={-120} />
      <Tag f={f} k="indoor" a={S.evaporator[0] + 50} b={S.balance[0] + 40} text="Chilled water out" accent={COLD} dx={70} dy={-50} />
      <Tag f={f} k="fan" a={S.balance[0] + 24} b={S.balance[1] - 4} text="Axial fan" accent={HOT} dy={-80} />
      <Tag f={f} k="coil" a={S.balance[0] + 40} b={S.balance[1] - 4} text="Finned air coil" accent={HOT} dx={-70} dy={-70} />
      <Tag f={f} k="plc" a={S.balance[0] + 55} b={S.balance[1] - 4} text="PLC" accent={GREEN} dx={70} dy={50} />
      {outro > 0.001 && <Img src={staticFile("AVITOR-wordmark-R-white.svg")} style={{position: "absolute", left: 960 - 170, bottom: 70, width: 340, opacity: outro}} />}
    </AbsoluteFill>
  );
};
