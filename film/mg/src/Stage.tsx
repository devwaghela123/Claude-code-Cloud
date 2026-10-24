/* The 3D stage. The world is built once (imperatively, like a set), then every frame the director's state is applied to it. */
import React, {useMemo} from "react";
import * as THREE from "three";
import {useThree} from "@react-three/fiber";
import {ThreeCanvas} from "@remotion/three";
import {useFrame} from "@react-three/fiber";
import {EffectComposer} from "three/examples/jsm/postprocessing/EffectComposer.js";
import {RenderPass} from "three/examples/jsm/postprocessing/RenderPass.js";
import {UnrealBloomPass} from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import {OutputPass} from "three/examples/jsm/postprocessing/OutputPass.js";
import {ShaderPass} from "three/examples/jsm/postprocessing/ShaderPass.js";
import {GTAOPass} from "three/examples/jsm/postprocessing/GTAOPass.js";
import {Pass, FullScreenQuad} from "three/examples/jsm/postprocessing/Pass.js";
import {RoomEnvironment} from "three/examples/jsm/environments/RoomEnvironment.js";
import {C, M, V, radial, prepFade, plumb, clamp, smooth, lerp, contactShadow, glow} from "./world/kit";
import {flowPipe, particles, stream, hash} from "./world/fx";
import {buildHouse, buildGarden, buildUnit, buildTank, buildToken, buildBuildings, buildVRF, drawMeter, ROOF, SHOWER_AT, Glyph, buildFloorHeat, buildEstate, buildHomes, POOL, SHOWER_OUT, CABIN} from "./world/models";
import {stateAt, S, HOME_X} from "./world/director";
import {glyph3d} from "./world/type3d";

const WATER = new THREE.Color("#5FD3FF");

function buildWorld(scene: THREE.Scene) {
  const root = new THREE.Group();
  // ---- studio: floor, light pool, fog, sky
  const floor = new THREE.Mesh(new THREE.CircleGeometry(30, 96), new THREE.MeshStandardMaterial({color: "#2A3343", roughness: 0.82, metalness: 0.05, envMapIntensity: 0.35,
    transparent: true, alphaMap: radial([[0, "#ffffff"], [0.55, "#ffffff"], [1, "#000000"]], 512), depthWrite: true}));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; floor.renderOrder = -5; root.add(floor);
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(26, 26), new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,226,196,0.07)"], [0.5, "rgba(255,226,196,0.02)"], [1, "rgba(255,255,255,0)"]]),
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}));
  pool.rotation.x = -Math.PI / 2; pool.position.y = 0.003; root.add(pool);
  scene.fog = new THREE.Fog(0x000000, 24, 62);
  const skyMat = new THREE.ShaderMaterial({
    uniforms: {top: {value: new THREE.Color()}, hor: {value: new THREE.Color()}, band: {value: new THREE.Color()}, opacity: {value: 0}},
    vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
    fragmentShader: `uniform vec3 top, hor, band; uniform float opacity; varying vec3 vP;
      void main(){ float h = clamp(vP.y * 1.5, 0.0, 1.0); vec3 c = mix(hor, top, pow(h, 0.62));
        c += band * exp(-abs(vP.y - 0.02) * 9.0);                      // a low warm glow on the horizon
        gl_FragColor = vec4(c, opacity); }`,
    side: THREE.BackSide, transparent: true, depthWrite: false, fog: false});
  const sky = new THREE.Mesh(new THREE.SphereGeometry(80, 48, 24), skyMat); sky.renderOrder = -10; root.add(sky);
  const disc = (col: string, size: number) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshBasicMaterial({map: radial([[0, col], [0.12, col], [0.2, "rgba(255,220,180,0.35)"], [1, "rgba(0,0,0,0)"]]),
      transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, toneMapped: false}));
    root.add(glow(m)); return m;
  };
  const sun = disc("rgba(255,236,200,1)", 16), moon = disc("rgba(210,225,255,1)", 9);

  // ---- the home and everything that lives in it (one group so it can rise and sink together)
  const hs = new THREE.Group(); root.add(hs);
  const house = buildHouse(); hs.add(house.group);
  const garden = buildGarden(); hs.add(garden.group);
  hs.add(contactShadow(9, 7, 0.85));
  const pipeNet = (pts: [number, number, number][][], col: THREE.Color, r = 0.05) => pts.map((p) => flowPipe(plumb(p, 0.15), r, col));
  // supply runs over the roof to the cut face, down a riser in front of the partition, and along the ceilings to each cassette
  const SUP = [
    [[0.38, 6.67, -0.85], [-0.12, 6.67, -0.85], [-0.12, 6.67, 2.05], [-0.12, 5.7, 2.05], [-1.6, 5.7, 2.05], [-1.6, 5.7, 0.35], [-1.6, 5.8, 0.35]],
    [[-0.12, 5.7, 2.05], [-0.12, 2.75, 2.05], [-1.5, 2.75, 2.05], [-1.5, 2.75, -0.3], [-1.5, 2.83, -0.3]],
    [[-0.12, 2.75, 2.05], [1.55, 2.75, 2.05], [1.55, 2.75, -0.6], [1.55, 2.83, -0.6]],
  ] as [number, number, number][][];
  const RET = SUP.map((p) => p.map(([x, y, z]) => [x + 0.17, y - 0.1, z - 0.17] as [number, number, number]).reverse());
  RET[0][RET[0].length - 1] = [0.38, 6.9, -0.85];
  RET[0][RET[0].length - 2] = [0.05, 6.9, -0.69];
  const sup = pipeNet(SUP, C.blue), ret = pipeNet(RET, C.red);
  const hot = pipeNet([[[0.38, 7.51, -0.85], [0.1, 7.51, -0.85], [0.1, 7.51, -1.0], [-0.42, 7.51, -1.0]]], C.amber);
  const out = pipeNet([[[-0.9, 6.3, -0.52], [-0.9, 6.3, -0.3], [2.6, 6.3, -0.3], [2.6, 6.3, -1.55], [2.45, 6.3, -1.55], [2.45, 5.25, -1.55]]], C.gold);
  const cableG = flowPipe(plumb([[3.2, 1.82, 1.62], [3.2, 3.22, 1.62], [2.85, 3.22, 1.62], [0.45, 3.22, 1.62], [0.45, 3.22, -0.66], [0.45, 4.3, -0.66]], 0.12), 0.022, C.volt, {density: 3, base: 0.25});
  const cableA = flowPipe(plumb([[3.24, 1.82, 1.78], [3.24, 4.05, 1.78], [3.24, 4.05, 1.28]], 0.12), 0.018, C.volt, {density: 3, base: 0.25});
  for (const f of [...sup, ...ret, ...hot, ...out, cableG, cableA]) hs.add(f.group);
  // particles in the home
  const cas = house.cassettes;
  const coolMotes = particles(270, (i, t, o) => {
    const c = cas[i % 3], ph = (hash(i) + t * 0.22) % 1, a = hash(i, 1) * 6.283, r = 0.15 + ph * (0.5 + 0.6 * hash(i, 2));
    o[0] = c.x + Math.cos(a) * r; o[1] = c.y - 0.1 - ph * 2.3; o[2] = c.z + Math.sin(a) * r;
    o[3] = 0.85 * Math.sin(ph * Math.PI); o[4] = 0.18 + 0.18 * hash(i, 3);
  }, C.ice);
  const rooms = [V(-1.5, 0.2, 0.3), V(1.6, 0.2, 0.2), V(-1.5, 3.15, 0.3)];
  const riseMotes = particles(200, (i, t, o) => {
    const r = rooms[i % 3], ph = (hash(i) + t * 0.18) % 1;
    const sx = (hash(i, 1) - 0.5) * 2.4, sz = (hash(i, 2) - 0.5) * 3.0;
    const c = cas[i % 3], k = ph * ph;
    o[0] = lerp(r.x + sx, c.x, k); o[1] = lerp(r.y + 0.3, c.y - 0.1, ph); o[2] = lerp(r.z + sz, c.z, k);
    o[3] = 0.9 * Math.sin(ph * Math.PI); o[4] = 0.2 + 0.15 * hash(i, 3);
  }, C.amber);
  const AC_IN = V(3.05, 4.55, 0.85);
  const heatIn = particles(180, (i, t, o) => {
    const r = rooms[i % 2 === 0 ? 0 : 2], ph = (hash(i) + t * 0.25) % 1;
    const s0 = V(r.x + (hash(i, 1) - 0.5) * 2.4, r.y + 0.5 + hash(i, 4) * 1.4, r.z + (hash(i, 2) - 0.5) * 3);
    const ctl = V(0.6, (r.y > 1 ? 5.5 : 2.6), 0.4);
    const a = (1 - ph) ** 2, b = 2 * ph * (1 - ph), c = ph * ph;
    o[0] = s0.x * a + ctl.x * b + AC_IN.x * c; o[1] = s0.y * a + ctl.y * b + AC_IN.y * c; o[2] = s0.z * a + ctl.z * b + AC_IN.z * c;
    o[3] = 0.9 * Math.sin(ph * Math.PI); o[4] = 0.22 + 0.12 * hash(i, 3);
  }, C.red);
  const plume = particles(220, (i, t, o) => {
    const ph = (hash(i) + t * 0.32) % 1, a = hash(i, 1) * 6.283, sp = ph * (0.3 + 1.3 * hash(i, 2));
    o[0] = 3.5 + ph * 4.2; o[1] = 4.55 + Math.sin(a) * sp + ph * ph * 1.4; o[2] = 0.75 + Math.cos(a) * sp;
    o[3] = (1 - ph) * Math.min(1, ph * 6); o[4] = 0.3 + ph * 0.9;
    o[5] = 1.0; o[6] = 0.35 + 0.25 * (1 - ph); o[7] = 0.15;
  }, C.red);
  const shower = stream(160, SHOWER_AT, 1.92, 0.14, C.amber, 1.5);
  const steam = particles(70, (i, t, o) => {
    const ph = (hash(i) + t * 0.12) % 1;
    o[0] = SHOWER_AT.x + (hash(i, 1) - 0.5) * 1.0 + Math.sin(t + i) * 0.1; o[1] = 3.2 + ph * 2.4; o[2] = SHOWER_AT.z + (hash(i, 2) - 0.2) * 1.2;
    o[3] = 0.28 * Math.sin(ph * Math.PI); o[4] = 0.9 + ph * 1.2; o[5] = 1; o[6] = 0.9; o[7] = 0.8;
  }, C.white);
  const shimmer = particles(50, (i, t, o) => {
    const ph = (hash(i) + t * 0.5) % 1;
    o[0] = 0.42 + (hash(i, 1) - 0.5) * 0.4; o[1] = 4.4 + ph * 1.2; o[2] = -0.75 + (hash(i, 2) - 0.5) * 0.3;
    o[3] = 0.8 * Math.sin(ph * Math.PI); o[4] = 0.2;
  }, C.red);
  const warmMotes = particles(270, (i, t, o) => {          // heater mode: warm air falling from the cassettes
    const c = cas[i % 3], ph = (hash(i, 7) + t * 0.2) % 1, a = hash(i, 8) * 6.283, r = 0.15 + ph * (0.55 + 0.6 * hash(i, 9));
    o[0] = c.x + Math.cos(a) * r; o[1] = c.y - 0.1 - ph * 2.3; o[2] = c.z + Math.sin(a) * r;
    o[3] = 0.85 * Math.sin(ph * Math.PI); o[4] = 0.2 + 0.18 * hash(i, 10);
  }, C.amber);
  // one cassette at a time: cool or warm air per room (a home running everything at once)
  const roomMotes = (k: number, col: THREE.Color, seed: number) => particles(110, (i, t, o) => {
    const c = cas[k], ph = (hash(i, seed) + t * 0.21) % 1, a = hash(i, seed + 1) * 6.283, r = 0.15 + ph * (0.5 + 0.6 * hash(i, seed + 2));
    o[0] = c.x + Math.cos(a) * r; o[1] = c.y - 0.1 - ph * 2.3; o[2] = c.z + Math.sin(a) * r;
    o[3] = 0.85 * Math.sin(ph * Math.PI); o[4] = 0.18 + 0.18 * hash(i, seed + 3);
  }, col);
  const roomCool = [0, 1, 2].map((k) => roomMotes(k, C.ice, 20 + k * 5)), roomWarm = [0, 1, 2].map((k) => roomMotes(k, C.amber, 40 + k * 5));
  const tap = stream(60, V(1.6, 1.3, -1.72), 0.3, 0.03, C.amber, 1.6);
  const tapSteam = particles(30, (i, t, o) => {
    const ph = (hash(i, 60) + t * 0.15) % 1;
    o[0] = 1.6 + (hash(i, 61) - 0.5) * 0.4 + Math.sin(t + i) * 0.05; o[1] = 1.05 + ph * 0.9; o[2] = -1.75 + (hash(i, 62) - 0.5) * 0.3;
    o[3] = 0.25 * Math.sin(ph * Math.PI); o[4] = 0.5 + ph * 0.6; o[5] = 1; o[6] = 0.9; o[7] = 0.8;
  }, C.white);
  for (const p of [coolMotes, riseMotes, heatIn, plume, shower, steam, shimmer, warmMotes, ...roomCool, ...roomWarm, tap, tapSteam]) hs.add(p.points);
  // ---- the estate: floor heating, pool, outdoor shower, guest cabin and the hot-water lines that reach them
  const floorHeat = buildFloorHeat(); hs.add(floorHeat.group);
  const estate = buildEstate();
  for (const pt of estate.parts) hs.add(pt.g);
  const g0 = 0.06;
  const SITE: [number, number, number][][] = [
    [[0.6, g0, 2.42], [1.75, g0, 2.42], [1.75, g0, 4.35], [POOL.x0 - 0.02, g0, 4.35]],
    [[-0.1, g0, 2.42], [-0.1, g0, 4.45], [SHOWER_OUT.x, g0, 4.45], [SHOWER_OUT.x, g0, SHOWER_OUT.z - 0.62]],
    [[-3.27, g0, 1.9], [-3.9, g0, 1.9], [-3.9, g0, 0.4], [CABIN.x1 + 0.06, g0, 0.4]],
  ];
  const site = SITE.map((p) => flowPipe(plumb(p, 0.3), 0.045, C.amber, {density: 1.2}));
  for (const f of site) hs.add(f.group);
  const ENDS = [V(POOL.x0 - 0.02, g0, 4.35), V(SHOWER_OUT.x, g0, SHOWER_OUT.z - 0.62), V(CABIN.x1 + 0.06, g0, 0.4)];
  const endRings = ENDS.map((p) => {
    const m = new THREE.Mesh(new THREE.RingGeometry(0.16, 0.22, 48), new THREE.MeshBasicMaterial({color: C.gold.clone().multiplyScalar(1.6), toneMapped: false, transparent: true,
      blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide}));
    m.rotation.x = -Math.PI / 2; m.position.copy(p).setY(0.07); hs.add(glow(m)); return m;
  });

  // ---- AVITOR, tank (move between hero stage and the roof)
  const unit = buildUnit(); root.add(unit.group);
  const tank = buildTank(); root.add(tank.group);
  const loopPts = (tilt: number, ph: number) => { const pts: THREE.Vector3[] = []; for (let k = 0; k <= 64; k++) { const a = ph + (k / 64) * Math.PI * 2; pts.push(V(Math.cos(a) * 2.2, 1.4 + Math.sin(a) * 2.2 * tilt, Math.sin(a) * 1.5)); } return pts; };
  const loops = [flowPipe(loopPts(0.22, 0), 0.03, C.blue, {density: 0.5}), flowPipe(loopPts(-0.22, 1.2), 0.03, C.red, {density: 0.5})];
  for (const l of loops) root.add(l.group);

  // ---- tokens: three things
  const tokens = [buildToken("snow", C.ice), buildToken("drop", C.amber), buildToken("bolt", C.green)];
  for (const k of tokens) root.add(k.group);

  // ---- ten showers
  const showers = new THREE.Group(); root.add(showers);
  const showerStreams: ReturnType<typeof stream>[] = [];
  const showerFades: ((o: number) => void)[] = [];
  for (let i = 0; i < 10; i++) {
    const x = -5.4 + i * 1.2;
    const g = new THREE.Group();
    const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.6, 12), M.steel()); arm.position.set(x, 4.55, 0); g.add(arm);
    const head = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.12, 0.05, 32), M.steel()); head.position.set(x, 4.24, 0); g.add(head);
    const puddle = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.4), new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,160,70,0.6)"], [1, "rgba(0,0,0,0)"]]), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}));
    puddle.rotation.x = -Math.PI / 2; puddle.position.set(x, 0.01, 0); g.add(puddle);
    const s = stream(90, V(x, 4.2, 0), 4.2, 0.13, C.amber, 1.1); g.add(s.points);
    showers.add(g); showerStreams.push(s); showerFades.push(prepFade(g));
  }

  // ---- power columns
  const cols = new THREE.Group(); root.add(cols);
  const glassCol = (x: number) => { const m = new THREE.Mesh(new THREE.BoxGeometry(1.15, 3.3, 1.15), M.glass()); m.position.set(x, 1.65, 0); (m.material as THREE.MeshPhysicalMaterial).opacity = 0.12; cols.add(m); return m; };
  glassCol(-1.6); glassCol(1.6);
  const fillMat = (c: THREE.Color) => new THREE.MeshStandardMaterial({color: c, emissive: c, emissiveIntensity: 0.22, roughness: 0.3, transparent: true});
  const acSeg = new THREE.Mesh(new THREE.BoxGeometry(1.0, 1, 1.0), fillMat(new THREE.Color("#7C9CC8")));
  const gzSeg = new THREE.Mesh(new THREE.BoxGeometry(1.0, 1, 1.0), fillMat(new THREE.Color("#E07A3A")));
  const avSeg = new THREE.Mesh(new THREE.BoxGeometry(1.0, 1, 1.0), fillMat(C.green.clone()));
  const ghost = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(1.0, 1, 1.0)), new THREE.LineBasicMaterial({color: C.green, transparent: true}));
  const ghostFill = new THREE.Mesh(new THREE.BoxGeometry(1.0, 1, 1.0), new THREE.MeshBasicMaterial({color: C.green, transparent: true, opacity: 0.08, depthWrite: false}));
  cols.add(acSeg, gzSeg, avSeg, ghost, ghostFill);
  cols.add(contactShadow(6, 3, 0.7));
  const colsFade = prepFade(cols);

  // ---- rings (cool air / warm air / hot water)
  const rings = new THREE.Group(); root.add(rings);
  const ringFill: THREE.ShaderMaterial[] = [], ringCaps: THREE.Mesh[] = [];
  const RC = [[C.ice, C.blue], [C.gold, C.amber], [C.amber, C.red]];
  for (let i = 0; i < 3; i++) {
    const g = new THREE.Group(); g.position.set(-3.3 + i * 3.3, 1.95, 0);
    const track = new THREE.Mesh(new THREE.TorusGeometry(1.05, 0.1, 20, 160), new THREE.MeshStandardMaterial({color: "#39435A", roughness: 0.6, transparent: true, opacity: 0.55}));
    g.add(track);
    const fm = new THREE.ShaderMaterial({uniforms: {fill: {value: 0}, a: {value: RC[i][0].clone()}, b: {value: RC[i][1].clone()}, opacity: {value: 1}},
      vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
      fragmentShader: `uniform float fill, opacity; uniform vec3 a, b; varying vec2 vUv;
        void main(){ if (vUv.x > fill) discard; vec3 c = mix(a, b, vUv.x / max(fill, 0.001)); gl_FragColor = vec4(c * 0.95, opacity); }`,
      transparent: true, toneMapped: false});
    const fill = new THREE.Mesh(new THREE.TorusGeometry(1.05, 0.105, 20, 200), fm);
    fill.rotation.z = Math.PI / 2; fill.scale.x = -1;
    g.add(glow(fill)); ringFill.push(fm);
    const cap = new THREE.Mesh(new THREE.SphereGeometry(0.105, 20, 12), new THREE.MeshBasicMaterial({color: RC[i][1].clone().multiplyScalar(1.2), toneMapped: false, transparent: true}));
    g.add(glow(cap)); ringCaps.push(cap);
    rings.add(g);
  }
  const ringsFade = prepFade(rings);

  // ---- compare: VRF vs AVITOR outputs
  const cmp = new THREE.Group(); root.add(cmp);
  const vrf = buildVRF(); vrf.group.position.set(-2.8, 0, 0); vrf.group.scale.setScalar(1.45); cmp.add(vrf.group);
  const vrfTok = buildToken("snow", C.ice); vrfTok.group.position.set(-2.8, 3.25, 0); vrfTok.group.scale.setScalar(0.42); cmp.add(vrfTok.group);
  const vrfLine = flowPipe([V(-2.8, 1.95, 0.1), V(-2.8, 2.55, 0.1), V(-2.8, 2.9, 0.05)], 0.025, C.blue); cmp.add(vrfLine.group);
  const cu = buildUnit(); cu.group.position.set(2.0, 0, 0); cu.group.scale.setScalar(1.5); cmp.add(cu.group);
  const kinds: [Glyph, THREE.Color][] = [["snow", C.ice], ["sun", C.gold], ["drop", C.amber], ["ice", WATER], ["floor", C.amber], ["pool", new THREE.Color("#4FE3D2")]];
  const cmpTok = kinds.map(([k, c], i) => {
    const tk = buildToken(k, c);
    const a = Math.PI * (0.93 - i * 0.172);
    tk.group.position.set(2.0 + Math.cos(a) * 2.6, 1.25 + Math.sin(a) * 2.35, 0);
    tk.group.scale.setScalar(0.36); cmp.add(tk.group);
    const line = flowPipe([V(2.0, 1.6, 0.35), V(2.0 + Math.cos(a) * 1.3, 1.6 + Math.sin(a) * 1.1, 0.25), tk.group.position.clone().add(V(-Math.cos(a) * 0.3, -Math.sin(a) * 0.3, 0))], 0.022, c);
    cmp.add(line.group);
    return {tk, line};
  });

  // ---- city typologies + five models
  const blds = buildBuildings();
  blds.forEach((b, i) => { b.group.position.set(-8.75 + i * 3.5, 0, 0); root.add(b.group); });
  const SIZES = [0.8, 1.0, 1.2, 1.45, 1.75, 1.95];               // 3, 5, 8, 12, 18, 20 TR
  const units5 = SIZES.map((sz, i) => { const u = buildUnit(); u.group.position.set(-6.75 + i * 2.7, 0, 0); u.group.scale.setScalar(sz); root.add(u.group); return u; });

  // ---- homes of India, each with its AVITOR
  const homes = buildHomes();
  homes.forEach((h, i) => { h.group.position.set(HOME_X[i], 0, 0); root.add(h.group); });
  const homeHalo = homes.map((h) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.3), new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,190,120,0.55)"], [1, "rgba(0,0,0,0)"]]),
      transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}));
    m.position.copy(h.unitAt).add(V(0, -0.15, 0.25)); h.group.add(m); return m;
  });

  // ---- the "3" (built once the font is in)
  const three = new THREE.Group(); root.add(three);
  const threeMat = new THREE.MeshPhysicalMaterial({color: "#E9E7E3", metalness: 0.9, roughness: 0.22, clearcoat: 1, transparent: true});

  // ---- weather
  const RN = 900;
  const rainGeo = new THREE.BufferGeometry(); const rainPos = new Float32Array(RN * 6);
  rainGeo.setAttribute("position", new THREE.BufferAttribute(rainPos, 3));
  const rainMat = new THREE.LineBasicMaterial({color: "#BFD3FF", transparent: true, opacity: 0.35, depthWrite: false, blending: THREE.AdditiveBlending});
  const rainLines = new THREE.LineSegments(rainGeo, rainMat); rainLines.frustumCulled = false;
  const rain = {points: rainLines, set: (o: number, t: number) => {
    rainLines.visible = o > 0.003; if (!rainLines.visible) return;
    rainMat.opacity = 0.35 * o;
    for (let i = 0; i < RN; i++) {
      const ph = (hash(i) + t * 1.5 * (0.8 + 0.4 * hash(i, 4))) % 1;
      const x = (hash(i, 1) - 0.5) * 26, y = 16 - ph * 16, z = (hash(i, 2) - 0.5) * 16;
      rainPos.set([x, y, z, x - 0.05, y + 0.55, z], i * 6);
    }
    rainGeo.attributes.position.needsUpdate = true;
  }};
  const snow = particles(500, (i, t, o) => {
    const ph = (hash(i) + t * 0.12 * (0.8 + 0.4 * hash(i, 4))) % 1;
    o[0] = (hash(i, 1) - 0.5) * 22 + Math.sin(t * 0.8 + i) * 0.4; o[1] = 15 - ph * 15; o[2] = (hash(i, 2) - 0.5) * 14;
    o[3] = 0.8; o[4] = 0.35 + 0.2 * hash(i, 3);
  }, C.white);
  root.add(rain.points, snow.points);

  scene.add(root);
  return {root, floor, pool, sky, skyMat, sun, moon, hs, house, garden, sup, ret, hot, out, cableG, cableA, coolMotes, riseMotes, heatIn, plume, shower, steam, shimmer,
    unit, tank, loops, tokens, showers, showerStreams, showerFades, cols, colsFade, acSeg, gzSeg, avSeg, ghost, ghostFill, rings, ringsFade, ringFill, ringCaps,
    cmp, vrf, vrfTok, vrfLine, cu, cmpTok, blds, units5, warmMotes, roomCool, roomWarm, tap, tapSteam, floorHeat, estate, site, endRings, homes, homeHalo, three, threeMat, threeFade: null as null | ((o: number) => void), rain, snow};
}
type World = ReturnType<typeof buildWorld>;

/* sky palette by phase: day 0, dusk 0.45, blue hour 0.7 (the film's home light), night 1.
   Blue hour: a deep navy that reads as trust and calm, with a low warm band; values kept low so nothing glares. */
const STOPS = [0, 0.45, 0.7, 1];
const P_TOP = ["#365B94", "#2A3560", "#0F1D38", "#060A16"].map((c) => new THREE.Color(c));
const P_HOR = ["#7F97B5", "#B07258", "#3B4A68", "#141C30"].map((c) => new THREE.Color(c));
const P_BAND = ["#3A3028", "#6E3E26", "#4A3026", "#140E10"].map((c) => new THREE.Color(c));
function pal(arr: THREE.Color[], k: number) {
  let i = 0; while (i < STOPS.length - 2 && k > STOPS[i + 1]) i++;
  return arr[i].clone().lerp(arr[i + 1], clamp((k - STOPS[i]) / (STOPS[i + 1] - STOPS[i])));
}

function apply(w: World, st: S, t: number, key: THREE.DirectionalLight, rim: THREE.DirectionalLight, scene: THREE.Scene) {
  const dk = 1 - 0.72 * st.dark;
  // studio
  (w.pool.material as THREE.MeshBasicMaterial).opacity = st.pool * dk;
  w.pool.position.x = st.cam[3]; w.pool.position.z = st.cam[5];
  w.floor.position.x = st.cam[3]; w.floor.position.z = st.cam[5];
  (scene.fog as THREE.Fog).near = 22; (scene.fog as THREE.Fog).far = 64;
  const top = pal(P_TOP, st.dayPhase), hor = pal(P_HOR, st.dayPhase), band = pal(P_BAND, st.dayPhase);
  const sk = st.sky * (0.38 + 0.62 * dk);              // even "one more thing" stays a deep navy, never a void
  w.skyMat.uniforms.top.value.copy(top).multiplyScalar(sk); w.skyMat.uniforms.hor.value.copy(hor).multiplyScalar(sk);
  w.skyMat.uniforms.band.value.copy(band).multiplyScalar(sk); w.skyMat.uniforms.opacity.value = 1;
  w.sky.visible = true;
  (scene.fog as THREE.Fog).color.copy(hor).multiplyScalar(0.82 * sk);
  w.garden.fade((st.house > 0.002 ? 1 : 0) * dk);
  const sa = lerp(2.3, -0.25, clamp(st.dayPhase / 0.6));
  w.sun.position.set(Math.cos(sa) * 34, Math.sin(sa) * 24 + 2, -40); w.sun.lookAt(st.cam[0], st.cam[1], st.cam[2]);
  (w.sun.material as THREE.MeshBasicMaterial).opacity = st.sky * clamp(1 - st.dayPhase / 0.6) * dk;
  const ma = lerp(-0.2, 1.0, clamp((st.dayPhase - 0.55) / 0.45));
  w.moon.position.set(Math.cos(ma) * 30 + 6, Math.sin(ma) * 20 + 2, -40); w.moon.lookAt(st.cam[0], st.cam[1], st.cam[2]);
  (w.moon.material as THREE.MeshBasicMaterial).opacity = st.sky * clamp((st.dayPhase - 0.55) / 0.2) * dk;
  const nightK = st.sky * smooth((st.dayPhase - 0.4) / 0.4);
  const xr = 1 - 0.86 * st.xray;
  key.intensity = (1.9 - 0.95 * nightK) * dk * xr; rim.intensity = 1.0 * dk * (1 - 0.4 * st.xray);
  key.color.set("#FFF1E0").lerp(new THREE.Color("#C2D0F2"), nightK);
  rim.color.set("#9CB6FF").lerp(new THREE.Color("#FFB98A"), 0.25);
  scene.environmentIntensity = (0.52 - 0.22 * nightK) * dk * xr;
  key.target.position.set(st.cam[3], 0, st.cam[5]); key.position.set(st.cam[3] - 7, 13, st.cam[5] + 9); key.target.updateMatrixWorld();

  // home
  const hk0 = st.house * dk;
  w.hs.position.y = st.houseY;
  w.house.fade((st.house > 0.002 ? 1 : 0) * dk);   // solid at once: it rises out of the ground, never a see-through fade   // solid early: the rise and the sink carry the transition, not a see-through fade
  const tints = [w.house.tint.living, w.house.tint.kitchen, w.house.tint.bed, w.house.tint.bath];
  tints.forEach((m, i) => m.color.copy(C.blue).multiplyScalar(st.cool[i] * 0.22).add(C.amber.clone().multiplyScalar(st.warm[i] * 0.22)).multiplyScalar(st.house));
  w.house.lamps.forEach((l, i) => {
    const c = C.ice.clone().multiplyScalar(st.cool[i]).add(C.amber.clone().multiplyScalar(st.warm[i] + 0.11 * nightK));
    const k = Math.max(c.r, c.g, c.b);
    l.intensity = 150 * k * hk0 * (1 - 0.65 * st.xray); if (k > 0) l.color.copy(c).multiplyScalar(1 / k);
  });
  w.house.windows.color.copy(C.gold).multiplyScalar(0.45 * Math.max(st.night, 0.6 * nightK) * st.house);
  w.house.acFade(st.ac * st.house * dk); w.house.acFan.rotation.x = t * (2 + 9 * st.acSpin);
  w.house.geyserFade(st.geyser * st.house * dk);
  w.house.geyserGlow.color.copy(C.red).multiplyScalar(0.25 + 3.0 * st.geyserHot * (0.85 + 0.15 * Math.sin(t * 9)));
  w.house.meterFade(st.meter * st.house * dk);
  if (st.meter > 0.01) drawMeter(w.house.meterScreen, 48213.4 + t * 0.9 * st.meterRate + st.meterRate * 6, clamp(st.meterRate / 4));
  const hk = st.house * dk;
  const fc = (c: THREE.Color) => c.clone().lerp(WATER, st.water);
  const supC = fc(C.blue).lerp(C.amber, st.heat);
  w.sup.forEach((f, i) => f.set({o: st.supO * hk, reveal: clamp((st.sup - [0, 0.3, 0.55][i]) / 0.45), t, speed: st.flowSpd, color: supC.clone().lerp(C.amber, st.supWarm[i])}));
  w.ret.forEach((f, i) => f.set({o: st.retO * hk, reveal: clamp((st.ret - [0.55, 0.3, 0][i]) / 0.45), t, speed: st.flowSpd, color: fc(C.red)}));
  w.hot.forEach((f) => f.set({o: st.hotO * hk, reveal: st.hot, t, speed: st.flowSpd, color: fc(C.amber)}));
  w.out.forEach((f) => f.set({o: st.outO * hk, reveal: st.out, t, speed: st.flowSpd, color: fc(C.gold)}));
  w.cableG.set({o: st.cableG * hk, reveal: st.cableG, t, speed: 3.5});
  w.cableA.set({o: st.cableA * hk, reveal: st.cableA, t, speed: 3.5});
  w.coolMotes.set(st.coolMotes * hk, t);
  w.riseMotes.set(st.riseMotes * hk, t);
  w.heatIn.set(st.heatIn * st.ac * hk, t);
  w.plume.set(st.plume * st.ac * hk, t);
  w.shower.set(st.shower * hk, t); w.steam.set(st.shower * hk, t);
  w.shimmer.set(st.geyserHot * st.geyser * hk, t);
  w.warmMotes.set(st.warmMotes * hk, t);
  w.roomCool.forEach((p, i) => p.set(st.roomCool[i] * hk, t)); w.roomWarm.forEach((p, i) => p.set(st.roomWarm[i] * hk, t));
  w.tap.set(st.tapHot * hk, t); w.tapSteam.set(st.tapHot * hk, t);
  // the estate
  w.floorHeat.set(st.floorH * hk, t);
  const builds = [st.poolB, st.showerB, st.cabinB];
  w.estate.parts.forEach((pt, i) => { const k = builds[i]; pt.g.scale.set(1, Math.max(0.001, k), 1); pt.fade((k > 0.002 ? 1 : 0) * dk); });
  w.estate.steam.set(st.poolH * st.poolB * hk, t);
  w.estate.water.emissive.set("#167C93").lerp(new THREE.Color("#2BA8A0"), st.poolH); w.estate.water.emissiveIntensity = 0.55 + 0.35 * st.poolH;
  w.estate.caust.map!.offset.set(t * 0.03, t * 0.02); w.estate.caust.opacity = (0.35 + 0.25 * st.poolH) * st.poolB;
  w.estate.showerStream.set(clamp(st.site[1] * 1.5 - 0.5) * st.showerB * hk, t);
  w.estate.cabinWin.color.copy(C.gold).multiplyScalar(0.25 + 0.6 * st.site[2]);
  w.site.forEach((f, i) => f.set({o: (st.site[i] > 0.001 ? 1 : 0) * hk, reveal: st.site[i], t, speed: 1.5}));
  w.endRings.forEach((m, i) => { const k = clamp(st.site[i] * 3 - 2); const ph = (t * 0.8 + i * 0.3) % 1;
    (m.material as THREE.MeshBasicMaterial).opacity = k * hk * (1 - ph); m.scale.setScalar(0.6 + 1.6 * ph); m.visible = k > 0.01; });

  // AVITOR + tank
  const [ux, uy, uz, us, ury] = st.unit;
  w.unit.group.position.set(ux, uy + (Math.abs(uy - ROOF) < 0.01 ? st.houseY : 0), uz); w.unit.group.scale.setScalar(us); w.unit.group.rotation.y = ury;
  w.unit.fade(st.unitO * dk);
  w.unit.fan.rotation.z = -t * 9 * st.unitSpin;
  const blink = st.ledBlink > 0.01 ? 0.55 + 0.45 * Math.sign(Math.sin(t * 6)) : 1;
  w.unit.led.color.copy(C.green).lerp(C.amber, st.led).multiplyScalar(2.6 * blink);
  w.unit.sweep.visible = false;
  w.unit.sweep.position.x = lerp(-0.75, 0.75, st.sweep);
  const [tx, ty, tz, ts] = st.tank;
  w.tank.group.position.set(tx, ty + (Math.abs(ty - ROOF) < 0.01 ? st.houseY : 0), tz); w.tank.group.scale.setScalar(ts);
  w.tank.fade(st.tankO * dk); w.tank.setFill(st.fill, t);
  w.loops.forEach((l) => { l.set({o: st.loops * st.unitO * dk, t, speed: 1.0}); l.group.position.set(ux, uy, uz); l.group.rotation.y = t * 0.25; });

  // tokens
  w.tokens.forEach((k, i) => {
    k.group.position.set(st.tok[i * 3], st.tok[i * 3 + 1], st.tok[i * 3 + 2]);
    const s = st.tokS[i]; k.group.scale.setScalar(Math.max(0.001, s));
    k.fade(st.tokO * clamp(s * 3) * dk);
    k.inner.rotation.set(0.1 * Math.sin(t * 0.7 + i), 0.22 * Math.sin(t * 0.5 + i * 2), 0);
  });

  // ten showers
  w.showerFades.forEach((f, i) => { const k = clamp((st.showersK - i / 10) * 8); f(st.showers * (0.25 + 0.75 * k) * dk); w.showerStreams[i].set(st.showers * k * dk, t + i * 0.37); });

  // columns
  w.colsFade(st.cols * dk);
  const H = 3.2;
  const hl = Math.max(0.002, H * st.colL);
  const acH = hl * (1.7 / 3.2), gzH = hl - acH;
  w.acSeg.scale.y = acH; w.acSeg.position.set(-1.6, acH / 2, 0);
  w.gzSeg.scale.y = Math.max(0.001, gzH); w.gzSeg.position.set(-1.6, acH + gzH / 2, 0);
  const hr = Math.max(0.001, H * 0.6 * st.colR);
  w.avSeg.scale.y = hr; w.avSeg.position.set(1.6, hr / 2, 0);
  const gh = H * 0.4;
  w.ghost.scale.y = gh; w.ghost.position.set(1.6, H * 0.6 + gh / 2, 0); w.ghostFill.scale.y = gh; w.ghostFill.position.copy(w.ghost.position);
  (w.ghost.material as THREE.LineBasicMaterial).opacity = st.ghost * st.cols * dk * (0.6 + 0.4 * Math.sin(t * 4));
  (w.ghostFill.material as THREE.MeshBasicMaterial).opacity = 0.1 * st.ghost * st.cols * dk;
  w.ghost.visible = w.ghostFill.visible = st.ghost * st.cols > 0.01;

  // rings
  w.ringsFade(st.rings * dk);
  w.ringFill.forEach((m, i) => { m.uniforms.fill.value = st.ringF[i]; m.uniforms.opacity.value = st.rings * dk; });
  w.ringCaps.forEach((c, i) => { const a = Math.PI / 2 - st.ringF[i] * Math.PI * 2; c.position.set(Math.cos(a) * 1.05, Math.sin(a) * 1.05, 0); c.visible = st.ringF[i] > 0.01 && st.rings > 0.01; });
  w.rings.position.y = -0.4 * (1 - st.rings);

  // compare
  w.vrf.fade(st.vrf * dk);
  w.vrfTok.fade(st.vrfLine * st.vrf * dk); w.vrfLine.set({o: st.vrfLine * st.vrf * dk, reveal: clamp(st.vrfLine * 1.5), t, speed: 1.4});
  w.cu.fade(st.cmpUnit * dk); w.cu.fan.rotation.z = -t * 9;
  w.cmpTok.forEach(({tk, line}, i) => {
    const k = st.cmp[i] * st.cmpUnit * dk;
    tk.fade(k); tk.inner.rotation.y = 0.25 * Math.sin(t * 0.6 + i);
    line.set({o: k, reveal: clamp(st.cmp[i] * 1.4), t, speed: 1.6});
  });

  // buildings, five models
  w.blds.forEach((b, i) => { const k = st.bld[i]; b.group.scale.set(1, Math.max(0.001, k), 1); b.fade(clamp(k * 2) * dk); });
  w.units5.forEach((u, i) => { const k = st.units5[i]; u.group.position.y = -0.6 * (1 - k); u.fade(k * dk); u.fan.rotation.z = -t * 8; });

  // homes of India
  w.homes.forEach((h, i) => { const k = st.homes[i]; h.group.scale.set(1, Math.max(0.001, k), 1); h.fade(clamp(k * 2) * dk);
    h.units.forEach((u) => { u.fan.rotation.z = -t * 8; u.led.color.copy(C.green).multiplyScalar(2.6); });
    (w.homeHalo[i].material as THREE.MeshBasicMaterial).opacity = clamp(k * 1.5 - 0.5) * dk * (0.8 + 0.2 * Math.sin(t * 2 + i)); });

  // the "3"
  if (w.threeFade) w.threeFade(st.three * dk);
  w.three.position.y = -3.2 * (1 - st.threeRise);
  w.three.rotation.y = -0.5 + 0.5 * smooth(st.threeRise) + 0.06 * Math.sin(t * 0.6);

  // weather
  w.rain.set(st.rain * dk, t); w.snow.set(st.snow * dk, t);
}

function World({t, clk}: {t: number; clk: number}) {
  const gl = useThree((s) => s.gl);
  const scene = useThree((s) => s.scene);
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const rig = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    gl.toneMapping = THREE.ACESFilmicToneMapping;
    gl.toneMappingExposure = 1.0;
    gl.shadowMap.enabled = true;
    gl.shadowMap.type = THREE.PCFShadowMap;
    const key = new THREE.DirectionalLight("#FFF3E4", 2.4);
    key.castShadow = true;
    key.shadow.mapSize.set(2048, 2048);
    const sc = key.shadow.camera as THREE.OrthographicCamera;
    sc.left = -17; sc.right = 17; sc.top = 17; sc.bottom = -17; sc.near = 1; sc.far = 60;
    key.shadow.bias = -0.0004; key.shadow.normalBias = 0.03; key.shadow.radius = 4;
    const rim = new THREE.DirectionalLight("#9CC0FF", 1.3); rim.position.set(6, 7, -9);
    const amb = new THREE.AmbientLight("#ffffff", 0.08);
    scene.add(key, key.target, rim, amb);
    const w = buildWorld(scene);
    return {w, key, rim};
  }, [gl, scene]);
  const {st} = stateAt(t);
  if (!rig.w.threeFade) {
    const geo = glyph3d("3", 3.4, 0.55);
    if (geo) {
      const m = new THREE.Mesh(geo, rig.w.threeMat); m.castShadow = true;
      const bb = new THREE.Box3().setFromObject(m); const c = bb.getCenter(new THREE.Vector3());
      m.position.set(-c.x, -bb.min.y + 0.02, -c.z);
      rig.w.three.add(m);
      const glow = new THREE.Mesh(new THREE.PlaneGeometry(5, 5), new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,150,60,0.55)"], [1, "rgba(0,0,0,0)"]]), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}));
      glow.position.set(0, 1.7, -0.6); rig.w.three.add(glow);
      rig.w.three.add(contactShadow(3.4, 1.6, 0.8));
      rig.w.threeFade = prepFade(rig.w.three);
    }
  }
  apply(rig.w, st, clk, rig.key, rig.rim, scene);       // the story runs on t; particles, flows and fans on the world clock
  camera.position.set(st.cam[0], st.cam[1], st.cam[2]);
  camera.fov = st.cam[6];
  camera.near = 0.1; camera.far = 200;
  camera.lookAt(st.cam[3], st.cam[4], st.cam[5]);
  camera.updateProjectionMatrix();
  return null;
}

/* selective bloom. Glow pass: everything on layer 0 drawn black (so walls hide what is behind them), then the glowing
   layer-1 objects in colour on top; that image is blurred by UnrealBloom and added to the normal render before tone mapping. */
const BLACK = new THREE.MeshBasicMaterial({color: "#000000"});
class GlowPass extends Pass {
  constructor(private scene: THREE.Scene, private camera: THREE.Camera) { super(); this.needsSwap = false; }
  render(r: THREE.WebGLRenderer, _w: THREE.WebGLRenderTarget, read: THREE.WebGLRenderTarget) {
    const hidden: THREE.Object3D[] = [];
    this.scene.traverse((o) => {
      const m = (o as THREE.Mesh).material as THREE.Material | undefined;
      if (o.visible && (o.userData.glow || o.userData.noOcclude || (m && (m.userData?.noOcclude || (m.transparent && (m as any).opacity < 0.5))) || (o as THREE.Points).isPoints || (o as THREE.Light).isLight)) {
        if (!(o as THREE.Light).isLight && (o as THREE.Mesh).isMesh || (o as THREE.Points).isPoints) { hidden.push(o); o.visible = false; }
      }
    });
    const bg = this.scene.background, fog = this.scene.fog;
    this.scene.background = null; this.scene.fog = null;
    this.scene.overrideMaterial = BLACK;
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
void FullScreenQuad;
function Post() {
  const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene), camera = useThree((s) => s.camera);
  const comp = useMemo(() => {
    const bloom = new EffectComposer(gl); bloom.renderToScreen = false; bloom.setSize(1280, 720);
    bloom.addPass(new GlowPass(scene, camera));
    bloom.addPass(new UnrealBloomPass(new THREE.Vector2(1280, 720), 0.8, 0.5, 0.0));
    const fin = new EffectComposer(gl); fin.setSize(1280, 720);
    fin.addPass(new RenderPass(scene, camera));
    const ao = new GTAOPass(scene, camera, 1280, 720);          // contact shadows and corner depth: what makes a model read as real
    ao.updateGtaoMaterial({radius: 0.55, distanceExponent: 1.4, thickness: 1.2, scale: 1.0, samples: 12});
    ao.updatePdMaterial({lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 12});
    ao.blendIntensity = 0.85;
    // glows, glass, halos and light quads never occlude: hide them from the AO depth/normal pass like points and lines
    (ao as any)._overrideVisibility = function () {
      const cache = this._visibilityCache;
      this.scene.traverse((o: any) => {
        const m = o.material;
        const soft = o.userData.glow || o.userData.noOcclude || (m && (m.userData?.noOcclude || m.blending === THREE.AdditiveBlending || (m.transparent && m.opacity < 0.6)));
        if ((o.isPoints || o.isLine || o.isLine2 || (o.isMesh && soft)) && o.visible) { o.visible = false; cache.push(o); }
      });
    };
    fin.addPass(ao);
    const mixPass = new ShaderPass(new THREE.ShaderMaterial({
      uniforms: {baseTexture: {value: null}, bloomTexture: {value: bloom.renderTarget2.texture}},
      vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
      fragmentShader: `uniform sampler2D baseTexture, bloomTexture; varying vec2 vUv;
        void main(){ gl_FragColor = texture2D(baseTexture, vUv) + vec4(texture2D(bloomTexture, vUv).rgb, 0.0); }`}), "baseTexture");
    fin.addPass(mixPass);
    fin.addPass(new OutputPass());
    return {bloom, fin};
  }, [gl, scene, camera]);
  useFrame(() => { comp.bloom.render(); comp.fin.render(); }, 1);
  return null;
}

export const Stage: React.FC<{t: number; clk?: number}> = ({t, clk}) => (
  <ThreeCanvas width={1280} height={720} gl={{antialias: true, alpha: false, powerPreference: "high-performance"}} style={{position: "absolute", inset: 0}}>
    <color attach="background" args={["#000000"]} />
    <World t={t} clk={clk ?? t} />
    <Post />
  </ThreeCanvas>
);
