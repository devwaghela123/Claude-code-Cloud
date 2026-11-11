/* Film 05 (Enrich) world. Everything you see is a modelled asset: the salon (film/models05/build_salon.py), AVITOR and its
   tank (build_avitor.py), and bought-in CC-BY/royalty-free models (film/models05/CREDITS_f05.txt), placed on the salon's
   named anchors. Code only places, routes the pipework and animates air and water. three.js: x across, y up, front = +z
   (street side); the salon runs z 0 -> -15, the yard behind it to z -18.8. */
import * as THREE from "three";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import {staticFile} from "remotion";
import {C, M, tube, plumb, prepFade, glow, V, box} from "../world/kit";
import {flowPipe, Flow, particles, Particles, hash} from "../world/fx";

const FILES = ["salon", "avitor", "tank", "wash_basin", "styling_chair", "hair_dryer", "pedicure_chair", "manicure_table", "facial_bed",
  "ac_outdoor", "monstera", "pothos", "pendant", "iphone", "reception_desk", "towels"] as const;
type Name = typeof FILES[number];
const LIB: Partial<Record<Name, THREE.Group>> = {};
export const assetsReady: Promise<void> = Promise.all(FILES.map((n) => fetch(staticFile(`models05/${n}.glb`)).then((r) => r.arrayBuffer())
  .then((buf) => new Promise<void>((res) => new GLTFLoader().parse(buf, "", (g) => { LIB[n] = g.scene; res(); }, () => res())))
  .catch(() => undefined))).then(() => undefined);

/* per-asset fit: target size in metres (h = height, w = longest footprint side) and a turn so its front faces +z */
const FIT: Partial<Record<Name, {h?: number; w?: number; ry?: number}>> = {
  wash_basin: {h: 1.0, ry: 0}, styling_chair: {h: 1.1, ry: 0}, hair_dryer: {w: 0.24, ry: 0}, pedicure_chair: {h: 1.25, ry: 0},
  manicure_table: {h: 0.78, ry: 0}, facial_bed: {w: 1.9, ry: 0}, ac_outdoor: {w: 1.25, ry: 0}, monstera: {h: 1.35}, pothos: {h: 0.75},
  pendant: {w: 0.34}, iphone: {h: 0.163}, reception_desk: {w: 2.4, ry: 0}, towels: {w: 0.38},
};
export function inst(n: Name, opt: {h?: number; w?: number; ry?: number; shadow?: boolean} = {}): THREE.Group {
  const src = LIB[n]; const g = new THREE.Group(); if (!src) return g;
  const c = src.clone(true);
  c.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return; m.castShadow = opt.shadow !== false; m.receiveShadow = true;
    m.material = Array.isArray(m.material) ? m.material.map((q) => q.clone()) : (m.material as THREE.Material).clone(); });
  const f = {...FIT[n], ...opt};
  const b = new THREE.Box3().setFromObject(c), sz = b.getSize(new THREE.Vector3()), ct = b.getCenter(new THREE.Vector3());
  const s = f.w ? f.w / Math.max(sz.x, sz.z) : f.h ? f.h / sz.y : 1;
  c.position.set(-ct.x, -b.min.y, -ct.z);
  const inner = new THREE.Group(); inner.add(c); inner.scale.setScalar(s); inner.rotation.y = f.ry ?? 0; g.add(inner);
  return g;
}
const node = (root: THREE.Object3D, name: string) => { let r: THREE.Object3D | undefined; root.traverse((o) => { if (!r && o.name === name) r = o; }); return r; };
const wpos = (o: THREE.Object3D) => o.getWorldPosition(new THREE.Vector3());
const wry = (o: THREE.Object3D) => new THREE.Euler().setFromQuaternion(o.getWorldQuaternion(new THREE.Quaternion()), "YXZ").y;

const ownMats = <T extends THREE.Object3D>(o: T): T => { o.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh) m.material = Array.isArray(m.material) ? m.material.map((q) => q.clone()) : (m.material as THREE.Material).clone(); }); return o; };
export const STUDIO = V(90, 0, 0), PLATES = V(90, 0, -60), LINEUP = V(90, 0, 60);
export const MODELS7 = [[-4.2, 0.55], [-2.95, 0.65], [-1.6, 0.75], [-0.1, 0.85], [1.45, 0.95], [3.1, 1.05], [4.9, 1.15]] as const;
const BLUE = () => new THREE.MeshStandardMaterial({color: "#2C5BC4", roughness: 0.55}), RED = () => new THREE.MeshStandardMaterial({color: "#C2352B", roughness: 0.55});
const COPPER = () => new THREE.MeshStandardMaterial({color: "#B87333", roughness: 0.35, metalness: 0.9});
const cB = new THREE.Color("#4F8BFF"), cI = new THREE.Color("#9CC8FF"), cH = new THREE.Color("#FF6B4A");

export function buildWorld(scene: THREE.Scene) {
  const root = new THREE.Group(); scene.add(root);
  const salon = ownMats(LIB.salon!.clone(true)); root.add(salon); salon.updateMatrixWorld(true);
  salon.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { m.castShadow = true; m.receiveShadow = true;
    const mt = m.material as THREE.MeshStandardMaterial; if (mt && mt.name === "glass") { mt.transparent = true; mt.opacity = 0.16; mt.depthWrite = false; mt.userData.noOcclude = true; }
    if (mt && /led|sign_glow|heater_led/.test(mt.name)) glow(m);
    if (mt && mt.name === "mirror") { mt.color.set("#5E6670"); mt.roughness = 0.08; mt.envMapIntensity = 0.5; }
    if (mt && /led_warm|sign_glow/.test(mt.name)) { (mt as any).emissiveIntensity = 0.45; }
    if (mt && mt.name === "cas_white") { mt.color.set("#D9DADB"); mt.roughness = 0.5; }
    if (mt && mt.name === "enrich_sign") { mt.transparent = true; mt.alphaTest = 0.4; mt.color.set("#E8E6E1"); } } });
  const A = (n: string) => node(salon, "A_" + n)!;
  const parts = {ceiling: node(salon, "ceiling")!, slab: node(salon, "slab_top")!, upper: node(salon, "upper")!, shutter: node(salon, "shutter")!,
    front: node(salon, "front")!, street: node(salon, "street")!, yard: node(salon, "yard")!,
    heaters: [node(salon, "heater0")!, node(salon, "heater1")!], cassettes: Array.from({length: 9}, (_, i) => node(salon, "cassette" + i)!)};
  const fade = {heaters: parts.heaters.map((h) => prepFade(h)), upper: prepFade(parts.upper), slab: prepFade(parts.slab), ceiling: prepFade(parts.ceiling)};
  const at = (g: THREE.Object3D, a: THREE.Object3D, dy = 0, extraRy = 0) => { const p = wpos(a); g.position.set(p.x, p.y + dy, p.z); g.rotation.y = wry(a) + extraRy; root.add(g); return g; };
  // ---- furniture and fittings (bought-in models)
  const chairs = Array.from({length: 8}, (_, i) => at(inst("styling_chair"), A(`chair_${i}`)));
  const dryers = Array.from({length: 8}, (_, i) => at(inst("hair_dryer"), A(`dryer_${i}`), 0, i < 4 ? Math.PI / 2 : -Math.PI / 2));
  const basins = Array.from({length: 4}, (_, i) => at(inst("wash_basin"), A(`basin_${i}`)));
  const pedis = [0, 1].map((i) => at(inst("pedicure_chair"), A(`pedicure_${i}`)));
  const manis = [0, 1].map((i) => at(inst("manicure_table"), A(`manicure_${i}`)));
  const facials = [0, 1].map((i) => at(inst("facial_bed"), A(`facial_${i}`)));
  at(inst("reception_desk"), A("reception")); at(inst("towels"), A("towels"));
  for (const [x, z, n] of [[-4.2, -3.2, "monstera"], [4.25, -9.4, "monstera"], [-0.3, -0.7, "pothos"], [2.9, -0.6, "pothos"], [-1.8, -10.8, "pothos"]] as [number, number, Name][]) {
    const p = inst(n); p.position.set(x, 0, z); p.rotation.y = hash(x, z) * 6; root.add(p); }
  for (const x of [-3.2, -2.6, -2.0]) { const p = inst("pendant"); p.position.set(x, 2.35, -1.7); root.add(p); }
  // ---- the machines in the yard, and the old way's AC outdoor unit
  const unit = at(inst("avitor", {h: 1.27}), A("avitor"), 0, Math.PI / 2); const tank = at(inst("tank", {h: 1.143}), A("tank"), 0, 0);
  const odu = at(inst("ac_outdoor"), A("odu"), 0, Math.PI);
  const unitFade = prepFade(unit), tankFade = prepFade(tank), oduFade = prepFade(odu);
  const led = (() => { let l: THREE.Mesh | null = null; unit.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh && (m.material as THREE.Material).name === "led") l = m; }); return l as THREE.Mesh | null; })();
  if (led) glow(led);
  // ---- pipework: AVITOR's left-side ports -> up the back wall -> into the ceiling void -> spines -> every ceiling unit;
  //      red: unit <-> tank (pair), tank -> hot spine -> every basin, the pedicure bar, the washroom tap and shower (+ return)
  const pipes = new THREE.Group(); root.add(pipes);
  const flowsC: Flow[] = [], flowsH: Flow[] = [];
  const run = (pts: [number, number, number][], mat: THREE.Material, col: THREE.Color, list: Flow[], r = 0.03) => {
    const p = plumb(pts, 0.12); pipes.add(tube(p, r, mat, Math.max(40, pts.length * 30)));
    const f = flowPipe(p, r + 0.004, col, {density: 1.2}); pipes.add(f.group); list.push(f);
    for (let i = 0; i + 1 < pts.length; i++) { const a = V(...pts[i]), b = V(...pts[i + 1]);                // hangers every 1.5 m on level runs in the void
      if (a.y > 3.05 && Math.abs(a.y - b.y) < 0.01) for (let s = 0.75; s < a.distanceTo(b); s += 1.5) { const q = a.clone().lerp(b, s / a.distanceTo(b));
        pipes.add(box(0.012, 3.4 - q.y, 0.012, M.steel(), q.x, (3.4 + q.y) / 2, q.z)); } }
  };
  const ux = unit.position.x, uz = unit.position.z;
  const portX = ux - 0.52;                       // the unit is turned so its port side faces -x... (left side) toward the tank
  const EZ = -15.0, YV = [3.28, 3.18, 3.28, 3.18];      // wall line, void heights: blue supply/return, red supply/return
  const BX = [-0.75, -0.6], RX = [0.55, 0.7];          // spine x positions
  const tx = tank.position.x, tz = tank.position.z;
  run([[portX, 0.62, uz - 0.05], [portX - 0.2, 0.62, uz - 0.05], [portX - 0.2, YV[0], uz - 0.05], [portX - 0.2, YV[0], EZ], [BX[0], YV[0], EZ], [BX[0], YV[0], -1.2]], BLUE(), cB, flowsC);
  run([[BX[1], YV[1], -1.2], [BX[1], YV[1], EZ - 0.12], [portX - 0.32, YV[1], EZ - 0.12], [portX - 0.32, YV[1], uz + 0.05], [portX - 0.32, 0.54, uz + 0.05], [portX, 0.54, uz + 0.05]], BLUE(), cI, flowsC);
  const cas = parts.cassettes.map((c) => wpos(c));
  const casXZ = Array.from({length: 9}, (_, i) => wpos(A(`cassette_${i}`)));
  casXZ.forEach((p) => {
    run([[BX[0], YV[0], p.z + 0.12], [p.x - 0.12, YV[0], p.z + 0.12], [p.x - 0.12, 3.02, p.z + 0.12]], BLUE(), cB, flowsC, 0.022);
    run([[p.x + 0.12, 3.02, p.z - 0.12], [p.x + 0.12, YV[1], p.z - 0.12], [BX[1], YV[1], p.z - 0.12]], BLUE(), cI, flowsC, 0.022);
  });
  run([[portX, 0.28, uz - 0.05], [tx + 0.3, 0.28, uz - 0.05], [tx + 0.3, 0.32, tz - 0.07]], RED(), cH, flowsH);
  run([[tx + 0.3, 0.95, tz + 0.07], [tx + 0.36, 0.95, uz + 0.08], [portX, 0.95, uz + 0.08]], RED(), cH, flowsH);
  run([[tx, 1.25, tz], [tx, YV[2], tz], [tx, YV[2], EZ], [RX[0], YV[2], EZ], [RX[0], YV[2], -1.0], [3.4, YV[2], -1.0]], RED(), cH, flowsH);
  run([[3.4, YV[3], -1.25], [RX[1], YV[3], -1.25], [RX[1], YV[3], EZ - 0.12], [tx + 0.12, YV[3], EZ - 0.12], [tx + 0.12, 0.75, tz + 0.1]], RED(), new THREE.Color("#FFB38A"), flowsH);
  const hotDrops: [number, number, number][] = [...basins.map((b) => [b.position.x, 1.0, b.position.z - 0.45] as [number, number, number]),
    [3.4, 0.6, -1.0], [-4.1, 1.05, -14.62], [-2.05, 2.1, -14.2]];
  hotDrops.forEach(([x, y, z], i) => {
    const onSpine = i < 4 || i >= 5;
    if (i < 4) run([[RX[0], YV[2], z - 0.4], [x, YV[2], z - 0.4], [x, y, z - 0.4 + 0.0], [x, y, z]], RED(), cH, flowsH, 0.018);
    else if (i === 4) run([[3.4, YV[2], -1.0], [3.4, y, -1.0]], RED(), cH, flowsH, 0.018);
    else run([[RX[0], YV[2], z], [x, YV[2], z], [x, y, z]], RED(), cH, flowsH, 0.018);
    void onSpine;
  });
  const pipesFade = prepFade(pipes);
  // ---- air and water: cool air falling from every ceiling unit (blue; amber in winter), steam at the basins, dryers' heat
  const air = particles(9 * 40, (i, t, o) => { const k = Math.floor(i / 40), p = casXZ[k], ph = (hash(i) + t * 0.45) % 1;
    o[0] = p.x + (hash(i, 1) - 0.5) * 0.9 + (hash(i, 4) - 0.5) * ph * 0.8; o[1] = 2.72 - ph * 1.6; o[2] = p.z + 0.2 + ph * 0.5 * (hash(i, 2) - 0.2);
    o[3] = 0.5 * Math.sin(ph * Math.PI); o[4] = 0.5 + ph * 0.8; o[5] = 0.62; o[6] = 0.82; o[7] = 1.0; }, new THREE.Color("#FFFFFF"));
  root.add(air.points);
  const warm = particles(9 * 40, (i, t, o) => { const k = Math.floor(i / 40), p = casXZ[k], ph = (hash(i, 7) + t * 0.4) % 1;
    o[0] = p.x + (hash(i, 1) - 0.5) * 0.9; o[1] = 2.72 - ph * 1.5; o[2] = p.z + 0.2 + ph * 0.45 * (hash(i, 2) - 0.2);
    o[3] = 0.5 * Math.sin(ph * Math.PI); o[4] = 0.5 + ph * 0.8; o[5] = 1.0; o[6] = 0.68; o[7] = 0.38; }, new THREE.Color("#FFFFFF"));
  root.add(warm.points);
  const steam = particles(4 * 30 + 60, (i, t, o) => { const k = i < 120 ? Math.floor(i / 30) : 4 + Math.floor((i - 120) / 30); const ph = (hash(i, 3) + t * 0.3) % 1;
    const b = k < 4 ? basins[k].position : k === 4 ? V(3.6, 0.5, -1.4) : V(-2.05, 0.6, -14.2);
    o[0] = b.x + (hash(i, 1) - 0.5) * 0.35 + Math.sin(t + i) * 0.04 * ph; o[1] = b.y + 0.95 + ph * 0.8; o[2] = b.z - 0.25 + (hash(i, 2) - 0.5) * 0.3;
    o[3] = 0.32 * Math.sin(ph * Math.PI); o[4] = 0.9 + ph * 1.2; o[5] = 1; o[6] = 0.9; o[7] = 0.82; }, new THREE.Color("#FFFFFF"));
  root.add(steam.points);
  const dryHeat = particles(8 * 14, (i, t, o) => { const k = Math.floor(i / 14), d = dryers[k].position, ph = (hash(i, 5) + t * 0.9) % 1;
    const dir = k < 4 ? 1 : -1;
    o[0] = d.x + dir * (0.2 + ph * 0.7); o[1] = d.y + 0.55 + (hash(i, 1) - 0.5) * 0.15 + ph * 0.25; o[2] = d.z + (hash(i, 2) - 0.5) * 0.2;
    o[3] = 0.45 * (1 - ph); o[4] = 0.35 + ph * 0.6; o[5] = 1.0; o[6] = 0.55; o[7] = 0.3; }, new THREE.Color("#FFFFFF"));
  root.add(dryHeat.points);
  const haze = particles(160, (i, t, o) => { const ph = (hash(i) + t * 0.35) % 1, p = odu.position;                // the AC unit's hot exhaust
    o[0] = p.x + (hash(i, 1) - 0.5) * 1.0; o[1] = 0.6 + ph * 2.2; o[2] = p.z + 0.5 + ph * 1.2 + (hash(i, 2) - 0.5) * 0.4;
    o[3] = 0.35 * Math.sin(ph * Math.PI); o[4] = 1.0 + ph * 1.6; o[5] = 1.0; o[6] = 0.5; o[7] = 0.25; }, new THREE.Color("#FFFFFF"));
  root.add(haze.points);
  // ---- the paused station (safe mode) and the amber ring over its ceiling unit
  const grey = new THREE.Mesh(new THREE.BoxGeometry(3.4, 3.0, 1.8), new THREE.MeshBasicMaterial({color: "#161A20", transparent: true, opacity: 0, depthWrite: false}));
  grey.position.set(casXZ[3].x + 0.6, 1.5, casXZ[3].z); grey.userData.noOcclude = true; root.add(grey);
  // ---- the studio: AVITOR + tank on a dark stage; the seven sizes; the iPhone
  const sUnit = inst("avitor", {h: 1.27}); sUnit.position.copy(STUDIO).add(V(0.45, 0, 0)); sUnit.rotation.y = -0.42; root.add(sUnit);
  const sTank = inst("tank", {h: 1.143}); sTank.position.copy(STUDIO).add(V(-0.75, 0, -0.35)); sTank.rotation.y = -0.4; root.add(sTank);
  const studioFade = [prepFade(sUnit), prepFade(sTank)];
  const stage = new THREE.Mesh(new THREE.CircleGeometry(4.2, 96), new THREE.MeshStandardMaterial({color: "#15171A", roughness: 0.42, metalness: 0.2}));
  stage.rotation.x = -Math.PI / 2; stage.position.copy(STUDIO).add(V(0, 0.002, 0)); stage.receiveShadow = true; root.add(stage);
  const line7 = MODELS7.map(([x, s]) => { const u = inst("avitor", {h: 1.27 * s}); u.position.copy(LINEUP).add(V(x, 0, 0)); u.rotation.y = -0.32; root.add(u); return {g: u, fade: prepFade(u)}; });
  const lineStage = stage.clone(); lineStage.scale.set(1.6, 0.6, 1); lineStage.position.copy(LINEUP).add(V(0, 0.002, 0)); root.add(lineStage);
  const phone = inst("iphone", {h: 0.163}); phone.scale.setScalar(6.5); phone.position.copy(STUDIO).add(V(0.2, 0.0, 3.6)); root.add(phone);
  const phoneFade = prepFade(phone);
  // ---- the numbers, per 1,000 sq ft: two plates side by side, the regular way (left) and AVITOR (right), at half scale
  const plates = new THREE.Group(); plates.position.copy(PLATES); root.add(plates);
  const plateMat = new THREE.MeshStandardMaterial({color: "#2A2D31", roughness: 0.6});
  const mkPlate = (x: number) => { const p = new THREE.Mesh(new THREE.BoxGeometry(4.8, 0.08, 4.8), plateMat.clone()); p.position.set(x, 0.04, 0); p.receiveShadow = true; plates.add(p); return p; };
  mkPlate(-3.0); mkPlate(3.0);
  const cas4 = (x0: number) => [[-1.2, -1.2], [1.2, -1.2], [-1.2, 1.2], [1.2, 1.2]].map(([a, b]) => { const c = ownMats(parts.cassettes[0].clone(true)); c.position.set(0, 0, 0);
    const g = new THREE.Group(); g.add(c); const p0 = wpos(parts.cassettes[0]); c.position.set(-p0.x, -3.0 + 1.6, -p0.z); g.position.set(x0 + a, 0, b); g.scale.setScalar(0.9); plates.add(g); return g; });
  cas4(-3.0); cas4(3.0);
  const pOdu = inst("ac_outdoor", {w: 1.0}); pOdu.position.set(-3.0, 0.08, -2.0); plates.add(pOdu);
  const pUnit = inst("avitor", {h: 0.85}); pUnit.position.set(3.6, 0.08, -2.0); plates.add(pUnit);
  const pTank = inst("tank", {h: 0.77}); pTank.position.set(2.6, 0.08, -2.0); plates.add(pTank);
  const pHeat = [0, 1].map((i) => { const h = ownMats(parts.heaters[i].clone(true)); const p0 = wpos(parts.heaters[i]); h.children.forEach((c) => c.position.sub(V(0, 0, 0)));
    const g = new THREE.Group(); g.add(h); h.position.set(-p0.x, -p0.y, -p0.z); g.position.set(-4.6 + i * 1.1, 1.15, 1.9); g.scale.setScalar(0.8); plates.add(g); return g; });
  const plateFlowsL: Flow[] = [], plateFlowsR: Flow[] = [];
  const prun = (pts: [number, number, number][], mat: THREE.Material, col: THREE.Color, list: Flow[], r = 0.03) => {
    const p = plumb(pts, 0.1); plates.add(tube(p, r, mat, 80)); const f = flowPipe(p, r + 0.004, col, {density: 1.4}); plates.add(f.group); list.push(f); };
  for (const [a, b] of [[-1.2, -1.2], [1.2, -1.2], [-1.2, 1.2], [1.2, 1.2]]) {
    prun([[-3.0, 0.5, -1.7], [-3.0, 1.55, -1.7], [-3.0 + a, 1.55, -1.7], [-3.0 + a, 1.55, b]], COPPER(), new THREE.Color("#FFB070"), plateFlowsL, 0.02);
    prun([[3.2, 0.5, -1.7], [3.2, 1.6, -1.7], [3.0 + a - 0.08, 1.6, -1.7], [3.0 + a - 0.08, 1.6, b]], BLUE(), cB, plateFlowsR, 0.022);
  }
  prun([[2.6, 0.6, -1.7], [2.6, 1.7, -1.7], [2.6, 1.7, 1.9], [4.2, 1.7, 1.9], [4.2, 0.9, 1.9]], RED(), cH, plateFlowsR, 0.022);
  const pBasin = inst("wash_basin", {h: 0.6}); pBasin.position.set(4.2, 0.08, 1.6); plates.add(pBasin);
  const pBasinL = inst("wash_basin", {h: 0.6}); pBasinL.position.set(-1.8, 0.08, 1.6); plates.add(pBasinL);
  const platesFade = prepFade(plates);
  return {root, salon, parts, fade, chairs, dryers, basins, pedis, manis, facials, unit, tank, odu, unitFade, tankFade, oduFade, led,
    pipes, pipesFade, flowsC, flowsH, air, warm, steam, dryHeat, haze, grey, sUnit, sTank, studioFade, stage, line7, lineStage, phone, phoneFade,
    plates, platesFade, plateFlowsL, plateFlowsR, pHeat, casXZ, cas};
}
export type World = ReturnType<typeof buildWorld>;
void C;
