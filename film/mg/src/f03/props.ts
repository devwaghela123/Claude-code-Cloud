/* Film 03 props: the "usual way" kit for the villa (a VRF on the roof, a geyser on every bathroom wall, a pool heat pump,
   copper refrigerant lines through the ceilings), township pieces (row houses, apartment towers with an AVITOR per flat
   in the shaft), and the line-drawing layer that lets any model be drawn, then built. */
import * as THREE from "three";
import {C, M, box, slab, cyl, sphere, tube, plumb, contactShadow, prepFade, glow} from "../world/kit";
import {flowPipe, Flow} from "../world/fx";
import {plaster} from "../world/tex";
import {buildVRF, buildAvitor, VRF} from "../f02/gear";
import {tree, lit, extra, proxyAvitor} from "./villa";

type P3 = [number, number, number];

/* ---------------------------------------------------------------- drawable: lines that follow the model, and a look control */
export type Drawable = {set: (solid: number, lines: number, ghost?: number) => void; lineMat: THREE.LineBasicMaterial};
export function drawable(root: THREE.Object3D, color = "#A9D8FF"): Drawable {
  const lineMat = new THREE.LineBasicMaterial({color: new THREE.Color(color), transparent: true, opacity: 0, depthWrite: false});
  const meshes: THREE.Mesh[] = [];
  root.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh && !m.userData.noBP && m.geometry && (m.material as any)?.blending !== THREE.AdditiveBlending && !(m.material as any)?.userData?.noBP) meshes.push(m); });
  const lines: THREE.LineSegments[] = [];
  for (const m of meshes) { const e = new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry, 30), lineMat); e.userData.bpLine = true; e.renderOrder = 3; m.add(e); lines.push(e); }
  const mats: {m: any; base: number; tr: boolean; inner: boolean}[] = [];
  root.traverse((o) => { const m = (o as any).material; if (!m || o.userData.bpLine || (o as any).isPoints) return;
    for (const x of Array.isArray(m) ? m : [m]) { const e = mats.find((q) => q.m === x); if (!e) mats.push({m: x, base: x.opacity ?? 1, tr: x.transparent, inner: !!o.userData.interior}); else if (!o.userData.interior) e.inner = false; } });
  let last = "";
  return {lineMat, set: (solid, ln, ghost = 0) => {
    const key = `${solid.toFixed(3)}|${ln.toFixed(3)}|${ghost.toFixed(3)}`; if (key === last) return; last = key;
    const k = solid * (1 - 0.84 * ghost), ki = solid;
    lineMat.opacity = ln; lines.forEach((l) => (l.visible = ln > 0.003));
    for (const e of mats) { const o = e.base * (e.inner ? ki : k); e.m.opacity = o; const tr = e.tr || o < 0.999; if (tr !== e.m.transparent) { e.m.transparent = tr; e.m.needsUpdate = true; } if (!e.tr) e.m.depthWrite = !tr; e.m.visible = o > 0.003; }
  }};
}

/* ---------------------------------------------------------------- the usual way, fitted to the villa */
export type Wall = {group: THREE.Group; glowMat: THREE.MeshBasicMaterial};
export function buildWallGeyser(): Wall {
  const g = new THREE.Group();
  const body = cyl(0.2, 0.62, M.paint("#EDEDEA", 0.35), 0, 0, 0, 32); body.rotation.z = Math.PI / 2; g.add(body);
  for (const s of [-1, 1]) { const c = sphere(0.2, M.paint("#EDEDEA", 0.35), s * 0.31, 0, 0); c.scale.x = 0.3; g.add(c); }
  g.add(box(0.12, 0.05, 0.03, M.paint("#3A3D42", 0.5), 0, -0.14, 0.19));
  const glowMat = M.glow(C.red, 1.0) as THREE.MeshBasicMaterial;
  g.add(glow(new THREE.Mesh(new THREE.CircleGeometry(0.018, 12), glowMat))); g.children[g.children.length - 1].position.set(0.12, -0.14, 0.21);
  g.add(cyl(0.012, 0.3, M.steel(), -0.12, -0.32, 0, 8), cyl(0.012, 0.3, M.steel(), 0.12, -0.32, 0, 8));
  return {group: g, glowMat};
}
/* the pool heat pump of the usual way: a grey box about two-thirds of AVITOR, vents down its sides, piped to the pool, heating only */
export function buildHeatPump() {
  const g = new THREE.Group();
  const grey = M.paint("#8E9398", 0.55), W = 0.72, H = 0.88, D = 0.42;
  g.add(box(W, H - 0.06, D, grey, 0, 0.06 + (H - 0.06) / 2, 0, 0.02), slab(-W / 2 + 0.05, 0, -D / 2 + 0.04, W / 2 - 0.05, 0.06, D / 2 - 0.04, M.dark()));
  for (let i = 0; i < 9; i++) for (const s of [-1, 1]) g.add(slab(s * W / 2 - 0.004, 0.16 + i * 0.075, -D / 2 + 0.05, s * W / 2 + 0.004, 0.19 + i * 0.075, D / 2 - 0.05, M.paint("#5F6469", 0.5)));
  const r = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.012, 8, 48), M.paint("#4A4E54", 0.5)); r.position.set(0, 0.55, D / 2 + 0.002); g.add(r);
  const h = new THREE.Mesh(new THREE.CircleGeometry(0.21, 32), M.black()); h.position.set(0, 0.55, D / 2 + 0.001); g.add(h);
  for (const a of [Math.PI / 4, -Math.PI / 4]) { const b = box(0.008, 0.44, 0.006, M.steel(), 0, 0.55, D / 2 + 0.006); b.rotation.z = a; g.add(b); }
  g.add(box(0.16, 0.06, 0.01, M.paint("#2A2D33", 0.4), 0.2, 0.2, D / 2 + 0.003));
  g.add(contactShadow(1.1, 0.8, 0.7));
  return g;
}
export type Usual = {group: THREE.Group; vrf: VRF; geysers: Wall[]; heatPump: THREE.Group; copper: Flow[]; copperG: THREE.Group;
  pos: {vrf: P3; geysers: P3[]; heatPump: P3}};
export function buildUsual(): Usual {
  const group = new THREE.Group();
  const vrf = buildVRF(); vrf.group.position.set(5.6, 7.5, -3.6); vrf.group.rotation.y = Math.PI; group.add(vrf.group);
  const gp: P3[] = [[3.4, 2.85, -4.72], [-3.8, 6.35, -5.12], [0.8, 6.35, -5.12], [5.0, 6.35, -5.12]];
  const geysers = gp.map((p) => { const w = buildWallGeyser(); w.group.position.set(...p); group.add(w.group); return w; });
  const heatPump = buildHeatPump(); heatPump.position.set(5.7, 0, 7.2); heatPump.rotation.y = -Math.PI / 2; group.add(heatPump);
  const pvc = M.paint("#B9BCC0", 0.5);                         // its own two pipes into the pool
  for (const [dz, y] of [[-0.12, 0.3], [0.12, 0.42]] as [number, number][]) group.add(tube(plumb([[5.48, y, 7.2 + dz], [4.8, y, 7.2 + dz], [4.8, 0.15, 7.2 + dz], [4.1, 0.15, 7.2 + dz]], 0.1), 0.035, pvc, 40));
  // copper gas lines: down from the roof unit, through the ceiling voids, to every indoor unit (dashed copper glow)
  const copperG = new THREE.Group(); group.add(copperG);
  const cu = new THREE.MeshStandardMaterial({color: "#B87333", metalness: 0.8, roughness: 0.35});
  const COP = new THREE.Color("#E39A55");
  const runs: P3[][] = [
    [[5.6, 7.55, -2.9], [5.6, 7.55, -2.2], [6.9, 7.55, -2.2], [6.9, 7.12, -2.2], [5.45, 7.12, -2.2], [5.45, 7.12, -0.8]],
    [[6.9, 7.12, -2.2], [1.3, 7.12, -2.2], [1.3, 7.12, -0.8]],
    [[1.3, 7.12, -2.2], [-2.9, 7.12, -2.2], [-2.9, 7.12, -0.8]],
    [[6.9, 7.12, -2.2], [6.9, 3.66, -2.2], [4.2, 3.66, -2.2], [1.4, 3.66, -2.2], [1.4, 3.66, -1.0]],
    [[4.2, 3.66, -2.2], [-4.6, 3.66, -2.2], [-4.6, 3.66, 0.6]],
  ];
  const copper = runs.map((pts) => { const v = plumb(pts, 0.15); copperG.add(tube(v, 0.04, cu, 80)); const f = flowPipe(v, 0.05, COP, {density: 2.4, base: 0.55, halo: 3.6}); copperG.add(f.group); return f; });
  return {group, vrf, geysers, heatPump, copper, copperG, pos: {vrf: [5.6, 9.4, -3.6], geysers: gp, heatPump: [5.7, 1.2, 7.2]}};
}

/* ---------------------------------------------------------------- township pieces */
export function buildRowHouses(n = 5) {
  const g = new THREE.Group();
  const w = 6.2;
  const frame = M.anthracite(), white = M.paint("#F1EEE8", 0.8), winM = lit("#FFC98A", 0.6);
  for (let i = 0; i < n; i++) {
    const x = (i - (n - 1) / 2) * w;
    const r = new THREE.MeshStandardMaterial({map: plaster(["#E7DFD2", "#D9CEBE", "#ECE6DC"][i % 3]), roughness: 0.9});
    g.add(slab(x - w / 2 + 0.05, 0, -4, x + w / 2 - 0.05, 6.2, 3, r));
    for (const [y0, y1] of [[0.5, 2.6], [3.6, 5.6]]) for (const c of [-1.6, 0.0, 1.6]) {
      g.add(slab(x + c - 0.62, y0 - 0.06, 3.0, x + c + 0.62, y1 + 0.06, 3.05, frame), slab(x + c - 0.56, y0, 3.05, x + c + 0.56, y1, 3.06, winM));
      g.add(slab(x + c - 0.62, y0 - 0.06, -4.05, x + c + 0.62, y1 + 0.06, -4.0, frame), slab(x + c - 0.56, y0, -4.06, x + c + 0.56, y1, -4.05, winM));
    }
    g.add(slab(x - 2.5, 3.1, 3.0, x + 2.5, 3.25, 4.0, white));
    const rail = M.glass(); rail.opacity = 0.2; g.add(slab(x - 2.5, 3.25, 3.95, x + 2.5, 4.2, 4.0, rail));
    const tile = M.paint(i % 2 ? "#8C4A36" : "#7A4031", 0.75), rise = 1.6, d = 7, slope = Math.hypot(d / 2, rise), ang = Math.atan2(rise, d / 2);
    for (const s of [-1, 1]) { const p = box(w + 0.1, 0.12, slope + 0.35, tile, x, 6.2 + rise / 2, -0.5 + s * d / 4); p.rotation.x = s * ang; g.add(p); }
    g.add(slab(x - w / 2 + 0.2, 0, 3.0, x + w / 2 - 0.2, 0.02, 8.0, new THREE.MeshStandardMaterial({color: "#5E7E52", roughness: 1})));
    g.add(slab(x - w / 2 + 0.05, 0, 7.8, x + w / 2 - 0.05, 0.9, 8.0, white), slab(x + w / 2 - 0.12, 0, 3.0, x + w / 2 - 0.02, 0.9, 8.0, white));
    const u = proxyAvitor(); u.position.set(x + 2.0, 0, -5.2); u.scale.setScalar(0.9); g.add(u);
    tree(g, x - 2.0, 6.8, 0.6, "#3E5A3C", 2);
  }
  return g;
}
export function buildTower(floors = 14) {
  const g = new THREE.Group();
  const r = new THREE.MeshStandardMaterial({map: plaster("#D9D1C4"), roughness: 0.9});
  const H = floors * 3.1;
  g.add(slab(-9, 0, -7, 9, H, 7, r));
  for (let f = 0; f < floors; f++) {
    const y = 0.6 + f * 3.1;
    const wl = lit(f % 3 ? "#FFC98A" : "#8FA6C6", f % 3 ? 0.55 : 0.2), wd = lit("#8FA6C6", 0.18);
    for (const s of [-1, 1]) { g.add(slab(s > 0 ? 1.2 : -8.4, y, 7.0, s > 0 ? 8.4 : -1.2, y + 2.0, 7.05, wl)); g.add(slab(s > 0 ? 1.2 : -8.4, y, -7.05, s > 0 ? 8.4 : -1.2, y + 2.0, -7.0, (f + (s > 0 ? 1 : 0)) % 3 ? wd : wl)); }
    for (const z of [-5.5, -2.5, 0.5, 3.5]) g.add(slab(-9.05, y, z - 1.0, -9.0, y + 2.0, z + 1.0, (f + z) % 2 ? wl : wd));
    g.add(slab(-9.2, y - 0.6, 7.0, 9.2, y - 0.45, 7.8, M.paint("#ECEAE5", 0.8)), slab(-9.2, y - 0.6, -7.8, 9.2, y - 0.45, -7.0, M.paint("#ECEAE5", 0.8)));
    const rl = M.glass(); rl.opacity = 0.16; g.add(slab(-9.2, y - 0.45, 7.75, 9.2, y + 0.5, 7.8, rl));
    // the shaft: a louvred slot on the side face; one small AVITOR per flat, per floor
    for (const z of [-4.5, 3.0]) { g.add(box(0.26, 0.7, 0.55, M.paint("#E6E4DF", 0.4), 9.25, y - 0.05, z, 0.02)); const d = new THREE.Mesh(new THREE.CircleGeometry(0.15, 20), M.black()); d.rotation.y = Math.PI / 2; d.position.set(9.39, y + 0.1, z); g.add(d); }
  }
  g.add(slab(-9.3, H, -7.3, 9.3, H + 0.4, 7.3, M.paint("#ECEAE5", 0.8)), slab(-4, H + 0.4, -3, 4, H + 3.2, 3, M.paint("#DCD4C8", 0.85)), slab(-9.3, H + 0.4, -7.3, 9.3, H + 1.3, -7.1, M.paint("#ECEAE5", 0.8)));
  g.add(slab(9.0, 0, -6.0, 9.6, H, 4.5, new THREE.MeshStandardMaterial({color: "#2C3036", transparent: true, opacity: 0.35, roughness: 0.6})));
  g.add(contactShadow(24, 20, 0.6));
  return {group: g, H};
}
void prepFade;

extra.rows = buildRowHouses; extra.tower = buildTower;

export function buildPoolLinks() {
  const g = new THREE.Group();
  const RED = new THREE.MeshStandardMaterial({color: "#C2352B", roughness: 0.7}), BLUE = new THREE.MeshStandardMaterial({color: "#2C5BC4", roughness: 0.7});
  const hotPts = plumb([[8.8, 1.16, -1.4], [8.8, 1.4, -1.4], [8.8, 1.4, -0.9], [8.8, -0.65, -0.9], [7.2, -0.65, -0.9], [7.2, -0.65, 4.6], [3.0, -0.65, 4.6], [3.0, 0.1, 5.6]], 0.2);
  const coolPts = plumb([[9.97, 0.86, -3.01], [9.97, 0.86, -2.6], [9.97, -0.35, -2.6], [6.6, -0.35, -2.6], [6.6, -0.35, 4.85], [3.5, -0.35, 4.85], [3.5, 0.1, 5.6]], 0.2);
  g.add(tube(hotPts, 0.05, RED, 120), tube(coolPts, 0.05, BLUE, 120));
  const hot = flowPipe(hotPts, 0.058, new THREE.Color("#FF5C3A")), cool = flowPipe(coolPts, 0.058, C.blue);
  g.add(hot.group, cool.group);
  return {group: g, hot, cool};
}
