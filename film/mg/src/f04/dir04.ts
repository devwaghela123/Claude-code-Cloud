/* Film 04 director: "See the heat." Each scene returns a full state; scene changes crossfade the camera, stage objects leave
   before others arrive. The thermal camera is a sweep (therm 0..1): a scan line crosses the frame and leaves the ironbow
   thermal image behind it; sweeping back returns to the normal view. Visual beats land on spoken words (at()). */
import * as THREE from "three";
import {Scene} from "../ui";
import {clamp, smooth, ease, lerp} from "../world/kit";
import tl from "./timeline04.json";
import {YARD, YS, ESTATE_X, HEAVY_X} from "./plant";

export const TL4 = tl as {total: number; scenes: Scene[]};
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

export const STUDIO = new THREE.Vector3(0, 0, 70);         // the machine on its own, far in front of the plant
export const ESTATE_Z = -70;                                // the industrial estate, far behind it
export const METER_AT = [3.6, 0, 11.0], GENSET_AT = [8.8, 0, 11.9], CAR_AT = [-9.2, 0, 18.6];
export const FRIDGE_AT = [STUDIO.x - 10, 0, STUDIO.z];
export const MODELS7 = [[-4.2, 0.55], [-2.95, 0.65], [-1.6, 0.75], [-0.1, 0.85], [1.45, 0.95], [3.1, 1.05], [4.9, 1.15]] as const;

export type S = {
  cam: number[]; sky: number; dark: number; therm: number; night: number;
  shedO: number; cut: number; insideO: number; chillerO: number; plume: number; boilerO: number; flue: number;
  unitO: number; unit: number[]; tankO: number; tank: number[]; fill: number;
  pipesO: number; chillF: number; hotF: number; wash: number; showers: number; air: number;
  cycleO: number; gasF: number; waterF: number; models7: number[];
  meterO: number; gensetO: number; carO: number; estateO: number; heavyO: number; blink: number; signal: number;
  fridgeO: number; ideaO: number; ideaF: number; procHeat: number; hotHeat: number; ledsO: number;
};
const BASE: S = {
  cam: [30, 9, 34, 0, 3, 0, 30], sky: 1, dark: 0, therm: 0, night: 0,
  shedO: 0, cut: 0, insideO: 0, chillerO: 0, plume: 0, boilerO: 0, flue: 0,
  unitO: 0, unit: [0, 0, 0, 1, 0], tankO: 0, tank: [0, 0, 0, 1], fill: 0.7,
  pipesO: 0, chillF: 0, hotF: 0, wash: 0, showers: 0, air: 0,
  cycleO: 0, gasF: 0, waterF: 0, models7: [0, 0, 0, 0, 0, 0, 0],
  meterO: 0, gensetO: 0, carO: 0, estateO: 0, heavyO: 0, blink: 0, signal: 0,
  fridgeO: 0, ideaO: 0, ideaF: 0, procHeat: 0.55, hotHeat: 0.45, ledsO: 0,
};
const IN = (lt: number, a: number, d = 0.9) => ease((lt - a) / d);
const OUT = (lt: number, a: number, d = 0.6) => 1 - smooth((lt - a) / d);
const SWEEP = (lt: number, a: number, d = 1.3) => clamp((lt - a) / d);          // the scan line crosses in d seconds
const camLerp = (a: number[], b: number[], k: number) => a.map((v, i) => lerp(v, b[i], k));
export const UNIT_YARD = [YARD.unit.x, 0, YARD.unit.z, YS, 0];
export const TANK_YARD = [YARD.tank.x, 0, YARD.tank.z, YS];
const plantOld = (st: S) => { st.shedO = 1; st.chillerO = 1; st.boilerO = 1; st.plume = 0.7; st.flue = 0.7; };
const plantNew = (st: S) => { st.shedO = 1; st.unitO = 1; st.unit = [...UNIT_YARD]; st.tankO = 1; st.tank = [...TANK_YARD]; st.pipesO = 1; };

function scene(s: Scene, lt: number): S {
  const st: S = JSON.parse(JSON.stringify(BASE));
  const end = s.end - s.start;
  const p = clamp(lt / end);
  const A = (w: string | string[], frac = 0, li = -1, n = 0) => at(s, w, frac, li, n);
  switch (s.name) {
    case "open": {           // dusk; the plant, from the road, slowly closer
      plantOld(st); st.plume = 0.25; st.flue = 0.3;
      st.cam = camLerp([34, 7.5, 38, -1, 3.2, 0, 30], [26, 6.2, 30, -0.5, 3.6, 0, 30], smooth(p));
      st.sky = 0.6 + 0.4 * IN(lt, 0, 3);
      break;
    }
    case "thermal": {        // the thermal camera comes on
      plantOld(st); st.therm = SWEEP(lt, A("thermal", 0.2) - 0.3, 1.6);
      st.cam = camLerp([26, 6.2, 30, -0.5, 3.6, 0, 30], [30, 16, 30, 0, 3, 0, 32], smooth(p));
      break;
    }
    case "heatout": {        // the chiller throws its heat into the sky
      plantOld(st); st.therm = 1; st.plume = 1;
      st.cam = camLerp([31, 9, 17, 17.4, 3.4, 2.6, 32], [27, 7.5, 13, 17.4, 3.8, 2.6, 32], smooth(p));
      break;
    }
    case "boiler": {         // and the boiler makes heat again
      plantOld(st); st.therm = 1; st.flue = 1;
      st.cam = camLerp([-32, 9, 12, -17.8, 5, -3.6, 32], [-28, 8, 8, -17.8, 5.5, -3.6, 32], smooth(p));
      break;
    }
    case "twice": {          // both, from above
      plantOld(st); st.therm = 1; st.plume = 1; st.flue = 1;
      st.cam = camLerp([0, 30, 40, 0, 2.5, -1, 34], [0, 34, 36, 0, 2.5, -1, 34], smooth(p));
      break;
    }
    case "meet": {           // the machine on its own
      st.therm = 0; st.unitO = IN(lt, 0.0, 0.9); st.unit = [STUDIO.x, 0, STUDIO.z, 1.6, lerp(-0.5, -0.2, smooth(p))];
      st.cam = camLerp([3.0, 2.0, STUDIO.z + 8.0, 0, 1.15, STUDIO.z, 30], [2.4, 1.8, STUDIO.z + 7.2, 0, 1.15, STUDIO.z, 30], smooth(p));
      break;
    }
    case "fridge": {         // a fridge: cold inside, its heat pushed out of the back (thermal), then we look at the back
      const F = FRIDGE_AT, push = A("pushing", 0.1), back = A("touch", 0.0);
      st.fridgeO = IN(lt, 0.0, 0.8); st.therm = SWEEP(lt, push - 0.3, 1.2);
      const a = lerp(0.55, 2.55, smooth(clamp((lt - back + 0.8) / 2.0))), r = 4.6;
      st.cam = [F[0] + Math.sin(a) * r, 1.9, F[2] + Math.cos(a) * r, F[0], 1.0, F[2], 32];
      break;
    }
    case "idea": {           // the same idea, at factory scale: heat leaves the process, goes into the hot water (thermal)
      st.unitO = 1; st.unit = [STUDIO.x, 0, STUDIO.z, 1.6, 0]; st.tankO = 1; st.tank = [STUDIO.x - 2.6, 0, STUDIO.z + 1.3, 1.3];
      st.ideaO = IN(lt, 0.0, 0.8); st.ideaF = IN(lt, A("takes", 0.0) - 0.3, 0.8); st.therm = SWEEP(lt, A("takes", 0.0) - 0.4, 1.2);
      const k = smooth(clamp((lt - A("takes", 0.2)) / 4.0));
      st.procHeat = lerp(0.62, 0.16, k); st.hotHeat = lerp(0.45, 0.84, k); st.fill = lerp(0.2, 0.9, k);
      st.cam = camLerp([1.6, 4.4, STUDIO.z + 8.6, -1.5, 0.9, STUDIO.z, 32], [0.8, 4.0, STUDIO.z + 8.0, -1.5, 0.9, STUDIO.z, 32], smooth(p));
      break;
    }
    case "four": {           // four things from one machine
      st.therm = 0; st.unitO = 1; st.unit = [STUDIO.x, 0, STUDIO.z, 1.6, lerp(0.2, 0.4, smooth(p))];
      st.cam = camLerp([1.6, 1.8, STUDIO.z + 7.4, -1.7, 1.15, STUDIO.z, 30], [1.2, 1.7, STUDIO.z + 7.0, -1.6, 1.15, STUDIO.z, 30], smooth(p));   // machine right, the four left
      break;
    }
    case "gas": {            // only water goes in; seven models
      const v2 = lineAt(s, 1);
      st.unitO = OUT(lt, v2 - 0.4, 0.5); st.unit = [STUDIO.x, 0, STUDIO.z, 1.6, 0.35];
      st.models7 = st.models7.map((_, i) => IN(lt, v2 + 0.2 + 0.14 * i, 0.7));
      st.cam = lt < v2 - 0.2 ? camLerp([1.4, 1.7, STUDIO.z + 7.2, -1.6, 1.15, STUDIO.z, 30], [1.2, 1.6, STUDIO.z + 6.8, -1.5, 1.15, STUDIO.z, 30], smooth(lt / v2))
        : camLerp([0.35, 2.3, STUDIO.z + 13.6, 0.35, 0.85, STUDIO.z, 30], [0.35, 2.1, STUDIO.z + 12.8, 0.35, 0.85, STUDIO.z, 30], smooth(clamp((lt - v2) / (end - v2))));
      break;
    }
    case "plant": {          // your factory, opened up; AVITOR in the yard; chilled water to the process and the AHUs
      plantNew(st); st.cut = IN(lt, 0.2, 1.6); st.insideO = 1;
      st.chillF = IN(lt, A("chilled", 0.2, 0) - 0.2, 1.0); st.air = IN(lt, A("air", 0.4, 0), 1.0);
      st.cam = camLerp([-2, 31, 33, 3.5, 0, -2, 34], [1, 28, 29, 4.0, 0, -2, 34], smooth(p));
      break;
    }
    case "tank": {           // ... and the heat goes into the tank (thermal)
      plantNew(st); st.cut = 1; st.insideO = 1; st.chillF = 1; st.hotF = IN(lt, A("tank", 0.3) - 0.2, 1.0); st.air = 1;
      st.therm = SWEEP(lt, A("instead", 0.1) - 0.2, 1.3); st.fill = 0.15 + 0.8 * smooth(clamp((lt - A("tank", 0.3)) / 3.0));
      st.cam = camLerp([30, 13, 12, 15.5, 1.6, -4, 32], [26, 11, 9, 15.5, 1.8, -4, 32], smooth(p));
      break;
    }
    case "uses": {           // wash bay, CIP, canteen, showers
      plantNew(st); st.cut = 1; st.insideO = 1; st.chillF = 1; st.hotF = 1; st.air = 1; st.fill = 0.95;
      st.therm = 1 - SWEEP(lt, 0.1, 1.2); st.wash = IN(lt, A("wash", 0.3) - 0.2, 0.6); st.showers = IN(lt, A("showers", 0.3) - 0.2, 0.6);
      st.cam = camLerp([12, 15, 14, 0, 1, -3, 34], [8, 14, 13, -1, 1, -3, 34], smooth(p));
      break;
    }
    case "reheat": {         // clean rooms: overcool to dry, reheat from the same hot water
      plantNew(st); st.cut = 1; st.insideO = 1; st.chillF = 1; st.hotF = 1; st.air = 1; st.fill = 0.95; st.wash = 0.6;
      st.therm = SWEEP(lt, A("over", 0.2) - 0.2, 1.2);
      st.cam = camLerp([6.6, 4.2, 2.4, 0.8, 1.6, -6.9, 34], [5.2, 3.8, 1.6, 0.8, 1.7, -6.9, 34], smooth(p));
      break;
    }
    case "bill": {           // the meter on the front wall
      plantNew(st); st.meterO = IN(lt, 0.0, 0.9); st.night = 0.5;
      st.cam = camLerp([6.6, 2.0, 17.8, 1.6, 1.6, 11.0, 32], [6.0, 1.9, 16.8, 1.5, 1.6, 11.0, 32], smooth(p));   // the meter right, the two parts left
      break;
    }
    case "numbers": {        // the savings, by the meter
      plantNew(st); st.meterO = 1; st.night = 0.5;
      st.cam = camLerp([6.0, 1.9, 16.8, 1.5, 1.6, 11.0, 32], [6.4, 2.1, 17.6, 1.3, 1.6, 11.0, 32], smooth(p));
      break;
    }
    case "travel": {         // the car, parked by the office (it doesn't move: the map shows the drive)
      plantNew(st); st.carO = IN(lt, 0.0, 0.9); st.night = 0.6;
      const a = lerp(-0.55, -0.15, smooth(p)), r = 7.8;
      st.cam = [CAR_AT[0] + Math.sin(a) * r, 1.6, CAR_AT[2] + Math.cos(a) * r, CAR_AT[0] + 2.4, 0.75, CAR_AT[2], 30];   // the car left, the map card right
      break;
    }
    case "data": {           // the estate from above
      st.estateO = IN(lt, 0.0, 1.0); st.heavyO = 1; st.night = 0.8;
      st.cam = camLerp([-10, 46, ESTATE_Z + 52, 6, 0, ESTATE_Z, 36], [8, 42, ESTATE_Z + 46, 10, 0, ESTATE_Z, 36], smooth(p));
      break;
    }
    case "proof": {          // the fit test, over the estate at night (the chart is in the type layer)
      st.estateO = 1; st.heavyO = 1; st.night = 0.9; st.dark = 0.55; st.ledsO = 1;
      st.cam = camLerp([8, 42, ESTATE_Z + 46, 10, 0, ESTATE_Z, 36], [20, 38, ESTATE_Z + 40, 16, 0, ESTATE_Z, 36], smooth(p));
      break;
    }
    case "people": {         // every factory has people: cool floor, hot water at the canteen and showers, warm air in winter
      plantNew(st); st.cut = 1; st.insideO = 1; st.chillF = 1; st.hotF = 1; st.air = 1; st.fill = 0.9;
      st.wash = 0.6; st.showers = IN(lt, A("showers", 0.2) - 0.3, 0.6);
      st.cam = camLerp([-2, 18, 18, -4, 1, -1, 34], [-5, 16, 16, -5, 1, -1, 34], smooth(p));
      break;
    }
    case "notfit": {         // steel, cement, glass: far above 55 °C (thermal: white-hot)
      st.estateO = 1; st.heavyO = 1; st.night = 0.8; st.therm = SWEEP(lt, A("steel", 0.0) - 0.3, 1.1);
      st.cam = camLerp([HEAVY_X[1] - 6, 6, ESTATE_Z + 34, HEAVY_X[1], 6, ESTATE_Z, 34], [HEAVY_X[1] - 3, 5, ESTATE_Z + 30, HEAVY_X[1], 6, ESTATE_Z, 34], smooth(p));
      break;
    }
    case "fits": {           // every other plant on the road: AVITOR fits
      st.estateO = 1; st.heavyO = 1; st.night = 0.85; st.ledsO = 1;
      st.cam = camLerp([ESTATE_X[2], 7, ESTATE_Z + 26, ESTATE_X[5], 2.0, ESTATE_Z, 34], [ESTATE_X[4], 6, ESTATE_Z + 24, ESTATE_X[7], 2.0, ESTATE_Z, 34], smooth(p));
      break;
    }
    case "win": {            // safe mode, flagged, one team
      plantNew(st); st.night = 0.6; st.blink = IN(lt, A("attention", 0.4) - 0.1, 0.4); st.signal = IN(lt, A("notified", 0.2) - 0.1, 0.6);
      st.cam = camLerp([27, 4.4, 6, 18.2, 2.2, -3.5, 32], [25, 4.0, 3.5, 18.2, 2.4, -3.5, 32], smooth(p));
      break;
    }
    case "close": {
      plantNew(st); st.night = 1; st.plume = 0; st.therm = 0;
      st.cam = camLerp([30, 12, 32, 0, 2, -1, 30], [40, 18, 42, 0, 1.5, -1, 30], smooth(p));
      st.dark = 0.95 * IN(lt, lineAt(s, 1) + 2.2, 1.2);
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
const SEQ = ["unitO", "tankO", "cycleO", "fridgeO", "ideaO", "models7", "meterO", "gensetO", "carO", "estateO", "heavyO", "shedO", "chillerO", "boilerO", "insideO", "pipesO"];
const BLEND = 1.2;
export function stateAt(t: number): {st: S; s: Scene; lt: number} {
  const sc = TL4.scenes;
  const i = Math.max(0, sc.findIndex((x) => t >= x.start && t < x.end));
  const s = t >= TL4.total ? sc[sc.length - 1] : sc[i];
  const lt = t - s.start;
  let st = scene(s, lt);
  const j = sc.indexOf(s);
  if (j > 0 && lt < BLEND) {
    const ps = sc[j - 1];
    const a = scene(ps, ps.end - ps.start);
    const k = smooth(lt / BLEND);
    const far = Math.hypot(a.cam[3] - st.cam[3], a.cam[5] - st.cam[5]) > 30;       // a jump to another place: cut through black
    const out = mix(a, st, k);
    if (far) { out.cam = k < 0.5 ? a.cam : st.cam; out.dark = Math.max(out.dark, 1 - Math.abs(2 * k - 1)); }
    const ko = clamp(1 - 2 * k), ki = clamp(2 * k - 1);
    const one = (x: number, y: number) => (x > 0.05 && y > 0.05 ? x + (y - x) * k : x * ko + y * ki);
    for (const key of SEQ) {
      const av = (a as any)[key], bv = (st as any)[key];
      out[key] = Array.isArray(av) ? av.map((v: number, q: number) => one(v, bv[q])) : one(av, bv);
    }
    const moved = Math.abs(a.unit[0] - st.unit[0]) > 0.5 || Math.abs(a.unit[2] - st.unit[2]) > 0.5;
    if (moved) { out.unit = k < 0.5 ? a.unit : st.unit; }
    else if (st.unitO < 0.01) out.unit = a.unit; else if (a.unitO < 0.01) out.unit = st.unit;
    const tm = Math.abs(a.tank[0] - st.tank[0]) > 0.5;
    if (tm || st.tankO < 0.01) out.tank = k < 0.5 || st.tankO < 0.01 ? a.tank : st.tank; else if (a.tankO < 0.01) out.tank = st.tank;
    out.therm = st.therm; if (a.therm > 0.5 && st.therm < 0.01) out.therm = 1 - SWEEP(lt, 0.0, 1.0);   // sweep back to normal
    st = out;
  }
  return {st, s, lt};
}

const pc = new THREE.PerspectiveCamera(30, 1280 / 720, 0.1, 400);
export function project(cam: number[], x: number, y: number, z: number): [number, number] {
  pc.fov = cam[6]; pc.position.set(cam[0], cam[1], cam[2]); pc.lookAt(cam[3], cam[4], cam[5]);
  pc.updateProjectionMatrix(); pc.updateMatrixWorld();
  const v = new THREE.Vector3(x, y, z).project(pc);
  return [(v.x + 1) / 2 * 1280, (1 - v.y) / 2 * 720];
}
