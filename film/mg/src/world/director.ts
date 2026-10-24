/* The director: for every moment of the keynote, what the world looks like.
   Each scene returns a full state; scene changes blend the previous scene's last state into the next (1.2 s). */
import * as THREE from "three";
import {TL, Scene, wt, beat} from "../ui";
import {clamp, smooth, ease, lerp} from "./kit";

export type S = {
  cam: number[];                // px py pz tx ty tz fov
  pool: number;                 // floor light pool strength
  house: number; houseY: number;
  cool: number[]; warm: number[]; // room tints [living, kitchen, bed, bath]
  night: number;                // windows glow
  ac: number; acSpin: number; heatIn: number; plume: number;
  geyser: number; geyserHot: number; meter: number; meterRate: number; cableG: number; cableA: number;
  coolMotes: number; riseMotes: number; shower: number; tap: number;
  unit: number[]; unitO: number; unitSpin: number; sweep: number; led: number; ledBlink: number;
  tank: number[]; tankO: number; fill: number;
  sup: number; supO: number; ret: number; retO: number; hot: number; hotO: number; out: number; outO: number; water: number; flowSpd: number;
  tok: number[]; tokO: number; tokS: number[];    // 3 tokens: x y z ×3, scales ×3
  loops: number;                // hero ribbons around the unit
  showers: number; showersK: number;
  cols: number; colL: number; colR: number; ghost: number;
  rings: number; ringF: number[];
  sky: number; dayPhase: number; rain: number; snow: number; sunny: number;
  vrf: number; vrfLine: number; cmpUnit: number; cmp: number[];   // 6 AVITOR outputs
  bld: number[]; units5: number[];
  three: number; threeRise: number;
  dark: number;                 // global darkness (one more thing)
  xray: number;                 // dim the clay so the flows carry the story
  heat: number; warmMotes: number;                  // heater mode: supply runs warm, warm air falls from the cassettes
  floorH: number; poolB: number; poolH: number; showerB: number; cabinB: number; site: number[];   // the estate (build 0..1, heat, lines)
  homes: number[];              // flat, bungalow, villa, row houses, penthouse
  roomCool: number[]; roomWarm: number[]; supWarm: number[]; tapHot: number;   // per cassette [living, kitchen, bedroom]: a home running everything at once
};

const Z6 = [0, 0, 0, 0, 0, 0];
const BASE: S = {
  cam: [7, 4.6, 13.5, 0, 3.4, 0, 32], pool: 1, house: 0, houseY: 0, cool: [0, 0, 0, 0], warm: [0, 0, 0, 0], night: 0,
  ac: 0, acSpin: 0, heatIn: 0, plume: 0, geyser: 0, geyserHot: 0, meter: 0, meterRate: 0, cableG: 0, cableA: 0,
  coolMotes: 0, riseMotes: 0, shower: 0, tap: 0,
  unit: [0, 0, 0, 2.2, 0], unitO: 0, unitSpin: 1, sweep: 0, led: 0, ledBlink: 0,
  tank: [-0.9, 6.1, -1.0, 1.35], tankO: 0, fill: 0,
  sup: 0, supO: 0, ret: 0, retO: 0, hot: 0, hotO: 0, out: 0, outO: 0, water: 0, flowSpd: 1.2,
  tok: [-2.8, 1.35, 0, 0, 1.35, 0, 2.8, 1.35, 0], tokO: 0, tokS: [0, 0, 0],
  loops: 0, showers: 0, showersK: 0, cols: 0, colL: 0, colR: 0, ghost: 0, rings: 0, ringF: [0, 0, 0],
  sky: 1, dayPhase: 0.7, rain: 0, snow: 0, sunny: 0,
  vrf: 0, vrfLine: 0, cmpUnit: 0, cmp: [...Z6], bld: [...Z6], units5: [0, 0, 0, 0, 0, 0], three: 0, threeRise: 0, dark: 0, xray: 0,
  heat: 0, warmMotes: 0, floorH: 0, poolB: 0, poolH: 0, showerB: 0, cabinB: 0, site: [0, 0, 0], homes: [0, 0, 0, 0, 0],
  roomCool: [0, 0, 0], roomWarm: [0, 0, 0], supWarm: [0, 0, 0], tapHot: 0,
};
export const ROOF_UNIT = [1.45, 6.1, -1.0, 1.9, 0];
const HOUSE_CAM = [10.6, 6.6, 21.0, 0.3, 4.15, 0, 30];
const XRAY_CAM = [8.6, 6.4, 19.6, 0.15, 4.75, 0, 30];
export const HOME_X = [-7.4, -3.7, 0, 3.7, 7.4];
const HOUSE_LOW = [10.6, 6.9, 21.8, 0.3, 5.15, 0, 30];   // house sits lower: room for two title lines

const on = (t: number, t0: number, d = 0.8) => ease((t - t0) / d);
const sm = (t: number, t0: number, d = 0.8) => smooth((t - t0) / d);
const camLerp = (a: number[], b: number[], k: number) => a.map((v, i) => lerp(v, b[i], k));

function scene(s: Scene, t: number): S {
  const st: S = JSON.parse(JSON.stringify(BASE));
  const d = s.end - s.start;
  const p = clamp(t / d);
  const W = (w: string | string[], fb: number, n = 0) => wt(s, w, fb, n);
  switch (s.name) {
    case "intro": {
      st.house = sm(t, 0.2, 1.4); st.houseY = -0.6 * (1 - ease(t / 2.0));
      st.pool = sm(t, 0, 1.6);
      st.cam = camLerp([15.0, 4.4, 25.5, 0.2, 3.9, 0, 28], HOUSE_CAM, smooth(t / d));
      const c = W("cool", 0.5), h = W("hot", 0.75);
      st.cool = [0.22, 0.16, 0.22, 0].map((v) => v * sm(t, c - 0.1, 1.0));
      st.coolMotes = sm(t, c - 0.3, 0.8);
      st.shower = sm(t, h, 0.6); st.warm = [0, 0, 0, 0.26 * sm(t, h, 1.0)];
      break;
    }
    case "waste": {
      // an AC moves no room air outside: it cools the rooms while its outdoor unit heats the air outside (the warm plume)
      st.house = 1; st.ac = sm(t, W("two", 0.15) - 0.2, 0.7); st.geyser = sm(t, W("separate", 0.2), 0.7);
      const cool = W("cools", 0.46), out = W("outdoor", 0.68), heats = W("heats", 0.79);
      st.cool = [0.12, 0.1, 0.12, 0].map((v) => v * (1 + 1.2 * sm(t, cool - 0.1, 0.9)));
      st.coolMotes = sm(t, cool, 0.9);
      st.heatIn = 0; st.acSpin = 1 + 4 * sm(t, cool - 0.2, 1.2);
      st.plume = sm(t, heats - 0.4, 0.9);
      void out;
      st.cam = camLerp(HOUSE_CAM, [13.6, 7.0, 11.0, 2.2, 4.7, 0.2, 30], smooth((t - 0.6) / (d - 0.6)));
      break;
    }
    case "twice": {
      st.house = 1; st.ac = 1; st.geyser = 1; st.acSpin = 5; st.cool = [0.1, 0.08, 0.1, 0]; st.plume = 1 - sm(t, 1.5, 1.5); st.heatIn = 1 - sm(t, 1.2, 1.2);
      const burn = W("burns", 0.22), again = W("again", 0.6), pay = W("pay", 0.85);
      st.geyserHot = sm(t, burn - 0.2, 0.6); st.meter = sm(t, burn - 0.4, 0.6);
      st.cableG = sm(t, burn - 0.2, 1.0); st.cableA = sm(t, pay - 0.5, 0.8);
      st.meterRate = 1 + 3 * sm(t, pay - 0.4, 0.8);
      st.shower = sm(t, again - 0.3, 0.6); st.warm = [0, 0, 0, 0.2 * st.shower];
      const close = [3.2, 5.5, 7.8, 0.6, 4.6, -0.8, 32], back = [9.6, 6.2, 17.0, 1.2, 4.4, 0.3, 30];
      st.cam = camLerp(camLerp([13.6, 7.0, 11.0, 2.2, 4.7, 0.2, 30], close, smooth(t / Math.max(0.1, burn + 0.8))), back, smooth((t - pay + 0.9) / 1.6));
      break;
    }
    case "three":
    case "again": {
      st.pool = 1; st.tokO = 1;
      if (s.name === "three") {
        st.tokS = [on(t, W("cooling", 0.41) - 0.15), on(t, W("heater", 0.58) - 0.35), on(t, W(["energy", "saver"], 0.74) - 0.2)];
        st.cam = camLerp([0, 1.9, 11.5, 0, 1.3, 0, 30], [0, 1.6, 10.3, 0, 1.3, 0, 30], smooth(p));
      } else {
        const spin = t * 2.0;
        const pos: number[] = [];
        for (let i = 0; i < 3; i++) pos.push(Math.sin(spin + i * 2.094) * 2.8, 1.35, Math.cos(spin + i * 2.094) * 1.3 - 0.6);
        st.tok = pos; st.tokS = [0, 1, 2].map((i) => 0.92 + 0.12 * Math.cos(spin + i * 2.094));
        st.cam = [0, 1.7, 10.3, 0, 1.3, 0, 30];
      }
      break;
    }
    case "one": {
      st.pool = 1;
      const one = W("one", 0.55), call = W(["avitor", "avatar", "aviator"], 0.92);
      const m = smooth((t - one + 0.3) / 1.0);
      const spin = t * (2.0 + 4 * m);
      st.tokO = 1 - sm(t, one + 0.5, 0.35);
      const pos: number[] = [];
      for (let i = 0; i < 3; i++) pos.push(Math.sin(spin + i * 2.094) * 2.8 * (1 - m), 1.35, (Math.cos(spin + i * 2.094) * 1.3 - 0.6) * (1 - m));
      st.tok = pos; st.tokS = [0, 1, 2].map(() => 1 - 0.5 * m);
      const u = ease((t - one - 0.35) / 1.4);
      st.unitO = u; st.unit = [0, -0.4 * (1 - u), 0, 2.0 * (0.8 + 0.2 * u), -0.55 + 0.75 * u + 0.05 * Math.max(0, t - call)];
      st.sweep = clamp((t - one - 0.6) / 1.4);
      st.loops = sm(t, call - 0.2, 0.6);
      st.cam = camLerp([0, 1.7, 10.3, 0, 1.3, 0, 30], [1.4, 2.0, 8.6, 0, 1.35, 0, 30], smooth((t - one) / (d - one)));
      break;
    }
    case "both": {
      st.house = sm(t, 0.0, 0.9); st.houseY = -0.6 * (1 - ease(t / 1.4)); st.unitO = 1; st.unit = [...ROOF_UNIT]; st.tankO = 1;
      st.xray = 0.55 * sm(t, 0.6, 1.0); st.flowSpd = 1.3;
      const c0 = W("cools", 0.07), h0 = W("water", 0.4) - 0.35, b0 = W("both", 0.6), built = W("built", 0.96), eff = W(["effortlessly"], 0.76);
      st.sup = clamp((t - c0 + 0.3) / 1.4); st.supO = 1;
      st.coolMotes = sm(t, c0 + 0.4, 0.8); st.cool = [0.24, 0.18, 0.24, 0].map((v) => v * sm(t, c0 + 0.4, 1.0));
      st.hot = clamp((t - h0 + 0.3) / 0.9); st.hotO = 1; st.fill = 0.25 + 0.6 * smooth((t - h0) / 2.5);
      st.out = clamp((t - h0 - 0.4) / 1.0); st.outO = 1;
      st.shower = sm(t, h0 + 0.9, 0.6); st.warm = [0, 0, 0, 0.3 * st.shower];
      st.flowSpd = 1.3 + 0.6 * sm(t, b0 - 0.3, 0.8);                   // both at the same time: everything runs together
      st.led = 0;
      const wide = [10.0, 6.6, 19.6, 0.25, 5.5, 0, 30], roof = [7.0, 8.0, 14.2, 0.6, 7.3, -0.9, 30];
      st.cam = camLerp(camLerp(camLerp([3.0, 6.0, 20.5, 0.3, 4.9, 0, 30], XRAY_CAM, smooth(t / 2.2)), wide, smooth((t - b0 + 0.6) / 2.0)), roof, smooth((t - eff) / (built - eff + 1.2)));
      break;
    }
    case "how1":
    case "how2":
    case "how3": {
      st.house = 1; st.unitO = 1; st.unit = [...ROOF_UNIT]; st.tankO = 1; st.flowSpd = 1.4; st.xray = 1;
      const k = s.name === "how1" ? 0 : s.name === "how2" ? 1 : 2;
      if (k === 0) {
        const one = W(["cools", "cool"], 0.75);
        st.house = sm(t, 0.0, 1.0); st.houseY = -0.5 * (1 - ease(t / 1.4)); st.xray = sm(t, one - 0.6, 1.0);
        st.sup = clamp((t - one + 0.2) / 1.6); st.supO = 1;
        st.coolMotes = sm(t, one + 0.6, 0.8); st.cool = [0.16, 0.12, 0.16, 0].map((v) => v * sm(t, one + 0.6, 1.2));
        st.cam = camLerp([3.0, 5.4, 19.5, 0.3, 4.6, 0, 30], XRAY_CAM, smooth(p));
      } else {
        st.sup = 1; st.supO = 0.55; st.coolMotes = 0.8; st.cool = [0.14, 0.1, 0.14, 0];
        st.riseMotes = k === 1 ? sm(t, W("heat", 0.5) - 0.3, 0.8) : 1 - sm(t, 0.5, 1.5);
        st.ret = k === 1 ? clamp((t - W("catches", 0.3)) / 1.8) : 1; st.retO = k === 1 ? 1 : 0.6;
        if (k === 2) {
          const heat = W("heat", 0.45), water = W("water", 0.85);
          st.hot = clamp((t - heat + 0.4) / 1.0); st.hotO = 1;
          st.fill = 0.15 + 0.7 * smooth((t - heat) / 2.6);
          st.out = clamp((t - water + 0.2) / 1.0); st.outO = 1;
          st.shower = sm(t, water + 0.5, 0.6); st.warm = [0, 0, 0, 0.18 * st.shower];
          st.cam = camLerp(XRAY_CAM, [5.2, 7.4, 13.6, 0.7, 5.2, -0.4, 30], smooth(p));
        } else {
          st.fill = 0.15;
          st.cam = camLerp(XRAY_CAM, [8.6, 5.6, 15.6, 0.0, 4.4, 0, 30], smooth(p));
        }
      }
      break;
    }
    case "liters": {
      st.pool = 1;
      const ten = W("10", 0.6) ?? 0, showers = W("showers", 0.66);
      st.tankO = 1 - sm(t, ten - 0.6, 0.8);
      st.tank = [-2.2, 0, 0, 2.5];
      st.fill = 0.08 + 0.9 * smooth((t - 0.5) / 3.0);
      st.showers = sm(t, ten - 0.4, 0.8); st.showersK = clamp((t - ten + 0.2) / 2.2);
      st.cam = camLerp(camLerp([-1.0, 2.3, 9.8, -1.2, 1.9, 0, 30], [-0.6, 2.0, 8.6, -1.0, 1.9, 0, 30], smooth(t / ten)),
        [0, 2.6, 13.5, 0, 2.3, 0, 30], smooth((t - ten + 0.6) / 1.4));
      void showers;
      break;
    }
    case "heater": {
      st.house = 1; st.unitO = 1; st.unit = [...ROOF_UNIT]; st.tankO = 1; st.fill = 0.8;
      const win = W("winter", 0.05), wm = W("warms", 0.26), ht = W("heater", 0.62);
      st.dayPhase = 1.0; st.night = 1; st.sky = 1;
      st.snow = sm(t, win - 0.2, 1.0);
      st.heat = sm(t, wm - 0.4, 1.0); st.led = st.heat;
      st.sup = 1; st.supO = 0.9; st.ret = 1; st.retO = 0.5 * st.heat; st.flowSpd = 1.2;
      st.warmMotes = sm(t, wm, 1.0);
      const w = 0.3 * sm(t, wm, 1.4);
      st.warm = [w, w * 0.8, w, w * 0.7]; st.cool = [0, 0, 0, 0];
      st.xray = 0.25;
      st.cam = camLerp(HOUSE_LOW, [8.6, 6.0, 18.0, -0.4, 4.6, 0, 30], smooth((t - 0.3) / (d - 0.3)));
      void ht;
      break;
    }
    case "property": {
      // one home, everything at once: a chilled bedroom, a warm living room with heated floors, a hot shower,
      // a cool kitchen with hot water at the tap, a warm pool, and hot water out to the rest of the property
      st.house = 1; st.unitO = 1; st.unit = [...ROOF_UNIT]; st.tankO = 1; st.fill = 0.8;
      st.dayPhase = 0.72; st.night = 0.55; st.sky = 1; st.xray = 0.3;
      st.sup = 1; st.supO = 0.75; st.hot = 1; st.hotO = 0.85; st.flowSpd = 1.3;
      const bed = W("chilled", 0.1), liv = W("living", 0.22), shw = W("shower", 0.39), kit = W("kitchen", 0.53), tap = W("tap", 0.64),
        pl = W("pool", 0.72), all = W("all", 0.83), any = W("anywhere", 0.9);
      const on2 = (t0: number) => sm(t, t0 - 0.3, 0.9);
      st.roomCool = [0, on2(kit), on2(bed)]; st.roomWarm = [on2(liv), 0, 0];
      st.supWarm = [0, on2(liv), 0];                                   // supply branches: [bedroom, living, kitchen]
      st.cool = [0, 0.55 * on2(kit), 0.6 * on2(bed), 0]; st.warm = [0.42 * on2(liv), 0, 0, 0.42 * on2(shw)];
      st.floorH = on2(liv);
      st.out = clamp((t - shw + 0.6) / 0.9); st.outO = 1; st.shower = on2(shw);
      st.tapHot = on2(tap);
      st.poolB = ease((t - 0.3) / 1.2); st.cabinB = ease((t - 0.6) / 1.2); st.showerB = ease((t - 0.45) / 1.2);
      st.poolH = on2(pl);
      st.site = [clamp((t - pl + 0.4) / 1.1), clamp((t - any + 0.3) / 1.4), clamp((t - any) / 1.4)];
      const est = [12.5, 11.5, 22.5, -0.6, 4.8, 1.8, 32], front = [8.4, 5.0, 16.8, 0.0, 3.0, 0, 30], front2 = [6.4, 4.8, 15.6, 0.1, 3.0, 0, 30],
        both = [11.6, 6.4, 16.4, 0.9, 2.7, 1.3, 31], aerial = [9.5, 15.5, 22.0, -0.8, 4.4, 0.6, 34];
      st.cam = camLerp(camLerp(camLerp(camLerp(camLerp(HOUSE_LOW, est, smooth(t / 1.4)), front, smooth((t - bed + 0.9) / 1.4)), front2, smooth((t - bed) / (pl - bed - 1.0))),
        both, smooth((t - pl + 0.8) / 1.6)), aerial, smooth((t - all + 0.2) / 2.0));
      break;
    }
    case "fits": {
      st.pool = 1;
      const words = [["flats"], ["bungalows"], ["villas"], ["row"], ["penthouses"]];
      const fbs = [0.0, 0.14, 0.27, 0.41, 0.55];
      const ts = words.map((w, i) => W(w, fbs[i]));
      const av = W(["avitor", "avatar"], 0.73);
      st.homes = ts.map((tt) => ease((t - tt + 0.35) / 0.9));
      let cx = HOME_X[0];
      for (let i = 0; i < 5; i++) cx = lerp(cx, HOME_X[i], smooth((t - ts[i] + 0.4) / 0.9));
      const k = smooth((t - av + 0.5) / 1.4);
      const hy = [3.0, 1.0, 1.6, 1.3, 3.2];
      let ty = hy[0];
      for (let i = 0; i < 5; i++) ty = lerp(ty, hy[i], smooth((t - ts[i] + 0.4) / 0.9));
      st.cam = camLerp([cx + 1.3, ty + 1.4, 12.0, cx, ty, 0, 30], [0, 4.6, 25.0, 0, 2.3, 0, 30], k);
      break;
    }
    case "power": {
      st.pool = 1; st.cols = sm(t, 0.0, 0.8);
      st.colL = ease((t - 0.2) / 1.2);
      st.colR = ease((t - W(["40", "forty"], 0.3)) / 1.6);
      st.ghost = sm(t, W(["less", "power"], 0.45), 0.8);
      st.cam = camLerp([0, 2.6, 11.6, 0, 2.35, 0, 30], [0.6, 2.4, 10.6, 0, 2.35, 0, 30], smooth(p));
      break;
    }
    case "temps": {
      const night = W("night", 0.72), sw = W("switches", 0.84);
      st.rings = 1 - sm(t, night - 1.1, 0.6);
      st.ringF = [ease((t - W("16", 0.15)) / 1.4), ease((t - W("30", 0.42)) / 1.4), ease((t - W("55", 0.62)) / 1.4)];
      const h = sm(t, night - 0.15, 0.8);
      st.house = h; st.houseY = -3.0 * (1 - ease((t - night + 0.15) / 1.3)); st.unitO = h; st.unit = [...ROOF_UNIT]; st.tankO = h;
      const u = clamp((t - night + 0.5) / (d - night + 0.3));
      st.sky = 1; st.dayPhase = u < 0.35 ? lerp(0.7, 0.1, smooth(u / 0.35)) : lerp(0.1, 1.0, smooth((u - 0.35) / 0.65));
      st.night = smooth((st.dayPhase - 0.45) / 0.3);
      st.sup = 1; st.supO = 0.8 * h; st.ret = 1; st.retO = 0.6 * h; st.hot = 1; st.hotO = 0.7 * h; st.fill = 0.8;
      st.cool = [0.14, 0.1, 0.14, 0].map((v) => v * h * (1 - st.night)); st.warm = [0.12, 0.12, 0.12, 0.12].map((v) => v * st.night);
      st.pool = 1;
      st.cam = camLerp([0, 2.0, 11.6, 0, 1.9, 0, 30], HOUSE_LOW, smooth((t - night + 1.1) / 1.3));
      void sw;
      break;
    }
    case "compare": {
      st.pool = 1; st.vrf = sm(t, 0.0, 0.8);
      const cool = W("cool", 0.22), its = W(["that's", "thats"], 0.3), av = W(["avitor", "avatar"], 0.38);
      st.vrfLine = sm(t, cool - 0.2, 0.8) * (1 - 0.65 * sm(t, its + 0.5, 0.6));
      st.cmpUnit = sm(t, av - 0.4, 0.8);
      const keys: [string | string[], number][] = [[["avitor", "avatar"], 0.38], ["warms", 0.45], ["heats", 0.55], ["chills", 0.64], ["floors", 0.85], ["pool", 0.95]];
      st.cmp = keys.map(([w, fb], i) => on(t, W(w, fb, i === 4 ? 0 : 0) - (i === 0 ? -0.3 : 0.15), 0.7));
      st.cam = camLerp([-1.4, 2.4, 11.5, -1.0, 1.9, 0, 30], [0.6, 2.6, 12.5, 0.4, 2.1, 0, 30], smooth(p));
      break;
    }
    case "who": {
      st.pool = 1;
      const words = [["homes"], ["hotels", "tells"], ["hospitals"], ["offices"], ["industry"], ["defence", "defense"]];
      const fbs = [0.0, 0.09, 0.19, 0.3, 0.39, 0.49];
      const ts = words.map((w, i) => W(w, fbs[i]));
      const five = W(["six", "6"], 0.72);
      st.bld = ts.map((tt) => ease((t - tt + 0.25) / 0.9) * (1 - sm(t, five - 0.3, 0.7)));
      st.units5 = [0, 1, 2, 3, 4, 5].map((i) => ease((t - five - 0.2 - i * 0.16) / 0.9));
      let cx = -8.75;
      for (let i = 0; i < 6; i++) cx = lerp(cx, -8.75 + i * 3.5, smooth((t - ts[i] + 0.4) / 0.9));
      const fiveK = smooth((t - five + 0.5) / 1.2);
      const cx2 = lerp(cx, 0, fiveK);
      st.cam = [cx2 + 1.6 * (1 - fiveK), lerp(4.4, 2.9, fiveK), lerp(15.5, 18.2, fiveK), cx2 * 0.92, lerp(2.5, 1.5, fiveK), 0, 30];
      break;
    }
    case "recap": {
      st.pool = 1; st.tokO = 1;
      const one = W("one", 0.82);
      st.tokS = [on(t, W("cool", 0.28) - 0.15), on(t, W("hot", 0.44) - 0.15), on(t, W("less", 0.6) - 0.15)];
      const m = smooth((t - one + 0.3) / 0.9);
      st.tok = [-2.8 * (1 - m), 1.35, 0, 0, 1.35, 0, 2.8 * (1 - m), 1.35, 0];
      st.tokO = 1 - sm(t, one + 0.4, 0.35);
      const u = ease((t - one - 0.2) / 1.2);
      st.unitO = u; st.unit = [0, 0, 0, 1.9, -0.5 + 0.5 * u];
      st.sweep = clamp((t - one - 0.3) / 1.2);
      st.cam = camLerp([0, 1.8, 10.5, 0, 1.3, 0, 30], [0.8, 1.9, 9.6, 0, 1.3, 0, 30], smooth(p));
      break;
    }
    case "omt":
      st.pool = 0; st.dark = 1;
      st.cam = [0, 1.8, 10.5, 0, 1.3, 0, 30];
      break;
    case "promise": {
      const water = W("only", 0.3), every = W("every", 0.5), war = W(["three", "3"], 0.63);
      const hk = sm(t, 0.0, 1.0) * (1 - sm(t, every - 0.3, 0.8));
      st.house = hk; st.houseY = -0.4 * (1 - sm(t, 0, 1.2)) - 4.5 * sm(t, every - 0.3, 0.9); st.xray = 0.7 * sm(t, water - 0.6, 0.8);
      const up = sm(t, 0.9, 0.4) * hk;           // unit and tank appear once the house is standing
      st.unitO = up; st.unit = [...ROOF_UNIT]; st.tankO = up; st.pool = 1;
      st.sup = 1; st.supO = up; st.hot = 1; st.hotO = up; st.out = 1; st.outO = up; st.fill = 0.8;
      st.water = sm(t, water - 0.4, 0.8);
      st.coolMotes = hk * 0.8; st.cool = [0.12, 0.1, 0.12, 0].map((v) => v * hk);
      st.three = sm(t, every - 0.1, 0.8); st.threeRise = ease((t - war + 0.6) / 1.4);
      const housec = XRAY_CAM, threec = [0, 1.9, 10.5, 0, 1.6, 0, 30];
      st.cam = camLerp(camLerp(housec, [7.6, 6.6, 18.4, 0.0, 5.1, 0, 30], smooth(t / Math.max(1, every))), threec, smooth((t - every + 0.4) / 1.1));
      break;
    }
    case "close": {
      st.house = 1; st.unitO = 1; st.unit = [...ROOF_UNIT]; st.tankO = 1; st.sky = 1; st.pool = 1;
      st.sup = 1; st.supO = 0.9; st.ret = 1; st.retO = 0.7; st.hot = 1; st.hotO = 0.8; st.out = 1; st.outO = 0.8; st.fill = 0.8;
      st.coolMotes = 0.6; st.cool = [0.12, 0.1, 0.12, 0];
      const doesnt = W(["doesn't", "doesnt"], 0.75);
      const wc = W("weather", 0.0);
      st.rain = clamp(t / 0.6) * (1 - sm(t, wc + 0.4, 0.6));
      st.snow = sm(t, wc + 0.4, 0.5) * (1 - sm(t, doesnt - 0.3, 0.6));
      st.sunny = sm(t, doesnt - 0.3, 0.8);
      st.dayPhase = 0.7 - 0.12 * st.sunny; st.night = 0.6 * (1 - st.sunny);
      st.warm = [0.1, 0.1, 0.1, 0.1].map((v) => v * st.night);
      st.cam = camLerp([10.6, 7.2, 23.2, 0.3, 5.75, 0, 30], [5.2, 6.8, 24.6, 0.2, 5.85, 0, 30], smooth(p));
      const out = sm(t, doesnt + 1.3, 1.4);
      st.houseY = -7.5 * out; st.house = 1 - out; st.pool = 1 - out;
      st.dayPhase = lerp(st.dayPhase, 0.74, out);
      st.unitO = 1 - out; st.tankO = 1 - out; st.supO = st.retO = st.hotO = st.outO = 1 - out;
      break;
    }
  }
  if (!HOUSE_SCENES.has(s.name)) st.houseY = -9.0;   // off-stage, the home sinks into the floor
  return st;
}
const HOUSE_SCENES = new Set(["intro", "waste", "twice", "both", "heater", "property", "how1", "how2", "how3", "temps", "promise", "close"]);

function mix(a: any, b: any, k: number): any {
  if (typeof a === "number") return a + ((b ?? a) - a) * k;
  if (Array.isArray(a)) return a.map((v: number, i: number) => v + ((b?.[i] ?? v) - v) * k);
  const o: any = {};
  for (const key of Object.keys(a)) o[key] = mix(a[key], b?.[key], k);
  return o;
}

const BLEND = 1.2;
export function stateAt(t: number): {st: S; s: Scene; lt: number} {
  const i = Math.max(0, TL.scenes.findIndex((x) => t >= x.start && t < x.end));
  const s = TL.scenes[i] ?? TL.scenes[TL.scenes.length - 1];
  const lt = t - s.start;
  let st = scene(s, lt);
  if (i > 0 && lt < BLEND) {
    const ps = TL.scenes[i - 1];
    st = mix(scene(ps, ps.end - ps.start), st, smooth(lt / BLEND));
  }
  return {st, s, lt};
}

/* screen position (1280×720) of a world point under the state camera, for HTML labels */
const pc = new THREE.PerspectiveCamera(30, 1280 / 720, 0.1, 200);
export function project(cam: number[], x: number, y: number, z: number): [number, number] {
  pc.fov = cam[6]; pc.position.set(cam[0], cam[1], cam[2]); pc.lookAt(cam[3], cam[4], cam[5]);
  pc.updateProjectionMatrix(); pc.updateMatrixWorld();
  const v = new THREE.Vector3(x, y, z).project(pc);
  return [(v.x + 1) / 2 * 1280, (1 - v.y) / 2 * 720];
}
export {beat};
