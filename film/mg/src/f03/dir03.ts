/* Film 03 director (blueprint concept): for every moment, what the world looks like. A scene change crossfades the camera
   and the looks; stage objects (studio machines, props) go out before the next ones come in. Beats land on spoken words. */
import {Scene} from "../ui";
import {clamp, smooth, ease, lerp} from "../world/kit";
import tl from "./timeline03.json";
import {at, lineAt} from "../f02/dir";

export const TL3 = tl as {total: number; scenes: Scene[]};
export {at, lineAt};

export type S3 = {
  cam: number[]; real: number; night: number; sheet: number; dark: number;
  vOn: number; vSolid: number; vLines: number; vGhost: number; land: number; pipes: number; reveal: number;
  cool: number[]; warm: number[]; baths: number; pool: number; loop: number; paused: number;
  yard: number; usualO: number; vrf: number; geys: number; hp: number; copper: number; vent: number; hot: number;
  hero: number[]; heroSolid: number; heroLines: number; tank: number[]; tankSolid: number; tankLines: number; fill: number;
  wallG: number; wallGOut: number; s7Solid: number[]; s7Lines: number;
  cOn: number; cSolid: number; cLines: number; rings: number; poolT: number; pHot: number; pCool: number;
};
const Z5 = [0, 0, 0, 0, 0], ON5 = [1, 1, 1, 1, 1], Z7 = [0, 0, 0, 0, 0, 0, 0];
const BASE: S3 = {
  cam: [3, 1.4, 5, 0, 0.7, 0, 30], real: 0, night: 0, sheet: 1, dark: 0,
  vOn: 0, vSolid: 0, vLines: 0, vGhost: 0, land: 0, pipes: 0, reveal: 1,
  cool: [...Z5], warm: [...Z5], baths: 0, pool: 0, loop: 0, paused: 0,
  yard: 0, usualO: 0, vrf: 0, geys: 0, hp: 0, copper: 0, vent: 0, hot: 0,
  hero: [0, 0, 0, 1, 0.3], heroSolid: 0, heroLines: 0, tank: [-1.3, 0, 0.05, 1], tankSolid: 0, tankLines: 0, fill: 0.85,
  wallG: 0, wallGOut: 0, s7Solid: [...Z7], s7Lines: 0,
  cOn: 0, cSolid: 0, cLines: 0, rings: 0, poolT: 0, pHot: 0, pCool: 0,
};
const IN = (lt: number, a: number, d = 0.9) => ease((lt - a) / d);
const OUT = (lt: number, a: number, d = 0.6) => 1 - smooth((lt - a) / d);
const camLerp = (a: number[], b: number[], k: number) => a.map((v, i) => lerp(v, b[i], k));
export const TOP = [0.0, 46, 0.01, 0.0, 0, -0.5, 34];                 // the villa plan, straight down
export const PERSP = [17, 12.5, 21, 0.2, 2.0, -0.5, 33];             // the villa, three-quarter
export const XRAY = [16, 14, 17, 1.5, 1.6, -1.0, 34];
const villaReal = (st: S3, k = 1) => { st.vOn = 1; st.vSolid = k; st.land = k; st.real = k; st.sheet = 1 - k; st.yard = k; };

function scene(s: Scene, lt: number): S3 {
  const st: S3 = JSON.parse(JSON.stringify(BASE));
  const end = s.end - s.start, p = clamp(lt / end);
  const A = (w: string | string[], frac = 0, li = -1, n = 0) => at(s, w, frac, li, n);
  switch (s.name) {
    case "intro": {
      st.heroLines = IN(lt, 0.3, 1.6) * OUT(lt, lineAt(s, 1) + 1.6, 1.2) * 0.9 + 0.1 * IN(lt, 0.3, 1.6);
      st.heroSolid = IN(lt, lineAt(s, 1) - 0.2, 1.6);
      st.hero = [0, 0, 0, 1, lerp(-0.55, 0.35, smooth(p))];
      st.cam = camLerp([2.8, 1.5, 5.0, 0, 0.66, 0, 30], [1.6, 1.25, 4.6, 0, 0.7, 0, 32], smooth(p));
      if (lt > lineAt(s, 2) - 0.5) st.cam = camLerp(st.cam, [0.0, 1.5, 6.4, 0, 0.85, 0, 32], smooth(clamp((lt - lineAt(s, 2) + 0.5) / 1.6)));
      break;
    }
    case "plan": {
      st.vOn = 1; st.vLines = IN(lt, 0.1, 1.6); st.sheet = 1;
      st.cam = camLerp(TOP, [0.0, 42, 0.01, 0.0, 0, -0.5, 34], smooth(p));
      break;
    }
    case "rise": {
      const k = smooth(clamp((lt - 0.2) / 3.4));
      st.cam = camLerp(TOP, PERSP, k);
      st.vOn = 1; st.vLines = 1 - 0.85 * smooth(clamp((lt - 1.4) / 2.2)); st.vSolid = smooth(clamp((lt - 1.2) / 2.4));
      st.land = st.vSolid; st.real = st.vSolid; st.sheet = 1 - st.vSolid; st.yard = st.vSolid;
      st.cool = ON5.map(() => st.vSolid * 0.6); st.warm = [0.6, 0.6, 0, 0, 0];
      break;
    }
    case "pipes": {
      villaReal(st); st.vGhost = IN(lt, 0.2, 1.2); st.vLines = 0.25 * st.vGhost; st.night = 0.5;
      st.cam = camLerp(PERSP, XRAY, smooth(clamp(lt / 3)));
      const blue = A("blue", 0.05, 1), red = A("red", 0.55, 1);
      st.pipes = 1; st.reveal = IN(lt, blue - 0.4, 3.0);
      st.cool = ON5.map(() => IN(lt, blue + 0.6, 1.2)); st.warm = [IN(lt, A("floors", 0.8, 1), 1), 0, 0, 0, 0];
      st.baths = IN(lt, red + 0.5, 1.0); st.pool = IN(lt, A("pool", 0.95, 1), 1.0); st.loop = st.warm[0];
      break;
    }
    case "liters": {
      st.sheet = 1; st.heroSolid = 1; st.heroLines = 0.12; st.hero = [-0.2, 0, 0, 1, 0.3]; st.tankSolid = 1; st.tankLines = 0.12;
      const n = A(["570", "five", "hundred"], 0.3, 0);
      st.fill = 0.08 + 0.86 * smooth(clamp((lt - n + 0.2) / 2.2));
      st.cam = camLerp([1.7, 1.5, 5.1, 0.35, 0.75, 0, 32], [1.4, 1.45, 4.8, 0.35, 0.72, 0, 32], smooth(p));
      break;
    }
    case "usual": {
      villaReal(st); st.yard = 0; st.usualO = 1; st.vGhost = 0.55 * IN(lt, A("vrf", 0.1, 1) - 0.4, 1.0); st.night = 0.35;
      st.vrf = IN(lt, A("vrf", 0.1, 1) - 0.1, 0.7); st.geys = IN(lt, A(["geyser", "geezer"], 0.4, 1) - 0.1, 0.7); st.hp = IN(lt, A("heater", 0.8, 1) - 0.1, 0.7);
      st.cool = [...ON5]; st.warm = [0, 0, 0, 0, 0];
      st.cam = camLerp([18, 13.5, 19, 0.6, 2.6, -0.8, 34], [15, 14.5, 21, 0.4, 2.6, -0.6, 34], smooth(p));
      break;
    }
    case "twice": {
      villaReal(st); st.yard = 0; st.usualO = 1; st.vrf = 1; st.geys = 1; st.hp = 1; st.vGhost = 0.55; st.night = 0.35; st.cool = [...ON5];
      st.vent = IN(lt, A("sky", 0.25, 0) - 0.6, 0.8); st.hot = IN(lt, A(["geezers", "geysers", "burn"], 0.5, 0) - 0.1, 0.8);
      st.copper = IN(lt, lineAt(s, 1) - 0.1, 1.0);
      st.cam = camLerp([15, 14.5, 21, 0.4, 2.6, -0.6, 34], [12, 11, 18, 1.0, 3.2, -1.2, 36], smooth(p));
      break;
    }
    case "morning": {
      st.sheet = 1; st.wallG = 0; st.tankSolid = IN(lt, lineAt(s, 1) - 0.2, 0.8); st.tankLines = 0.15 * st.tankSolid; st.tank = [1.6, 0, 0, 1]; st.fill = 0.9;
      st.cam = [0.15, 1.05, 6.2, 0.15, 0.85, 0, 30];
      break;
    }
    case "pool": {
      villaReal(st); st.night = 0.3; st.cool = [...ON5]; st.vGhost = 0.0;
      const v2 = lineAt(s, 1), warm = A("warm", 0.5, 1), cools = A(["cools", "cool"], 0.85, 1);
      st.usualO = OUT(lt, v2 - 0.4, 0.6); st.hp = st.usualO; st.yard = IN(lt, v2 - 0.2, 0.6);
      st.vGhost = 0.5 * IN(lt, v2 - 0.4, 0.8);
      st.pHot = IN(lt, warm - 0.3, 0.8); st.pCool = IN(lt, cools - 0.3, 0.8);
      st.poolT = lt < v2 ? 0.6 : st.pHot * (1 - st.pCool) - st.pCool;
      st.pool = 1;
      st.cam = lt < v2 - 0.1 ? camLerp([10.5, 3.4, 13.5, 3.6, 0.6, 6.6, 34], [9.6, 3.0, 12.2, 3.8, 0.6, 6.8, 34], smooth(clamp(lt / v2)))
        : camLerp([15, 10, 17, 3.2, 0.4, 2.4, 36], [13, 11, 18, 3.4, 0.4, 2.2, 36], smooth(clamp((lt - v2) / (end - v2))));
      break;
    }
    case "power": {
      st.sheet = 1; st.heroSolid = 1; st.heroLines = 0.1; st.hero = [-2.2, 0, -0.2, 0.9, 0.35];
      st.wallG = IN(lt, lineAt(s, 2) - 0.3, 0.6); st.wallGOut = IN(lt, A(["eight", "8"], 0.6, 2) - 0.2, 1.0);
      st.cam = [0.0, 1.35, 7.4, 0.0, 1.0, 0, 32];
      break;
    }
    case "safe": {
      villaReal(st); st.night = 0.75; st.vGhost = 0.5; st.pipes = 1; st.cool = [...ON5]; st.warm = [1, 0, 0, 0, 0]; st.loop = 1; st.baths = 0.6;
      st.paused = IN(lt, A("attention", 0.4, 0) - 0.1, 0.7); st.cool[3] = 1 - st.paused;
      st.cam = camLerp([14, 12, 16, 0.5, 3.2, -1.2, 34], [11, 11, 18, 0.2, 3.4, -1.2, 34], smooth(p));
      break;
    }
    case "town": {
      const v2 = lineAt(s, 1), v3 = lineAt(s, 2), v4 = lineAt(s, 3);
      st.cOn = 1; st.sheet = 1;
      const realK = smooth(clamp((lt - v3 + 0.3) / 2.2));
      st.cLines = IN(lt, 0.2, 1.4) * (1 - 0.8 * realK); st.cSolid = realK; st.real = realK; st.sheet = 1 - realK; st.night = 0.55;
      st.rings = IN(lt, A("own", 0.4, 2) - 0.1, 0.8);
      st.cam = lt < v3 ? camLerp([0, 210, 0.01, 6, 0, -3, 34], [0, 196, 0.01, 6, 0, -3, 34], smooth(clamp(lt / (v3 + 0.01))))
        : camLerp([0, 196, 0.01, 6, 0, -3, 34], [78, 74, 96, 4, 0, -4, 32], smooth(clamp((lt - v3) / 3.4)));
      void v2; void v4;
      break;
    }
    case "range": {
      const t0 = 0.2;
      st.sheet = 1; st.s7Lines = IN(lt, t0, 0.8) * (1 - 0.85 * IN(lt, t0 + 1.4, 1.5)); st.s7Solid = st.s7Solid.map((_, i) => IN(lt, t0 + 1.0 + 0.18 * i, 0.8));
      st.cam = camLerp([0, 2.0, 10.5, 0, 0.85, 0, 30], [0, 1.8, 9.8, 0, 0.8, 0, 30], smooth(p));
      break;
    }
    case "recap": {
      st.sheet = 1; st.heroSolid = 0.0; st.heroLines = 0.0;
      st.cam = [0, 1.5, 6, 0, 1.0, 0, 32];
      break;
    }
    case "close": {
      villaReal(st); st.night = 1; st.cool = [...ON5]; st.warm = [1, 1, 1, 1, 1]; st.pool = 1;
      st.cam = camLerp([16, 7.5, 22, -0.5, 2.8, 0, 32], [22, 12, 30, -0.5, 2.6, 0, 32], smooth(p));
      st.dark = 0.95 * IN(lt, 3.3, 1.2);
      break;
    }
  }
  return st;
}

function mix(a: any, b: any, k: number): any {
  if (typeof a === "number") return a + ((b ?? a) - a) * k;
  if (Array.isArray(a)) return a.map((v: number, i: number) => v + ((b?.[i] ?? v) - v) * k);
  const o: any = {}; for (const key of Object.keys(a)) o[key] = mix(a[key], b?.[key], k); return o;
}
/* these go out, then the next come in: nothing morphs into anything else */
const SEQ = ["heroSolid", "heroLines", "tankSolid", "tankLines", "wallG", "s7Solid", "s7Lines", "cOn", "cSolid", "cLines", "vOn", "usualO", "vrf", "geys", "hp"];
const BLEND = 1.2;
export function stateAt(t: number): {st: S3; s: Scene; lt: number} {
  const sc = TL3.scenes;
  const i = Math.max(0, sc.findIndex((x) => t >= x.start && t < x.end));
  const s = t >= TL3.total ? sc[sc.length - 1] : sc[i];
  const lt = t - s.start;
  let st = scene(s, lt);
  const j = sc.indexOf(s);
  if (j > 0 && lt < BLEND) {
    const ps = sc[j - 1], a = scene(ps, ps.end - ps.start), b = st;
    const k = smooth(lt / BLEND);
    const out = mix(a, b, k);
    const ko = clamp(1 - 2 * k), ki = clamp(2 * k - 1);
    // only when something actually leaves or arrives; an object on screen in both scenes just stays
    const seq = (x: number, y: number, m: number) => (Math.abs(x - y) < 0.02 ? m : x * ko + y * ki);
    for (const key of SEQ) { const av = (a as any)[key], bv = (b as any)[key], mv = (out as any)[key];
      out[key] = Array.isArray(av) ? av.map((v: number, q: number) => seq(v, bv[q], mv[q])) : seq(av, bv, mv); }
    // positions jump while hidden, never slide
    out.hero = k < 0.5 ? a.hero : b.hero; out.tank = k < 0.5 ? a.tank : b.tank;
    if ((a.vOn > 0.5) !== (b.vOn > 0.5) || (a.cOn > 0.5) !== (b.cOn > 0.5)) out.cam = k < 0.5 ? a.cam : b.cam;
    st = out;
  }
  return {st, s, lt};
}
