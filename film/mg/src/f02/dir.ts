/* Film 02 v3 director: for every moment, what the world looks like. Each scene returns a full state from the base;
   a scene change blends the previous scene's last state into the next. Visual beats land on spoken words (wt). */
import * as THREE from "three";
import {Scene, wt, beat} from "../ui";
import {clamp, smooth, ease, lerp} from "../world/kit";
import tl from "./timeline02.json";
import {UNIT_AT, TANK_AT} from "./spa";

export const TL2 = tl as {total: number; scenes: Scene[]};
export type S = {
  cam: number[]; sky: number; dark: number; pool: number;
  unit: number[]; unitO: number; spin: number; led: number; blink: number; sweep: number;
  tank: number[]; tankO: number; fill: number;
  tokO: number; tokS: number[]; tokA: number;
  venueY: number; venueO: number; lift: number[]; turn: number[]; dimOthers: number; lights: number;
  cool: number[]; warm: number[]; water: number[];
  xray: number; yardR: number; spineR: number; localR: number; chillO: number; hotO: number; onlyWater: number;
  fault: number; signal: number;
  vrfO: number; vent: number; heatersO: number; heatersHot: number;
  barsO: number; barL: number; barR: number; ghost: number; dryersO: number; dryersK: number;
  phoneO: number; phoneS: number; press: number; phoneY: number;
  placesO: number[]; units7: number[]; night: number;
};
const Z7 = [0, 0, 0, 0, 0, 0, 0];
const ON7 = [1, 1, 1, 1, 1, 1, 1];
const BASE: S = {
  cam: [3, 1.4, 5, 0, 0.7, 0, 30], sky: 1, dark: 0, pool: 1,
  unit: [0, 0, 0, 1, 0], unitO: 0, spin: 1, led: 0, blink: 0, sweep: -1,
  tank: [TANK_AT.x, 0, TANK_AT.z, 1], tankO: 0, fill: 0.8,
  tokO: 0, tokS: [0, 0, 0], tokA: 0,
  venueY: -9, venueO: 0, lift: [...Z7], turn: [...Z7], dimOthers: 0, lights: 0.8,
  cool: [...Z7], warm: [...Z7], water: [...Z7],
  xray: 0, yardR: 0, spineR: 0, localR: 0, chillO: 0, hotO: 0, onlyWater: 0,
  fault: 0, signal: 0,
  vrfO: 0, vent: 0, heatersO: 0, heatersHot: 0,
  barsO: 0, barL: 0, barR: 0, ghost: 0, dryersO: 0, dryersK: 0,
  phoneO: 0, phoneS: 0, press: 0, phoneY: 0,
  placesO: [0, 0, 0, 0], units7: [...Z7], night: 0,
};
export const UNIT_YARD = [UNIT_AT.x, 0, UNIT_AT.z, 1, Math.PI];
const IN = (lt: number, a: number, d = 0.9) => ease((lt - a) / d);         // 0 -> 1 from a over d
const camLerp = (a: number[], b: number[], k: number) => a.map((v, i) => lerp(v, b[i], k));
const WIDE = [15.0, 15.5, 20.0, 0.3, -0.2, -0.9, 31];
export const LIFT = (front: boolean) => ({y: 4.0, z: front ? 4.2 : 5.2});   // a dissected room rises and comes forward (back rooms clear the services layer)
const venueOn = (st: S) => { st.venueY = 0; st.venueO = 1; st.unit = [...UNIT_YARD]; st.unitO = 1; st.tankO = 1; };

function scene(s: Scene, lt: number): S {
  const st: S = JSON.parse(JSON.stringify(BASE));
  const end = s.end - s.start;
  const W = (w: string | string[], fb: number, n = 0) => wt(s, w, fb, n);
  const p = clamp(lt / end);
  switch (s.name) {
    case "intro": {
      st.unitO = IN(lt, 0.2, 1.6); st.unit = [0, 0, 0, 1, lerp(-0.75, 0.35, smooth(p))];
      st.sweep = lerp(-1, 1.6, clamp((lt - 1.0) / 2.6));
      st.cam = camLerp([2.9, 1.45, 4.9, 0, 0.72, 0, 28], [1.9, 1.15, 4.1, 0, 0.72, 0, 30], smooth(p));
      st.sky = 0.7 + 0.3 * IN(lt, 0, 3);
      break;
    }
    case "basics": {
      st.unitO = 1; st.unit = [0, 0, 0, 1, 0.35 + 0.25 * smooth(p)];
      st.cam = camLerp([0.6, 1.5, 6.4, 0, 0.82, 0, 32], [-0.4, 1.7, 7.0, 0, 0.9, 0, 32], smooth(p));
      const a = W("cool", 0.05), b = W("hot", 0.3), c = W("winter", 0.6), off = beat(s, 0.1, 1);
      st.tokO = 1 - IN(lt, off, 0.8);
      st.tokS = [IN(lt, a - 0.1, 0.8), IN(lt, b - 0.1, 0.8), IN(lt, c - 0.1, 0.8)];
      st.tokA = lt * 0.12;
      break;
    }
    case "venue": {
      venueOn(st);
      st.venueY = lerp(-4.5, 0, ease(lt / 2.4));
      st.cam = camLerp([10.5, 9.5, 14.5, 0.5, 0.4, -2.5, 32], WIDE, smooth(clamp(lt / 6)));
      st.cam[0] += -1.5 * smooth(p);
      const at = W("same", 0.85);
      st.cool = ON7.map(() => IN(lt, at - 0.6, 1.2)); st.warm = [0, 0, 0, 1, 1, 0, 0].map((v) => v * IN(lt, at - 0.3, 1.2));
      st.water = [0, 1, 0, 0, 0, 0, 1].map((v) => v * IN(lt, at, 1.2));
      st.lights = 0.8;
      break;
    }
    case "yard": {
      venueOn(st);
      st.cam = camLerp([13.5, 7.5, -16.5, 5.4, 0.6, -6.6, 30], [10.2, 3.4, -12.6, 6.0, 0.75, -7.0, 30], smooth(p));
      st.cool = [...ON7]; st.warm = [0, 0, 0, 1, 1, 0, 0]; st.water = [0, 1, 0, 0, 0, 0, 1];
      st.fill = 0.55 + 0.3 * p;
      break;
    }
    case "pipes": {
      venueOn(st);
      st.cam = camLerp([9.5, 18.5, 12.5, 0.8, 1.2, -2.2, 33], [5.0, 19.5, 14.0, 0.2, 1.2, -1.6, 33], smooth(p));
      st.xray = IN(lt, 0, 1.2);
      const ch = W("chilled", 0.2), ho = W("hot", 0.62);
      st.yardR = IN(lt, 0.4, 2.0); st.spineR = IN(lt, ch - 0.4, 2.2); st.localR = IN(lt, ch + 1.2, 2.2);
      st.chillO = IN(lt, ch - 0.6, 0.8); st.hotO = IN(lt, ho - 0.4, 0.8);
      st.cool = ON7.map(() => IN(lt, ch + 2.5, 1.5)); st.warm = [0, 0, 0, 1, 1, 0, 0].map((v) => v * IN(lt, ho + 1.5, 1.5));
      st.water = [0, 1, 0, 0, 0, 0, 1].map((v) => v * IN(lt, ho + 0.8, 1.2));
      st.lights = 0.55;
      break;
    }
    case "salon": case "treat": case "gym": {
      venueOn(st);
      const idx = s.name === "salon" ? [1] : s.name === "treat" ? [4] : [2, 6];
      const up = IN(lt, 0.2, 1.8);
      idx.forEach((i) => { st.lift[i] = up; st.turn[i] = lerp(0, s.name === "gym" ? 0.55 : s.name === "treat" ? -0.55 : 0.7, smooth(clamp((lt - 0.6) / (end - 0.6)))) * up; });
      st.dimOthers = up;
      st.cool = [...ON7]; st.warm = [0, 0, 0, 1, 1, 0, 0]; st.water = [0, 1, 0, 0, 0, 0, 1];
      st.xray = 0.35; st.spineR = 1; st.localR = 1; st.yardR = 1; st.chillO = 0.8; st.hotO = 0.8;
      if (s.name === "salon") {
        const c = [-0.8, 4.0 + 1.1, 2.98 + 4.2];
        st.cam = camLerp([c[0] + 6.0, c[1] + 7.5, c[2] + 9.0, c[0], c[1] - 0.9, c[2], 34], [c[0] + 3.0, c[1] + 7.2, c[2] + 10.0, c[0] + 0.1, c[1] - 0.9, c[2], 34], smooth(p));
        const n = W(["570", "five"], 0.0, 0);
        st.dimOthers = up * (1 - 0.0 * IN(lt, n, 1));
      } else if (s.name === "treat") {
        const c = [-3.9, 4.0 + 1.0, -2.975 + 5.2];
        st.cam = camLerp([c[0] - 6.0, c[1] + 7.6, c[2] + 8.0, c[0], c[1] - 0.9, c[2], 34], [c[0] - 3.0, c[1] + 7.4, c[2] + 9.0, c[0], c[1] - 0.9, c[2], 34], smooth(p));
      } else {
        const c = [5.8, 5.0, 4.7];
        st.cam = camLerp([c[0] + 8.0, c[1] + 9.5, c[2] + 11.0, c[0], c[1] - 1.0, c[2], 36], [c[0] + 4.5, c[1] + 9.0, c[2] + 12.5, c[0] - 0.4, c[1] - 1.0, c[2], 36], smooth(p));
      }
      break;
    }
    case "together": {
      venueOn(st);
      st.cam = camLerp([13.5, 12.0, 18.5, 0, 0.6, -1.4, 30], [17.0, 13.5, 16.0, 0, 0.6, -1.8, 30], smooth(p));
      st.cool = [...ON7]; st.warm = [0, 0, 0, 1, 1, 0, 0]; st.water = [0, 1, 0, 0, 0, 0, 1];
      st.xray = 0.2; st.spineR = 1; st.localR = 1; st.yardR = 1; st.chillO = 0.6; st.hotO = 0.6;
      break;
    }
    case "vrf": {
      st.vrfO = IN(lt, 0.3, 1.2); st.heatersO = IN(lt, W("heaters", 0.7) - 0.3, 1.0);
      const ang = lerp(-0.85, 0.55, smooth(p)), r = 7.4;
      st.cam = [0.2 + Math.sin(ang) * r, 2.4 + 0.6 * Math.sin(p * 3.1), Math.cos(ang) * r, 0.2, 0.95, 0, 32];
      st.vent = IN(lt, W("heats", 0.4, 0) - 0.3, 1.0);
      st.heatersHot = IN(lt, W("burn", 0.7) - 0.2, 0.8);
      st.pool = 1;
      break;
    }
    case "power": {
      st.barsO = 1 - IN(lt, beat(s, 0.0, 1) - 0.4, 0.8);
      st.barL = IN(lt, 0.3, 1.4); st.barR = IN(lt, W("both", 0.3) + 0.2, 1.4); st.ghost = IN(lt, W("forty", 0.6) - 0.1, 0.8);
      st.dryersO = IN(lt, beat(s, 0.0, 1) - 0.1, 1.0);
      st.dryersK = clamp((lt - W("five", 0.55, 0) + 0.3) / 1.6) * 5;
      st.cam = camLerp([0, 1.9, 8.6, 0, 1.25, 0, 32], [0, 1.6, 7.6, 0, 1.0, 0, 32], smooth(p));
      break;
    }
    case "fault": {
      venueOn(st);
      st.cam = camLerp([2.0, 13.0, 13.5, -3.2, 0.6, -2.4, 32], [-0.5, 11.5, 12.0, -3.6, 0.6, -2.8, 32], smooth(p));
      st.cool = [...ON7]; st.warm = [0, 0, 0, 1, 1, 0, 0]; st.water = [0, 1, 0, 0, 0, 0, 1];
      st.xray = 0.55; st.spineR = 1; st.localR = 1; st.yardR = 1; st.chillO = 0.85; st.hotO = 0.85;
      st.fault = IN(lt, W("attention", 0.45) - 0.2, 0.8);
      st.cool[4] = 1 - st.fault;
      st.signal = IN(lt, W("flags", 0.2, 0) - 0.2, 0.6);
      st.blink = st.signal; st.led = st.signal;
      break;
    }
    case "service": {
      const tap = W("tap", 0.45);
      st.phoneO = IN(lt, tap - 1.2, 0.9) * (1 - IN(lt, beat(s, 0.0, 1) - 0.3, 0.8));
      st.phoneS = 1 + (lt > tap + 0.25 ? 1 : 0);
      st.press = clamp((lt - tap + 0.1) / 0.35) * (lt < tap + 0.6 ? 1 : 0);
      st.phoneY = 0.08 * Math.sin(lt * 0.9);
      const wa = beat(s, 0.0, 1);
      st.unitO = IN(lt, wa - 0.2, 1.0); st.unit = [0, 0, 0, 1, lerp(-0.4, 0.3, smooth(clamp((lt - wa) / (end - wa))))];
      st.sweep = lerp(-1, 1.6, clamp((lt - wa) / 2.4));
      const k = smooth(clamp((lt - wa + 0.6) / 1.2));
      st.cam = camLerp([0.2, 1.2, 4.6, 0.2, 1.15, 0, 32], [1.1, 1.2, 4.3, 0, 0.7, 0, 30], k);
      break;
    }
    case "fits": {
      const t7 = beat(s, 0.0, 1);
      ["day", "salons", "gyms", "hotel"].forEach((w, i) => { st.placesO[i] = IN(lt, W(w, 0.2 * i) - 0.2, 0.9) * (1 - IN(lt, t7 - 0.5, 0.7)); });
      st.units7 = st.units7.map((_, i) => IN(lt, t7 + 0.15 * i, 0.7));
      st.cam = lt < t7 ? camLerp([0, 3.6, 15.5, 0, 1.5, 0, 30], [0, 3.2, 14.0, 0, 1.4, 0, 30], smooth(lt / t7))
        : camLerp([0, 2.0, 10.5, 0, 0.75, 0, 30], [0, 1.8, 9.6, 0, 0.7, 0, 30], smooth(clamp((lt - t7) / (end - t7))));
      break;
    }
    case "omt": {
      const v2 = beat(s, 0.0, 1);
      st.dark = 1 - IN(lt, v2 - 0.3, 1.2) * 0.6;
      if (lt > v2 - 0.6) { venueOn(st); }
      st.venueY = lt > v2 - 0.6 ? lerp(-3, 0, ease((lt - v2 + 0.6) / 1.6)) : -9;
      st.unitO = lt > v2 - 0.6 ? 1 : 0; st.tankO = st.unitO;
      st.xray = 1; st.yardR = 1; st.spineR = 1; st.localR = 1; st.chillO = 1; st.hotO = 1; st.onlyWater = IN(lt, v2 + 0.5, 1.0);
      st.cam = camLerp([8.0, 17.0, 13.0, 0.4, 1.0, -2.0, 33], [5.5, 17.8, 14.0, 0.2, 1.0, -1.8, 33], smooth(p));
      break;
    }
    case "close": {
      venueOn(st);
      st.night = 1; st.lights = 1.0;
      st.cool = [...ON7]; st.warm = [0, 0, 0, 1, 1, 0, 0]; st.water = [0, 1, 0, 0, 0, 0, 1];
      st.cam = camLerp([14.0, 9.5, 18.0, 0, 0.8, -1.4, 30], [20.0, 15.0, 25.0, 0, 0.4, -1.6, 30], smooth(p));
      st.dark = 0.92 * IN(lt, 3.4, 1.4);
      st.sky = 1;
      break;
    }
  }
  return st;
}

function mix(a: any, b: any, k: number): any {
  if (typeof a === "number") return a + ((b ?? a) - a) * k;
  if (Array.isArray(a)) return a.map((v: number, i: number) => v + ((b?.[i] ?? v) - v) * k);
  const o: any = {};
  for (const key of Object.keys(a)) o[key] = mix(a[key], b?.[key], k);
  return o;
}
const BLEND = 1.4;
export function stateAt(t: number): {st: S; s: Scene; lt: number} {
  const sc = TL2.scenes;
  const i = Math.max(0, sc.findIndex((x) => t >= x.start && t < x.end));
  const s = t >= TL2.total ? sc[sc.length - 1] : sc[i];
  const lt = t - s.start;
  let st = scene(s, lt);
  const j = sc.indexOf(s);
  if (j > 0 && lt < BLEND) {
    const ps = sc[j - 1];
    const a = scene(ps, ps.end - ps.start);
    // things that appear and vanish across stages: never let a sunk venue drag through the frame
    if (a.venueO < 0.5 && st.venueO > 0.5) a.venueY = st.venueY;
    if (st.venueO < 0.5 && a.venueO > 0.5) st.venueY = a.venueY - 9 * smooth(lt / BLEND);
    if (st.unitO < 0.01) st.unit = a.unit; if (a.unitO < 0.01) a.unit = st.unit;
    if (st.tankO < 0.01) st.tank = a.tank; if (a.tankO < 0.01) a.tank = st.tank;
    st = mix(a, st, smooth(lt / BLEND));
  }
  return {st, s, lt};
}

const pc = new THREE.PerspectiveCamera(30, 1280 / 720, 0.1, 300);
export function project(cam: number[], x: number, y: number, z: number): [number, number] {
  pc.fov = cam[6]; pc.position.set(cam[0], cam[1], cam[2]); pc.lookAt(cam[3], cam[4], cam[5]);
  pc.updateProjectionMatrix(); pc.updateMatrixWorld();
  const v = new THREE.Vector3(x, y, z).project(pc);
  return [(v.x + 1) / 2 * 1280, (1 - v.y) / 2 * 720];
}
