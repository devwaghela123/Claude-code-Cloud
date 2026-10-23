import React from "react";
import {AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {TL, wt, clamp, appear} from "./ui";

/* The countdown: a quiet ring in the top-right corner that counts the seconds left until the end card.
   Rendered on its own (transparent, 140 x 140) and laid over the film, so the 3D frames never need re-rendering for it. */
const fontHandle = delayRender("timer-font");
new FontFace("SF Pro Display", `url(${staticFile("fonts/SFPRODISPLAYMEDIUM.OTF")})`, {weight: "500"}).load()
  .then((f) => { (document as any).fonts.add(f); continueRender(fontHandle); });

const close = TL.scenes.find((s) => s.name === "close")!;
export const END_CARD = close.start + wt(close, ["doesn't", "doesnt"], 0.75) + 1.8;
export const TIMER = {size: 140, x: 1280 - 140 - 6, y: 6};

export const Timer: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const left = Math.max(0, END_CARD - t);
  const n = Math.ceil(left - 1e-6);
  const o = appear(t, 0.8, 1.0) * (1 - clamp((t - END_CARD + 0.1) / 0.6));
  const R = 27, C = 2 * Math.PI * R, prog = left / END_CARD;
  const tick = 1 - clamp((Math.ceil(left) - left) / 0.25);   // the number settles in at each new second
  return (
    <AbsoluteFill style={{backgroundColor: "transparent"}}>
      <svg width={140} height={140} viewBox="0 0 140 140" style={{opacity: o}}>
        <circle cx={70} cy={70} r={R + 6} fill="rgba(8,14,28,0.34)" />
        <circle cx={70} cy={70} r={R} fill="none" stroke="rgba(255,255,255,0.14)" strokeWidth={2.6} />
        <circle cx={70} cy={70} r={R} fill="none" stroke="rgba(236,240,246,0.62)" strokeWidth={2.6} strokeLinecap="round"
          strokeDasharray={`${C * prog} ${C}`} transform="rotate(-90 70 70)" />
        <text x={70} y={70} textAnchor="middle" dominantBaseline="central" fontFamily="SF Pro Display" fontWeight={500}
          fontSize={n >= 100 ? 19 : 22} fill="rgba(245,245,247,0.82)" style={{fontVariantNumeric: "tabular-nums"}}
          opacity={0.55 + 0.45 * (1 - tick)}>{n}</text>
      </svg>
    </AbsoluteFill>
  );
};
