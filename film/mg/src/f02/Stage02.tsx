/* Film 02 v3 stage: the world is built once, then the director's state is applied every frame. */
import React, {useMemo} from "react";
import * as THREE from "three";
import {useThree, useFrame} from "@react-three/fiber";
import {ThreeCanvas} from "@remotion/three";
import {EffectComposer} from "three/examples/jsm/postprocessing/EffectComposer.js";
import {RenderPass} from "three/examples/jsm/postprocessing/RenderPass.js";
import {UnrealBloomPass} from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import {OutputPass} from "three/examples/jsm/postprocessing/OutputPass.js";
import {ShaderPass} from "three/examples/jsm/postprocessing/ShaderPass.js";
import {GTAOPass} from "three/examples/jsm/postprocessing/GTAOPass.js";
import {Pass} from "three/examples/jsm/postprocessing/Pass.js";
import {RoomEnvironment} from "three/examples/jsm/environments/RoomEnvironment.js";
import {C, M, box, slab, radial, prepFade, clamp, smooth, lerp, contactShadow, glow} from "../world/kit";
import {particles, hash} from "../world/fx";
import {buildAvitor, buildTank, buildVRF, buildHeater, buildTreadmill, buildPhone, buildPlaces, AV} from "./gear";
import {flowPipe} from "../world/fx";
import {tube, plumb} from "../world/kit";
import {buildVenue, ROOMS, TANK_AT} from "./spa";
import {stateAt, recapState, S, LIFT, STUDIO_UNIT, STUDIO_TANK} from "./dir";

const WATER = new THREE.Color("#5FD3FF");
const TR = [3, 5, 8, 10, 12, 16, 20];
export const UNITS7_X = (() => { const s = TR.map((t) => 0.5 + 0.7 * (t - 3) / 17); const gap = 0.35; const tot = s.reduce((a, b) => a + b, 0) + gap * 6;
  let x = -tot / 2; return s.map((v) => { const c = x + v / 2; x += v + gap; return [c, v]; }); })();
export const PLACES_X = [-4.9, -1.65, 1.5, 4.7];
const HOT = new THREE.Color("#FF5C3A");
export const TOKP = [[-1.45, 0.95, 0.35], [0, 1.95, 0.25], [1.45, 0.95, 0.35]];

function buildWorld(scene: THREE.Scene) {
  const root = new THREE.Group(); scene.add(root);
  // ---- studio: a dark slate floor that reflects a little, a sky, a far line of soft city lights
  const floor = new THREE.Mesh(new THREE.CircleGeometry(60, 96), new THREE.MeshStandardMaterial({color: "#1E2533", roughness: 0.62, metalness: 0.12, envMapIntensity: 0.4,
    transparent: true, alphaMap: radial([[0, "#ffffff"], [0.5, "#ffffff"], [1, "#000000"]], 512)}));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -0.002; floor.receiveShadow = true; floor.renderOrder = -5; root.add(floor);
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(24, 24), new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,226,196,0.08)"], [0.5, "rgba(255,226,196,0.025)"], [1, "rgba(255,255,255,0)"]]),
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}));
  pool.rotation.x = -Math.PI / 2; pool.position.y = 0.002; root.add(pool);
  scene.fog = new THREE.Fog(0x000000, 30, 90);
  const skyMat = new THREE.ShaderMaterial({
    uniforms: {top: {value: new THREE.Color("#0C1730")}, hor: {value: new THREE.Color("#33405E")}, band: {value: new THREE.Color("#5A3A2A")}, k: {value: 1}},
    vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
    fragmentShader: `uniform vec3 top, hor, band; uniform float k; varying vec3 vP;
      void main(){ float h = clamp(vP.y * 1.4, 0.0, 1.0); vec3 c = mix(hor, top, pow(h, 0.55));
        c += band * exp(-abs(vP.y - 0.015) * 11.0);
        float ang = atan(vP.x, vP.z); c *= 0.92 + 0.08 * sin(ang * 1.3 + 0.6);
        gl_FragColor = vec4(c * k, 1.0); }`,
    side: THREE.BackSide, depthWrite: false, fog: false});
  const sky = new THREE.Mesh(new THREE.SphereGeometry(140, 48, 24), skyMat); sky.renderOrder = -10; root.add(sky);
  const city = particles(420, (i, t, o) => {
    const a = hash(i) * Math.PI * 2, r = 70 + 30 * hash(i, 1);
    o[0] = Math.cos(a) * r; o[1] = 0.3 + Math.pow(hash(i, 2), 3) * 7; o[2] = Math.sin(a) * r;
    o[3] = (0.25 + 0.35 * hash(i, 3)) * (0.8 + 0.2 * Math.sin(t * (0.5 + hash(i, 4)) + i)); o[4] = 1.6 + 3.5 * hash(i, 5);
    const warm = hash(i, 6) < 0.7; o[5] = warm ? 1 : 0.6; o[6] = warm ? 0.72 : 0.78; o[7] = warm ? 0.45 : 1;
  }, C.gold);
  (city.points.material as THREE.ShaderMaterial).fog = false; root.add(city.points);

  // ---- the spa
  const venue = buildVenue(); root.add(venue.group);
  // body heat in a full class: warm motes rising off the gym floor
  const gymR = venue.rooms[2];
  const heat = particles(90, (i, t, o) => {
    const ph = (hash(i) + t * 0.16 * (0.7 + 0.6 * hash(i, 1))) % 1;
    o[0] = (hash(i, 2) - 0.5) * (gymR.w - 0.8); o[1] = 0.3 + ph * 2.2; o[2] = (hash(i, 3) - 0.5) * (gymR.d - 0.8);
    o[3] = 0.35 * Math.sin(ph * Math.PI); o[4] = 1.0 + ph; o[5] = 1.0; o[6] = 0.55; o[7] = 0.3;
  }, C.amber);
  gymR.group.add(heat.points);
  const veil = new THREE.Mesh(new THREE.BoxGeometry(19.0, 3.8, 16.2), new THREE.MeshBasicMaterial({color: "#05070C", transparent: true, opacity: 0, depthWrite: false}));
  veil.position.set(0.1, 1.55, -2.35); veil.userData.noOcclude = true; veil.renderOrder = 5; root.add(veil);
  const faultHalo = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 2.4), new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,170,60,0.9)"], [1, "rgba(0,0,0,0)"]]), transparent: true,
    blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false}));
  faultHalo.rotation.x = -Math.PI / 2; root.add(glow(faultHalo));
  const unit = buildAvitor(); root.add(unit.group);
  const tank = buildTank(); root.add(tank.group);
  const sweep = new THREE.Mesh(new THREE.PlaneGeometry(0.16, 1.5), new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,255,255,0.55)"], [1, "rgba(255,255,255,0)"]]),
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false}));
  sweep.rotation.z = 0.35; root.add(sweep);
  const rings = [0, 1, 2].map(() => { const m = new THREE.Mesh(new THREE.TorusGeometry(0.6, 0.012, 8, 96), new THREE.MeshBasicMaterial({color: C.amber.clone().multiplyScalar(2), transparent: true, toneMapped: false, depthWrite: false}));
    m.rotation.x = Math.PI / 2; root.add(glow(m)); return m; });
  // ---- three tokens around the machine (cool air, hot water, warm air)
  const tokCol = [C.ice, C.amber, C.gold];
  const toks = tokCol.map((c) => {
    const g = new THREE.Group();
    g.add(glow(new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.018, 12, 96), new THREE.MeshBasicMaterial({color: c.clone().multiplyScalar(0.95), toneMapped: false, transparent: true}))));
    const disc = new THREE.Mesh(new THREE.CircleGeometry(0.29, 64), new THREE.MeshBasicMaterial({map: radial([[0, "rgba(20,26,38,0.9)"], [1, "rgba(10,12,18,0.75)"]]), transparent: true, depthWrite: false}));
    disc.position.z = -0.005; g.add(disc);

    root.add(g); return {g, fade: prepFade(g)};
  });
  // ---- the old way: VRF + three water heaters
  const vrf = buildVRF(); vrf.group.position.set(-1.0, 0, 0); root.add(vrf.group);
  const heaters = [0.85, 1.5, 2.15].map((x) => { const h = buildHeater(); h.group.position.set(x, 0, -0.1); root.add(h.group); return h; });
  // ---- power columns
  const bars = new THREE.Group(); root.add(bars);
  const colMat = (c: THREE.Color, k = 0.55) => new THREE.MeshPhysicalMaterial({color: c.clone().multiplyScalar(k), emissive: c, emissiveIntensity: 0.35, roughness: 0.25, clearcoat: 1, transparent: true, opacity: 0.92});
  const H_V = 0.51, H_H = 2.29, H_A = (H_V + H_H) * 0.6;
  const segV = box(0.95, 1, 0.95, colMat(C.blue), -1.3, 0, 0, 0.03), segH = box(0.95, 1, 0.95, colMat(C.amber), -1.3, 0, 0, 0.03), segA = box(0.95, 1, 0.95, colMat(C.green), 1.3, 0, 0, 0.03);
  bars.add(segV, segH, segA);
  const ghostBox = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(0.95, 1, 0.95)), new THREE.LineBasicMaterial({color: C.green.clone().multiplyScalar(1.6), transparent: true}));
  bars.add(glow(ghostBox));
  bars.add(contactShadow(5, 2, 0.7));
  const barsFade = prepFade(bars);
  // ---- the treadmill (studio)
  const mill = buildTreadmill(); mill.group.position.set(-0.55, 0, 0); mill.group.rotation.y = 0.9; root.add(mill.group);
  // ---- studio: the red heating loop between AVITOR's ports and the tank
  const loopG = new THREE.Group(); root.add(loopG);
  const RED = new THREE.MeshStandardMaterial({color: "#C2352B", roughness: 0.75});
  const su = STUDIO_UNIT, stk = STUDIO_TANK;
  const portX = (y: number) => { const v = new THREE.Vector3(-AV.W / 2 - 0.09, y, 0.07).applyAxisAngle(new THREE.Vector3(0, 1, 0), su[4]); return [su[0] + v.x, y, su[2] + v.z] as [number, number, number]; };
  const loops = [0.42, 0.28].map((y, i) => { const p0 = portX(y); const pts = plumb([p0, [stk[0] + 0.32, y, p0[2] + (i ? 0.02 : -0.02)]], 0.1);
    loopG.add(tube(pts, 0.03, RED, 40)); const f = flowPipe(pts, 0.034, HOT); loopG.add(f.group); return f; });
  const loopFade = prepFade(loopG);
  // ---- a grey veil for a paused room
  const greyBox = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({color: "#5A5E66", transparent: true, opacity: 0, depthWrite: false}));
  greyBox.userData.noOcclude = true; greyBox.renderOrder = 6; root.add(greyBox);
  // ---- phone
  const phone = buildPhone(); root.add(phone.group);
  // ---- where it fits, and the seven models
  const places = buildPlaces(); places.forEach((p, i) => { p.group.position.set(PLACES_X[i], 0, 0); root.add(p.group); });
  const units7 = UNITS7_X.map(([x, s]) => { const u = buildAvitor(); u.group.position.set(x, 0, 0); u.group.scale.setScalar(s); u.group.rotation.y = -0.35; root.add(u.group); return u; });
  return {root, floor, pool, skyMat, city, venue, veil, faultHalo, unit, tank, sweep, rings, toks, vrf, heaters, bars, segV, segH, segA, ghostBox, barsFade, H_V, H_H, H_A, heat, mill, loopG, loops, loopFade, greyBox, phone, places, units7};
}
type World = ReturnType<typeof buildWorld>;

function apply(w: World, st: S, t: number, key: THREE.DirectionalLight, rim: THREE.DirectionalLight, scene: THREE.Scene) {
  const dk = 1 - 0.75 * st.dark;
  const xr = 1 - 0.7 * st.xray;
  w.pool.position.set(st.cam[3], 0.002, st.cam[5]); (w.pool.material as THREE.MeshBasicMaterial).opacity = st.pool * dk;
  w.floor.position.x = st.cam[3]; w.floor.position.z = st.cam[5];
  w.skyMat.uniforms.k.value = st.sky * (0.45 + 0.55 * dk) * (1 - 0.25 * st.night);
  (scene.fog as THREE.Fog).color.set("#2A3550").multiplyScalar(0.7 * dk);
  w.city.set((0.55 + 0.45 * st.night) * dk, t);
  key.intensity = 1.3 * dk * xr * (1 - 0.35 * st.night); const front = clamp((st.cam[2] + 4) / 6); rim.intensity = 0.9 * dk * (0.2 + 0.8 * front);
  key.color.set("#FFEBD6").lerp(new THREE.Color("#BCCBEF"), st.night);
  scene.environmentIntensity = 0.27 * dk * xr * (1 - 0.3 * st.night) * (0.55 + 0.45 * front);
  key.target.position.set(st.cam[3], 0, st.cam[5]); key.position.set(st.cam[3] - 8, 15, st.cam[5] + 10); key.target.updateMatrixWorld();

  // ---- venue
  const V = w.venue;
  const vOn = st.venueO > 0.002;
  V.group.visible = vOn; V.group.position.y = st.venueY;
  V.fadeBase(vOn ? dk : 0);
  const lamp = (V.base as any).lamp as THREE.PointLight; lamp.intensity = 2.5 * dk * (0.5 + 0.5 * st.night) * xr;
  const isLifted = st.lift.map((l) => l > 0.01);
  V.rooms.forEach((r, i) => {
    const def = ROOMS[i]; const L = LIFT(r.front); const k = st.lift[i];
    r.group.position.set(r.cx, k * L.y, r.cz + k * L.z); r.group.rotation.y = st.turn[i];
    r.fade(vOn ? 1 : 0);
    const dim = isLifted[i] ? 0 : st.dimOthers;
    r.light.intensity = 7.5 * st.lights * dk * (1 - 0.6 * st.xray) * (1 - 0.8 * dim) * (1 + 0.6 * st.night);
    r.tint.color.copy(C.blue).multiplyScalar(0.09 * st.cool[i] * (i === 4 ? 1 - st.fault : 1)).add(C.amber.clone().multiplyScalar(0.16 * st.warm[i])).multiplyScalar(dk);
    r.cool.set(st.cool[i] * dk * (1 - 0.5 * dim), t + i * 3.1);
    r.cas.forEach((c) => { c.led.color.copy(C.ice).lerp(new THREE.Color("#FFB347"), i === 4 ? st.fault : 0).multiplyScalar(2.2 * (st.cool[i] > 0.05 || st.fault > 0.05 ? 1 : 0.25)); });
    if (r.warm) r.warm.set({o: st.warm[i] * dk * (0.35 + 0.65 * Math.max(st.xray, isLifted[i] ? 1 : 0)), t, speed: 0.8, color: HOT});
    if (r.warmGlow) (r.warmGlow.material as THREE.MeshBasicMaterial).opacity = st.warm[i] * 0.8 * dk;
    r.water.forEach((p) => p.set(st.water[i] * dk, t + i));
    r.steam.forEach((p) => p.set(st.water[i] * dk * 0.7, t + i));
    const GREY = new THREE.Color("#6A6E76");
    const flowCol = (kk: string) => (kk === "hot" ? HOT : kk === "sup" ? C.blue : C.ice).clone().lerp(WATER, st.onlyWater).lerp(GREY, i === 4 ? st.fault : 0);
    r.flows.forEach(({k: kk, f}) => {
      const base = kk === "hot" ? st.hotO : st.chillO;
      const paused = i === 4 && kk !== "hot" ? 1 - 0.85 * st.fault : 1;
      const vis = Math.max(st.xray, isLifted[i] ? 0.9 : 0);
      f.set({o: base * vis * paused * dk, reveal: isLifted[i] ? 1 : st.localR, t: paused < 0.5 ? 0 : t, speed: 1.1 * paused, color: flowCol(kk)});
    });
    void def;
  });
  const flowCol = (kk: string) => (kk === "hot" || kk === "loop" ? HOT : kk === "sup" ? C.blue : C.ice).clone().lerp(WATER, st.onlyWater);
  V.spine.forEach(({k, f}) => f.set({o: (k === "hot" ? st.hotO : st.chillO) * st.xray * dk, reveal: st.spineR, t, speed: 1.1, color: flowCol(k)}));
  V.yard.forEach(({k, f}) => f.set({o: (k === "hot" || k === "loop" ? st.hotO : st.chillO) * Math.max(st.xray, 0.0) * dk, reveal: st.yardR, t, speed: 1.1, color: flowCol(k)}));
  (w.veil.material as THREE.MeshBasicMaterial).opacity = 0.62 * st.dimOthers * (vOn ? 1 : 0);
  w.veil.visible = st.dimOthers > 0.01 && vOn; w.veil.position.y = 1.55 + st.venueY;
  w.faultHalo.visible = false;
  const r4h = V.rooms[4];
  w.faultHalo.position.set(r4h.cx, 2.9 + st.venueY, r4h.cz);
  (w.faultHalo.material as THREE.MeshBasicMaterial).opacity = st.fault * (0.75 + 0.25 * Math.sin(t * 5)) * dk;

  // ---- AVITOR + tank
  const [ux, uy, uz, us, ury] = st.unit;
  const onYard = Math.abs(ux) > 1;
  w.unit.group.position.set(ux, uy + (onYard ? st.venueY : 0), uz); w.unit.group.scale.setScalar(us); w.unit.group.rotation.y = ury;
  w.unit.fade(st.unitO * dk);
  w.unit.fan.rotation.z = -t * 10 * st.spin;
  const blink = st.blink > 0.01 ? 0.5 + 0.5 * Math.sign(Math.sin(t * 7)) : 1;
  w.unit.led.color.copy(C.green).lerp(C.amber, st.led).multiplyScalar(2.4 * blink);
  const [tx, ty, tz, ts] = st.tank;
  w.tank.group.position.set(tx, ty + (Math.abs(tx - TANK_AT.x) < 0.5 ? st.venueY : 0), tz); w.tank.group.scale.setScalar(ts); w.tank.fade(st.tankO * dk); w.tank.setFill(st.fill, t);
  w.sweep.visible = st.sweep > -0.99 && st.sweep < 1.59 && st.unitO > 0.1;
  w.sweep.position.set(ux + lerp(-0.8, 0.8, clamp((st.sweep + 1) / 2.6)), 0.7, uz + 0.32);
  (w.sweep.material as THREE.MeshBasicMaterial).opacity = Math.sin(clamp((st.sweep + 1) / 2.6) * Math.PI) * 0.3 * st.unitO;
  w.rings.forEach((m, i) => { const ph = (t * 0.7 + i / 3) % 1; m.visible = st.signal > 0.01;
    m.position.set(ux, 1.45 * us + (onYard ? st.venueY : 0), uz); m.scale.setScalar(0.4 + 3.2 * ph); (m.material as THREE.MeshBasicMaterial).opacity = st.signal * (1 - ph) * 0.8 * dk; });

  // ---- tokens orbit the machine
  w.toks.forEach((k, i) => {
    const s = st.tokS[i];
    const P = TOKP[i]; k.g.position.set(P[0], P[1] + 0.05 * Math.sin(t * 0.8 + i * 2), P[2]);
    k.g.scale.setScalar(Math.max(0.001, s));
    k.g.lookAt(st.cam[0], st.cam[1], st.cam[2]);
    k.fade(st.tokO * clamp(s * 2) * dk);
  });
  // ---- VRF + heaters
  w.vrf.fade(st.vrfO * dk); w.vrf.fans.forEach((f) => (f.rotation.y = t * 9)); w.vrf.vent.set(st.vent * st.vrfO * dk, t);
  w.heaters.forEach((h, i) => { h.fade(st.heatersO * dk); h.glowMat.color.copy(C.red).multiplyScalar(0.3 + 2.6 * st.heatersHot * (0.8 + 0.2 * Math.sin(t * 8 + i))); });
  // ---- power columns
  w.barsFade(st.barsO * dk);
  const hv = Math.max(0.001, w.H_V * st.barL), hh = Math.max(0.001, w.H_H * st.barL), ha = Math.max(0.001, w.H_A * st.barR);
  w.segV.scale.y = hv; w.segV.position.y = hv / 2; w.segH.scale.y = hh; w.segH.position.y = hv + hh / 2 + 0.01;
  w.segA.scale.y = ha; w.segA.position.y = ha / 2;
  const gh = (w.H_V + w.H_H) - w.H_A;
  w.ghostBox.scale.set(1, gh, 1); w.ghostBox.position.set(1.3, w.H_A + gh / 2, 0);
  (w.ghostBox.material as THREE.LineBasicMaterial).opacity = st.ghost * st.barsO * dk * (0.65 + 0.35 * Math.sin(t * 4));
  w.ghostBox.visible = st.ghost * st.barsO > 0.01;
  w.heat.set(st.people * dk * (vOn ? 1 : 0), t);
  // ---- treadmill + studio loop
  w.mill.fade(st.millO * dk); w.mill.run(st.belt);
  w.loopFade(st.loopO * dk); w.loops.forEach((f) => f.set({o: st.loopO * dk, t, speed: 1.0, color: HOT}));
  // ---- the paused room, greyed out
  const r4 = V.rooms[4];
  w.greyBox.visible = st.fault > 0.01 && vOn;
  w.greyBox.scale.set(r4.w + 0.05, 3.1, r4.d + 0.05); w.greyBox.position.set(r4.cx, 1.55 + st.venueY, r4.cz);
  (w.greyBox.material as THREE.MeshBasicMaterial).opacity = 0.62 * st.fault * dk;
  // ---- phone
  w.phone.group.position.set(0.7, 1.15 + st.phoneY, 0); w.phone.group.rotation.set(-0.05, -0.18 + 0.05 * Math.sin(t * 0.6), 0.02);
  w.phone.fade(st.phoneO * dk); if (st.phoneO > 0.01) w.phone.draw(st.phoneS, st.press, t);
  // ---- places + seven models
  w.places.forEach((p, i) => { const k = st.placesO[i]; p.group.scale.set(1, Math.max(0.001, smooth(k)), 1); p.fade(clamp(k * 2) * dk); });
  w.units7.forEach((u, i) => { const k = st.units7[i]; u.group.position.y = -0.5 * (1 - k); u.fade(k * dk); u.fan.rotation.z = -t * 9; });
}

function World({t, recap}: {t: number; recap?: boolean}) {
  const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene);
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const rig = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 0.95;
    gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFShadowMap;
    const key = new THREE.DirectionalLight("#FFEBD6", 1.6); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
    const sc = key.shadow.camera as THREE.OrthographicCamera; sc.left = -16; sc.right = 16; sc.top = 16; sc.bottom = -16; sc.near = 1; sc.far = 70;
    key.shadow.bias = -0.0004; key.shadow.normalBias = 0.03;
    const rim = new THREE.DirectionalLight("#8FB2FF", 0.9); rim.position.set(8, 9, -12);
    scene.add(key, key.target, rim, new THREE.AmbientLight("#ffffff", 0.06));
    return {w: buildWorld(scene), key, rim};
  }, [gl, scene]);
  const st = recap ? recapState(t) : stateAt(t).st;
  apply(rig.w, st, t, rig.key, rig.rim, scene);
  camera.position.set(st.cam[0], st.cam[1], st.cam[2]); camera.fov = st.cam[6]; camera.near = 0.1; camera.far = 300;
  camera.lookAt(st.cam[3], st.cam[4], st.cam[5]); camera.updateProjectionMatrix();
  return null;
}

/* selective bloom (layer 1 glows; walls hide what is behind them), then AO, then the mix */
const BLACK = new THREE.MeshBasicMaterial({color: "#000000"});
export class GlowPass extends Pass {
  constructor(private scene: THREE.Scene, private camera: THREE.Camera) { super(); this.needsSwap = false; }
  render(r: THREE.WebGLRenderer, _w: THREE.WebGLRenderTarget, read: THREE.WebGLRenderTarget) {
    const hidden: THREE.Object3D[] = [];
    this.scene.traverse((o) => {
      const m = (o as THREE.Mesh).material as THREE.Material | undefined;
      if (o.visible && (o.userData.glow || o.userData.noOcclude || (m && (m.userData?.noOcclude || (m.transparent && (m as any).opacity < 0.5))) || (o as THREE.Points).isPoints)) {
        if ((o as THREE.Mesh).isMesh || (o as THREE.Points).isPoints || (o as THREE.LineSegments).isLineSegments) { hidden.push(o); o.visible = false; }
      }
    });
    const bg = this.scene.background, fog = this.scene.fog;
    this.scene.background = null; this.scene.fog = null; this.scene.overrideMaterial = BLACK;
    r.setRenderTarget(read); r.setClearColor(0x000000, 1); r.clear();
    this.camera.layers.set(0); r.render(this.scene, this.camera);
    this.scene.overrideMaterial = null;
    for (const o of hidden) o.visible = true;
    const ac = r.autoClear; r.autoClear = false;
    this.camera.layers.set(1); r.render(this.scene, this.camera);
    r.autoClear = ac; this.camera.layers.set(0);
    this.scene.background = bg; this.scene.fog = fog;
  }
}
export function Post() {
  const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene), camera = useThree((s) => s.camera);
  const comp = useMemo(() => {
    const bloom = new EffectComposer(gl); bloom.renderToScreen = false; bloom.setSize(1280, 720);
    bloom.addPass(new GlowPass(scene, camera));
    bloom.addPass(new UnrealBloomPass(new THREE.Vector2(1280, 720), 0.45, 0.4, 0.0));
    const fin = new EffectComposer(gl); fin.setSize(1280, 720);
    fin.addPass(new RenderPass(scene, camera));
    const ao = new GTAOPass(scene, camera, 1280, 720);
    ao.updateGtaoMaterial({radius: 0.5, distanceExponent: 1.4, thickness: 1.2, scale: 1.0, samples: 12});
    ao.updatePdMaterial({lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 12});
    ao.blendIntensity = 0.85;
    (ao as any)._overrideVisibility = function () {
      const cache = this._visibilityCache;
      this.scene.traverse((o: any) => {
        const m = o.material;
        const soft = o.userData.glow || o.userData.noOcclude || (m && (m.userData?.noOcclude || m.blending === THREE.AdditiveBlending || (m.transparent && m.opacity < 0.6)));
        if ((o.isPoints || o.isLine || o.isLineSegments || (o.isMesh && soft)) && o.visible) { o.visible = false; cache.push(o); }
      });
    };
    fin.addPass(ao);
    fin.addPass(new ShaderPass(new THREE.ShaderMaterial({
      uniforms: {baseTexture: {value: null}, bloomTexture: {value: bloom.renderTarget2.texture}},
      vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
      fragmentShader: `uniform sampler2D baseTexture, bloomTexture; varying vec2 vUv;
        void main(){ vec4 b = texture2D(baseTexture, vUv); vec2 d = vUv - 0.5; float vig = 1.0 - 0.32 * dot(d, d) * 2.2;
          gl_FragColor = vec4((b.rgb + texture2D(bloomTexture, vUv).rgb) * vig, b.a); }`}), "baseTexture"));
    fin.addPass(new OutputPass());
    return {bloom, fin};
  }, [gl, scene, camera]);
  useFrame(() => { comp.bloom.render(); comp.fin.render(); }, 1);
  return null;
}

export const Stage02: React.FC<{t: number; recap?: boolean}> = ({t, recap}) => (
  <ThreeCanvas width={1280} height={720} gl={{antialias: true, alpha: false, powerPreference: "high-performance"}} style={{position: "absolute", inset: 0}}>
    <color attach="background" args={["#000000"]} />
    <World t={t} recap={recap} />
    <Post />
  </ThreeCanvas>
);
