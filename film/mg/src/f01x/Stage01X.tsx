/* Film 01 v12 stage: the world is built once, then the director's state is applied every frame.
   Palette (its own, not Film 02's blue hour): late golden hour over the city. A deep teal sky, an apricot horizon,
   warm sandstone underfoot, a hazy skyline instead of stars. Pipes stay two blue, two red. */
import React, {useMemo, useState, useEffect} from "react";
import {continueRender, delayRender} from "remotion";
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
import {C, M, box, slab, cyl, radial, prepFade, clamp, smooth, lerp, contactShadow, glow, tube, plumb} from "../world/kit";
const lit = (c: string, k = 1) => new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(k), toneMapped: false});
import {particles, hash, flowPipe} from "../world/fx";
import {buildAvitor, buildTank, buildVRF, AV} from "../f02/gear";
import {buildGeyser, buildTesla, buildPlaces, buildHomePhone, evCarReady} from "../f01/gear01";
import {buildHome, buildOffice, ROOMS, TANK_AT, UNIT_AT, homeModelsReady} from "./homeX";
import {stateAt, S, LIFT, STUDIO_UNIT, STUDIO_TANK, PAUSED, PLACES_X} from "../f01/dir01";

const WATER = new THREE.Color("#5FD3FF");
const HOT = new THREE.Color("#FF5C3A");
const TR = [3, 5, 8, 10, 12, 16, 20];
export const UNITS7_X = (() => { const s = TR.map((t) => 0.5 + 0.7 * (t - 3) / 17); const gap = 0.35; const tot = s.reduce((a, b) => a + b, 0) + gap * 6;
  let x = -tot / 2; return s.map((v) => { const c = x + v / 2; x += v + gap; return [c, v]; }); })();
export {PLACES_X};
export const TOKP = [[-1.45, 0.95, 0.35], [0, 1.95, 0.25], [1.45, 0.95, 0.35]];
export const BIG_AT = [1.3, 2.6, 0.3];

function buildWorld(scene: THREE.Scene) {
  const root = new THREE.Group(); scene.add(root);
  // ---- the ground: warm sandstone that fades into the haze
  const floor = new THREE.Mesh(new THREE.CircleGeometry(60, 96), new THREE.MeshStandardMaterial({color: "#3A322B", roughness: 0.72, metalness: 0.06, envMapIntensity: 0.4,
    transparent: true, alphaMap: radial([[0, "#ffffff"], [0.5, "#ffffff"], [1, "#000000"]], 512)}));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -0.002; floor.receiveShadow = true; floor.renderOrder = -5; root.add(floor);
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(24, 24), new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,214,170,0.08)"], [0.5, "rgba(255,214,170,0.025)"], [1, "rgba(255,255,255,0)"]]),
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}));
  pool.rotation.x = -Math.PI / 2; pool.position.y = 0.002; root.add(pool);
  scene.fog = new THREE.Fog(0x000000, 30, 95);
  const skyMat = new THREE.ShaderMaterial({
    uniforms: {top: {value: new THREE.Color("#0C2A30")}, hor: {value: new THREE.Color("#3C4A48")}, band: {value: new THREE.Color("#8A4E2C")}, k: {value: 1}, night: {value: 0}},
    vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
    fragmentShader: `uniform vec3 top, hor, band; uniform float k, night; varying vec3 vP;
      void main(){ float h = clamp(vP.y * 1.3, 0.0, 1.0); vec3 c = mix(hor, top, pow(h, 0.6));
        float ang = atan(vP.x, vP.z); float sun = exp(-pow(ang - 2.4, 2.0) * 1.6);
        c += band * exp(-abs(vP.y - 0.02) * 9.0) * (0.55 + 0.45 * sun) * (1.0 - 0.6 * night);
        c *= 1.0 - 0.35 * night;
        gl_FragColor = vec4(c * k, 1.0); }`,
    side: THREE.BackSide, depthWrite: false, fog: false});
  const sky = new THREE.Mesh(new THREE.SphereGeometry(140, 48, 24), skyMat); sky.renderOrder = -10; root.add(sky);
  // ---- no box skyline (reads as placeholder blocks): only a far, low scatter of warm town lights on the horizon
  const sk = new THREE.Group(); root.add(sk);
  const city = particles(260, (i, t, o) => {
    const a = hash(i) * Math.PI * 2, r = 115 + 14 * hash(i, 1);
    o[0] = Math.cos(a) * r; o[1] = 0.3 + Math.pow(hash(i, 2), 2) * 2.4; o[2] = Math.sin(a) * r;
    o[3] = (0.18 + 0.3 * hash(i, 3)); o[4] = 1.3 + 2.4 * hash(i, 5); o[5] = 1; o[6] = 0.74; o[7] = 0.46;
  }, C.gold);
  (city.points.material as THREE.ShaderMaterial).fog = false; root.add(city.points);

  // ---- the home and its veils
  const home = buildHome(); root.add(home.group);
  const veil = new THREE.Mesh(new THREE.BoxGeometry(16.0, 3.8, 18.0), new THREE.MeshBasicMaterial({color: "#05070A", transparent: true, opacity: 0, depthWrite: false}));
  veil.position.set(0.1, 1.55, -1.7); veil.userData.noOcclude = true; veil.renderOrder = 5; root.add(veil);
  const greyBox = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({color: "#20232A", transparent: true, opacity: 0, depthWrite: false}));
  greyBox.userData.noOcclude = true; greyBox.renderOrder = 6; root.add(greyBox);
  // ---- the office floor (commercial)
  const office = buildOffice(); root.add(office.group);
  // ---- AVITOR + tank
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
    const disc = new THREE.Mesh(new THREE.CircleGeometry(0.29, 64), new THREE.MeshBasicMaterial({map: radial([[0, "rgba(16,24,26,0.9)"], [1, "rgba(10,14,16,0.75)"]]), transparent: true, depthWrite: false}));
    disc.position.z = -0.005; g.add(disc);
    root.add(g); return {g, fade: prepFade(g)};
  });
  // ---- the hard way: a VRF and three wall geysers
  const vrf = buildVRF(); vrf.group.position.set(-1.0, 0, 0); root.add(vrf.group);
  const geysers = [0.75, 1.75, 2.75].map((x) => { const h = buildGeyser(); h.group.position.set(x, 0, -0.4); h.group.scale.setScalar(0.62); root.add(h.group); return h; });
  // ---- power columns
  const bars = new THREE.Group(); root.add(bars);
  const colMat = (c: THREE.Color, k = 0.55) => new THREE.MeshPhysicalMaterial({color: c.clone().multiplyScalar(k), emissive: c, emissiveIntensity: 0.3, roughness: 0.25, clearcoat: 1, transparent: true, opacity: 0.92});
  const H_V = 0.51, H_H = 2.29, H_A = (H_V + H_H) * 0.6;
  const SAVE = new THREE.Color("#F2C46D");
  const segV = box(0.95, 1, 0.95, colMat(C.blue), -1.3, 0, 0, 0.03), segH = box(0.95, 1, 0.95, colMat(C.red), -1.3, 0, 0, 0.03), segA = box(0.95, 1, 0.95, colMat(SAVE), 1.3, 0, 0, 0.03);
  bars.add(segV, segH, segA);
  const ghostBox = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(0.95, 1, 0.95)), new THREE.LineBasicMaterial({color: SAVE.clone().multiplyScalar(1.4), transparent: true}));
  bars.add(glow(ghostBox));
  bars.add(contactShadow(5, 2, 0.7));
  const barsFade = prepFade(bars);
  // ---- the car and its road
  const car = buildTesla(); root.add(car.group);
  // a straight road for the drive: asphalt, lane dashes and lamp posts that stream past as the camera tracks the car
  const roadG = new THREE.Group(); root.add(roadG);
  roadG.add(slab(-80, 0.0, -3.2, 260, 0.012, 3.2, M.stone("#22231F"), 0.0));
  const dashM = new THREE.MeshBasicMaterial({color: "#C9C4B6"});
  for (let x = -80; x < 260; x += 6) roadG.add(box(2.6, 0.004, 0.12, dashM, x, 0.014, 0, 0));
  for (const z of [-3.05, 3.05]) roadG.add(box(340, 0.004, 0.08, dashM, 90, 0.014, z, 0));
  const poleM = M.paint("#3A3B3E", 0.6), headM = lit("#FFD9A0", 1.6);
  for (let x = -80; x < 260; x += 14) {
    roadG.add(cyl(0.05, 4.2, poleM, x, 2.1, -4.0, 10));
    roadG.add(box(0.9, 0.06, 0.1, poleM, x, 4.18, -3.6, 0));
    roadG.add(glow(box(0.4, 0.04, 0.18, headM, x, 4.13, -3.2, 0)));
  }
  const roadFade = prepFade(roadG);
  const road = flowPipe([new THREE.Vector3(-80, 0.03, 1.55), new THREE.Vector3(260, 0.03, 1.55)], 0.03, SAVE, {density: 0.6}); root.add(road.group);
  // ---- studio: the red heating loop between AVITOR's ports and the tank
  const loopG = new THREE.Group(); root.add(loopG);
  const RED = new THREE.MeshStandardMaterial({color: "#C2352B", roughness: 0.75});
  const su = STUDIO_UNIT, stk = STUDIO_TANK;
  const portX = (y: number) => { const v = new THREE.Vector3(-AV.W / 2 - 0.09, y, 0.07).applyAxisAngle(new THREE.Vector3(0, 1, 0), su[4]); return [su[0] + v.x, y, su[2] + v.z] as [number, number, number]; };
  const loops = [0.42, 0.28].map((y, i) => { const p0 = portX(y); const pts = plumb([p0, [stk[0] + 0.32, y, p0[2] + (i ? 0.02 : -0.02)]], 0.1);
    loopG.add(tube(pts, 0.03, RED, 40)); const f = flowPipe(pts, 0.034, HOT); loopG.add(f.group); return f; });
  const loopFade = prepFade(loopG);
  // ---- bigger buildings: ONE bigger AVITOR and ONE bigger tank on a roof; blue pair down into the building, red pair to the tank
  const roof = new THREE.Group(); root.add(roof);
  roof.add(slab(-4.4, -0.3, -1.6, 4.4, 0.0, 1.8, M.stone("#6E685F"), 0.03));
  roof.add(slab(-4.4, 0.0, -1.6, 4.4, 0.7, -1.45, M.render("#8A8378")));
  const BS = 1.9, BU: [number, number, number] = [1.3, 0, 0.3], BT: [number, number, number] = [-1.1, 0, 0.3];
  const bigU = buildAvitor(); bigU.group.position.set(...BU); bigU.group.scale.setScalar(BS); roof.add(bigU.group);
  const bigT = buildTank(); bigT.group.position.set(...BT); bigT.group.scale.setScalar(BS); roof.add(bigT.group);
  const BLUE = new THREE.MeshStandardMaterial({color: "#2C5BC4", roughness: 0.75});
  const bp = bigU.ports.map((q) => [BU[0] + q.x * BS, q.y * BS, BU[2] + q.z * BS] as [number, number, number]);
  const pr = 0.045 * BS * 0.6, tankX = BT[0] + Math.sqrt((0.3 * BS) ** 2 - (bp[2][2] - BT[2]) ** 2);
  // chilled out / in: leave the port, turn back, run to the roof sleeves (they continue down the riser)
  const sleeve = M.paint("#4A4A48", 0.7);
  [[bp[0], -1.3], [bp[1], -1.15]].forEach(([q, zEnd]) => { const [x, y, z] = q as [number, number, number];
    roof.add(tube(plumb([[x, y, z], [x - 0.15, y, z], [x - 0.15, y, zEnd as number], [x - 0.15, 0.0, zEnd as number]], 0.08), pr, BLUE, 60));
    roof.add(cyl(pr * 1.8, 0.12, sleeve, x - 0.15, 0.06, zEnd as number, 20)); });
  roof.add(box(0.06, bp[0][1], 0.06, M.steel(), bp[0][0] - 0.15, bp[0][1] / 2, -0.45, 0.005));           // pipe stand halfway (≤ 1.5 m spans)
  roof.add(box(0.06, bp[1][1], 0.06, M.steel(), bp[1][0] - 0.15, bp[1][1] / 2, -0.45 + 0.001, 0.005));
  // hot out / in: straight to the tank
  [bp[2], bp[3]].forEach(([x, y, z]) => roof.add(tube(plumb([[x, y, z], [tankX, y, z]], 0.05), pr, RED, 30)));
  // the part that changes with the building: an architectural louvre screen rising along the back and the side
  const fins = new THREE.Group(); roof.add(fins); const finM = M.render("#9A9284");
  for (let x = -4.2; x <= 4.21; x += 0.32) fins.add(box(0.06, 1, 0.22, finM, x, 0.5, -1.38, 0.005));
  for (let z = -1.2; z <= 1.61; z += 0.32) fins.add(box(0.22, 1, 0.06, finM, -4.2, 0.5, z, 0.005));
  roof.add(contactShadow(9.5, 4, 0.7));
  const roofFade = prepFade(roof);
  const roofUnits = [bigU];
  // ---- capture: the heat a normal outdoor unit would throw upward, drawn back into AVITOR instead
  const plume = particles(220, (i, t, o) => {
    const ph = (((hash(i) + t * (0.3 + 0.15 * hash(i, 1))) % 1) + 1) % 1;
    const a = hash(i, 3) * 6.28, r = 0.16 * Math.sqrt(hash(i, 4)) * (1 + ph * 2.6);
    o[0] = Math.cos(a) * r + ph * 0.25; o[1] = ph * 2.1; o[2] = Math.sin(a) * r;
    o[3] = 0.55 * Math.sin(ph * Math.PI) * (1 - ph * 0.25); o[4] = 0.55 + ph * 0.9;
    o[5] = 1.0; o[6] = 0.5 + 0.2 * (1 - ph); o[7] = 0.22;
  }, C.amber);
  root.add(plume.points);
  // ---- power: two feeds for the old way (VRF, geysers), one lighter feed for AVITOR
  const feeds = [[-4.2, 3.0], [-1.45, 3.0], [3.1, 1.0]].map(([x, d]) => {
    const f = flowPipe([new THREE.Vector3(x, 0.03, -9), new THREE.Vector3(x, 0.03, -0.75)], d > 2 ? 0.035 : 0.022, SAVE, {density: d}); root.add(f.group); return {f, d}; });
  // ---- phone, places, seven models
  const phone = buildHomePhone(); root.add(phone.group);
  const places = buildPlaces(); places.forEach((p, i) => { p.group.position.set(PLACES_X[i], 0, 0); root.add(p.group); });
  const units7 = UNITS7_X.map(([x, s]) => { const u = buildAvitor(); u.group.position.set(x, 0, 0); u.group.scale.setScalar(s); u.group.rotation.y = -0.35; root.add(u.group); return u; });
  return {root, floor, pool, skyMat, sk, city, home, veil, greyBox, office, unit, tank, sweep, rings, toks, vrf, geysers, bars, segV, segH, segA, ghostBox, barsFade, H_V, H_H, H_A,
    car, road, roadG, roadFade, loopG, loops, loopFade, roof, roofUnits, roofFade, fins, plume, feeds, phone, places, units7};
}
type World = ReturnType<typeof buildWorld>;

function apply(w: World, st: S, t: number, key: THREE.DirectionalLight, rim: THREE.DirectionalLight, scene: THREE.Scene) {
  const dk = 1 - 0.75 * st.dark;
  const xr = 1 - 0.7 * st.xray;
  w.pool.position.set(st.cam[3], 0.002, st.cam[5]); (w.pool.material as THREE.MeshBasicMaterial).opacity = st.pool * dk;
  w.floor.position.x = st.cam[3]; w.floor.position.z = st.cam[5];
  w.skyMat.uniforms.k.value = st.sky * (0.45 + 0.55 * dk); w.skyMat.uniforms.night.value = st.night;
  (scene.fog as THREE.Fog).color.set("#2E3633").multiplyScalar(0.75 * dk);
  w.city.set((0.4 + 0.6 * st.night) * dk, t);
  key.intensity = 1.25 * dk * xr * (1 - 0.35 * st.night); const front = clamp((st.cam[2] + 4) / 6); rim.intensity = 0.8 * dk * (0.2 + 0.8 * front);
  key.color.set("#FFE2C2").lerp(new THREE.Color("#BFD0E8"), st.night);
  scene.environmentIntensity = 0.26 * dk * xr * (1 - 0.3 * st.night) * (0.55 + 0.45 * front);
  key.target.position.set(st.cam[3], 0, st.cam[5]); key.position.set(st.cam[3] - 9, 13, st.cam[5] + 9); key.target.updateMatrixWorld();

  // ---- home
  const H = w.home;
  const hOn = st.homeO > 0.002;
  H.group.visible = hOn; H.group.position.y = st.homeY;
  H.fadeBase(hOn ? dk : 0);
  const lamp = (H.base as any).lamp as THREE.PointLight; lamp.intensity = 2.5 * dk * (0.5 + 0.5 * st.night) * xr;
  const isLifted = st.lift.map((l) => l > 0.01);
  const GREY = new THREE.Color("#6A6E76");
  H.rooms.forEach((r, i) => {
    const L = LIFT(r.front); const k = st.lift[i];
    r.group.position.set(r.cx, k * L.y, r.cz + k * L.z); r.group.rotation.y = st.turn[i];
    r.fade(hOn ? 1 : 0);
    const dim = isLifted[i] ? 0 : st.dimOthers;
    const paused = i === PAUSED ? st.fault : 0;
    r.light.intensity = 7.0 * st.lights * dk * (1 - 0.6 * st.xray) * (1 - 0.8 * dim) * (1 + 0.6 * st.night) * (1 - 0.7 * paused);
    r.tint.color.copy(C.blue).multiplyScalar(0.09 * st.cool[i]).add(C.amber.clone().multiplyScalar(0.16 * st.warm[i])).multiplyScalar(dk);
    r.cool.set(st.cool[i] * dk * (1 - 0.5 * dim), t + i * 3.1);
    r.cas.forEach((c) => { c.led.color.copy(C.ice).lerp(new THREE.Color("#FFB347"), paused).multiplyScalar(2.2 * (st.cool[i] > 0.05 || paused > 0.05 ? 1 : 0.25)); });
    if (r.warm) r.warm.set({o: st.warm[i] * dk * (0.35 + 0.65 * Math.max(st.xray, isLifted[i] ? 1 : 0)), t, speed: 0.8, color: HOT});
    if (r.warmGlow) (r.warmGlow.material as THREE.MeshBasicMaterial).opacity = st.warm[i] * 0.8 * dk;
    r.water.forEach((p) => p.set(st.water[i] * dk, t + i));
    r.steam.forEach((p) => p.set(st.water[i] * dk * 0.7, t + i));
    const flowCol = (kk: string) => (kk === "hot" ? HOT : kk === "sup" ? C.blue : C.ice).clone().lerp(WATER, st.onlyWater).lerp(GREY, kk !== "hot" ? paused : 0);
    r.flows.forEach(({k: kk, f}) => {
      const base = kk === "hot" ? st.hotO : st.chillO;
      const pz = kk !== "hot" ? 1 - 0.85 * paused : 1;
      const vis = Math.max(st.xray, isLifted[i] ? 0.9 : 0);
      f.set({o: base * vis * pz * dk, reveal: isLifted[i] ? 1 : st.localR, t: pz < 0.5 ? 0 : t, speed: 1.1 * pz, color: flowCol(kk)});
    });
  });
  const flowCol = (kk: string) => (kk === "hot" || kk === "loop" ? HOT : kk === "sup" ? C.blue : C.ice).clone().lerp(WATER, st.onlyWater);
  H.spine.forEach(({k, f}) => f.set({o: (k === "hot" ? st.hotO : st.chillO) * st.xray * dk, reveal: st.spineR, t, speed: 1.1, color: flowCol(k)}));
  H.yard.forEach(({k, f}) => f.set({o: (k === "hot" || k === "loop" ? st.hotO : st.chillO) * st.xray * dk, reveal: st.yardR, t, speed: 1.1, color: flowCol(k)}));
  (w.veil.material as THREE.MeshBasicMaterial).opacity = 0.62 * st.dimOthers * (hOn ? 1 : 0);
  w.veil.visible = st.dimOthers > 0.01 && hOn; w.veil.position.y = 1.55 + st.homeY;
  const rp = H.rooms[PAUSED];
  w.greyBox.visible = st.fault > 0.01 && hOn;
  w.greyBox.scale.set(rp.w - 0.06, 2.2, rp.d - 0.06); w.greyBox.position.set(rp.cx, 1.12 + st.homeY, rp.cz);   // inside the walls, wall height
  (w.greyBox.material as THREE.MeshBasicMaterial).opacity = 0.74 * st.fault * dk;

  // ---- office
  const oOn = st.officeO > 0.002;
  w.office.group.visible = oOn; w.office.group.position.y = st.officeY; w.office.fade(st.officeO * dk);
  w.office.cool.set(st.officeOn * st.officeO * dk, t);
  w.office.water.forEach((p) => p.set(st.officeOn * st.officeO * dk, t));
  w.office.flows.forEach((f) => f.set({o: 0.55 * st.officeOn * st.officeO * dk, reveal: 1, t, speed: 1.1}));
  w.office.lights.forEach((l) => (l.intensity = 6.5 * st.officeO * dk));

  // ---- AVITOR + tank
  const [ux, uy, uz, us, ury] = st.unit;
  const onYard = Math.abs(ux - UNIT_AT.x) < 0.5 && Math.abs(uz - UNIT_AT.z) < 0.5;
  w.unit.group.position.set(ux, uy + (onYard ? st.homeY : 0), uz); w.unit.group.scale.setScalar(us); w.unit.group.rotation.y = ury;
  w.unit.fade(st.unitO * dk);
  w.unit.fan.rotation.z = -t * 10 * st.spin;
  const blink = st.blink > 0.01 ? 0.5 + 0.5 * Math.sign(Math.sin(t * 7)) : 1;
  w.unit.led.color.copy(C.green).lerp(C.amber, st.led).multiplyScalar(2.4 * blink);
  const [tx, ty, tz, ts] = st.tank;
  w.tank.group.position.set(tx, ty + (Math.abs(tx - TANK_AT.x) < 0.5 ? st.homeY : 0), tz); w.tank.group.scale.setScalar(ts); w.tank.fade(st.tankO * dk); w.tank.setFill(st.fill, t);
  w.sweep.visible = st.sweep > -0.99 && st.sweep < 1.59 && st.unitO > 0.1;
  w.sweep.position.set(ux + lerp(-0.8, 0.8, clamp((st.sweep + 1) / 2.6)), 0.7, uz + 0.32);
  (w.sweep.material as THREE.MeshBasicMaterial).opacity = Math.sin(clamp((st.sweep + 1) / 2.6) * Math.PI) * 0.3 * st.unitO;
  w.rings.forEach((m, i) => { const ph = (t * 0.7 + i / 3) % 1; m.visible = st.signal > 0.01;
    m.position.set(ux, 1.45 * us + (onYard ? st.homeY : 0), uz); m.scale.setScalar(0.4 + 3.2 * ph); (m.material as THREE.MeshBasicMaterial).opacity = st.signal * (1 - ph) * 0.8 * dk; });
  w.toks.forEach((k, i) => {
    const s = st.tokS[i];
    const P = TOKP[i]; k.g.position.set(P[0], P[1] + 0.05 * Math.sin(t * 0.8 + i * 2), P[2]);
    k.g.scale.setScalar(Math.max(0.001, s));
    k.g.lookAt(st.cam[0], st.cam[1], st.cam[2]);
    k.fade(st.tokO * clamp(s * 2) * dk);
  });
  // ---- VRF + geysers
  w.vrf.group.position.x = -1.0 + st.vrfX; w.geysers.forEach((h, i) => (h.group.position.x = 0.75 + i + st.vrfX));
  w.vrf.fade(st.vrfO * dk); w.vrf.fans.forEach((f) => (f.rotation.y = t * 9)); w.vrf.vent.set(st.vent * st.vrfO * dk, t);
  w.geysers.forEach((h, i) => { h.fade(st.geysersO * dk); h.glowMat.color.copy(C.red).multiplyScalar(0.3 + 2.6 * st.geysersHot * (0.8 + 0.2 * Math.sin(t * 8 + i))); });
  // ---- power columns
  w.barsFade(st.barsO * dk);
  const hv = Math.max(0.001, w.H_V * st.barL), hh = Math.max(0.001, w.H_H * st.barL), ha = Math.max(0.001, w.H_A * st.barR);
  w.segV.scale.y = hv; w.segV.position.y = hv / 2; w.segH.scale.y = hh; w.segH.position.y = hv + hh / 2 + 0.01;
  w.segA.scale.y = ha; w.segA.position.y = ha / 2;
  const gh = (w.H_V + w.H_H) - w.H_A;
  w.ghostBox.scale.set(1, gh, 1); w.ghostBox.position.set(1.3, w.H_A + gh / 2, 0);
  (w.ghostBox.material as THREE.LineBasicMaterial).opacity = st.ghost * st.barsO * dk * (0.65 + 0.35 * Math.sin(t * 4));
  w.ghostBox.visible = st.ghost * st.barsO > 0.01;
  // ---- the car drives; the camera tracks it (director), so the road, dashes and lamps stream past
  w.car.group.position.set(st.drive + st.roadX, 0, 0); w.car.fade(st.carO * dk);
  w.roadG.position.x = st.roadX % 84; w.road.group.position.x = st.roadX % 84;
  w.car.wheels.forEach((wh) => (wh.rotation.z = -st.drive / w.car.radius));   // axle along Z, rolling toward +X
  w.roadFade(st.carO * dk);
  w.road.set({o: st.carO * st.road * dk, reveal: st.road, t, speed: 1.4});
  // ---- studio loop
  w.loopFade(st.loopO * dk); w.loops.forEach((f) => f.set({o: st.loopO * dk, t, speed: 1.0, color: HOT}));
  // ---- commercial roof
  w.roofFade(st.bigO * dk); w.roof.visible = st.bigO > 0.002; w.roofUnits.forEach((u) => (u.fan.rotation.z = -t * 6));
  w.fins.scale.y = Math.max(0.001, 2.6 * smooth(st.screen)); w.fins.visible = st.screen > 0.01;
  // ---- capture plume, above the studio unit: rising (thrown away), then reversed (drawn back in)
  w.plume.points.position.set(STUDIO_UNIT[0], AV.H + 0.08, STUDIO_UNIT[2]);
  w.plume.set(st.plume * st.unitO * dk, st.plumeT);
  // ---- power feeds
  w.feeds.forEach(({f, d}, i) => f.set({o: st.powerO * dk * (i < 2 ? st.vrfO : st.unitO), reveal: st.powerR, t, speed: d > 2 ? 2.2 : 0.9}));
  // ---- phone
  w.phone.group.position.set(0.7, 1.15 + st.phoneY, 0); w.phone.group.rotation.set(-0.05, -0.18 + 0.05 * Math.sin(t * 0.6), 0.02);
  w.phone.fade(st.phoneO * dk); if (st.phoneO > 0.01) w.phone.draw(st.phoneS, st.press, t);
  // ---- places + seven models
  w.places.forEach((p, i) => { const k = st.placesO[i]; p.group.scale.set(1, Math.max(0.001, smooth(k)), 1); p.fade(clamp(k * 2) * dk); p.group.visible = k > 0.002; });
  w.units7.forEach((u, i) => { const k = st.units7[i]; u.group.position.y = -0.5 * (1 - k); u.fade(k * dk); u.fan.rotation.z = -t * 9; u.group.visible = k > 0.002; });
}

function World({t}: {t: number}) {
  const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene);
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const rig = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 0.92;
    gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFShadowMap;
    const key = new THREE.DirectionalLight("#FFE2C2", 1.5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
    const sc = key.shadow.camera as THREE.OrthographicCamera; sc.left = -16; sc.right = 16; sc.top = 16; sc.bottom = -16; sc.near = 1; sc.far = 70;
    key.shadow.bias = -0.0004; key.shadow.normalBias = 0.03;
    const rim = new THREE.DirectionalLight("#7FC2C9", 0.8); rim.position.set(8, 9, -12);
    scene.add(key, key.target, rim, new THREE.AmbientLight("#ffffff", 0.06));
    return {w: buildWorld(scene), key, rim};
  }, [gl, scene]);
  const {st} = stateAt(t);
  apply(rig.w, st, t, rig.key, rig.rim, scene);
  camera.position.set(st.cam[0], st.cam[1], st.cam[2]); camera.fov = st.cam[6]; camera.near = 0.1; camera.far = 300;
  camera.lookAt(st.cam[3], st.cam[4], st.cam[5]); camera.updateProjectionMatrix();
  return null;
}

const BLACK = new THREE.MeshBasicMaterial({color: "#000000"});
class GlowPass extends Pass {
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
function Post() {
  const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene), camera = useThree((s) => s.camera);
  const comp = useMemo(() => {
    const bloom = new EffectComposer(gl); bloom.renderToScreen = false; bloom.setSize(1280, 720);
    bloom.addPass(new GlowPass(scene, camera));
    bloom.addPass(new UnrealBloomPass(new THREE.Vector2(1280, 720), 0.4, 0.4, 0.0));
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
        void main(){ vec4 b = texture2D(baseTexture, vUv); vec2 d = vUv - 0.5; float vig = 1.0 - 0.3 * dot(d, d) * 2.2;
          vec3 c = (b.rgb + texture2D(bloomTexture, vUv).rgb) * vig;
          c = mix(c, c * vec3(1.03, 1.0, 0.95), 0.6);
          gl_FragColor = vec4(c, b.a); }`}), "baseTexture"));
    fin.addPass(new OutputPass());
    return {bloom, fin};
  }, [gl, scene, camera]);
  useFrame(() => { comp.bloom.render(); comp.fin.render(); }, 1);
  return null;
}

export const Stage01X: React.FC<{t: number}> = ({t}) => {
  // the car model loads at import; hold the frame until it is in, then draw (an async mesh would miss the frame)
  const [ready, setReady] = useState(false);
  const [h] = useState(() => delayRender("ev car"));
  useEffect(() => { Promise.all([evCarReady, homeModelsReady]).then(() => setReady(true)); }, []);
  useEffect(() => { if (ready) continueRender(h); }, [ready, h]);
  if (!ready) return null;
  return <ThreeCanvas width={1280} height={720} gl={{antialias: true, alpha: false, powerPreference: "high-performance"}} style={{position: "absolute", inset: 0}}>
    <color attach="background" args={["#000000"]} />
    <World t={t} />
    <Post />
  </ThreeCanvas>;
};
