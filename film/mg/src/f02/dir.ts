/* Film 02 v3.1 director: for every moment, what the world looks like. Each scene returns a full state from the base.
   A scene change crossfades the camera and the venue, but stage objects (VRF, bars, phone, places...) go out first
   and come in after: nothing morphs into anything else. Visual beats land on spoken words (at()). */
import * as THREE from "three";
import {Scene} from "../ui";
import {clamp, smooth, ease, lerp} from "../world/kit";
import tl from "./timeline02.json";
import {UNIT_AT, TANK_AT, YS} from "./spa";

export const TL2 = tl as {total: number; scenes: Scene[]};

/* scene-local time of a spoken word: searches every line of the scene (or line `li`), nth match of any spelling.
   Falls back to a fraction of line `li` (default the first). */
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
export const lineEnd = (s: Scene, i: number) => s.vo[i].start - s.start + s.vo[i].dur;

export type S = {
  cam: number[]; sky: number; dark: number; pool: number;
  unit: number[]; unitO: number; spin: number; led: number; blink: number; sweep: number;
  tank: number[]; tankO: number; fill: number; loopO: number;
  tokO: number; tokS: number[];
  venueY: number; venueO: number; lift: number[]; turn: number[]; dimOthers: number; lights: number;
  cool: number[]; warm: number[]; water: number[]; people: number;
  xray: number; yardR: number; spineR: number; localR: number; chillO: number; hotO: number; onlyWater: number;
  fault: number; signal: number;
  vrfO: number; vent: number; heatersO: number; heatersHot: number;
  barsO: number; barL: number; barR: number; ghost: number;
  millO: number; belt: number;
  phoneO: number; phoneS: number; press: number; phoneY: number;
  placesO: number[]; units7: number[]; night: number;
};
const Z7 = [0, 0, 0, 0, 0, 0, 0];
const ON7 = [1, 1, 1, 1, 1, 1, 1];
const WARM7 = [0, 0, 0, 1, 1, 0, 0], WATER7 = [0, 1, 0, 0, 0, 0, 1];
const BASE: S = {
  cam: [3, 1.4, 5, 0, 0.7, 0, 30], sky: 1, dark: 0, pool: 1,
  unit: [0, 0, 0, 1, 0], unitO: 0, spin: 1, led: 0, blink: 0, sweep: -1,
  tank: [TANK_AT.x, 0, TANK_AT.z, YS], tankO: 0, fill: 0.8, loopO: 0,
  tokO: 0, tokS: [0, 0, 0],
  venueY: -9, venueO: 0, lift: [...Z7], turn: [...Z7], dimOthers: 0, lights: 0.8,
  cool: [...Z7], warm: [...Z7], water: [...Z7], people: 0,
  xray: 0, yardR: 0, spineR: 0, localR: 0, chillO: 0, hotO: 0, onlyWater: 0,
  fault: 0, signal: 0,
  vrfO: 0, vent: 0, heatersO: 0, heatersHot: 0,
  barsO: 0, barL: 0, barR: 0, ghost: 0,
  millO: 0, belt: 0,
  phoneO: 0, phoneS: 0, press: 0, phoneY: 0,
  placesO: [0, 0, 0, 0], units7: [...Z7], night: 0,
};
export const UNIT_YARD = [UNIT_AT.x, 0, UNIT_AT.z, YS, Math.PI];
export const STUDIO_UNIT = [-0.2, 0, 0, 1, 0.3];
export const STUDIO_TANK = [-1.5, 0, 0.05, 1];
const IN = (lt: number, a: number, d = 0.9) => ease((lt - a) / d);         // 0 -> 1 from a over d
const OUT = (lt: number, a: number, d = 0.6) => 1 - smooth((lt - a) / d);  // 1 -> 0 from a over d
const camLerp = (a: number[], b: number[], k: number) => a.map((v, i) => lerp(v, b[i], k));
const WIDE = [15.0, 15.5, 20.0, 0.3, -0.2, -0.9, 31];
export const LIFT = (front: boolean) => ({y: 4.0, z: front ? 4.2 : 5.2});   // a dissected room rises and comes forward
const venueOn = (st: S) => { st.venueY = 0; st.venueO = 1; st.unit = [...UNIT_YARD]; st.unitO = 1; st.tankO = 1; };
const allOn = (st: S) => { st.cool = [...ON7]; st.warm = [...WARM7]; st.water = [...WATER7]; };
const services = (st: S, x = 0.35, o = 0.8) => { st.xray = x; st.spineR = 1; st.localR = 1; st.yardR = 1; st.chillO = o; st.hotO = o; };

function lifted(st: S, s: Scene, lt: number, end: number, idx: number, turn: number) {
  venueOn(st); allOn(st); services(st);
  const up = IN(lt, 0.2, 1.8);
  st.lift[idx] = up; st.turn[idx] = turn * smooth(clamp((lt - 0.6) / (end - 0.6))) * up;
  st.dimOthers = up;
  void s;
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
    case "venue": {
      venueOn(st);
      st.venueY = lerp(-4.5, 0, ease(lt / 2.4));
      st.cam = camLerp([10.5, 9.5, 14.5, 0.5, 0.4, -2.5, 32], WIDE, smooth(clamp(lt / 6)));
      st.cam[0] += -1.5 * smooth(p);
      const same = A("same", 0.85, 1);
      st.cool = ON7.map(() => IN(lt, A("cool", 0.7, 1) - 0.1, 1.0)); st.warm = WARM7.map((v) => v * IN(lt, A("hot", 0.78, 1), 1.0));
      st.water = WATER7.map((v) => v * IN(lt, A("hot", 0.78, 1) + 0.2, 1.0));
      void same;
      break;
    }
    case "yard": {
      venueOn(st); allOn(st);
      st.cam = camLerp([14.5, 8.0, -18.0, 5.6, 1.0, -6.9, 30], [11.2, 4.6, -14.2, 5.6, 1.1, -7.0, 30], smooth(p));
      st.fill = 0.55 + 0.3 * p;
      break;
    }
    case "pipes": {
      venueOn(st);
      st.cam = camLerp([9.5, 18.5, 12.5, 0.8, 1.2, -2.2, 33], [5.0, 19.5, 14.0, 0.2, 1.2, -1.6, 33], smooth(p));
      st.xray = IN(lt, 0, 1.2);
      const ch = A("chilled", 0.2), ho = A("hot", 0.62);
      st.yardR = IN(lt, 0.4, 2.0); st.spineR = IN(lt, ch - 0.2, 2.2); st.localR = IN(lt, ch + 1.0, 2.2);
      st.chillO = IN(lt, ch - 0.3, 0.6); st.hotO = IN(lt, ho - 0.2, 0.6);
      st.cool = ON7.map(() => IN(lt, A("ceiling", 0.4) - 0.1, 1.2)); st.warm = WARM7.map((v) => v * IN(lt, A("floor", 0.95), 1.2));
      st.water = [0, IN(lt, A("basin", 0.8) - 0.1, 1.0), 0, 0, 0, 0, IN(lt, A("shower", 0.88) - 0.1, 1.0)];
      st.lights = 0.55;
      break;
    }
    case "salon": {
      lifted(st, s, lt, end, 1, 0.6);
      const c = [-0.8, 5.1, 2.98 + 4.2];
      st.cam = camLerp([c[0] + 6.0, c[1] + 7.5, c[2] + 9.0, c[0], c[1] + 0.2, c[2], 34], [c[0] + 3.0, c[1] + 7.2, c[2] + 10.0, c[0] + 0.1, c[1] + 0.2, c[2], 34], smooth(p));
      break;
    }
    case "liters": {
      // studio: AVITOR, its tank and the red loop between them; the tank fills as the voice says the figure
      st.unitO = 1; st.unit = [...STUDIO_UNIT]; st.tankO = 1; st.tank = [...STUDIO_TANK]; st.loopO = 1;
      const n = A(["570", "five", "hundred"], 0.3, 0);
      st.fill = 0.08 + 0.86 * smooth(clamp((lt - n + 0.2) / 2.2));
      st.cam = camLerp([1.7, 1.55, 5.2, 0.3, 0.75, 0, 32], [1.4, 1.45, 4.9, 0.3, 0.72, 0, 32], smooth(p));
      break;
    }
    case "treat": {
      lifted(st, s, lt, end, 4, -0.55);
      const c = [-3.9, 5.0, -2.975 + 5.2];
      st.cam = camLerp([c[0] - 6.0, c[1] + 7.6, c[2] + 8.0, c[0], c[1] + 0.2, c[2], 34], [c[0] - 3.0, c[1] + 7.4, c[2] + 9.0, c[0], c[1] + 0.2, c[2], 34], smooth(p));
      break;
    }
    case "gym": {
      lifted(st, s, lt, end, 2, 0.5);
      const cl = A("class", 0.25), cool = A("cool", 0.55);
      st.people = IN(lt, cl - 0.2, 0.8) * OUT(lt, cool + 0.6, 1.2);
      st.cool[2] = IN(lt, cool - 0.1, 1.0);
      const c = [5.8, 5.1, 2.98 + 4.2];
      st.cam = camLerp([c[0] + 6.0, c[1] + 7.5, c[2] + 9.0, c[0], c[1] + 0.2, c[2], 34], [c[0] + 2.6, c[1] + 7.2, c[2] + 10.2, c[0] - 0.2, c[1] + 0.2, c[2], 34], smooth(p));
      break;
    }
    case "treadmill": {
      st.millO = 1; st.belt = lt;
      st.cam = camLerp([2.6, 1.7, 4.3, 0.85, 0.75, 0, 32], [2.0, 1.55, 4.0, 0.85, 0.72, 0, 32], smooth(p));
      break;
    }
    case "showers": {
      lifted(st, s, lt, end, 6, 0.45);
      const c = [5.8, 5.0, -2.975 + 5.2];
      st.cam = camLerp([c[0] + 6.5, c[1] + 7.2, c[2] + 8.5, c[0], c[1] + 0.2, c[2], 34], [c[0] + 3.0, c[1] + 7.0, c[2] + 9.6, c[0], c[1] + 0.2, c[2], 34], smooth(p));
      break;
    }
    case "together": {
      venueOn(st); allOn(st); services(st, 0.2, 0.6);
      st.cam = camLerp([13.5, 12.0, 18.5, 0, 0.6, -1.4, 30], [17.0, 13.5, 16.0, 0, 0.6, -1.8, 30], smooth(p));
      break;
    }
    case "vrf": {
      const twin = A("twin", 0.9, 0), vrf = A("vrf", 0.05, 1), thr = A("throws", 0.4, 1), sec = A("second", 0.25, 2), pay = A("pay", 0.1, 3);
      st.vrfO = IN(lt, Math.min(twin, vrf) - 0.5, 0.9); st.heatersO = IN(lt, twin - 0.2, 0.9);
      st.heatersO *= lt < vrf - 0.3 || lt > sec - 0.3 ? 1 : 0.35 + 0.65 * OUT(lt, vrf - 0.3, 0.5);  // while the VRF talks, the heaters step back
      st.vent = IN(lt, thr - 0.2, 0.9);
      st.heatersHot = IN(lt, sec + 0.4, 0.8);
      const ang = lerp(-0.85, 0.55, smooth(p)), r = 7.6;
      st.cam = [0.2 + Math.sin(ang) * r, 2.2 + 0.4 * Math.sin(p * 3.1), Math.cos(ang) * r, 0.25, 0.85, 0, 32];
      void pay;
      break;
    }
    case "power": {
      const both = A("both", 0.3, 0), v2 = lineAt(s, 1);
      st.barsO = OUT(lt, v2 - 0.5, 0.5);
      st.barL = IN(lt, 0.2, 1.2); st.barR = IN(lt, both - 0.1, 1.2); st.ghost = IN(lt, A(["40", "forty"], 0.7, 0) - 0.1, 0.8);
      st.cam = [0, 1.7, 9.2, 0, 1.35, 0, 32];
      if (lt > v2 - 0.1) {            // the spa again, everything running at once, at night
        venueOn(st); allOn(st); st.night = 0.6; st.lights = 1.0;
        st.venueY = lerp(-4.5, 0, ease((lt - v2 + 0.1) / 1.8));
        const k = smooth(clamp((lt - v2) / (end - v2)));
        st.cam = camLerp([14.5, 13.0, 19.0, 0.2, -0.2, -1.0, 31], [17.5, 14.5, 17.0, 0.2, -0.2, -1.2, 31], k);
      }
      break;
    }
    case "fault": {
      venueOn(st); allOn(st); services(st, 0.55, 0.85);
      st.cam = camLerp([2.0, 13.0, 13.5, -3.2, 0.6, -2.4, 32], [-0.5, 11.5, 12.0, -3.6, 0.6, -2.8, 32], smooth(p));
      st.fault = IN(lt, A("attention", 0.45, 0) - 0.1, 0.7);
      st.cool[4] = 1 - st.fault; st.warm[4] = 1 - st.fault;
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
    case "fits": {
      const t7 = lineAt(s, 1);
      ["day", "salons", "gyms", "hotel"].forEach((w, i) => { st.placesO[i] = IN(lt, A(w, 0.2 * i, 0) - 0.15, 0.9) * OUT(lt, t7 - 0.5, 0.5); });
      st.units7 = st.units7.map((_, i) => IN(lt, t7 + 0.1 + 0.15 * i, 0.7));
      st.cam = lt < t7 - 0.05 ? camLerp([0, 4.2, 15.6, 0, 1.6, 0, 32], [0, 3.9, 14.8, 0, 1.5, 0, 32], smooth(lt / t7))
        : camLerp([0, 2.0, 10.5, 0, 0.85, 0, 30], [0, 1.8, 9.8, 0, 0.8, 0, 30], smooth(clamp((lt - t7) / (end - t7))));
      break;
    }
    case "omt": {
      const v2 = lineAt(s, 1);
      st.dark = 1 - IN(lt, v2 - 0.3, 1.2) * 0.6;
      if (lt > v2 - 0.6) { venueOn(st); st.venueY = lerp(-3, 0, ease((lt - v2 + 0.6) / 1.6)); }
      st.xray = 1; st.yardR = 1; st.spineR = 1; st.localR = 1; st.chillO = 1; st.hotO = 1; st.onlyWater = IN(lt, A("only", 0.8, 1), 1.0);
      st.cam = camLerp([8.0, 17.0, 13.0, 0.4, 1.0, -2.0, 33], [5.5, 17.8, 14.0, 0.2, 1.0, -1.8, 33], smooth(p));
      break;
    }
    case "close": {
      venueOn(st); allOn(st);
      st.night = 1; st.lights = 1.0;
      st.cam = camLerp([14.0, 9.5, 18.0, 0, 0.8, -1.4, 30], [20.0, 15.0, 25.0, 0, 0.4, -1.6, 30], smooth(p));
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
/* stage objects never crossfade into each other: the old one is gone before the new one arrives */
const SEQ = ["vrfO", "heatersO", "vent", "barsO", "millO", "phoneO", "placesO", "units7", "tokO", "loopO"];
const BLEND = 1.4;
/* the 10 s recap: AVITOR and its tank centre stage, the camera drifting in slowly; everything else is type */
export function recapState(t: number): S {
  const st: S = JSON.parse(JSON.stringify(BASE));
  const k = smooth(clamp(t / 10));
  st.unitO = clamp(t / 0.8); st.unit = [...STUDIO_UNIT];
  st.tankO = st.unitO; st.tank = [...STUDIO_TANK]; st.fill = 0.85; st.loopO = st.unitO;
  st.cam = camLerp([-0.75, 1.35, 6.6, -0.75, 0.85, 0, 32], [-0.6, 1.3, 6.1, -0.75, 0.85, 0, 32], k);
  return st;
}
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
    if (a.venueO < 0.5 && st.venueO > 0.5) a.venueY = st.venueY;
    if (st.venueO < 0.5 && a.venueO > 0.5) st.venueY = a.venueY - 9 * smooth(lt / BLEND);
    // the unit and tank: if they change place (yard <-> studio), fade out and in rather than fly
    const moved = Math.abs(a.unit[0] - st.unit[0]) > 0.5 || Math.abs(a.unit[2] - st.unit[2]) > 0.5;
    if (st.unitO < 0.01 || moved) { const b = st.unit; st.unit = a.unit; if (moved) { (st as any)._unitB = b; } }
    if (a.unitO < 0.01) a.unit = st.unit;
    const tmoved = Math.abs(a.tank[0] - st.tank[0]) > 0.5;
    const tb = st.tank;
    if (st.tankO < 0.01 || tmoved) st.tank = a.tank; if (a.tankO < 0.01) a.tank = st.tank;
    const k = smooth(lt / BLEND);
    const out = mix(a, st, k);
    const ko = clamp(1 - 2 * k), ki = clamp(2 * k - 1);
    for (const key of SEQ) {
      const av = (a as any)[key], bv = (scene(s, lt) as any)[key];
      out[key] = Array.isArray(av) ? av.map((v: number, q: number) => v * ko + bv[q] * ki) : av * ko + bv * ki;
    }
    if (moved || tmoved) {
      const sb = scene(s, lt);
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
