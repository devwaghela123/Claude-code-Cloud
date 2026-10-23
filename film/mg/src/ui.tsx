import React from "react";
import {Easing} from "remotion";
import timeline from "./timeline.json";

export type Word = {w: string; s: number; e: number};
export type Scene = {name: string; start: number; end: number; vo: {key: string; start: number; dur: number; words?: Word[]}[]};
export const TL = timeline as {total: number; scenes: Scene[]; clock?: number[][]};
/** world time for particles, flows and fans: a re-cut keeps the clock of the frames it re-uses (see tools_timeline.py) */
export function clockAt(t: number): number {
  let off = 0;
  for (const [t0, o] of TL.clock ?? []) if (t >= t0 - 1e-4) off = o;
  return t - off;
}
export const EASE = Easing.bezier(0.16, 1, 0.3, 1);
export const SOFT = Easing.inOut(Easing.cubic);
export const clamp = (x: number) => Math.min(1, Math.max(0, x));
export const appear = (t: number, t0: number, d = 0.9) => EASE(clamp((t - t0) / d));
export const leave = (t: number, t1: number, d = 0.6) => 1 - SOFT(clamp((t - (t1 - d)) / d));
/** local time at which a fraction of the scene's (first) voice line is reached */
export const beat = (s: Scene, frac: number, i = 0) => s.vo[i].start - s.start + s.vo[i].dur * frac;
const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9%']/g, "").replace(/'/g, "");
/** scene-local time at which a spoken word starts (nth match, any of the spellings); falls back to a fraction of the line.
    The fallback also guards against a mis-heard word: a match far from where the script puts it is ignored. */
export function wt(s: Scene, word: string | string[], frac: number, n = 0): number {
  const want = (Array.isArray(word) ? word : [word]).map(norm);
  const fb = beat(s, frac);
  for (const v of s.vo) {
    let c = 0;
    for (const w of v.words ?? []) {
      const x = norm(w.w);
      if (want.some((q) => x === q || (q.length >= 4 && x.startsWith(q)) || (x.length >= 4 && q.startsWith(x)))) {
        const tt = v.start - s.start + w.s;
        if (Math.abs(tt - fb) < Math.max(1.6, v.dur * 0.3)) { if (c === n) return tt; c++; }
      }
    }
  }
  return fb;
}

export const G = {
  cool: "linear-gradient(90deg,#E4F7FF 0%,#6FA8FF 100%)",
  hot: "linear-gradient(90deg,#FFD27A 0%,#FF7A3D 100%)",
  green: "linear-gradient(90deg,#8AF07A 0%,#2DD4BF 100%)",
  grey: "linear-gradient(90deg,#8E939C,#8E939C)",
  both: "linear-gradient(90deg,#BFE3FF 0%,#7FB0FF 38%,#FFB27A 62%,#FF8A4C 100%)",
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
        opacity: k, filter: `blur(${(1 - a) * 14}px) drop-shadow(0 2px 14px rgba(0,0,0,0.55))`, transform: `translateY(${(1 - a) * 26 - (1 - o) * 14}px) scale(${0.985 + 0.015 * a})`,
        transformOrigin: "50% 50%"}}>
        {children}
      </div>
    );
  };
