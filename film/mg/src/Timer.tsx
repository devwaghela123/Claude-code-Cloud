import React from "react";
import {AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {TL, clamp, appear, EASE} from "./ui";

/* Topic countdowns: a quiet ring in the top-right corner. Each topic gets its own short count (its length in seconds),
   runs down to 0, then the ring refills for the next topic — a small hook every 10–30 s instead of one long clock.
   Rendered on its own (transparent, 140 x 140) and laid over the film, so the 3D frames never need re-rendering for it. */
const fontHandle = delayRender("timer-font");
Promise.all(["MEDIUM", "BOLD"].map((w, i) => new FontFace("SF Pro Display", `url(${staticFile(`fonts/SFPRODISPLAY${w}.OTF`)})`, {weight: i ? "700" : "500"}).load()
  .then((f) => (document as any).fonts.add(f)))).then(() => continueRender(fontHandle));

const CHAPTERS: [string, string[]][] = [
  ["THE PROBLEM", ["intro", "waste", "twice"]],
  ["THE REVEAL", ["three", "again", "one"]],
  ["BOTH AT ONCE", ["both"]],
  ["THE NUMBERS", ["liters", "power", "temps"]],
  ["HEATING TOO", ["heater", "compare"]],
  ["AT HOME", ["property"]],
  ["FITS EVERYWHERE", ["who", "fits"]],
  ["ONE MACHINE", ["recap"]],
  ["ONE MORE THING", ["omt", "promise"]],
];                                     // the close and end card run without a timer
const sc = Object.fromEntries(TL.scenes.map((s) => [s.name, s]));
const SPANS = CHAPTERS.map(([label, names]) => ({label, a: sc[names[0]].start, b: sc[names[names.length - 1]].end}));
export const TIMER = {size: 140, x: 1280 - 140 - 6, y: 6};

export const Timer: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const i = SPANS.findIndex((c) => t >= c.a && t < c.b);
  if (i < 0 && t < SPANS[0].a) return null;
  const c = SPANS[Math.max(0, i)];
  const end = SPANS[SPANS.length - 1].b;
  const o = appear(t, 0.8, 1.0) * (1 - clamp((t - end + 0.05) / 0.5));
  if (i < 0 || o <= 0.001) return null;
  const left = Math.max(0, c.b - t), dur = c.b - c.a, lt = t - c.a;
  const n = Math.ceil(left - 1e-6);
  const refill = i === 0 ? 1 : EASE(clamp(lt / 0.55));               // the ring sweeps back to full as a new topic starts
  const prog = (left / dur) * refill;
  const R = 27, C = 2 * Math.PI * R;
  const tick = clamp((Math.ceil(left) - left) / 0.25);                // each new second settles in
  const last3 = n <= 3 ? 1 : 0;                                       // the final seconds warm up a little: the hook
  const ring = last3 ? "rgba(255,196,140,0.78)" : "rgba(236,240,246,0.62)";
  const pop = i === 0 ? 1 : appear(lt, 0.0, 0.45);
  return (
    <AbsoluteFill style={{backgroundColor: "transparent"}}>
      <svg width={140} height={140} viewBox="0 0 140 140" style={{opacity: o}}>
        <circle cx={70} cy={62} r={R + 6} fill="rgba(8,14,28,0.34)" />
        <circle cx={70} cy={62} r={R} fill="none" stroke="rgba(255,255,255,0.14)" strokeWidth={2.6} />
        <circle cx={70} cy={62} r={R} fill="none" stroke={ring} strokeWidth={2.6} strokeLinecap="round"
          strokeDasharray={`${C * prog} ${C}`} transform="rotate(-90 70 62)" />
        <text x={70} y={62} textAnchor="middle" dominantBaseline="central" fontFamily="SF Pro Display" fontWeight={500}
          fontSize={22} fill="rgba(245,245,247,0.86)" style={{fontVariantNumeric: "tabular-nums"}}
          opacity={(0.55 + 0.45 * tick) * pop}>{n}</text>
        <text x={70} y={112} textAnchor="middle" fontFamily="SF Pro Display" fontWeight={700} fontSize={9.5} letterSpacing={1.6}
          fill="rgba(225,230,238,0.62)" opacity={pop}>{c.label}</text>
      </svg>
    </AbsoluteFill>
  );
};
