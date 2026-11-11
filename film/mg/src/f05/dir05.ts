/* Film 05 director, "A day at Enrich". Each scene returns a full state; scene changes blend (or cut through black when the
   camera jumps between the salon and the studio). Beats land on spoken words through at(). */
import * as THREE from "three";
import {Scene} from "../ui";
import {clamp, smooth, ease, lerp} from "../world/kit";
import tl from "./timeline05.json";
import {STUDIO, PLATES, LINEUP} from "./world05";

export const TL5 = tl as {total: number; scenes: Scene[]};
const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9%]/g, "").replace(/^avatar/, "avitor");
export function at(s: Scene, words: string | string[], frac = 0, li = -1, n = 0): number {
  const want = (Array.isArray(words) ? words : [words]).map(norm);
  let c = 0;
  for (let i = 0; i < s.vo.length; i++) {
    if (li >= 0 && i !== li) continue;
    const v = s.vo[i];
    for (const w of v.words ?? []) { const x = norm(w.w);
      if (want.some((q) => x === q || (q.length >= 4 && x.startsWith(q)))) { if (c === n) return v.start - s.start + w.s; c++; } }
  }
  const v = s.vo[Math.max(0, li)] ?? s.vo[0];
  return v.start - s.start + v.dur * frac;
}
export const lineAt = (s: Scene, i: number) => s.vo[i].start - s.start;
export const lineEnd = (s: Scene, i: number) => s.vo[i].start - s.start + s.vo[i].dur;

export type S = {
  cam: number[]; dark: number; night: number; winter: number; studio: number;
  cut: number; shutter: number; heaters: number; odu: number; haze: number; unitO: number; tankO: number;
  pipesO: number; chillF: number; hotF: number; air: number; warm: number; steam: number; dryers: number;
  sUnit: number; sTank: number; platesO: number; plateL: number; plateR: number; line7: number[]; phoneO: number; grey: number; blink: number;
};
const BASE: S = {
  cam: [8, 10, 6, 0, 0.6, -6.5, 40], dark: 0, night: 0.2, winter: 0, studio: 0,
  cut: 1, shutter: 1, heaters: 0, odu: 0, haze: 0, unitO: 1, tankO: 1,
  pipesO: 0, chillF: 0, hotF: 0, air: 0, warm: 0, steam: 0, dryers: 0,
  sUnit: 0, sTank: 0, platesO: 0, plateL: 0, plateR: 0, line7: [0, 0, 0, 0, 0, 0, 0], phoneO: 0, grey: 0, blink: 0,
};
const IN = (lt: number, a: number, d = 0.9) => ease((lt - a) / d);
const camLerp = (a: number[], b: number[], k: number) => a.map((v, i) => lerp(v, b[i], k));
const glide = (a: number[], b: number[], lt: number, end: number) => camLerp(a, b, smooth(lt / Math.max(1, end)));
const sx = STUDIO.x, px = PLATES.x, pz = PLATES.z, lx = LINEUP.x, lz = LINEUP.z;
const DOLL = [9.5, 12.5, 5.5, 0, 0.4, -7.2, 40];

function scene(s: Scene, lt: number): S {
  const st: S = {...BASE, cam: [...BASE.cam], line7: [...BASE.line7]};
  const end = s.end - s.start, A = (w: string | string[], f = 0, li = -1, n = 0) => at(s, w, f, li, n);
  switch (s.name) {
    case "open": {
      st.cut = 0; st.shutter = IN(lt, A("open", 0.4) - 0.3, 2.2); st.night = 0.35 - 0.25 * IN(lt, 2, 6); st.unitO = 0; st.tankO = 0;
      st.cam = glide([6.8, 1.75, 14.5, -0.2, 2.6, 0, 40], [2.6, 1.55, 7.6, -0.3, 2.1, -1, 42], lt, end); break;
    }
    case "day": {
      st.night = 0.1; st.air = IN(lt, A("cool", 0.3)); st.steam = IN(lt, A("warm", 0.5));
      st.cam = glide([8.8, 11.5, 7.5, 0, 0.4, -6.0, 40], [7.2, 9.0, 1.5, 0, 0.5, -6.8, 40], lt, end); break;
    }
    case "oldway": {
      st.night = 0.1; st.unitO = 0; st.tankO = 0; st.odu = 1; st.air = 0.9;
      const a = A("outside", 0.6) - 1.4, b = A("water", 0.2, 2) - 0.3;
      st.haze = IN(lt, A("throws", 0.6) - 0.2, 1.2);
      st.heaters = IN(lt, b - 0.3, 0.6); st.steam = 0.8 * IN(lt, b + 0.4);
      const yardCam = [6.5, 4.8, -27.5, 0.6, 1.0, -16.8, 38], wash = [0.8, 2.35, -5.6, 0, 1.9, -11.1, 44];
      st.cam = lt < b ? camLerp([8.5, 10.5, 4.5, 0, 0.5, -8.5, 40], yardCam, smooth((lt - a) / 2.2)) : camLerp(yardCam, wash, smooth((lt - b) / 2.0));
      if (lt < a) st.cam = [8.5, 10.5, 4.5, 0, 0.5, -8.5, 40]; break;
    }
    case "twice": {
      st.night = 0.1; st.unitO = 0; st.tankO = 0; st.odu = 1; st.haze = 1; st.heaters = 1; st.air = 0.8; st.steam = 0.6;
      st.cam = glide([9.5, 13.5, 0, 0, 0.3, -10.5, 40], [8.0, 12.0, -3.5, 0, 0.3, -11.0, 40], lt, end); break;
    }
    case "meet": case "numbers": case "gas": {
      st.studio = 1; st.sUnit = 1; st.sTank = 1; st.unitO = 0; st.tankO = 0; st.dark = 0;
      const k = s.name === "meet" ? 0 : s.name === "numbers" ? 1 : 2;
      const cams = [[sx - 3.9, 1.35, 4.6, sx + 0.1, 0.72, 0, 32], [sx - 3.0, 1.15, 3.6, sx + 0.1, 0.7, 0, 32], [sx - 2.4, 0.75, 2.6, sx + 0.25, 0.6, 0, 34], [sx - 1.9, 0.9, 2.3, sx + 0.45, 0.65, 0, 34]];
      st.cam = glide(cams[k], cams[k + 1], lt, end);
      if (s.name === "numbers") { st.cam[3] -= 0.55; st.cam[5] -= 0.45; st.cam[0] -= 0.5; st.cam[2] += 0.6; }
      if (s.name === "meet") { st.sUnit = IN(lt, A("meet", 0) - 0.4, 1.2); st.sTank = IN(lt, A("water", 0.3) - 0.4, 1.0); }
      break;
    }
    case "fit": {
      st.night = 0.15; st.pipesO = IN(lt, A(["two", "blue"], 0.2, 1) - 0.6, 1.0); st.chillF = IN(lt, A("chilled", 0.3, 1)); st.hotF = IN(lt, A(["two", "red"], 0.2, 2), 0.8);
      st.air = st.chillF * 0.9; st.steam = st.hotF * 0.9;
      const t1 = lineAt(s, 1) - 0.3, t2 = lineAt(s, 2) - 0.3;
      const yard = [-7.5, 6.5, -26, -1.2, 1.0, -15.5, 38], over = [9.2, 14.5, 3.0, 0, 0.6, -8.0, 40], hot = [7.5, 8.0, -4.0, -0.5, 0.8, -11.5, 40];
      st.cam = lt < t1 ? glide([-6.0, 5.2, -24.5, -1.4, 0.9, -16.4, 38], yard, lt, t1) : lt < t2 ? camLerp(yard, over, smooth((lt - t1) / 2.5)) : camLerp(over, hot, smooth((lt - t2) / 2.5)); break;
    }
    case "rush": {
      st.night = 0.05; st.pipesO = 0.0; st.air = 1; st.dryers = IN(lt, A("dryer", 0.4), 0.8); st.steam = 0.6 + 0.4 * IN(lt, A("seventy", 0.6), 1);
      st.chillF = 0; st.hotF = 0;
      const t2 = A("harder", 0.0, 1) - 0.4, t3 = A("five", 0.1, 2) - 0.3;
      if (lt > t2) { st.pipesO = IN(lt, t2, 1.0); st.chillF = st.pipesO; st.hotF = st.pipesO; }
      const a = [8.0, 8.8, 0.5, 0, 0.7, -6.0, 40], b = [6.8, 7.2, -3.0, 0, 0.7, -7.5, 40], c = [5.5, 5.5, -5.0, 0, 0.9, -10.8, 40];
      st.cam = lt < t2 ? glide(a, b, lt, t2) : lt < t3 ? camLerp(b, [9.0, 13.0, -2.0, -0.5, 0.3, -11.0, 40], smooth((lt - t2) / 2.2)) : camLerp([9.0, 13.0, -2.0, -0.5, 0.3, -11.0, 40], c, smooth((lt - t3) / 2.5)); break;
    }
    case "winter": {
      st.winter = 1; st.night = 0.15; st.warm = IN(lt, A("warms", 0.3) - 0.2); st.steam = 0.5;
      st.cam = glide([-8.0, 8.5, 0.5, 0, 0.6, -6.5, 40], [-6.5, 7.0, -3.5, 0, 0.7, -7.5, 40], lt, end); break;
    }
    case "per1000": case "power": {
      st.studio = 1; st.unitO = 0; st.tankO = 0; st.platesO = 1;
      st.plateL = s.name === "power" ? 1 : IN(lt, A("regular", 0.1, 1) - 0.2);
      st.plateR = s.name === "power" ? 1 : IN(lt, A("avitor", 0.1, 2) - 0.2);
      const wide = [px - 8.5, 7.0, pz + 7.8, px + 0.0, 0.5, pz - 0.2, 38], L = [px - 7.5, 5.0, pz + 5.0, px - 3.0, 0.6, pz, 36], R = [px - 3.5, 5.0, pz + 6.5, px + 3.0, 0.6, pz, 36];
      if (s.name === "per1000") { const t2 = lineAt(s, 1) - 0.2, t3 = lineAt(s, 2) - 0.2;
        st.cam = lt < t2 ? glide(wide, L, lt, t2) : lt < t3 ? camLerp(L, L, 0) : camLerp(L, R, smooth((lt - t3) / 2.2)); }
      else st.cam = glide(R, [px - 9.5, 8.0, pz + 9.0, px + 0.3, 0.3, pz, 38], lt, end);
      break;
    }
    case "safe": {
      st.night = 0.25; st.air = 1; st.steam = 0.5; st.grey = IN(lt, A("pauses", 0.5) - 0.3, 0.8); st.blink = IN(lt, A("attention", 0.4) - 0.6, 0.5);
      st.cam = glide([8.5, 9.0, -2.5, 2.2, 0.6, -7.2, 38], [7.0, 7.5, -4.5, 2.2, 0.6, -7.2, 38], lt, end); break;
    }
    case "app": {
      st.studio = 1; st.unitO = 0; st.tankO = 0; st.phoneO = 1; st.sUnit = 1; st.sTank = 1;
      st.cam = glide([sx - 4.6, 1.5, 5.2, sx - 0.6, 0.7, 0.2, 32], [sx - 4.0, 1.3, 4.6, sx - 0.5, 0.7, 0.2, 32], lt, lineAt(s, 1));
      if (lt > lineAt(s, 1)) st.cam = camLerp([sx - 4.0, 1.3, 4.6, sx - 0.5, 0.7, 0.2, 32], [sx - 3.6, 1.3, 4.6, sx + 0.1, 0.7, 0.6, 32], smooth((lt - lineAt(s, 1)) / 2.5));
      break;
    }
    case "sizes": {
      st.studio = 1; st.unitO = 0; st.tankO = 0;
      st.line7 = [0, 1, 2, 3, 4, 5, 6].map((i) => IN(lt, A("seven", 0.1) - 0.2 + i * 0.22, 0.8));
      st.cam = glide([lx - 7.5, 2.4, lz + 8.0, lx + 0.3, 0.75, lz, 34], [lx - 6.5, 2.0, lz + 7.0, lx + 0.4, 0.8, lz, 34], lt, end); break;
    }
    case "close": {
      st.cut = 0; st.night = 1; st.shutter = 1 - IN(lt, 0.6, 3.0); st.unitO = 0; st.tankO = 0;
      st.cam = glide([3.0, 1.6, 8.5, -0.3, 2.0, -1, 42], [7.0, 2.0, 15.5, -0.2, 2.8, 0, 40], lt, end); break;
    }
  }
  return st;
}

const KEYS: (keyof S)[] = ["dark", "night", "winter", "studio", "cut", "shutter", "heaters", "odu", "haze", "unitO", "tankO", "pipesO", "chillF", "hotF",
  "air", "warm", "steam", "dryers", "sUnit", "sTank", "platesO", "plateL", "plateR", "phoneO", "grey", "blink"];
const BLEND = 1.2;
export function stateAt(t: number): {st: S; s: Scene; lt: number} {
  const sc = TL5.scenes;
  const i = Math.max(0, sc.findIndex((x) => t >= x.start && t < x.end));
  const s = t >= TL5.total ? sc[sc.length - 1] : sc[i];
  const lt = t - s.start;
  let st = scene(s, lt);
  const j = sc.indexOf(s);
  if (j > 0 && lt < BLEND) {
    const ps = sc[j - 1], a = scene(ps, ps.end - ps.start), k = smooth(lt / BLEND);
    const far = Math.hypot(a.cam[3] - st.cam[3], a.cam[5] - st.cam[5]) > 25;
    const out: S = {...st};
    for (const key of KEYS) (out as any)[key] = lerp((a as any)[key], (st as any)[key], k);
    out.line7 = a.line7.map((v, q) => lerp(v, st.line7[q], k));
    if (far) { out.cam = k < 0.5 ? a.cam : st.cam; out.dark = Math.max(out.dark, 1 - Math.abs(2 * k - 1));
      out.studio = k < 0.5 ? a.studio : st.studio; out.cut = k < 0.5 ? a.cut : st.cut; }
    else out.cam = camLerp(a.cam, st.cam, k);
    st = out;
  }
  return {st, s, lt};
}

const pc = new THREE.PerspectiveCamera(40, 1280 / 720, 0.1, 400);
export function project(cam: number[], x: number, y: number, z: number): [number, number] {
  pc.fov = cam[6]; pc.position.set(cam[0], cam[1], cam[2]); pc.lookAt(cam[3], cam[4], cam[5]);
  pc.updateProjectionMatrix(); pc.updateMatrixWorld();
  const v = new THREE.Vector3(x, y, z).project(pc);
  return [(v.x + 1) / 2 * 1280, (1 - v.y) / 2 * 720];
}
void clamp;
