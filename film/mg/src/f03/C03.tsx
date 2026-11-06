/* Film 03 concept frames: four ways to tell the villas & gated communities story, five frames each (20 frames, one per
   composition frame). Each frame sets the whole world from a shot description. Stills only; nothing here animates. */
import React, {useMemo} from "react";
import * as THREE from "three";
import {useThree} from "@react-three/fiber";
import {ThreeCanvas} from "@remotion/three";
import {RoomEnvironment} from "three/examples/jsm/environments/RoomEnvironment.js";
import {AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame, Img} from "remotion";
import {C, M, box, slab, cyl, radial, contactShadow, glow, tube, plumb} from "../world/kit";
import {particles, hash, flowPipe} from "../world/fx";
import {Post} from "../f02/Stage02";
import {buildAvitor, buildTank, buildVRF, buildHeater, buildPhone} from "../f02/gear";
import {buildVilla, buildCommunity, buildVignettes, blueprint, buildMiniVilla} from "./villa";

const fh = delayRender("c03 fonts");
Promise.all([["BOLD", 700], ["MEDIUM", 500], ["REGULAR", 400]].map(([w, n]) =>
  new FontFace("SF Pro Display", `url(${staticFile(`fonts/SFPRODISPLAY${w}.OTF`)})`, {weight: String(n)}).load().then((f) => (document as any).fonts.add(f)))).then(() => continueRender(fh));

type Pal = "dawn" | "day" | "dusk" | "night" | "blue" | "studio";
type Shot = {
  set: "villa" | "community" | "studio" | "plan";
  cam: number[]; pal: Pal;
  cool?: number[]; warm?: number[]; baths?: number; pool?: number; xray?: number; bp?: number; heat?: number;
  studio?: "hero" | "vignettes" | "tank" | "lineup" | "phone";
  rings?: number; alert?: number; tilt?: number; inside?: number;
  title?: string; sub?: string; pins?: [number[], string, string?][]; panel?: [string, string, string?]; foot?: string; tag: string;
};
const COOL = "#7DB8FF", HOT = "#FF7A4D", GREEN = "#4FD6A0";
const SHOTS: Shot[] = [
  // A. The glass house: one villa through one day, seen like architectural photography; no cutaways, we look in through glass
  {tag: "A1", set: "villa", pal: "dawn", cam: [12.4, 1.45, -0.2, 9.4, 0.85, -3.0, 38], title: "This is AVITOR.", sub: "Out in the side yard. Running the whole villa."},
  {tag: "A2", set: "villa", pal: "dawn", cam: [1.6, 5.7, -1.2, 1.3, 5.3, -5.0, 52], baths: 1, inside: 1, warm: [1, 1, 1, 1, 1], title: "6 am. Hot water in every bathroom, at once.", sub: "About 10 hot showers an hour, from one 5 TR AVITOR."},
  {tag: "A3", set: "villa", pal: "day", cam: [-15, 4.5, 21, -0.5, 2.8, 0, 32], cool: [1, 1, 1, 1, 1], pool: 1, title: "Cool bedrooms. A warm pool. At the same time."},
  {tag: "A4", set: "villa", pal: "dusk", cam: [16, 13, 17, 1.5, 1.2, -1.0, 34], xray: 1, cool: [1, 1, 1, 1, 1], warm: [1, 0, 0, 0, 0], pool: 1, baths: 1, title: "Only water runs through the house.", sub: "Two blue lines for cooling, two red for hot water. No gas inside."},
  {tag: "A5", set: "villa", pal: "night", cam: [11.5, 3.4, 15.5, -0.8, 3.0, 0, 34], warm: [1, 1, 1, 1, 1], title: "Winter nights: warm air, up to 30°.", sub: "Weather changes. AVITOR doesn't."},
  // B. From above: the gated community as a living map, tilt-shift, data drawn on the world
  {tag: "B1", set: "community", pal: "dusk", cam: [70, 78, 92, 0, 0, 0, 30], tilt: 0.6, title: "A gated community.", sub: "One AVITOR for every villa. One for the clubhouse."},
  {tag: "B2", set: "community", pal: "dusk", cam: [-12, 14, -4, -26, 0, 20, 34], tilt: 1, pins: [[[-32.6, 2.4, 20.0], "AVITOR"], [[-18.6, 2.4, 20.0], "AVITOR"], [[-46.6, 2.4, 20.0], "AVITOR"]], title: "Every villa runs on its own machine.", sub: "Cool rooms, hot water and a warm pool, all at once."},
  {tag: "B3", set: "community", pal: "night", cam: [60, 58, 70, 0, 0, 0, 32], rings: 1, tilt: 0.5, panel: ["40%", "less power, up to, in every villa", "≈ 60 km in your EV, every hour it saves*"], foot: "*One 5 TR AVITOR at full load saves up to ≈ 10 kWh an hour vs a VRF and electric geysers; an EV uses ≈ 0.15 kWh per km."},
  {tag: "B4", set: "community", pal: "night", cam: [-10, 24, -8, -26, 0, 20, 34], rings: 1, alert: 1, tilt: 0.8, title: "One villa needs attention. The rest never notice.", sub: "Safe mode, an automatic alert, one tap to book our team."},
  {tag: "B5", set: "community", pal: "dusk", cam: [22, 16, 26, 0, 0, 0, 32], tilt: 0.7, title: "And the clubhouse: pool, gym, showers.", sub: "Seven models, 3 to 20 TR. Sized to every building."},
  // C. Blueprint: the architect's drawing comes alive; engineering clarity, lines that turn into the real thing
  {tag: "C1", set: "plan", pal: "blue", cam: [0, 40, 0.01, 0, 0, 0, 34], bp: 1, title: "Start with the plan.", sub: "A 5-bedroom villa. Every room needs cooling. Every tap needs hot water."},
  {tag: "C2", set: "plan", pal: "blue", cam: [18, 9, 20, -0.5, 2.6, -0.5, 32], bp: 0.5, cool: [1, 1, 1, 1, 1], title: "Drawn once. Built once."},
  {tag: "C3", set: "plan", pal: "blue", cam: [16, 13, 17, 1.5, 1.2, -1.0, 34], bp: 1, xray: 1, pins: [[[-3.5, 3.7, -2.6], "Chilled water · out and back", COOL], [[2.5, 6.9, -4.4], "Hot water · every bath", HOT], [[-4.0, 0.6, 1.0], "Warm floor", HOT], [[3.0, 0.4, 6.0], "Warm pool", HOT]], title: "Two kinds of pipe. Nothing else inside."},
  {tag: "C4", set: "studio", pal: "blue", studio: "lineup", cam: [0, 2.2, 10.5, 0, 1.0, 0, 32], bp: 1, title: "VRF plus a geyser in every bathroom: you pay twice.", sub: "Five machines, five warranties, or one AVITOR."},
  {tag: "C5", set: "community", pal: "blue", cam: [0, 150, 0.01, 0, 0, 0, 34], bp: 1, rings: 1, title: "The master plan.", sub: "One AVITOR per villa, one for the clubhouse. No gas lines anywhere."},
  // D. Product hero: AVITOR on a stage, and the real things it feeds around it (Apple product-film language)
  {tag: "D1", set: "studio", pal: "studio", studio: "hero", cam: [2.4, 1.25, 4.4, 0, 0.66, 0, 28], title: "One machine."},
  {tag: "D2", set: "studio", pal: "studio", studio: "vignettes", cam: [0, 4.2, 9.6, 0, 0.6, 0.8, 34], title: "Everything a villa needs, from one machine.", sub: "Cool bedrooms · Hot showers · A warm pool · Warm floors"},
  {tag: "D3", set: "studio", pal: "studio", studio: "tank", cam: [1.7, 1.5, 5.0, 0.35, 0.75, 0, 32], panel: ["570", "liters of hot water, every hour", "≈ 10 hot showers an hour. Free, while it cools."]},
  {tag: "D4", set: "studio", pal: "studio", studio: "lineup", cam: [0, 2.2, 10.5, 0, 1.0, 0, 32], title: "Five machines, or one.", sub: "VRF + four geysers vs one AVITOR. Up to 40% less power."},
  {tag: "D5", set: "studio", pal: "studio", studio: "phone", cam: [0.4, 1.3, 4.8, 0.4, 1.0, 0, 32], title: "One tap. One team. One warranty.", sub: "3-year comprehensive warranty on the outdoor unit."},
];
export const C03_FRAMES = SHOTS.length;

const PAL: Record<Pal, {top: string; hor: string; band: string; key: string; keyI: number; env: number; amb: number; keyPos: number[]}> = {
  dawn: {top: "#243457", hor: "#C08A6E", band: "#C77A4C", key: "#FFC79A", keyI: 1.4, env: 0.25, amb: 0.05, keyPos: [-14, 6, 12]},
  day: {top: "#5F8FC8", hor: "#C9D8E4", band: "#000000", key: "#FFF4E4", keyI: 2.0, env: 0.4, amb: 0.08, keyPos: [-10, 18, 10]},
  dusk: {top: "#141E3C", hor: "#6E5A6A", band: "#6E3E26", key: "#FFD2A8", keyI: 0.9, env: 0.2, amb: 0.05, keyPos: [-16, 10, 12]},
  night: {top: "#04070F", hor: "#121A2C", band: "#000000", key: "#B8C8F0", keyI: 0.35, env: 0.1, amb: 0.03, keyPos: [-10, 16, 10]},
  blue: {top: "#0C2240", hor: "#123056", band: "#000000", key: "#FFFFFF", keyI: 0.9, env: 0.35, amb: 0.1, keyPos: [-10, 18, 10]},
  studio: {top: "#0E1014", hor: "#1E2127", band: "#2A2422", key: "#FFF1E6", keyI: 1.6, env: 0.35, amb: 0.04, keyPos: [-6, 9, 7]},
};

function build(scene: THREE.Scene) {
  const root = new THREE.Group(); scene.add(root);
  const skyMat = new THREE.ShaderMaterial({uniforms: {top: {value: new THREE.Color()}, hor: {value: new THREE.Color()}, band: {value: new THREE.Color()}},
    vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
    fragmentShader: `uniform vec3 top, hor, band; varying vec3 vP; void main(){ float h = clamp(vP.y * 1.4, 0.0, 1.0); vec3 c = mix(hor, top, pow(h, 0.55)); c += band * exp(-abs(vP.y - 0.01) * 10.0); gl_FragColor = vec4(c, 1.0); }`,
    side: THREE.BackSide, depthWrite: false, fog: false});
  root.add(new THREE.Mesh(new THREE.SphereGeometry(400, 48, 24), skyMat));
  const ground = new THREE.Mesh(new THREE.CircleGeometry(300, 64), new THREE.MeshStandardMaterial({color: "#1E2533", roughness: 0.7}));
  ground.rotation.x = -Math.PI / 2; ground.position.y = -0.06; ground.receiveShadow = true; root.add(ground);
  const grid = new THREE.GridHelper(400, 200, "#2E5C8E", "#1B3E66"); (grid.material as THREE.Material).transparent = true; (grid.material as any).opacity = 0.5; grid.position.y = -0.04; root.add(grid);
  const villa = buildVilla(); root.add(villa.group);
  const vbp = blueprint(villa.shell); root.add(vbp.lines);
  const comm = buildCommunity(); root.add(comm.group);
  const cbp = blueprint(comm.group, "#9FD4FF"); root.add(cbp.lines);
  // studio pieces
  const studio = new THREE.Group(); root.add(studio);
  const hero = buildAvitor(); studio.add(hero.group);
  const tank = buildTank(); studio.add(tank.group);
  const vig = buildVignettes();
  const vigPos = [[-3.6, 0, 2.2], [-1.25, 0, 3.0], [1.25, 0, 3.0], [3.6, 0, 2.2]];
  vig.forEach((v, i) => { v.group.position.set(vigPos[i][0], 0, vigPos[i][2]); v.group.rotation.y = -vigPos[i][0] * 0.12; studio.add(v.group); });
  const vigPipes = new THREE.Group(); studio.add(vigPipes);
  const vflows: ReturnType<typeof flowPipe>[] = [];
  const kinds = [HOT, COOL, HOT, HOT];
  vig.forEach((v, i) => { const [x, , z] = vigPos[i]; const k = i === 1 ? C.blue : new THREE.Color("#FF5C3A");
    const pts = plumb([[-0.55, 0.3 + 0.12 * (i % 2), 0.1], [-0.55 + (x + 0.55) * 0.5, 0.06, 0.6 + 0.2 * i], [x, 0.06, z - 0.85]], 0.4);
    vigPipes.add(tube(pts, 0.03, new THREE.MeshStandardMaterial({color: i === 1 ? "#2C5BC4" : "#C2352B", roughness: 0.7}), 60));
    const f = flowPipe(pts, 0.035, k); vigPipes.add(f.group); vflows.push(f); void kinds; });
  const vrf = buildVRF(); studio.add(vrf.group);
  const geysers = [0, 1, 2, 3].map(() => { const h = buildHeater(); h.group.scale.setScalar(0.62); studio.add(h.group); return h; });
  const unit2 = buildAvitor(); studio.add(unit2.group);
  const phone = buildPhone(["Living", "Kitchen", "Bedroom 1", "Bedroom 2", "Bedroom 3", "Pool", "Bathrooms"], "Villa 23 · Palm Grove", 3); studio.add(phone.group);
  studio.add(contactShadow(12, 8, 0.6));
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,226,196,0.10)"], [1, "rgba(0,0,0,0)"]]), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}));
  pool.rotation.x = -Math.PI / 2; pool.position.y = 0.003; studio.add(pool);
  return {root, skyMat, ground, grid, villa, vbp, comm, cbp, studio, hero, tank, vig, vigPipes, vflows, vrf, geysers, unit2, phone};
}
type W = ReturnType<typeof build>;

function apply(w: W, s: Shot, key: THREE.DirectionalLight, rim: THREE.DirectionalLight, amb: THREE.AmbientLight, scene: THREE.Scene) {
  const P = PAL[s.pal], t = 3.0;
  w.skyMat.uniforms.top.value.set(P.top); w.skyMat.uniforms.hor.value.set(P.hor); w.skyMat.uniforms.band.value.set(P.band);
  key.color.set(P.key); key.intensity = P.keyI; amb.intensity = P.amb; scene.environmentIntensity = P.env;
  key.position.set(s.cam[3] + P.keyPos[0], P.keyPos[1], s.cam[5] + P.keyPos[2]); key.target.position.set(s.cam[3], 0, s.cam[5]); key.target.updateMatrixWorld();
  rim.intensity = s.pal === "studio" ? 1.2 : 0.5;
  const bp = s.bp ?? 0;
  w.grid.visible = s.pal === "blue"; (w.ground.material as THREE.MeshStandardMaterial).color.set(s.pal === "blue" ? "#0E2747" : s.pal === "studio" ? "#16181D" : "#1E2533");
  // villa
  const V = w.villa, onV = s.set === "villa" || s.set === "plan";
  V.group.visible = onV;
  V.shell.visible = onV && bp < 0.99;
  V.group.children.forEach((o) => { if (o !== V.shell && o !== V.pipes && o !== V.unit.group && o !== V.tank.group) o.visible = !(s.set === "plan" && bp > 0.6) && !(s.set === "plan" && bp > 0.4 && (o as any).isMesh === false); });
  w.vbp.lines.visible = onV && bp > 0.01; w.vbp.mat.opacity = 0.85 * bp;
  const xr = s.xray ?? 0;
  V.lawn.opacity = 1 - 0.85 * xr; V.lawn.color.set(s.pal === "day" ? "#4A6B3E" : s.pal === "blue" ? "#0E2747" : "#33452E");
  V.pipes.visible = onV && (xr > 0.01);
  V.shell.traverse((o) => { const m = (o as THREE.Mesh).material as any; if (m && m.userData.base === undefined) { m.userData.base = m.opacity ?? 1; m.userData.tr = m.transparent; } });
  V.shell.traverse((o) => { const m = (o as THREE.Mesh).material as any; if (!m || (o as any).isPoints) return; const ghost = xr > 0.01 && bp < 0.5 ? 0.22 : 1;
    m.opacity = m.userData.base * ghost * (bp > 0.01 && bp < 0.99 ? 0.75 : 1); m.transparent = m.userData.tr || m.opacity < 0.999; m.depthWrite = m.opacity > 0.9 || !m.transparent; m.needsUpdate = true; });
  V.flows.forEach(({k, f}) => f.set({o: xr, t, speed: 1, color: k === "hot" ? new THREE.Color("#FF5C3A") : k === "sup" ? C.blue : C.ice}));
  V.floorLoop.set({o: xr * ((s.warm ?? [])[0] ?? 0.8), t, speed: 0.8});
  const cool = s.cool ?? [0, 0, 0, 0, 0], warm = s.warm ?? [0, 0, 0, 0, 0];
  const night = s.pal === "night" ? 1 : s.pal === "dusk" ? 0.6 : s.pal === "dawn" ? 0.45 : 0.1;
  V.zones.forEach((z, i) => {
    const c = new THREE.Color("#FFC48A").multiplyScalar(0.7 + 0.5 * warm[i]).lerp(new THREE.Color("#BFD9FF"), cool[i] * 0.85);
    z.light.color.copy(c); z.light.intensity = (6 + 10 * night) * (bp > 0.99 ? 0 : 1);
    z.tint.color.copy(C.blue).multiplyScalar(0.12 * cool[i]).add(new THREE.Color("#FF9A3D").multiplyScalar(0.16 * warm[i]));
  });
  V.ghost.forEach((m) => ((m.material as THREE.MeshBasicMaterial).color.set("#FFB46A").multiplyScalar(0.55 * (s.baths ?? 0))));
  V.showers.forEach((p) => p.set((s.baths ?? 0) * (xr > 0 || s.inside ? 1 : 0.0), t)); V.steam.forEach((p) => p.set((s.baths ?? 0) * 0.6, t));
  V.pool.emissive.set(s.pool ? "#2BA8A0" : "#167C93"); V.pool.emissiveIntensity = 0.45 + 0.3 * (s.pool ?? 0) + 0.2 * night;
  V.poolSteam.set((s.pool ?? 0) * 0.9, t);
  V.unit.fan.rotation.z = -1.3; V.tank.setFill(0.8, t);
  V.unit.group.visible = V.tank.group.visible = onV && bp < 0.99;
  // community
  const onC = s.set === "community";
  w.comm.group.visible = onC && bp < 0.99; w.cbp.lines.visible = onC && bp > 0.01; w.cbp.mat.opacity = 0.7;
  w.comm.villas.forEach((v: any, i: number) => {
    v.win.color.set("#FFC98A").multiplyScalar(0.35 + 0.5 * night);
    const bad = (s.alert ?? 0) > 0 && i === 9;
    (v.ring.material as THREE.MeshBasicMaterial).opacity = (s.rings ?? 0) * 0.9; (v.ring.material as THREE.MeshBasicMaterial).color.set(bad ? "#FFB347" : "#3DE0A8");
    v.ring.scale.setScalar(bp > 0.5 ? 2.2 : 1.6);
  });
  w.comm.group.traverse((o) => { if (o !== w.comm.group) o.visible = bp > 0.5 && onC ? !(o as THREE.Mesh).isMesh || !!(o as any).geometry?.type?.includes("Ring") : true; });
  w.comm.group.visible = onC;
  // studio sets
  const st = s.set === "studio";
  w.studio.visible = st;
  const show = (o: THREE.Object3D, on: boolean) => { o.visible = on; };
  show(w.hero.group, st && (s.studio === "hero" || s.studio === "vignettes" || s.studio === "tank" || s.studio === "phone"));
  show(w.tank.group, st && s.studio === "tank");
  w.vig.forEach((v) => show(v.group, st && s.studio === "vignettes")); show(w.vigPipes, st && s.studio === "vignettes");
  show(w.vrf.group, st && s.studio === "lineup"); w.geysers.forEach((g) => show(g.group, st && s.studio === "lineup")); show(w.unit2.group, st && s.studio === "lineup");
  show(w.phone.group, st && s.studio === "phone");
  if (s.studio === "hero") { w.hero.group.position.set(0, 0, 0); w.hero.group.rotation.y = 0.35; }
  if (s.studio === "vignettes") { w.hero.group.position.set(0, 0, -0.6); w.hero.group.rotation.y = 0; }
  if (s.studio === "tank") { w.hero.group.position.set(-0.2, 0, 0); w.hero.group.rotation.y = 0.3; w.tank.group.position.set(-1.5, 0, 0.05); w.tank.setFill(0.9, t); }
  if (s.studio === "phone") { w.hero.group.position.set(-1.1, 0, -0.4); w.hero.group.rotation.y = 0.4; w.phone.group.position.set(0.95, 1.0, 0.3); w.phone.group.rotation.set(-0.05, -0.25, 0.02); w.phone.group.scale.setScalar(0.8); w.phone.draw(2, 0, t); }
  if (s.studio === "lineup") {
    w.vrf.group.position.set(-3.6, 0, 0); [-1.75, -0.95, -0.15, 0.65].forEach((x, i) => w.geysers[i].group.position.set(x, 0, 0)); w.unit2.group.position.set(3.0, 0, 0); w.unit2.group.rotation.y = -0.25;
    w.vrf.vent.set(0.6, t); w.geysers.forEach((g) => g.glowMat.color.copy(C.red).multiplyScalar(2.2));
  } else w.vrf.vent.set(0, t);
  w.vig.forEach((v) => v.fx.forEach((p) => p.set(1, t))); w.vflows.forEach((f) => f.set({o: 1, t, speed: 1})); (w.vig[3].group as any).flow?.set({o: 1, t, speed: 0.8});
  w.hero.fan.rotation.z = -0.7; w.unit2.fan.rotation.z = -0.7;
  // blueprint mode for the studio lineup: draw every machine in lines except AVITOR
  [w.vrf.group, ...w.geysers.map((g) => g.group)].forEach((g) => g.traverse((o) => { const m = (o as THREE.Mesh).material as any; if (!m || (o as any).isPoints || !m.color) return;
    if (m.userData.col0 === undefined) m.userData.col0 = m.color.getHex();
    const on = st && bp > 0.5; m.wireframe = on; m.color.setHex(on ? 0x9fd4ff : m.userData.col0); }));
}

function World({i}: {i: number}) {
  const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene), camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const rig = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 0.95; gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFShadowMap;
    const key = new THREE.DirectionalLight("#fff", 1.5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
    const sc = key.shadow.camera as THREE.OrthographicCamera; sc.left = -30; sc.right = 30; sc.top = 30; sc.bottom = -30; sc.near = 1; sc.far = 120; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.04;
    const rim = new THREE.DirectionalLight("#8FB2FF", 0.6); rim.position.set(10, 10, -14);
    const amb = new THREE.AmbientLight("#ffffff", 0.05);
    scene.add(key, key.target, rim, amb);
    return {w: build(scene), key, rim, amb};
  }, [gl, scene]);
  const s = SHOTS[Math.min(i, SHOTS.length - 1)];
  apply(rig.w, s, rig.key, rig.rim, rig.amb, scene);
  camera.position.set(s.cam[0], s.cam[1], s.cam[2]); camera.fov = s.cam[6]; camera.near = 0.1; camera.far = 900; camera.lookAt(s.cam[3], s.cam[4], s.cam[5]); camera.updateProjectionMatrix();
  return null;
}

const pc = new THREE.PerspectiveCamera(30, 1280 / 720, 0.1, 900);
const project = (cam: number[], p: number[]): [number, number] => { pc.fov = cam[6]; pc.position.set(cam[0], cam[1], cam[2]); pc.lookAt(cam[3], cam[4], cam[5]); pc.updateProjectionMatrix(); pc.updateMatrixWorld();
  const v = new THREE.Vector3(p[0], p[1], p[2]).project(pc); return [(v.x + 1) / 2 * 1280, (1 - v.y) / 2 * 720]; };

export const C03: React.FC = () => {
  const i = useCurrentFrame();
  const s = SHOTS[Math.min(i, SHOTS.length - 1)];
  const F = "SF Pro Display";
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <ThreeCanvas width={1280} height={720} gl={{antialias: true, alpha: false}} style={{position: "absolute", inset: 0}}>
        <color attach="background" args={["#000000"]} />
        <World i={i} />
        <Post />
      </ThreeCanvas>
      {s.tilt ? <><div style={{position: "absolute", left: 0, top: 0, width: 1280, height: 200, backdropFilter: `blur(${3 * s.tilt}px)`, WebkitMaskImage: "linear-gradient(180deg,#000,transparent)"}} />
        <div style={{position: "absolute", left: 0, bottom: 0, width: 1280, height: 220, backdropFilter: `blur(${4 * s.tilt}px)`, WebkitMaskImage: "linear-gradient(0deg,#000,transparent)"}} /></> : null}
      <div style={{position: "absolute", left: 0, top: 0, width: 1280, height: 190, background: "linear-gradient(180deg, rgba(6,9,16,0.6), rgba(6,9,16,0))"}} />
      {s.title && <div style={{position: "absolute", top: 46, width: 1280, textAlign: "center", fontFamily: F, fontWeight: 600, fontSize: Math.min(40, 1120 / (s.title.length * 0.5)), color: "#F5F5F7", letterSpacing: "-0.015em"}}>{s.title}</div>}
      {s.sub && <div style={{position: "absolute", top: 100, width: 1280, textAlign: "center", fontFamily: F, fontWeight: 500, fontSize: 20, color: "#B9BEC7"}}>{s.sub}</div>}
      {(s.pins ?? []).map(([p, txt, col], k) => { const [x0, y0] = project(s.cam, p); const x = Math.min(1120, Math.max(160, x0)), y = Math.min(640, Math.max(178, y0));
        return <div key={k} style={{position: "absolute", left: x - 250, top: y - 16, width: 500, textAlign: "center", fontFamily: F}}>
          <span style={{fontWeight: 600, fontSize: 15, color: "#F5F5F7", background: "rgba(20,22,28,0.8)", padding: "5px 12px", borderRadius: 999}}>
            {col && <span style={{display: "inline-block", width: 7, height: 7, borderRadius: 9, background: col, marginRight: 7, verticalAlign: "middle"}} />}{txt}</span></div>; })}
      {s.panel && <div style={{position: "absolute", left: s.set === "community" ? 760 : 700, top: s.set === "community" ? 170 : 200, width: s.set === "community" ? 440 : 520, fontFamily: F,
        ...(s.set === "community" ? {background: "rgba(12,15,22,0.82)", borderRadius: 22, padding: "26px 30px", boxSizing: "border-box" as const} : {})}}>
        <div style={{fontWeight: 700, fontSize: 108, lineHeight: 1, color: s.tag === "D3" ? HOT : GREEN, letterSpacing: "-0.03em"}}>{s.panel[0]}</div>
        <div style={{fontWeight: 600, fontSize: 27, color: "#F5F5F7", marginTop: 14}}>{s.panel[1]}</div>
        {s.panel[2] && <div style={{fontWeight: 500, fontSize: 19, color: "#B9BEC7", marginTop: 10}}>{s.panel[2]}</div>}</div>}
      {s.foot && <div style={{position: "absolute", top: 676, left: 140, width: 1000, textAlign: "center", fontFamily: F, fontSize: 12, color: "#8E939C"}}>{s.foot}</div>}
      {s.tag === "B4" && <div style={{position: "absolute", left: 640 - 250, top: 560, width: 500, padding: "14px 20px", boxSizing: "border-box", borderRadius: 20, background: "rgba(28,31,38,0.9)", fontFamily: F, display: "flex", gap: 16, alignItems: "center"}}>
        <Img src={staticFile("AVITOR-symbol-white.svg")} style={{width: 34, height: 34}} />
        <div><div style={{color: "#F5F5F7", fontWeight: 600, fontSize: 16}}>Villa 23 · Bedroom 2 needs attention</div><div style={{color: "#9AA0AA", fontWeight: 500, fontSize: 13, marginTop: 3}}>Technician booked · Today, 4:30 pm · One team</div></div></div>}
      {s.tag === "D2" && ["A warm pool", "Cool bedrooms", "Hot showers", "Warm floors"].map(() => null)}
    </AbsoluteFill>
  );
};
void box; void slab; void cyl; void M; void particles; void hash; void glow; void buildMiniVilla;
