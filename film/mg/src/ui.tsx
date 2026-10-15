import React from "react";
import {Easing} from "remotion";
import timeline from "./timeline.json";

export type Scene = {name: string; start: number; end: number; vo: {key: string; start: number; dur: number}[]};
export const TL = timeline as {total: number; scenes: Scene[]};
export const EASE = Easing.bezier(0.16, 1, 0.3, 1);
export const SOFT = Easing.inOut(Easing.cubic);
export const clamp = (x: number) => Math.min(1, Math.max(0, x));
export const appear = (t: number, t0: number, d = 0.9) => EASE(clamp((t - t0) / d));
export const leave = (t: number, t1: number, d = 0.6) => 1 - SOFT(clamp((t - (t1 - d)) / d));
/** local time at which a fraction of the scene's (first) voice line is reached */
export const beat = (s: Scene, frac: number, i = 0) => s.vo[i].start - s.start + s.vo[i].dur * frac;

export const G = {
  cool: "linear-gradient(90deg,#E4F7FF 0%,#6FA8FF 100%)",
  hot: "linear-gradient(90deg,#FFD27A 0%,#FF7A3D 100%)",
  green: "linear-gradient(90deg,#8AF07A 0%,#2DD4BF 100%)",
  grey: "linear-gradient(90deg,#8E939C,#8E939C)",
};

export const Grad: React.FC<{g?: string; children: React.ReactNode}> = ({g, children}) =>
  g ? <span style={{backgroundImage: g, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent"}}>{children}</span> : <>{children}</>;

/** Apple-style line: rises out of a soft blur, settles, leaves upward. */
export const Line: React.FC<{t: number; t0: number; t1?: number; x?: number; y: number; size: number; weight?: number;
  color?: string; align?: "center" | "left"; width?: number; children: React.ReactNode; track?: number}> =
  ({t, t0, t1 = 1e9, x = 640, y, size, weight = 700, color = "#F5F5F7", align = "center", width = 1100, children, track = -0.02}) => {
    const a = appear(t, t0);
    const o = leave(t, t1);
    const k = Math.min(a, o);
    if (k <= 0.001) return null;
    return (
      <div style={{position: "absolute", left: align === "center" ? x - width / 2 : x, top: y, width, textAlign: align,
        fontFamily: "SF Pro Display", fontWeight: weight, fontSize: size, lineHeight: 1.08, color, letterSpacing: `${track}em`,
        opacity: k, filter: `blur(${(1 - a) * 14}px)`, transform: `translateY(${(1 - a) * 26 - (1 - o) * 14}px) scale(${0.985 + 0.015 * a})`,
        transformOrigin: "50% 50%"}}>
        {children}
      </div>
    );
  };
