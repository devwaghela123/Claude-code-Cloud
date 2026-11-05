/* Film 02 recap (10 s): everything AVITOR does, on one screen, around the machine. Same type rules as the film:
   one title, cards that never overlap, solid accent colours, no glow. */
import React from "react";
import {AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {Stage02} from "./Stage02";
import {appear, clamp} from "../ui";

const h = delayRender("recap fonts");
Promise.all([["BOLD", 700], ["MEDIUM", 500], ["REGULAR", 400]].map(([w, n]) =>
  new FontFace("SF Pro Display", `url(${staticFile(`fonts/SFPRODISPLAY${w}.OTF`)})`, {weight: String(n)}).load().then((f) => (document as any).fonts.add(f)))).then(() => continueRender(h));

const COOL = "#7DB8FF", HOT = "#FF7A4D", GREEN = "#4FD6A0", WHITE = "#F5F5F7";
export const RECAP_CARDS: [string, string, string][] = [
  ["16°C", "Cool air in every room", COOL],
  ["570 L/hr", "Hot water from one 5 TR AVITOR", HOT],
  ["≈ 50", "Hot hair washes an hour, free", HOT],
  ["40%", "Up to 40% less power", GREEN],
  ["50 km", "On a treadmill, per hour saved", GREEN],
  ["Only water", "No gas anywhere inside your spa", "#8FE3FF"],
  ["1 tap", "Safe mode, auto alerts, one team", WHITE],
  ["3 years", "Comprehensive warranty, outdoor unit", WHITE],
];
export const RECAP_T0 = (i: number) => 0.9 + i * 0.85;

export const Recap02: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const fade = clamp(t / 0.5) * (1 - clamp((t - 9.5) / 0.5));
  const tk = appear(t, 0.2, 0.6);
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <AbsoluteFill style={{opacity: fade}}>
        <Stage02 t={t} recap />
        <div style={{position: "absolute", left: 0, top: 0, width: 1280, height: 150, background: "linear-gradient(180deg, rgba(6,9,16,0.6), rgba(6,9,16,0))"}} />
        <div style={{position: "absolute", top: 50, width: 1280, textAlign: "center", fontFamily: "SF Pro Display", fontWeight: 600, fontSize: 40, color: WHITE,
          letterSpacing: "-0.015em", opacity: tk, transform: `translateY(${(1 - tk) * 10}px)`}}>AVITOR, at a glance.</div>
        {RECAP_CARDS.map(([big, label, col], i) => {
          const k = appear(t, RECAP_T0(i), 0.5);
          if (k < 0.002) return null;
          const left = i < 4, row = i % 4;
          return <div key={i} style={{position: "absolute", left: left ? 56 : 924, top: 168 + row * 112, width: 300, height: 94, boxSizing: "border-box",
            padding: "14px 20px", borderRadius: 16, background: "rgba(20,23,30,0.74)", fontFamily: "SF Pro Display", opacity: k,
            transform: `translateX(${(1 - k) * (left ? -14 : 14)}px)`}}>
            <div style={{fontWeight: 700, fontSize: 30, lineHeight: 1.05, color: col, letterSpacing: "-0.02em"}}>{big}</div>
            <div style={{fontWeight: 500, fontSize: 15, lineHeight: 1.3, color: "#C3C8D0", marginTop: 6}}>{label}</div>
          </div>;
        })}
        <div style={{position: "absolute", top: 676, width: 1280, textAlign: "center", fontFamily: "SF Pro Display", fontSize: 12, color: "#8E939C",
          opacity: appear(t, RECAP_T0(7), 0.5)}}>Figures for a 5 TR AVITOR. Savings depend on how much cooling and hot water you use together.</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
