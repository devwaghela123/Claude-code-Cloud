/* Film 01 v12: the home. A ~1,700 sq ft three-bedroom flat (15 m x 10.5 m) as an architectural cutaway model:
   living room, kitchen and master bedroom along the balcony glass; bedroom 2, bathroom, bedroom 3, ensuite and a utility
   room along the back. Behind the utility room, through its back door, an open utility area with AVITOR and its tank.
   Every room is its own group so it can be lifted out, turned and put back.

   Pipework (orthogonal, every run on a real port, nothing crosses at the same height):
     risers on the outside of the back wall at x = 7.25 / 7.1 / 6.95 (chilled return / chilled supply / hot), over the
     wall into the corridor spines: return y 3.30 z +0.25, supply y 3.18 z 0, hot y 3.06 z -0.25; branches off the spines
     into each room at their own height. Two blue (chilled out and back) and two red (hot out and back) everywhere. */
import * as THREE from "three";
import {C, M, box, slab, cyl, sphere, tube, plumb, contactShadow, prepFade, glow, radial, V} from "../world/kit";
import {flowPipe, particles, stream, hash, Flow, Particles} from "../world/fx";
import {oak, stone, plaster} from "../world/tex";
import {buildCassette, Cassette, AV} from "../f02/gear";

export const Y = {ret: 3.3, sup: 3.18, hot: 3.06, hret: 2.98, cas: 2.95, wall: 2.25, outer: 2.9};
export const Z = {ret: 0.25, sup: 0.0, hot: -0.25, hret: -0.42};
export const YS = 1.7;                           // the utility-area unit and tank drawn big enough to read (Dev, 5 Nov)
export const UNIT_AT = V(4.1, 0, -7.7);          // AVITOR, fan facing the open utility area (-z)
export const TANK_AT = V(6.15, 0, -6.45);        // the tank, just smaller than the unit (0.9x its height)
const RISER = {ret: 7.25, sup: 7.1, hot: 6.95, hret: 6.8};

type P3 = [number, number, number];
const rep = (t: THREE.Texture, rx: number, ry: number) => { const c = t.clone(); c.repeat.set(rx, ry); c.needsUpdate = true; return c; };
const lit = (c: string, k = 1) => new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(k), toneMapped: false});

export type Kind = "living" | "kitchen" | "master" | "bed2" | "bath" | "bed3" | "ensuite" | "utility";
export type Room = {
  id: Kind; name: string; group: THREE.Group; cx: number; cz: number; w: number; d: number; front: boolean;
  fade: (o: number) => void; cas: Cassette[]; light: THREE.PointLight; cool: Particles; warm?: Flow; warmGlow?: THREE.Mesh;
  water: Particles[]; steam: Particles[]; flows: {k: "sup" | "ret" | "hot"; f: Flow}[]; tint: THREE.MeshBasicMaterial;
};
export const ROOMS: {id: Kind; name: string; x0: number; x1: number; z0: number; z1: number}[] = [
  {id: "living", name: "Living room", x0: -7.5, x1: -0.6, z0: 0.7, z1: 5.25},
  {id: "kitchen", name: "Kitchen", x0: -0.6, x1: 2.6, z0: 0.7, z1: 5.25},
  {id: "master", name: "Bedroom", x0: 2.6, x1: 7.5, z0: 0.7, z1: 5.25},
  {id: "bed2", name: "Bedroom", x0: -7.5, x1: -3.9, z0: -5.25, z1: -0.7},
  {id: "bath", name: "Bathroom", x0: -3.9, x1: -1.6, z0: -5.25, z1: -0.7},
  {id: "bed3", name: "Bedroom", x0: -1.6, x1: 2.4, z0: -5.25, z1: -0.7},
  {id: "ensuite", name: "Bathroom", x0: 2.4, x1: 4.7, z0: -5.25, z1: -0.7},
  {id: "utility", name: "Utility", x0: 4.7, x1: 7.5, z0: -5.25, z1: -0.7},
];
export const N = ROOMS.length;
export const IDX = Object.fromEntries(ROOMS.map((r, i) => [r.id, i])) as Record<Kind, number>;


/* ---------------------------------------------------------------- real models (CC0, Poly Haven glTF 1k): test of production assets */
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import {staticFile} from "remotion";
const LIB: Record<string, THREE.Object3D> = {};
const NAMES = ["sofa_02", "ArmChair_01", "modern_coffee_table_01", "Television_01", "side_table_01", "potted_plant_02", "potted_plant_04", "pachira_aquatica_01",
  "calathea_orbifolia_01", "dining_table", "dining_chair_02", "throw_pillows_01", "ceramic_vase_02", "standing_picture_frame_01", "modern_wooden_cabinet",
  "drawer_cabinet", "desk_lamp_arm_01", "Ottoman_01", "modern_arm_chair_01"];
export const homeModelsReady = Promise.all(NAMES.map((n) => new GLTFLoader().loadAsync(staticFile(`props/${n}/${n}.gltf`)).then((g) => { LIB[n] = g.scene; }).catch(() => {})));
/* drop a model on the floor at (x, z), turned ry, scaled to a real footprint (w = longest side) or height (h); returns its height */
function put(g: THREE.Object3D, name: string, x: number, z: number, ry: number, fit: {w?: number; h?: number}, y = 0.14): number {
  const src = LIB[name]; if (!src) return 0;
  const c = src.clone(true);
  c.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return; m.castShadow = true; m.receiveShadow = true;
    m.material = Array.isArray(m.material) ? m.material.map((q) => q.clone()) : (m.material as THREE.Material).clone(); });
  const b = new THREE.Box3().setFromObject(c), sz = b.getSize(new THREE.Vector3()), ct = b.getCenter(new THREE.Vector3());
  const s = fit.w ? fit.w / Math.max(sz.x, sz.z) : (fit.h ?? 1) / sz.y;
  c.position.set(-ct.x, -b.min.y, -ct.z);
  const w = new THREE.Group(); w.add(c); w.scale.setScalar(s); w.position.set(x, y, z); w.rotation.y = ry; g.add(w);
  return sz.y * s;
}
const PLANTS = ["potted_plant_02", "pachira_aquatica_01", "calathea_orbifolia_01", "potted_plant_04"];

/* ---------------------------------------------------------------- furniture (simple, soft, believable) */
const fab = (c: string) => M.fabric(c);
function plant(g: THREE.Group, x: number, z: number, s = 1) {
  if (put(g, PLANTS[Math.floor(hash(x * 7, z * 3) * PLANTS.length)], x, z, hash(x, z) * 6.28, {h: 1.15 * s}, z > 5.5 ? 0.1 : 0.14)) return;
  g.add(cyl(0.17 * s, 0.42 * s, M.paint("#3A3632", 0.7), x, 0.35 * s, z, 24, 0.2 * s));
  const leaf = M.leaf("#3F5A41");
  for (let i = 0; i < 9; i++) {
    const a = hash(i, x * 3 + z) * 6.28, r = 0.12 * s * hash(i, 2), h = (0.55 + 0.5 * hash(i, 4)) * s;
    const l = sphere(0.13 * s, leaf, x + Math.cos(a) * r, 0.56 * s + h * 0.6, z + Math.sin(a) * r); l.scale.set(1, 1.6, 0.5); l.rotation.set(hash(i, 5), a, hash(i, 6) * 0.8); g.add(l);
  }
}
function lamp(g: THREE.Group, x: number, z: number, y = 1.95) {
  g.add(cyl(0.004, Y.wall - y, M.dark(), x, (Y.wall + y) / 2 + 0.5, z, 6));
  g.add(cyl(0.16, 0.14, M.paint("#2A2724", 0.5), x, y, z, 32, 0.05));
  g.add(glow(sphere(0.05, lit("#FFD9A0", 1.4), x, y - 0.06, z)));
}
function sofa(g: THREE.Group, x: number, z: number, ry: number, c = "#7E7466") {
  if (put(g, "sofa_02", x, z, ry, {w: 2.3}, 0.14)) return;
  const p = new THREE.Group(); p.position.set(x, 0.14, z); p.rotation.y = ry;
  p.add(box(2.3, 0.42, 0.9, fab(c), 0, 0.21, 0, 0.08), box(2.3, 0.45, 0.22, fab(c), 0, 0.55, -0.34, 0.08));
  for (const s of [-1, 1]) p.add(box(0.2, 0.55, 0.9, fab(c), s * 1.05, 0.3, 0, 0.06));
  for (const s of [-0.55, 0.55]) p.add(box(0.95, 0.12, 0.62, fab("#8C8273"), s, 0.47, 0.08, 0.05));
  g.add(p);
}
function rug(g: THREE.Group, x: number, z: number, w: number, d: number, c = "#6B5E52") { g.add(slab(x - w / 2, 0.141, z - d / 2, x + w / 2, 0.152, z + d / 2, fab(c))); }
function bed(g: THREE.Group, x: number, z: number, ry = 0, w = 1.8) {
  const p = new THREE.Group(); p.position.set(x, 0.14, z); p.rotation.y = ry;
  p.add(box(w + 0.1, 0.32, 2.1, M.oak("#6E5038"), 0, 0.16, 0, 0.03));
  p.add(box(w, 0.22, 2.0, fab("#ECE7DD"), 0, 0.43, 0.02, 0.06));
  p.add(box(w + 0.02, 0.08, 1.2, fab("#C9BBA4"), 0, 0.57, 0.38, 0.04));
  for (const s of [-1, 1]) p.add(box(w * 0.42, 0.14, 0.36, fab("#F4F1EA"), s * w * 0.24, 0.6, -0.78, 0.06));
  p.add(box(w + 0.3, 1.0, 0.1, fab("#5E5348"), 0, 0.6, -1.05, 0.04));
  for (const s of [-1, 1]) { const nh = put(p, "drawer_cabinet", s * (w / 2 + 0.38), -0.82, 0, {w: 0.5}, 0) || (p.add(box(0.46, 0.45, 0.4, M.oak("#5C4430"), s * (w / 2 + 0.38), 0.225, -0.82, 0.02)), 0.45);
    if (!put(p, "desk_lamp_arm_01", s * (w / 2 + 0.38), -0.85, s > 0 ? -0.6 : 0.6, {h: 0.42}, nh)) p.add(glow(sphere(0.07, lit("#FFCF94", 1.2), s * (w / 2 + 0.38), nh + 0.17, -0.82)));
    else p.add(glow(sphere(0.035, lit("#FFCF94", 1.4), s * (w / 2 + 0.38), nh + 0.33, -0.78))); }
  g.add(p);
}
function wardrobe(g: THREE.Group, x0: number, x1: number, z: number) {
  g.add(slab(x0, 0.14, z - 0.3, x1, 2.15, z + 0.3, M.oak("#8A6A4C")));
  for (let x = x0 + 0.6; x < x1 - 0.1; x += 0.6) g.add(slab(x - 0.005, 0.2, z + 0.3, x + 0.005, 2.1, z + 0.305, M.dark()));
}
function shower(g: THREE.Group, x: number, z: number, water: Particles[], steamAt: (x: number, y: number, z: number, n?: number) => void, glassZ: number) {
  g.add(slab(x - 0.55, 0.14, z - 0.55, x + 0.55, 0.17, z + 0.55, new THREE.MeshStandardMaterial({map: rep(stone("#6E6A64"), 1, 1), roughness: 0.5})));
  g.add(slab(x - 0.6, 0.17, glassZ - 0.01, x + 0.6, 2.05, glassZ + 0.01, M.glass()));
  g.add(cyl(0.12, 0.02, M.steel(), x, 2.08, z, 24));
  const s = stream(60, V(x, 2.06, z), 1.9, 0.11, C.gold, 1.5); g.add(s.points); water.push(s);
  steamAt(x, 1.2, z, 22);
}
function basin(g: THREE.Group, x: number, z: number, ry: number, water: Particles[]) {
  const p = new THREE.Group(); p.position.set(x, 0, z); p.rotation.y = ry;
  p.add(box(0.9, 0.5, 0.48, M.oak("#6E5038"), 0, 0.62, 0, 0.02), box(0.95, 0.04, 0.52, M.paint("#E9E5DD", 0.25), 0, 0.89, 0, 0.01));
  p.add(cyl(0.2, 0.12, M.paint("#F1EEE8", 0.2), 0, 0.97, 0.02, 32, 0.16));
  p.add(cyl(0.012, 0.2, M.steel(), 0, 1.05, -0.2, 10), box(0.03, 0.03, 0.14, M.steel(), 0, 1.15, -0.14));
  g.add(p);
  const wv = new THREE.Vector3(0, 1.12, -0.08).applyAxisAngle(V(0, 1, 0), ry).add(V(x, 0, z));
  const s = stream(18, wv, 0.16, 0.012, C.gold, 1.6); g.add(s.points); water.push(s);
}
function wc(g: THREE.Group, x: number, z: number, ry: number) {
  const p = new THREE.Group(); p.position.set(x, 0, z); p.rotation.y = ry;
  p.add(box(0.38, 0.4, 0.56, M.paint("#F1EEE8", 0.2), 0, 0.34, 0.08, 0.12), box(0.4, 0.55, 0.18, M.paint("#F1EEE8", 0.2), 0, 0.6, -0.22, 0.04));
  g.add(p);
}

/* ---------------------------------------------------------------- one room */
function buildRoom(def: typeof ROOMS[number]): Room {
  const {id, x0, x1, z0, z1} = def;
  const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, w = x1 - x0, d = z1 - z0, front = z0 > 0;
  const g = new THREE.Group(); g.position.set(cx, 0, cz);
  const L = (x: number) => x - cx, Lz = (z: number) => z - cz;
  const wet = id === "bath" || id === "ensuite" || id === "utility";
  const floorMat = wet ? new THREE.MeshStandardMaterial({map: rep(stone("#8E8A84"), w / 1.2, d / 1.2), roughness: 0.55})
    : id === "kitchen" ? new THREE.MeshStandardMaterial({map: rep(stone("#A49D92"), w / 1.6, d / 1.6), roughness: 0.5})
    : id === "living" ? new THREE.MeshStandardMaterial({map: rep(stone("#B7AFA2"), w / 2.4, d / 2.4), roughness: 0.35})
    : new THREE.MeshStandardMaterial({map: rep(oak("#9C7A5A"), w / 3, d / 3), roughness: 0.6});
  g.add(slab(-w / 2 + 0.02, 0, -d / 2 + 0.02, w / 2 - 0.02, 0.12, d / 2 - 0.02, M.paint("#3A3A3C", 0.8)));
  const fl = slab(-w / 2 + 0.04, 0.12, -d / 2 + 0.04, w / 2 - 0.04, 0.14, d / 2 - 0.04, floorMat); fl.castShadow = false; g.add(fl);
  const tint = new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,255,255,0.55)"], [1, "rgba(255,255,255,0)"]]), transparent: true, blending: THREE.AdditiveBlending,
    depthWrite: false, color: new THREE.Color(0, 0, 0)});
  const tp = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.05, d * 1.05), tint); tp.rotation.x = -Math.PI / 2; tp.position.y = 0.155; g.add(tp);
  const wallMat = new THREE.MeshStandardMaterial({map: rep(plaster(wet ? "#C9C4BB" : "#C4B8A6"), 2, 1), roughness: 0.92});
  const t = 0.1, hBack = !front ? Y.outer : Y.wall;
  g.add(slab(-w / 2, 0.12, -d / 2, w / 2, hBack, -d / 2 + t, wallMat));
  if (front) {                                                           // the balcony side: full glass
    g.add(slab(-w / 2, 0.12, d / 2 - 0.06, w / 2, 0.24, d / 2, M.anthracite()));
    const gm = M.glass(); gm.opacity = 0.05; const gl = slab(-w / 2 + 0.05, 0.24, d / 2 - 0.05, w / 2 - 0.05, Y.wall, d / 2 - 0.03, gm); gl.castShadow = false; g.add(gl);
    g.add(slab(-w / 2, Y.wall - 0.06, d / 2 - 0.07, w / 2, Y.wall, d / 2, M.anthracite()));
  } else {
    g.add(slab(-w / 2, 0.12, d / 2 - t, w / 2, 0.85, d / 2, wallMat));      // corridor side, cut low so we see in
  }
  if (x0 <= -7.49) g.add(slab(-w / 2, 0.12, -d / 2, -w / 2 + t, Y.outer, d / 2, wallMat));
  else g.add(slab(-w / 2, 0.12, -d / 2 + t, -w / 2 + t / 2, Y.wall, d / 2 - (front ? 0.06 : t), wallMat));
  if (x1 >= 7.49) g.add(slab(w / 2 - t, 0.12, -d / 2, w / 2, Y.outer, d / 2, wallMat));
  else g.add(slab(w / 2 - t / 2, 0.12, -d / 2 + t, w / 2, Y.wall, d / 2 - (front ? 0.06 : t), wallMat));

  const water: Particles[] = [], steam: Particles[] = [];
  const steamAt = (x: number, y: number, z: number, n = 26) => {
    const p = particles(n, (i, tt, o) => {
      const ph = (hash(i) + tt * 0.22 * (0.7 + 0.6 * hash(i, 1))) % 1;
      o[0] = x + (hash(i, 2) - 0.5) * 0.3 + Math.sin(tt * 0.8 + i) * 0.06 * ph; o[1] = y + ph * 0.9; o[2] = z + (hash(i, 3) - 0.5) * 0.3;
      o[3] = 0.3 * Math.sin(ph * Math.PI); o[4] = 0.9 + ph * 1.2; o[5] = 1; o[6] = 0.86; o[7] = 0.72;
    }, C.white); g.add(p.points); steam.push(p);
  };
  const casAt: [number, number][] = [];
  const hotPath: P3[][] = [];
  const edge = front ? z0 : z1;

  switch (id) {
    case "living": {
      sofa(g, L(-5.6), Lz(3.0), Math.PI / 2); rug(g, L(-4.3), Lz(3.0), 2.6, 2.4);
      if (!put(g, "modern_coffee_table_01", L(-4.3), Lz(3.0), Math.PI / 2, {w: 1.2}, 0.152)) g.add(box(1.2, 0.35, 0.7, M.oak("#5C4430"), L(-4.3), 0.32, Lz(3.0), 0.04));
      const th = put(g, "modern_wooden_cabinet", L(-2.95), Lz(3.0), -Math.PI / 2, {w: 2.0});
      if (th) put(g, "Television_01", L(-2.95), Lz(3.0), -Math.PI / 2, {w: 1.25}, 0.14 + th);
      else { g.add(box(0.5, 0.75, 2.4, M.oak("#4E3A29"), L(-2.9), 0.52, Lz(3.0), 0.03)); g.add(slab(L(-2.7), 0.95, Lz(2.2), L(-2.66), 1.75, Lz(3.8), M.black())); }
      if (put(g, "dining_table", L(-1.9), Lz(1.6), 0, {w: 1.9})) {
        for (const [a, b, r] of [[-2.35, 1.05, 0], [-1.45, 1.05, 0], [-2.35, 2.15, Math.PI], [-1.45, 2.15, Math.PI]]) put(g, "dining_chair_02", L(a), Lz(b), r, {h: 0.9});
      } else {
        g.add(box(2.0, 0.06, 0.95, M.oak("#7A5A3E"), L(-1.9), 0.9, Lz(1.6), 0.02));
        for (const [a, b] of [[-2.6, 1.1], [-1.2, 1.1], [-2.6, 2.1], [-1.2, 2.1]]) g.add(box(0.45, 0.45, 0.45, fab("#4A4440"), L(a), 0.36, Lz(b), 0.05));
      }
      put(g, "ArmChair_01", L(-4.3), Lz(4.55), Math.PI, {w: 0.85});
      const sh = put(g, "side_table_01", L(-5.75), Lz(4.45), 0, {w: 0.45}); if (sh) put(g, "ceramic_vase_02", L(-5.75), Lz(4.45), 0, {h: 0.28}, 0.14 + sh);
      plant(g, L(-7.0), Lz(4.7), 1.2); plant(g, L(-3.4), Lz(4.8), 0.8);
      lamp(g, L(-1.9), Lz(1.6), 1.85);
      casAt.push([-5.2, 2.6], [-2.4, 3.6]);
      hotPath.push([[-1.2, Y.hot, edge], [-1.2, Y.hot, 0.86], [-1.2, 0.2, 0.86]]);   // drops to the warm-floor manifold
      break;
    }
    case "kitchen": {
      g.add(slab(L(-0.5), 0.14, Lz(4.55), L(2.5), 0.98, Lz(5.15), M.paint("#3E4A44", 0.5)));              // counter on the balcony side
      g.add(slab(L(-0.52), 0.98, Lz(4.5), L(2.52), 1.02, Lz(5.17), M.paint("#E7E3DC", 0.25)));
      g.add(slab(L(-0.5), 0.14, Lz(0.85), L(0.1), 2.1, Lz(1.45), M.paint("#3E4A44", 0.5)));               // tall unit
      g.add(box(2.0, 0.9, 0.9, M.paint("#3E4A44", 0.5), L(1.2), 0.59, Lz(2.8), 0.02));                  // island
      g.add(box(2.1, 0.04, 1.0, M.paint("#E7E3DC", 0.25), L(1.2), 1.06, Lz(2.8), 0.01));
      g.add(slab(L(0.5), 1.0, Lz(4.65), L(1.2), 1.03, Lz(5.05), M.steel()));                             // sink
      g.add(cyl(0.012, 0.32, M.steel(), L(0.85), 1.18, Lz(5.08), 10), box(0.03, 0.03, 0.2, M.steel(), L(0.85), 1.33, Lz(4.98)));
      const s = stream(20, V(L(0.85), 1.3, Lz(4.9)), 0.26, 0.012, C.gold, 1.6); g.add(s.points); water.push(s); steamAt(L(0.85), 1.05, Lz(4.85), 14);
      g.add(slab(L(1.6), 1.03, Lz(4.6), L(2.3), 1.05, Lz(5.1), M.black()));                              // hob
      lamp(g, L(0.7), Lz(2.8), 1.75); lamp(g, L(1.7), Lz(2.8), 1.75);
      casAt.push([1.0, 1.7]);
      hotPath.push([[0.9, Y.hot, edge], [0.9, Y.hot, 5.0], [0.9, 1.25, 5.0]]);
      break;
    }
    case "master": {
      bed(g, L(5.1), Lz(2.8), Math.PI);
      wardrobe(g, L(2.8), L(4.4), Lz(1.05));
      rug(g, L(5.1), Lz(3.4), 2.6, 2.0, "#5B6066");
      if (!put(g, "Ottoman_01", L(7.0), Lz(4.6), 0.3, {w: 0.75})) g.add(box(0.7, 0.42, 0.7, fab("#5E5348"), L(7.0), 0.35, Lz(4.6), 0.08));
      put(g, "modern_arm_chair_01", L(6.95), Lz(3.55), -Math.PI / 2, {w: 0.8});
      plant(g, L(2.95), Lz(4.85), 0.9);
      casAt.push([5.1, 2.0]);
      break;
    }
    case "bed2": case "bed3": {
      const bx = id === "bed2" ? -5.7 : 0.4;
      bed(g, L(bx), Lz(-3.6), 0, 1.5);
      wardrobe(g, L(bx + (id === "bed2" ? 0.8 : -1.6)), L(bx + (id === "bed2" ? 1.6 : -0.8)), Lz(-1.2));
      g.add(box(1.0, 0.75, 0.5, M.oak("#7A5A3E"), L(bx + (id === "bed2" ? -1.1 : 1.3)), 0.52, Lz(-1.25), 0.02));   // desk
      casAt.push([bx, -2.6]);
      break;
    }
    case "bath": case "ensuite": {
      const sx = id === "bath" ? -2.75 : 3.55;
      shower(g, L(sx), Lz(-4.55), water, steamAt, Lz(-3.95));
      basin(g, L(sx - 0.55), Lz(-1.5), Math.PI, water);
      wc(g, L(sx + 0.55), Lz(-1.5), Math.PI);
      g.add(slab(L(sx - 1.0), 1.1, Lz(-1.05), L(sx - 0.1), 1.9, Lz(-1.02), new THREE.MeshPhysicalMaterial({color: "#9EB0C2", metalness: 1, roughness: 0.08})));
      // hot water: off the hot spine, into the room, down the wall to the shower and the basin
      hotPath.push([[sx + 0.95, Y.hot, edge], [sx + 0.95, Y.hot, -4.95], [sx + 0.95, 2.2, -4.95], [sx, 2.2, -4.95], [sx, 2.2, -4.55]]);
      hotPath.push([[sx + 0.95, 1.05, -4.95], [sx + 0.95, 1.05, -1.0], [sx - 0.55, 1.05, -1.0]]);
      break;
    }
    case "utility": {
      g.add(box(0.6, 0.85, 0.6, M.paint("#E7E4DE", 0.3), L(5.3), 0.57, Lz(-1.4), 0.04));                // washing machine
      const door = cyl(0.2, 0.02, M.paint("#2D3036", 0.2), L(5.3), 0.62, Lz(-1.09), 32); door.rotation.x = Math.PI / 2; g.add(door);
      g.add(slab(L(5.9), 0.14, Lz(-1.7), L(7.4), 0.95, Lz(-1.1), M.paint("#5C6168", 0.5)));                 // laundry counter
      g.add(slab(L(6.3), 0.12, Lz(-5.26), L(7.2), 2.1, Lz(-5.14), M.anthracite()));                        // the back door to the utility area
      g.add(glow(slab(L(6.3), 2.12, Lz(-5.27), L(7.2), 2.14, Lz(-5.2), lit("#FFD9A6", 0.8))));
      break;
    }
  }

  const cas: Cassette[] = [];
  const flows: Room["flows"] = [];
  const PIPE = {sup: new THREE.MeshStandardMaterial({color: "#2C5BC4", roughness: 0.7}), ret: new THREE.MeshStandardMaterial({color: "#2C5BC4", roughness: 0.7}),
    hot: new THREE.MeshStandardMaterial({color: "#C2352B", roughness: 0.7})};
  const addPath = (k: "sup" | "ret" | "hot", pts: P3[]) => {
    const loc = pts.map(([x, y, z]) => [L(x), y, Lz(z)] as P3);
    const v = plumb(loc, 0.1);
    g.add(tube(v, 0.028, PIPE[k], 80));
    const col = k === "hot" ? C.red : k === "sup" ? C.blue : C.ice;
    const f = flowPipe(v, 0.03, col); g.add(f.group); flows.push({k, f});
  };
  for (const [x, z] of casAt) {
    const c = buildCassette(); c.group.position.set(L(x), Y.cas, Lz(z)); g.add(c.group); cas.push(c);
    addPath("sup", [[x - 0.08, Y.sup, edge], [x - 0.08, Y.sup, z], [x - 0.08, Y.cas + 0.04, z]]);
    addPath("ret", [[x + 0.08, Y.ret, edge], [x + 0.08, Y.ret, z], [x + 0.08, Y.cas + 0.04, z]]);
  }
  for (const p of hotPath) addPath("hot", p);
  // the warm floor: a hot-water loop under the living room (winter), fed from its manifold by the dining wall
  let warm: Flow | undefined, warmGlow: THREE.Mesh | undefined;
  if (id === "living") {
    const xs = [0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => -1.5 - i * 0.62), ze = (i: number) => (i % 2 ? 1.15 : 4.8);
    const pts: P3[] = [[-1.2, 0.2, 0.86], [-1.2, 0.155, 0.86], [xs[0], 0.155, 0.86]];
    xs.forEach((x, i) => { pts.push([x, 0.155, ze(i)]); if (i < 8) pts.push([xs[i + 1], 0.155, ze(i)]); });
    const loc = pts.map(([x, y, z]) => [L(x), y, Lz(z)] as P3);
    warm = flowPipe(plumb(loc, 0.2), 0.025, C.amber, {density: 2.2}); g.add(warm.group);
    warmGlow = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.85, d * 0.85), new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,150,70,0.5)"], [1, "rgba(0,0,0,0)"]]),
      transparent: true, blending: THREE.AdditiveBlending, depthWrite: false})); warmGlow.rotation.x = -Math.PI / 2; warmGlow.position.set(0, 0.16, 0); g.add(warmGlow);
  }
  const cool = particles(Math.max(1, 34 * casAt.length), (i, tt, o) => {
    if (!casAt.length) { o[3] = 0; return; }
    const [x, z] = casAt[i % casAt.length];
    const ph = (hash(i) + tt * 0.11 * (0.7 + 0.6 * hash(i, 1))) % 1, a = Math.floor(hash(i, 2) * 4) * Math.PI / 2 + (hash(i, 3) - 0.5) * 0.9;
    const r = 0.35 + ph * 1.1;
    o[0] = L(x) + Math.cos(a) * r; o[1] = Y.cas - 0.08 - ph * ph * 2.2; o[2] = Lz(z) + Math.sin(a) * r;
    o[3] = 0.28 * Math.sin(ph * Math.PI); o[4] = 0.9 + ph * 1.6;
  }, C.ice);
  g.add(cool.points);
  const light = new THREE.PointLight("#FFC890", 0, Math.max(w, d) * 0.62 + 0.4, 2); light.position.set(0, 2.1, 0); g.add(light);
  g.add(contactShadow(w * 1.08, d * 1.08, 0.45));
  return {id, name: def.name, group: g, cx, cz, w, d, front, fade: prepFade(g), cas, light, cool, warm, warmGlow, water, steam, flows, tint};
}

/* ---------------------------------------------------------------- the home */
export type Home = {
  group: THREE.Group; base: THREE.Group; fadeBase: (o: number) => void; rooms: Room[];
  spine: {k: "sup" | "ret" | "hot"; f: Flow}[]; yard: {k: "sup" | "ret" | "hot" | "loop"; f: Flow}[];
};
export function buildHome(): Home {
  const group = new THREE.Group(), base = new THREE.Group(); group.add(base);
  base.add(slab(-7.75, -0.35, -10.2, 7.95, 0.0, 6.9, M.paint("#2C2925", 0.85), 0.04));                // the floor slab of the building
  base.add(slab(-7.5, 0.0, -0.7, 7.5, 0.14, 0.7, new THREE.MeshStandardMaterial({map: rep(stone("#A39B8F"), 6, 0.5), roughness: 0.6})));   // corridor
  // the balcony along the front, with a glass rail
  base.add(slab(-7.5, 0.0, 5.3, 7.5, 0.1, 6.8, new THREE.MeshStandardMaterial({map: rep(stone("#7E776C"), 6, 1), roughness: 0.75})));
  const rail = M.glass(); rail.opacity = 0.08; base.add(slab(-7.5, 0.1, 6.74, 7.5, 1.1, 6.78, rail), slab(-7.5, 1.08, 6.72, 7.5, 1.12, 6.8, M.steel()));
  plant(base, -6.6, 6.2, 1.1); plant(base, 1.2, 6.25, 0.9); plant(base, 6.6, 6.2, 1.0);
  // the utility area behind the utility room: tiled, an open parapet, a drying rack, empty floor around the machine
  base.add(slab(0.6, 0.0, -10.0, 7.75, 0.05, -5.3, new THREE.MeshStandardMaterial({map: rep(stone("#5E5952"), 4, 2), roughness: 0.85})));
  const bw = M.render("#6A645B");
  base.add(slab(0.6, 0, -10.2, 7.95, 1.05, -10.0, bw), slab(7.75, 0, -10.2, 7.95, 1.05, -5.3, bw), slab(0.4, 0, -10.2, 0.6, 1.05, -5.3, bw));
  base.add(slab(0.4, 1.05, -10.24, 7.95, 1.1, -9.96, M.steel()));
  for (const x of [1.3, 2.3]) base.add(cyl(0.015, 1.6, M.steel(), x, 0.8, -9.3, 8));
  for (const y of [1.2, 1.4, 1.58]) { const r = cyl(0.008, 1.0, M.steel(), 1.8, y, -9.3, 6); r.rotation.z = Math.PI / 2; base.add(r); }
  const yardLamp = new THREE.PointLight("#FFD6A8", 0, 8, 1.8); yardLamp.position.set(5.0, 2.4, -5.6); base.add(yardLamp); (base as any).lamp = yardLamp;
  glow(base.add(sphere(0.06, lit("#FFD9A6", 1.6), 5.0, 2.45, -5.38)));
  const rooms = ROOMS.map(buildRoom);
  for (const r of rooms) group.add(r.group);
  const spine: Home["spine"] = [], yard: Home["yard"] = [];
  const BLUE = new THREE.MeshStandardMaterial({color: "#2C5BC4", roughness: 0.75}), RED = new THREE.MeshStandardMaterial({color: "#C2352B", roughness: 0.75});
  const add = (list: any[], k: string, pts: P3[], r: number, parent: THREE.Group) => {
    const v = plumb(pts, 0.14);
    parent.add(tube(v, r, k === "hot" || k === "loop" ? RED : BLUE, 160));
    const col = k === "hot" || k === "loop" ? C.red : k === "sup" ? C.blue : C.ice;
    const f = flowPipe(v, r + 0.004, col); parent.add(f.group); list.push({k: k === "hret" ? "hot" : k, f});
  };
  const u = UNIT_AT, px = u.x + (AV.W / 2 + 0.09) * YS, pz = u.z - 0.07 * YS;
  // chilled supply and return (two blue): ports -> along x -> along z to the back wall -> up -> over the wall -> corridor spine
  const runs: [("sup" | "ret"), number, number][] = [["sup", 0.86 * YS, RISER.sup], ["ret", 0.72 * YS, RISER.ret]];
  for (const [k, y, xr] of runs) add(yard, k, [[px, y, pz], [xr, y, pz], [xr, y, -5.42], [xr, Y[k], -5.42], [xr, Y[k], Z[k]]], 0.06, base);
  // AVITOR <-> tank (two red): the heating loop
  const tz = TANK_AT.z - 0.3 * YS - 0.01;
  add(yard, "loop", [[px, 0.42 * YS, pz], [TANK_AT.x - 0.14, 0.42 * YS, pz], [TANK_AT.x - 0.14, 0.42 * YS, tz]], 0.055, base);
  add(yard, "loop", [[px, 0.28 * YS, pz], [TANK_AT.x + 0.14, 0.28 * YS, pz], [TANK_AT.x + 0.14, 0.28 * YS, tz]], 0.055, base);
  // hot supply to the home and its return (two red): tank -> risers -> corridor spines
  const top = 1.17 * YS;
  add(yard, "hot", [[TANK_AT.x, top - 0.02, TANK_AT.z], [TANK_AT.x, top + 0.3, TANK_AT.z], [RISER.hot, top + 0.3, TANK_AT.z], [RISER.hot, top + 0.3, -5.42], [RISER.hot, Y.hot, -5.42], [RISER.hot, Y.hot, Z.hot]], 0.055, base);
  add(yard, "hot", [[TANK_AT.x + 0.32 * YS, 0.6, TANK_AT.z], [RISER.hret, 0.6, TANK_AT.z], [RISER.hret, 0.6, -5.42], [RISER.hret, Y.hret, -5.42], [RISER.hret, Y.hret, Z.hret]], 0.05, base);
  add(spine, "ret", [[RISER.ret, Y.ret, Z.ret], [-5.6, Y.ret, Z.ret]], 0.034, base);
  add(spine, "sup", [[RISER.sup, Y.sup, Z.sup], [-5.6, Y.sup, Z.sup]], 0.034, base);
  add(spine, "hot", [[RISER.hot, Y.hot, Z.hot], [-2.0, Y.hot, Z.hot]], 0.034, base);
  add(spine, "hot", [[RISER.hret, Y.hret, Z.hret], [-2.0, Y.hret, Z.hret]], 0.03, base);              // the hot-water return, back to the tank
  const branch = (k: "sup" | "ret" | "hot", x: number, edge: number) => add(spine, k, [[x, Y[k], Z[k]], [x, Y[k], edge]], 0.03, base);
  for (const def of ROOMS) {
    const edge = def.z0 > 0 ? def.z0 : def.z1;
    const r = rooms.find((q) => q.id === def.id)!;
    for (const c of r.cas) { const x = c.group.position.x + r.cx; branch("sup", x - 0.08, edge); branch("ret", x + 0.08, edge); }
  }
  branch("hot", -1.2, 0.7); branch("hot", 0.9, 0.7); branch("hot", -2.75 + 0.95, -0.7); branch("hot", 3.55 + 0.95, -0.7);
  return {group, base, fadeBase: prepFade(base), rooms, spine, yard};
}

/* ---------------------------------------------------------------- the office floor (commercial), same rules */
export type Office = {group: THREE.Group; fade: (o: number) => void; cool: Particles; water: Particles[]; flows: Flow[]; lights: THREE.PointLight[]};
export function buildOffice(): Office {
  const g = new THREE.Group();
  g.add(slab(-9.25, -0.35, -5.5, 9.25, 0.0, 5.5, M.paint("#2C2925", 0.85), 0.04));
  g.add(slab(-9, 0.0, -5.25, 9, 0.14, 5.25, new THREE.MeshStandardMaterial({map: rep(stone("#8A857D"), 8, 4), roughness: 0.6})));
  const wallMat = new THREE.MeshStandardMaterial({map: rep(plaster("#BDB4A6"), 4, 1), roughness: 0.92});
  g.add(slab(-9, 0.14, -5.25, 9, Y.outer, -5.15, wallMat), slab(-9, 0.14, -5.25, -8.9, Y.outer, 5.25, wallMat), slab(8.9, 0.14, -5.25, 9, Y.outer, 5.25, wallMat));
  const gm = M.glass(); gm.opacity = 0.06; g.add(slab(-9, 0.24, 5.2, 9, Y.wall, 5.24, gm), slab(-9, 0.12, 5.18, 9, 0.24, 5.25, M.anthracite()));
  // meeting room (glass walls) and pantry + washrooms along the back
  g.add(slab(3.4, 0.14, 0.6, 3.46, Y.wall, 5.1, gm), slab(3.4, 0.14, 0.6, 9, Y.wall, 0.66, gm));
  g.add(slab(-9, 0.14, -1.6, 2.0, 0.85, -1.5, wallMat), slab(-3.0, 0.14, -5.15, -2.9, Y.wall, -1.5, wallMat));
  g.add(box(3.6, 0.06, 1.4, M.oak("#6E5038"), 6.2, 0.86, 2.9, 0.02));
  for (let i = 0; i < 4; i++) for (const s of [-1, 1]) g.add(box(0.5, 0.5, 0.5, fab("#3A3D44"), 4.9 + i * 0.85, 0.4, 2.9 + s * 1.05, 0.06));
  g.add(slab(8.85, 1.0, 1.6, 8.88, 1.9, 4.2, M.black()));
  // open desks: four clusters of four, with screens
  for (const [cx, cz] of [[-7.0, 2.8], [-4.2, 2.8], [-1.4, 2.8], [1.4, 2.8], [-7.0, 0.3], [-4.2, 0.3], [-1.4, 0.3]]) {
    g.add(box(2.2, 0.05, 1.5, M.paint("#D8D2C6", 0.4), cx, 0.85, cz, 0.01));
    for (const [dx, dz] of [[-0.55, -0.4], [0.55, -0.4], [-0.55, 0.4], [0.55, 0.4]]) {
      g.add(box(0.5, 0.32, 0.03, M.black(), cx + dx, 1.08, cz + dz * 0.55, 0.005));
      g.add(glow(slab(cx + dx - 0.22, 0.94, cz + dz * 0.55 + (dz < 0 ? 0.017 : -0.02), cx + dx + 0.22, 1.21, cz + dz * 0.55 + (dz < 0 ? 0.02 : -0.017), lit("#8FB8E8", 0.35))));
      g.add(box(0.5, 0.45, 0.5, fab("#3B3F46"), cx + dx, 0.4, cz + dz * 2.2, 0.08));
    }
  }
  // pantry: counter, sink, a hot-water tap
  const water: Particles[] = [];
  g.add(slab(-8.8, 0.14, -5.1, -3.2, 0.95, -4.5, M.paint("#3E4A44", 0.5)), slab(-8.82, 0.95, -5.12, -3.18, 0.99, -4.48, M.paint("#E7E3DC", 0.25)));
  g.add(slab(-6.4, 0.97, -5.0, -5.8, 1.0, -4.6, M.steel()));
  const s1 = stream(20, V(-6.1, 1.25, -4.85), 0.24, 0.012, C.gold, 1.6); g.add(s1.points); water.push(s1);
  for (const x of [-7.6, -5.0]) g.add(box(0.8, 0.75, 0.8, M.oak("#7A5A3E"), x, 0.52, -3.0, 0.02));
  // washrooms: basins along the back wall
  for (const x of [-2.0, -0.9, 0.2, 1.3]) {
    g.add(box(0.8, 0.12, 0.48, M.paint("#E9E5DD", 0.25), x, 0.88, -4.85, 0.02));
    const s = stream(14, V(x, 1.08, -4.82), 0.14, 0.01, C.gold, 1.6); g.add(s.points); water.push(s);
  }
  g.add(slab(-2.5, 1.1, -5.14, 1.8, 1.9, -5.11, new THREE.MeshPhysicalMaterial({color: "#9EB0C2", metalness: 1, roughness: 0.08})));
  for (let i = 0; i < 4; i++) g.add(slab(2.2 + i * 1.1, 0.14, -5.1, 2.25 + i * 1.1, 2.1, -3.3, wallMat));
  plant(g, -8.4, 4.7, 1.3); plant(g, 2.9, 4.7, 1.0); plant(g, 8.4, -1.0, 1.1);
  // cassettes and the services: chilled pair to every ceiling unit, hot to the pantry and the washrooms
  const casAt: [number, number][] = [[-7.0, 1.6], [-4.2, 1.6], [-1.4, 1.6], [1.4, 1.6], [6.2, 2.9], [-6.0, -3.4], [-0.5, -3.4]];
  const flows: Flow[] = [];
  const BLUE = new THREE.MeshStandardMaterial({color: "#2C5BC4", roughness: 0.75}), RED = new THREE.MeshStandardMaterial({color: "#C2352B", roughness: 0.75});
  const run = (pts: P3[], hot: boolean, r = 0.03) => { const v = plumb(pts, 0.12); g.add(tube(v, r, hot ? RED : BLUE, 120)); const f = flowPipe(v, r + 0.004, hot ? C.red : C.blue); g.add(f.group); flows.push(f); };
  run([[8.6, Y.sup, -4.9], [8.6, Y.sup, -2.2], [-7.6, Y.sup, -2.2]], false, 0.04);
  run([[8.45, Y.ret, -4.9], [8.45, Y.ret, -2.0], [-7.6, Y.ret, -2.0]], false, 0.04);
  run([[8.3, Y.hot, -4.9], [8.3, Y.hot, -4.4], [-6.1, Y.hot, -4.4]], true, 0.035);
  for (const [x, z] of casAt) {
    const c = buildCassette(); c.group.position.set(x, Y.cas, z); g.add(c.group);
    run([[x - 0.08, Y.sup, -2.2], [x - 0.08, Y.sup, z], [x - 0.08, Y.cas + 0.04, z]], false);
    run([[x + 0.08, Y.ret, -2.0], [x + 0.08, Y.ret, z], [x + 0.08, Y.cas + 0.04, z]], false);
  }
  run([[-6.1, Y.hot, -4.4], [-6.1, Y.hot, -4.95], [-6.1, 1.25, -4.95]], true);
  run([[0.6, Y.hot, -4.4], [0.6, 1.2, -4.4], [0.6, 1.2, -5.0], [-2.0, 1.2, -5.0]], true);
  const cool = particles(30 * casAt.length, (i, tt, o) => {
    const [x, z] = casAt[i % casAt.length];
    const ph = (hash(i) + tt * 0.11 * (0.7 + 0.6 * hash(i, 1))) % 1, a = Math.floor(hash(i, 2) * 4) * Math.PI / 2 + (hash(i, 3) - 0.5) * 0.9;
    const r = 0.35 + ph * 1.1;
    o[0] = x + Math.cos(a) * r; o[1] = Y.cas - 0.08 - ph * ph * 2.2; o[2] = z + Math.sin(a) * r;
    o[3] = 0.28 * Math.sin(ph * Math.PI); o[4] = 0.9 + ph * 1.6;
  }, C.ice);
  g.add(cool.points);
  const lights = [[-5, 2], [0, 2], [6, 2.8], [-5, -3.5], [0, -3.5]].map(([x, z]) => { const l = new THREE.PointLight("#FFD6A8", 0, 9, 2); l.position.set(x, 2.2, z); g.add(l); return l; });
  g.add(contactShadow(19, 11.5, 0.5));
  return {group: g, fade: prepFade(g), cool, water, flows, lights};
}
