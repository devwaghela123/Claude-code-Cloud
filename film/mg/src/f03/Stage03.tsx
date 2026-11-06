/* Film 03 stage: the drafting sheet, the villa on real land, the usual-way kit, the township, and the studio machines.
   Built once; the director's state is applied every frame. */
import React, {useMemo} from "react";
import * as THREE from "three";
import {useThree} from "@react-three/fiber";
import {ThreeCanvas} from "@remotion/three";
import {RoomEnvironment} from "three/examples/jsm/environments/RoomEnvironment.js";
import {C, clamp, lerp, prepFade, contactShadow, radial} from "../world/kit";
import {particles, hash} from "../world/fx";
import {Post} from "../f02/Stage02";
import {buildAvitor, buildTank} from "../f02/gear";
import {buildVilla, buildCommunity} from "./villa";
import {buildUsual, buildWallGeyser, drawable, buildPoolLinks} from "./props";
import {stateAt, S3} from "./dir03";

const TR = [3, 5, 8, 10, 12, 16, 20];
export const S7_X = (() => { const s = TR.map((t) => 0.5 + 0.7 * (t - 3) / 17); const gap = 0.35; const tot = s.reduce((a, b) => a + b, 0) + gap * 6;
  let x = -tot / 2; return s.map((v) => { const c = x + v / 2; x += v + gap; return [c, v]; }); })();
export const WALLG_X = [-1.65, -0.55, 0.55, 1.65];
const HOT = new THREE.Color("#FF5C3A");

function build(scene: THREE.Scene) {
  const root = new THREE.Group(); scene.add(root);
  const skyMat = new THREE.ShaderMaterial({uniforms: {top: {value: new THREE.Color()}, hor: {value: new THREE.Color()}, band: {value: new THREE.Color()}},
    vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
    fragmentShader: `uniform vec3 top, hor, band; varying vec3 vP; void main(){ float h = clamp(vP.y * 1.4, 0.0, 1.0); vec3 c = mix(hor, top, pow(h, 0.55)); c += band * exp(-abs(vP.y - 0.01) * 10.0); gl_FragColor = vec4(c, 1.0); }`,
    side: THREE.BackSide, depthWrite: false, fog: false});
  root.add(new THREE.Mesh(new THREE.SphereGeometry(600, 48, 24), skyMat));
  // the studio: a dark graphite floor that reflects a little, a soft pool of light under the subject
  const sheetM = new THREE.MeshStandardMaterial({color: "#1A1D23", roughness: 0.6, metalness: 0.1, transparent: true});
  const sheet = new THREE.Mesh(new THREE.CircleGeometry(400, 64), sheetM); (sheetM as any).userData.noBP = true; sheet.rotation.x = -Math.PI / 2; sheet.position.y = -0.08; sheet.receiveShadow = true; root.add(sheet);
  const poolM = new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,226,196,0.10)"], [0.5, "rgba(255,226,196,0.035)"], [1, "rgba(0,0,0,0)"]]), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false});
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(16, 16), poolM); pool.rotation.x = -Math.PI / 2; pool.position.y = -0.07; root.add(pool);
  const g1 = new THREE.Group(), g2 = new THREE.Group();
  // the villa, its kit, the yard machines, all drawable
  const villa = buildVilla(); root.add(villa.group);
  const vShell = drawable(villa.shell), vUnit = drawable(villa.unit.group), vTank = drawable(villa.tank.group);
  const landFade = prepFade(villa.land);
  const usual = buildUsual(); villa.group.add(usual.group);
  const uFade = prepFade(usual.group);
  const poolLinks = buildPoolLinks(); villa.group.add(poolLinks.group);
  // the township
  const comm = buildCommunity(); root.add(comm.group);
  const cDraw = drawable(comm.group);
  // studio: the machine, its tank, four wall geysers, the seven models
  const studio = new THREE.Group(); root.add(studio);
  const hero = buildAvitor(); studio.add(hero.group); const heroD = drawable(hero.group);
  const tank = buildTank(); studio.add(tank.group); const tankD = drawable(tank.group);
  const wall = WALLG_X.map((x) => { const w = buildWallGeyser(); w.group.position.set(x, 1.0, 0); w.group.scale.setScalar(1.6); studio.add(w.group); return {w, d: drawable(w.group)}; });
  // the heat a VRF throws into the sky: a warm plume over the roof unit
  const plume = particles(220, (i, t, o) => { const ph = (hash(i) + t * (0.22 + 0.15 * hash(i, 1))) % 1, a = hash(i, 2) * 6.28, r = (0.2 + 0.9 * ph) * Math.sqrt(hash(i, 3));
    o[0] = 5.6 + Math.cos(a) * r + ph * 0.8; o[1] = 9.3 + ph * 4.5; o[2] = -3.6 + Math.sin(a) * r; o[3] = 0.55 * Math.sin(ph * Math.PI) * (1 - 0.4 * ph); o[4] = 2.0 + 3.5 * ph;
    o[5] = 1.0; o[6] = 0.45 + 0.25 * (1 - ph); o[7] = 0.18; }, C.amber);
  villa.group.add(plume.points);
  const s7 = S7_X.map(([x, s]) => { const u = buildAvitor(); u.group.position.set(x, 0, 0); u.group.scale.setScalar(s); u.group.rotation.y = -0.35; studio.add(u.group); return {u, d: drawable(u.group)}; });
  studio.add(contactShadow(10, 6, 0.5));
  return {root, skyMat, sheetM, sheet, poolM, pool, plume, g1, g2, villa, vShell, vUnit, vTank, landFade, usual, uFade, poolLinks, comm, cDraw, studio, hero, heroD, tank, tankD, wall, s7};
}
type W = ReturnType<typeof build>;

const BP = {top: new THREE.Color("#0B0D11"), hor: new THREE.Color("#1D2027"), band: new THREE.Color("#2A2422")};
const DUSK = {top: new THREE.Color("#141E3C"), hor: new THREE.Color("#6E5A6A"), band: new THREE.Color("#6E3E26")};
const NIGHT = {top: new THREE.Color("#04070F"), hor: new THREE.Color("#121A2C"), band: new THREE.Color("#000000")};

function apply(w: W, st: S3, t: number, key: THREE.DirectionalLight, rim: THREE.DirectionalLight, amb: THREE.AmbientLight, scene: THREE.Scene) {
  const dk = 1 - st.dark;
  const real = (k: "top" | "hor" | "band") => DUSK[k].clone().lerp(NIGHT[k], st.night);
  for (const k of ["top", "hor", "band"] as const) w.skyMat.uniforms[k].value.copy(BP[k]).lerp(real(k), st.real).multiplyScalar(dk);
  w.sheetM.opacity = st.sheet; w.sheetM.color.set("#1A1D23").multiplyScalar(dk); (w.sheet as any)?.visible; w.poolM.opacity = st.sheet * dk;
  w.pool.position.set(st.cam[3], -0.07, st.cam[5]);
  key.intensity = lerp(1.1, 0.95 - 0.6 * st.night, st.real) * dk; key.color.set("#FFF1E0").lerp(new THREE.Color("#BCCBEF"), st.night * st.real);
  key.position.set(st.cam[3] - 14, 18, st.cam[5] + 12); key.target.position.set(st.cam[3], 0, st.cam[5]); key.target.updateMatrixWorld();
  rim.intensity = 0.6 * dk; amb.intensity = 0.05 * dk; scene.environmentIntensity = lerp(0.35, 0.22 - 0.1 * st.night, st.real) * dk;
  // villa
  const V = w.villa, vOn = st.vOn > 0.003;
  V.group.visible = vOn;
  w.vShell.set(st.vSolid * st.vOn * dk, st.vLines * st.vOn * dk, st.vGhost);
  w.vUnit.set(st.yard * st.vOn * dk, st.vLines * st.vOn * 0.6 * dk); w.vTank.set(st.yard * st.vOn * dk, st.vLines * st.vOn * 0.6 * dk);
  w.landFade(st.land * st.vOn * dk);
  V.lawn.opacity = st.land * (1 - 0.85 * st.vGhost) * st.vOn * dk;
  V.pipes.visible = vOn && st.pipes > 0.01;
  V.flows.forEach(({k, f}) => f.set({o: st.pipes * st.vOn * dk, reveal: st.reveal, t, speed: 1, color: k === "hot" ? HOT : k === "sup" ? C.blue : C.ice}));
  V.floorLoop.set({o: st.loop * st.pipes * dk, t, speed: 0.8, color: HOT});
  V.zones.forEach((z, i) => {
    const c = new THREE.Color("#FFC48A").multiplyScalar(0.7 + 0.5 * st.warm[i]).lerp(new THREE.Color("#BFD9FF"), st.cool[i] * 0.8);
    const paused = i === 3 ? st.paused : 0;
    z.light.color.copy(c).lerp(new THREE.Color("#8A8E96"), paused); z.light.intensity = (5 + 9 * st.night) * st.vSolid * st.vOn * dk * (1 - 0.5 * paused);
    z.tint.color.copy(C.blue).multiplyScalar(0.12 * st.cool[i]).add(new THREE.Color("#FF9A3D").multiplyScalar(0.14 * st.warm[i])).multiplyScalar(st.vSolid * dk).lerp(new THREE.Color("#3A3D44"), paused * 0.8);
  });
  V.ghost.forEach((m) => (m.material as THREE.MeshBasicMaterial).color.set("#FFB46A").multiplyScalar(0.55 * st.baths * st.vSolid * dk));
  V.showers.forEach((p) => p.set(st.baths * st.vGhost * st.vOn * dk, t)); V.steam.forEach((p) => p.set(st.baths * 0.5 * st.vOn * dk, t));
  const pw = new THREE.Color("#167C93").lerp(new THREE.Color("#2BA8A0"), clamp(st.pool)).lerp(new THREE.Color("#2FB59A"), clamp(st.poolT)).lerp(new THREE.Color("#1F62B8"), clamp(-st.poolT));
  V.pool.emissive.copy(pw); V.pool.emissiveIntensity = (0.45 + 0.3 * st.pool + 0.2 * st.night) * st.vSolid;
  V.poolSteam.set(st.pool * 0.8 * clamp(0.4 + st.poolT) * st.vOn * dk, t);
  w.poolLinks.group.visible = vOn && st.pHot + st.pCool > 0.01;
  w.poolLinks.hot.set({o: st.pHot * dk, reveal: st.pHot, t, speed: 1.1, color: HOT}); w.poolLinks.cool.set({o: st.pCool * dk, reveal: st.pCool, t, speed: 1.1, color: C.blue});
  V.unit.fan.rotation.z = -t * 9; V.tank.setFill(0.8, t);
  // the usual way
  const U = w.usual; w.uFade(st.usualO * st.vOn * dk);
  U.vrf.group.visible = st.vrf > 0.01; U.vrf.group.scale.setScalar(Math.max(0.001, st.vrf)); U.vrf.fans.forEach((f) => (f.rotation.y = t * 9)); U.vrf.vent.set(st.vent * dk, t);
  w.plume.set(st.vent * st.vOn * dk, t);
  U.geysers.forEach((g, i) => { const k = clamp(st.geys * 4 - i); g.group.visible = k > 0.01; g.group.scale.setScalar(Math.max(0.001, k) * 1.5); g.glowMat.color.copy(C.red).multiplyScalar(0.4 + 2.4 * st.hot); });
  U.heatPump.visible = st.hp > 0.01; U.heatPump.scale.setScalar(Math.max(0.001, st.hp));
  U.copperG.visible = st.copper > 0.01; U.copper.forEach((f) => f.set({o: st.copper * dk, reveal: st.copper, t, speed: 1.4}));
  // township
  const CM = w.comm; CM.group.visible = st.cOn > 0.003;
  w.cDraw.set(st.cSolid * st.cOn * dk, st.cLines * st.cOn * dk);
  CM.villas.forEach((v) => { (v.ring.material as THREE.MeshBasicMaterial).opacity = st.rings * st.cOn * dk; v.ring.scale.setScalar(1.6 + 1.2 * (1 - st.cSolid)); v.win.color.set("#FFC98A").multiplyScalar((0.35 + 0.5 * st.night) * st.cSolid); });
  // studio
  w.studio.visible = st.heroSolid + st.heroLines + st.tankSolid + st.tankLines + st.wallG + st.s7Lines + st.s7Solid.reduce((a, b) => a + b, 0) > 0.003;
  const [hx, hy, hz, hs, hry] = st.hero; w.hero.group.position.set(hx, hy, hz); w.hero.group.scale.setScalar(hs); w.hero.group.rotation.y = hry;
  w.heroD.set(st.heroSolid * dk, st.heroLines * dk); w.hero.fan.rotation.z = -t * 9 * st.heroSolid;
  const [tx, ty, tz, ts] = st.tank; w.tank.group.position.set(tx, ty, tz); w.tank.group.scale.setScalar(ts); w.tankD.set(st.tankSolid * dk, st.tankLines * dk); w.tank.setFill(st.tankSolid > 0.02 ? st.fill : 0, t);
  w.wall.forEach(({w: g, d}, i) => {
    const single = st.wallMode > 0.5, on = single ? (i === 0 ? 1 : 0) : 1;
    d.set(st.wallG * on * (1 - st.wallGOut) * dk, 0);
    if (single) { g.group.position.set(-1.7, 1.55, 0); g.group.scale.setScalar(2.3); } else { g.group.position.set(WALLG_X[i] * 1.15 + 1.1, 1.0 - 0.8 * st.wallGOut, 0); g.group.scale.setScalar(1.3); }
    g.glowMat.color.copy(C.red).multiplyScalar(0.4 + 2.4 * st.hot);
  });
  w.s7.forEach(({u, d}, i) => { d.set(st.s7Solid[i] * dk, st.s7Lines * dk); u.fan.rotation.z = -t * 8; });
}

function World({t}: {t: number}) {
  const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene), camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const rig = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 0.95; gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFShadowMap;
    const key = new THREE.DirectionalLight("#fff", 1.2); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
    const sc = key.shadow.camera as THREE.OrthographicCamera; sc.left = -40; sc.right = 40; sc.top = 40; sc.bottom = -40; sc.near = 1; sc.far = 150; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.04;
    const rim = new THREE.DirectionalLight("#8FB2FF", 0.6); rim.position.set(10, 10, -14);
    const amb = new THREE.AmbientLight("#ffffff", 0.05);
    scene.add(key, key.target, rim, amb);
    return {w: build(scene), key, rim, amb};
  }, [gl, scene]);
  const {st} = stateAt(t);
  apply(rig.w, st, t, rig.key, rig.rim, rig.amb, scene);
  camera.position.set(st.cam[0], st.cam[1], st.cam[2]); camera.fov = st.cam[6]; camera.near = 0.1; camera.far = 1500;
  camera.lookAt(st.cam[3], st.cam[4], st.cam[5]); camera.updateProjectionMatrix();
  return null;
}

export const Stage03: React.FC<{t: number}> = ({t}) => (
  <ThreeCanvas width={1280} height={720} gl={{antialias: true, alpha: false}} style={{position: "absolute", inset: 0}}>
    <color attach="background" args={["#000000"]} />
    <World t={t} />
    <Post />
  </ThreeCanvas>
);
