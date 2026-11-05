/* Film 01 v12 director: for every moment, what the world looks like. Each scene returns a full state from the base.
   Scene changes crossfade the camera and the home; stage objects (VRF, geysers, bars, car, phone, places...) leave
   before the next arrives, so nothing morphs into anything else. Visual beats land on spoken words (at()). */
import * as THREE from "three";
import {Scene} from "../ui";
import {clamp, smooth, ease, lerp} from "../world/kit";
import tl from "./timeline01.json";
import {UNIT_AT, TANK_AT, YS, ROOMS, N, IDX} from "./home";

export const TL1 = tl as {total: number; scenes: Scene[]};

const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9%]/g, "");
export function at(s: Scene, words: string | string[], frac = 0, li = -1, n = 0): number {
  const want = (Array.isArray(words) ? words : [words]).map(norm);
  let c = 0;
  for (let i = 0; i < s.vo.length; i++) {
    if (li >= 0 && i !== li) continue;
    const v = s.vo[i];
    for (const w of v.words ?? []) {
      const x = norm(w.w);
      if (want.some((q) => x === q || (q.length >= 5 && x.startsWith(q)))) { if (c === n) return v.start - s.start + w.s; c++; }
    }
  }
  const v = s.vo[Math.max(0, li)] ?? s.vo[0];
  return v.start - s.start + v.dur * frac;
}
export const lineAt = (s: Scene, i: number) => s.vo[i].start - s.start;

const ZN = () => Array(N).fill(0) as number[];
const COOLN = ROOMS.map((r) => (["living", "kitchen", "master", "bed2", "bed3"].includes(r.id) ? 1 : 0));
const WARMN = ROOMS.map((r) => (r.id === "living" ? 1 : 0));
const WATERN = ROOMS.map((r) => (["kitchen", "bath", "ensuite"].includes(r.id) ? 1 : 0));
export const PAUSED = IDX.bed3;                    // the room whose unit needs attention

export type S = {
  cam: number[]; sky: number; dark: number; pool: number; night: number;
  unit: number[]; unitO: number; spin: number; led: number; blink: number; sweep: number;
  tank: number[]; tankO: number; fill: number; loopO: number;
  tokO: number; tokS: number[];
  homeY: number; homeO: number; lift: number[]; turn: number[]; dimOthers: number; lights: number;
  cool: number[]; warm: number[]; water: number[];
  xray: number; yardR: number; spineR: number; localR: number; chillO: number; hotO: number; onlyWater: number;
  fault: number; signal: number;
  vrfO: number; vent: number; geysersO: number; geysersHot: number;
  barsO: number; barL: number; barR: number; ghost: number;
  carO: number; drive: number; road: number;
  phoneO: number; phoneS: number; press: number; phoneY: number;
  officeO: number; officeY: number; officeOn: number;
  roofO: number; placesO: number[]; units7: number[];
};
const Z7 = [0, 0, 0, 0, 0, 0, 0];
const BASE: S = {
  cam: [3, 1.4, 5, 0, 0.7, 0, 30], sky: 1, dark: 0, pool: 1, night: 0,
  unit: [0, 0, 0, 1, 0], unitO: 0, spin: 1, led: 0, blink: 0, sweep: -1,
  tank: [TANK_AT.x, 0, TANK_AT.z, YS], tankO: 0, fill: 0.8, loopO: 0,
  tokO: 0, tokS: [0, 0, 0],
  homeY: -9, homeO: 0, lift: ZN(), turn: ZN(), dimOthers: 0, lights: 0.8,
  cool: ZN(), warm: ZN(), water: ZN(),
  xray: 0, yardR: 0, spineR: 0, localR: 0, chillO: 0, hotO: 0, onlyWater: 0,
  fault: 0, signal: 0,
  vrfO: 0, vent: 0, geysersO: 0, geysersHot: 0,
  barsO: 0, barL: 0, barR: 0, ghost: 0,
  carO: 0, drive: 0, road: 0,
  phoneO: 0, phoneS: 0, press: 0, phoneY: 0,
  officeO: 0, officeY: -9, officeOn: 0,
  roofO: 0, placesO: [0, 0, 0, 0, 0], units7: [...Z7],
};
export const UNIT_YARD = [UNIT_AT.x, 0, UNIT_AT.z, YS, Math.PI];
export const STUDIO_UNIT = [-0.2, 0, 0, 1, 0.3];
export const STUDIO_TANK = [-1.5, 0, 0.05, 1];
const IN = (lt: number, a: number, d = 0.9) => ease((lt - a) / d);
const OUT = (lt: number, a: number, d = 0.6) => 1 - smooth((lt - a) / d);
const camLerp = (a: number[], b: number[], k: number) => a.map((v, i) => lerp(v, b[i], k));
const WIDE = [13.0, 14.0, 18.5, 0.3, -0.2, -0.9, 31];
export const LIFT = (front: boolean) => ({y: 4.0, z: front ? 4.2 : 5.2});
const homeOn = (st: S) => { st.homeY = 0; st.homeO = 1; st.unit = [...UNIT_YARD]; st.unitO = 1; st.tankO = 1; };
const allOn = (st: S) => { st.cool = [...COOLN]; st.warm = [...WARMN]; st.water = [...WATERN]; };
const services = (st: S, x = 0.35, o = 0.8) => { st.xray = x; st.spineR = 1; st.localR = 1; st.yardR = 1; st.chillO = o; st.hotO = o; };
/* where a lifted room hangs, and a camera that frames it */
export function liftCam(idx: number, side: number, k: number, wide = false): number[] {
  const d = ROOMS[idx], f = d.z0 > 0, L = LIFT(f);
  const c = [(d.x0 + d.x1) / 2, 4.15 + 0.9, (d.z0 + d.z1) / 2 + L.z];
  const big = Math.max(d.x1 - d.x0, d.z1 - d.z0) > 4.5 || wide;
  const r = big ? 1.0 : 0.72;
  const a = [c[0] + side * 5.6 * r, c[1] + 6.6 * r, c[2] + 8.6 * r, c[0], c[1] - 0.4, c[2], 34];
  const b = [c[0] + side * 2.6 * r, c[1] + 6.4 * r, c[2] + 9.6 * r, c[0], c[1] - 0.4, c[2], 34];
  return camLerp(a, b, k);
}
function lifted(st: S, lt: number, end: number, idx: number, turn: number) {
  homeOn(st); allOn(st); services(st);
  const up = IN(lt, 0.2, 1.8);
  st.lift[idx] = up; st.turn[idx] = turn * smooth(clamp((lt - 0.6) / (end - 0.6))) * up;
  st.dimOthers = up;
}

function scene(s: Scene, lt: number): S {
  const st: S = JSON.parse(JSON.stringify(BASE));
  const end = s.end - s.start;
  const p = clamp(lt / end);
  const A = (w: string | string[], frac = 0, li = -1, n = 0) => at(s, w, frac, li, n);
  switch (s.name) {
    case "intro": {
      st.unitO = IN(lt, 0.2, 1.6); st.unit = [0, 0, 0, 1, lerp(-0.75, 0.35, smooth(p))];
      st.sweep = lerp(-1, 1.6, clamp((lt - 1.0) / 2.6));
      st.cam = camLerp([2.9, 1.45, 4.9, 0, 0.62, 0, 28], [1.9, 1.15, 4.1, 0, 0.62, 0, 30], smooth(p));
      st.sky = 0.7 + 0.3 * IN(lt, 0, 3);
      break;
    }
    case "basics": {
      st.unitO = 1; st.unit = [0, 0, 0, 1, 0.35 + 0.25 * smooth(p)];
      st.cam = camLerp([0.6, 1.5, 6.6, 0, 0.95, 0, 32], [-0.4, 1.7, 7.2, 0, 1.0, 0, 32], smooth(p));
      const off = lineAt(s, 1);
      st.tokO = OUT(lt, off - 0.2, 0.6);
      st.tokS = [IN(lt, A(["cool"], 0.05, 0) - 0.1, 0.8), IN(lt, A(["hot"], 0.3, 0) - 0.1, 0.8), IN(lt, A(["winter"], 0.6, 0) - 0.1, 0.8)];
      break;
    }
    case "home": {
      homeOn(st);
      st.homeY = lerp(-4.5, 0, ease(lt / 2.4));
      st.cam = camLerp([10.0, 9.0, 13.5, 0.5, 0.4, -2.0, 32], WIDE, smooth(clamp(lt / 6)));
      st.cam[0] += -1.5 * smooth(p);
      st.cool = COOLN.map((v) => v * IN(lt, A("cool", 0.7, 1) - 0.1, 1.0));
      st.water = WATERN.map((v) => v * IN(lt, A("hot", 0.78, 1), 1.0));
      st.warm = WARMN.map((v) => v * IN(lt, A("both", 0.9, 1), 1.0));
      break;
    }
    case "yard": {
      homeOn(st); allOn(st);
      st.cam = camLerp([13.5, 7.6, -17.0, 4.8, 1.0, -6.9, 30], [10.4, 4.4, -13.6, 4.9, 1.1, -7.0, 30], smooth(p));
      st.fill = 0.55 + 0.3 * p;
      break;
    }
    case "pipes": {
      homeOn(st);
      st.cam = camLerp([8.5, 17.5, 11.5, 0.6, 1.2, -2.0, 33], [4.5, 18.5, 13.0, 0.2, 1.2, -1.5, 33], smooth(p));
      st.xray = IN(lt, 0, 1.2);
      const bl = A("blue", 0.2), rd = A("red", 0.6);
      st.yardR = IN(lt, 0.4, 2.0); st.spineR = IN(lt, bl - 0.2, 2.2); st.localR = IN(lt, bl + 1.0, 2.2);
      st.chillO = IN(lt, bl - 0.3, 0.6); st.hotO = IN(lt, rd - 0.2, 0.6);
      st.cool = COOLN.map((v) => v * IN(lt, A("ceiling", 0.4) - 0.1, 1.2)); st.warm = WARMN.map((v) => v * IN(lt, A("floor", 0.9), 1.2));
      st.water = WATERN.map((v) => v * IN(lt, A("tap", 0.75) - 0.1, 1.0));
      st.lights = 0.55;
      break;
    }
    case "bedroom": {
      lifted(st, lt, end, IDX.master, 0.55);
      st.cam = liftCam(IDX.master, 1, smooth(p));
      break;
    }
    case "liters": {
      st.unitO = 1; st.unit = [...STUDIO_UNIT]; st.tankO = 1; st.tank = [...STUDIO_TANK]; st.loopO = 1;
      const n = A(["570", "five", "hundred"], 0.3, 0);
      st.fill = 0.08 + 0.86 * smooth(clamp((lt - n + 0.2) / 2.2));
      st.cam = camLerp([1.7, 1.55, 5.2, 0.3, 0.75, 0, 32], [1.4, 1.45, 4.9, 0.3, 0.72, 0, 32], smooth(p));
      break;
    }
    case "bath": {
      lifted(st, lt, end, IDX.bath, -0.5);
      st.cam = liftCam(IDX.bath, -1, smooth(p));
      break;
    }
    case "kitchen": {
      lifted(st, lt, end, IDX.kitchen, 0.5);
      st.cam = liftCam(IDX.kitchen, 1, smooth(p));
      break;
    }
    case "floor": {
      lifted(st, lt, end, IDX.living, -0.45);
      st.warm[IDX.living] = IN(lt, A("warms", 0.6) - 0.2, 1.2);
      st.cool[IDX.living] = 0.3;
      st.cam = liftCam(IDX.living, -1, smooth(p), true);
      break;
    }
    case "together": {
      homeOn(st); allOn(st); services(st, 0.2, 0.6);
      st.cam = camLerp([12.0, 11.5, 17.5, 0, 0.6, -1.4, 30], [15.5, 13.0, 15.0, 0, 0.6, -1.8, 30], smooth(p));
      break;
    }
    case "vrf": {
      const hard = A("hard", 0.9, 0), vrf = A("vrf", 0.05, 1), thr = A("throws", 0.4, 1), gz = A(["geezer", "geyser", "geysers"], 0.25, 2), pay = A("pay", 0.1, 3);
      st.vrfO = IN(lt, Math.min(hard, vrf) - 0.5, 0.9); st.geysersO = IN(lt, hard - 0.2, 0.9);
      st.geysersO *= lt < vrf - 0.3 || lt > gz - 0.3 ? 1 : 0.35 + 0.65 * OUT(lt, vrf - 0.3, 0.5);
      st.vent = IN(lt, thr - 0.2, 0.9);
      st.geysersHot = IN(lt, gz + 0.4, 0.8);
      const ang = lerp(-0.85, 0.55, smooth(p)), r = 7.6;
      st.cam = [0.2 + Math.sin(ang) * r, 2.2 + 0.4 * Math.sin(p * 3.1), Math.cos(ang) * r, 0.25, 0.95, 0, 32];
      void pay;
      break;
    }
    case "power": {
      const both = A("both", 0.3, 0);
      st.barsO = 1;
      st.barL = IN(lt, 0.2, 1.2); st.barR = IN(lt, both - 0.1, 1.2); st.ghost = IN(lt, A(["40", "forty"], 0.7, 0) - 0.1, 0.8);
      st.cam = [0, 1.7, 9.2, 0, 1.35, 0, 32];
      break;
    }
    case "drive": {
      st.carO = IN(lt, 0.1, 0.9); st.drive = lt; st.road = IN(lt, A("drive", 0.5) - 0.2, 2.5);
      st.cam = camLerp([5.8, 2.3, 9.0, 2.7, 0.9, 0, 32], [5.0, 2.1, 8.4, 2.7, 0.9, 0, 32], smooth(p));   // the car in the left half, the number on the right
      break;
    }
    case "fault": {
      homeOn(st); allOn(st); services(st, 0.55, 0.85);
      const c = ROOMS[PAUSED], cx = (c.x0 + c.x1) / 2, cz = (c.z0 + c.z1) / 2;
      st.cam = camLerp([cx + 4.8, 13.0, cz + 15.5, cx, 0.6, cz + 0.6, 32], [cx + 2.4, 11.5, cz + 14.0, cx, 0.6, cz + 0.2, 32], smooth(p));
      st.fault = IN(lt, A("attention", 0.45, 0) - 0.1, 0.7);
      st.cool[PAUSED] = 1 - st.fault;
      st.signal = IN(lt, A("flags", 0.2, 1) - 0.1, 0.6);
      st.blink = st.signal; st.led = st.signal;
      break;
    }
    case "service": {
      const tap = A("tap", 0.45, 0), wa = lineAt(s, 1);
      st.phoneO = IN(lt, tap - 1.0, 0.7) * OUT(lt, wa - 0.6, 0.5);
      st.phoneS = 1 + (lt > tap + 0.25 ? 1 : 0);
      st.press = clamp((lt - tap + 0.1) / 0.35) * (lt < tap + 0.6 ? 1 : 0);
      st.phoneY = 0.06 * Math.sin(lt * 0.9);
      st.unitO = IN(lt, wa - 0.05, 0.9); st.unit = [0, 0, 0, 1, lerp(-0.4, 0.3, smooth(clamp((lt - wa) / (end - wa))))];
      st.sweep = lerp(-1, 1.6, clamp((lt - wa) / 2.4));
      st.cam = lt < wa - 0.1 ? [0.2, 1.2, 4.6, 0.2, 1.15, 0, 32] : camLerp([0.9, 1.2, 4.4, 0, 0.62, 0, 30], [1.2, 1.2, 4.2, 0, 0.62, 0, 30], smooth(clamp((lt - wa) / (end - wa))));
      break;
    }
    case "office": {
      const v2 = lineAt(s, 1);
      st.officeO = IN(lt, v2 - 0.8, 0.8); st.officeY = lerp(-4.5, 0, ease((lt - v2 + 0.8) / 2.4));
      st.officeOn = IN(lt, A("cool", 0.55, 1) - 0.1, 1.0);
      st.unitO = OUT(lt, v2 - 0.9, 0.6); st.unit = [0, 0, 0, 1, 0.4];
      st.cam = lt < v2 - 0.3 ? [1.4, 1.3, 4.4, 0, 0.7, 0, 30]
        : camLerp([12.5, 12.0, 15.5, 0.0, 0.2, -0.6, 32], [8.5, 11.0, 17.0, -0.6, 0.2, -0.8, 32], smooth(clamp((lt - v2) / (end - v2))));
      break;
    }
    case "roof": {
      st.roofO = IN(lt, 0.1, 0.9);
      st.cam = camLerp([6.2, 4.2, 8.6, 0, 0.9, -0.2, 32], [4.2, 3.4, 8.2, 0, 0.9, -0.2, 32], smooth(p));
      break;
    }
    case "fits": {
      const t7 = lineAt(s, 1);
      ["flats", "row", "bungalows", "offices"].forEach((w, i) => { st.placesO[i === 0 ? 0 : i + 1] = IN(lt, A(w, 0.2 * i, 0) - 0.15, 0.9) * OUT(lt, t7 - 0.5, 0.5); });
      st.placesO[1] = IN(lt, A("penthouses", 0.2, 0) - 0.15, 0.9) * OUT(lt, t7 - 0.5, 0.5);
      st.units7 = st.units7.map((_, i) => IN(lt, t7 + 0.1 + 0.15 * i, 0.7));
      st.cam = lt < t7 - 0.05 ? camLerp([0, 4.6, 17.5, 0, 1.8, 0, 32], [0, 4.3, 16.6, 0, 1.7, 0, 32], smooth(lt / t7))
        : camLerp([0, 2.0, 10.5, 0, 0.85, 0, 30], [0, 1.8, 9.8, 0, 0.8, 0, 30], smooth(clamp((lt - t7) / (end - t7))));
      break;
    }
    case "omt": {
      const v2 = lineAt(s, 1);
      st.dark = 1 - IN(lt, v2 - 0.3, 1.2) * 0.6;
      if (lt > v2 - 0.6) { homeOn(st); st.homeY = lerp(-3, 0, ease((lt - v2 + 0.6) / 1.6)); }
      st.xray = 1; st.yardR = 1; st.spineR = 1; st.localR = 1; st.chillO = 1; st.hotO = 1; st.onlyWater = IN(lt, A("only", 0.8, 1), 1.0);
      st.cam = camLerp([7.5, 16.0, 12.0, 0.4, 1.0, -1.8, 33], [5.0, 16.8, 13.0, 0.2, 1.0, -1.6, 33], smooth(p));
      break;
    }
    case "close": {
      homeOn(st); allOn(st);
      st.night = 1; st.lights = 1.0;
      st.cam = camLerp([12.5, 9.0, 16.5, 0, 0.8, -1.4, 30], [18.0, 14.0, 23.0, 0, 0.4, -1.6, 30], smooth(p));
      st.dark = 0.95 * IN(lt, 3.3, 1.2);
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
const SEQ = ["vrfO", "geysersO", "vent", "barsO", "carO", "phoneO", "placesO", "units7", "tokO", "loopO", "roofO", "officeO"];
const BLEND = 1.4;
export function stateAt(t: number): {st: S; s: Scene; lt: number} {
  const sc = TL1.scenes;
  const i = Math.max(0, sc.findIndex((x) => t >= x.start && t < x.end));
  const s = t >= TL1.total ? sc[sc.length - 1] : sc[i];
  const lt = t - s.start;
  let st = scene(s, lt);
  const j = sc.indexOf(s);
  if (j > 0 && lt < BLEND) {
    const ps = sc[j - 1];
    const a = scene(ps, ps.end - ps.start);
    if (a.homeO < 0.5 && st.homeO > 0.5) a.homeY = st.homeY;
    if (st.homeO < 0.5 && a.homeO > 0.5) st.homeY = a.homeY - 9 * smooth(lt / BLEND);
    const moved = Math.abs(a.unit[0] - st.unit[0]) > 0.5 || Math.abs(a.unit[2] - st.unit[2]) > 0.5;
    if (st.unitO < 0.01 || moved) st.unit = a.unit;
    if (a.unitO < 0.01) a.unit = st.unit;
    const tmoved = Math.abs(a.tank[0] - st.tank[0]) > 0.5;
    const tb = st.tank;
    if (st.tankO < 0.01 || tmoved) st.tank = a.tank; if (a.tankO < 0.01) a.tank = st.tank;
    const k = smooth(lt / BLEND);
    const out = mix(a, st, k);
    const ko = clamp(1 - 2 * k), ki = clamp(2 * k - 1);
    const sb = scene(s, lt);
    for (const key of SEQ) {
      const av = (a as any)[key], bv = (sb as any)[key];
      out[key] = Array.isArray(av) ? av.map((v: number, q: number) => v * ko + bv[q] * ki) : av * ko + bv * ki;
    }
    if (moved || tmoved) {
      if (moved) { out.unit = k < 0.5 ? a.unit : sb.unit; out.unitO = k < 0.5 ? a.unitO * ko : sb.unitO * ki; }
      if (tmoved) { out.tank = k < 0.5 ? a.tank : tb; out.tankO = k < 0.5 ? a.tankO * ko : sb.tankO * ki; }
    }
    st = out;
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
