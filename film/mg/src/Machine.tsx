import React from "react";
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame} from "remotion";
import data from "./machine_anchors.json";

/* The machine film's 2D layer (transparent, laid over the Blender render): only part-name tags pinned to the real
   parts, plus the wordmark at the start and the end. All explanation lives outside the video (film/machine/INFO.md and
   machine_info.srt), so nothing on screen is too small to read on a phone or big enough to hide the machine.
   Anchor positions come from the Blender camera, per frame (build_scene.py -> anchors.json), in 1920x1080 space. */
const fontHandle = delayRender("machine-fonts");
new FontFace("SF Pro Display", `url(${staticFile("fonts/SFPRODISPLAYBOLD.OTF")})`, {weight: "700"}).load()
  .then((f) => { (document as any).fonts.add(f); continueRender(fontHandle); });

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

export const Machine: React.FC = () => {
  const f = useCurrentFrame() + 1;                 // Blender frames start at 1
  const S = D.sections;
  const intro = win(f, 14, 112, 18, 14), outro = ease((f - 818) / 22);
  return (
    <AbsoluteFill style={{backgroundColor: "transparent"}}>
      {intro > 0.001 && <Img src={staticFile("AVITOR-wordmark-R-white.svg")} style={{position: "absolute", left: 64, top: 56, width: 300, opacity: intro}} />}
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
      {outro > 0.001 && <Img src={staticFile("AVITOR-wordmark-R-white.svg")} style={{position: "absolute", left: 960 - 190, top: 70, width: 380, opacity: outro}} />}
    </AbsoluteFill>
  );
};
