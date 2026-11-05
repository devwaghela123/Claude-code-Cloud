/* Film 02 v3: the venue. A ~2,000 sq ft day spa (18 m x 10.5 m), shown as an architectural cutaway model:
   rooms below, the services layer (cassettes, pipes) above. Every room is its own group so it can be lifted out,
   turned around and put back. Behind it, an open service yard with AVITOR and its tank.

   Pipework (all orthogonal, every run starts and ends on a real port, nothing crosses at the same height):
     risers on the outside of the back wall at x = 8.25 / 8.10 / 7.95 (chilled return / chilled supply / hot),
     over the wall into the corridor spines: return y 3.30 z +0.25, supply y 3.18 z 0, hot y 3.06 z -0.25;
     branches off the spines into each room at their own height, so a branch only ever passes over or under a spine. */
import * as THREE from "three";
import {C, M, box, slab, cyl, sphere, tube, plumb, contactShadow, prepFade, glow, radial, V} from "../world/kit";
import {flowPipe, particles, stream, hash, Flow, Particles} from "../world/fx";
import {oak, stone, plaster} from "../world/tex";
import {buildCassette, Cassette, AV} from "./gear";

export const Y = {ret: 3.3, sup: 3.18, hot: 3.06, cas: 2.95, wall: 2.25, outer: 2.9};
export const Z = {ret: 0.25, sup: 0.0, hot: -0.25};
export const YS = 1.7;                          // the yard unit and tank are drawn big enough to read (Dev, 5 Nov)
export const UNIT_AT = V(4.5, 0, -7.7);        // AVITOR, front (fan) facing the open yard (-z)
export const TANK_AT = V(6.85, 0, -6.35);
const RISER = {ret: 8.25, sup: 8.1, hot: 7.95};

type P3 = [number, number, number];
const rep = (t: THREE.Texture, rx: number, ry: number) => { const c = t.clone(); c.repeat.set(rx, ry); c.needsUpdate = true; return c; };
const lit = (c: string, k = 1) => new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(k), toneMapped: false});

export type Kind = "recep" | "salon" | "gym" | "treatA" | "treatB" | "relax" | "shower";
export type Room = {
  id: Kind; name: string; group: THREE.Group; cx: number; cz: number; w: number; d: number; front: boolean;
  fade: (o: number) => void; cas: Cassette[]; light: THREE.PointLight; cool: Particles; warm?: Flow; warmGlow?: THREE.Mesh;
  water: Particles[]; steam: Particles[]; flows: {k: "sup" | "ret" | "hot"; f: Flow}[]; tint: THREE.MeshBasicMaterial;
};
export const ROOMS: {id: Kind; name: string; x0: number; x1: number; z0: number; z1: number}[] = [
  {id: "recep", name: "Reception", x0: -9, x1: -4.2, z0: 0.7, z1: 5.25},
  {id: "salon", name: "Salon", x0: -4.2, x1: 2.6, z0: 0.7, z1: 5.25},
  {id: "gym", name: "Gym", x0: 2.6, x1: 9, z0: 0.7, z1: 5.25},
  {id: "treatA", name: "Treatment room", x0: -9, x1: -5.6, z0: -5.25, z1: -0.7},
  {id: "treatB", name: "Treatment room", x0: -5.6, x1: -2.2, z0: -5.25, z1: -0.7},
  {id: "relax", name: "Relax lounge", x0: -2.2, x1: 2.6, z0: -5.25, z1: -0.7},
  {id: "shower", name: "Showers", x0: 2.6, x1: 9, z0: -5.25, z1: -0.7},
];

/* ---------------------------------------------------------------- furniture (simple, soft, believable) */
const fab = (c: string) => M.fabric(c);
function plant(g: THREE.Group, x: number, z: number, s = 1) {
  g.add(cyl(0.17 * s, 0.42 * s, M.paint("#3A3632", 0.7), x, 0.21 * s, z, 24, 0.2 * s));
  const leaf = M.leaf("#3F5A41");
  for (let i = 0; i < 9; i++) {
    const a = hash(i, x * 3 + z) * 6.28, r = 0.12 * s * hash(i, 2), h = (0.55 + 0.5 * hash(i, 4)) * s;
    const l = sphere(0.13 * s, leaf, x + Math.cos(a) * r, 0.42 * s + h * 0.6, z + Math.sin(a) * r); l.scale.set(1, 1.6, 0.5); l.rotation.set(hash(i, 5), a, hash(i, 6) * 0.8); g.add(l);
  }
}
function pendant(g: THREE.Group, x: number, z: number, y = 1.95) {
  g.add(cyl(0.004, Y.wall - y, M.dark(), x, (Y.wall + y) / 2 + 0.5, z, 6));
  const sh = cyl(0.16, 0.14, M.paint("#2A2724", 0.5), x, y, z, 32, 0.05); g.add(sh);
  const bulb = sphere(0.05, lit("#FFD9A0", 1.4), x, y - 0.06, z); g.add(glow(bulb));
}
function lounger(g: THREE.Group, x: number, z: number, ry: number, c = "#BFB3A2") {
  const p = new THREE.Group(); p.position.set(x, 0, z); p.rotation.y = ry;
  p.add(box(0.7, 0.28, 1.8, M.oak("#8A6A4C"), 0, 0.14, 0, 0.03));
  p.add(box(0.66, 0.1, 1.3, fab(c), 0, 0.33, 0.22, 0.05));
  const back = box(0.66, 0.1, 0.6, fab(c), 0, 0.5, -0.6, 0.05); back.rotation.x = -0.75; p.add(back);
  g.add(p);
}
function bed(g: THREE.Group, x: number, z: number, ry = 0) {
  const p = new THREE.Group(); p.position.set(x, 0, z); p.rotation.y = ry;
  for (const [a, b] of [[-0.3, -0.85], [0.3, -0.85], [-0.3, 0.85], [0.3, 0.85]]) p.add(cyl(0.035, 0.66, M.oak("#7A5A3E"), a, 0.33, b, 12));
  p.add(box(0.78, 0.12, 1.95, fab("#E8E2D6"), 0, 0.72, 0, 0.05));
  p.add(box(0.8, 0.05, 0.6, fab("#B9A58A"), 0, 0.8, 0.5, 0.02));
  p.add(box(0.36, 0.06, 0.24, fab("#F2EEE6"), 0, 0.81, -0.78, 0.03));
  g.add(p);
}
function candle(g: THREE.Group, x: number, y: number, z: number) {
  g.add(cyl(0.035, 0.08, M.paint("#EFE7DA", 0.6), x, y + 0.04, z, 16));
  g.add(glow(sphere(0.018, lit("#FFB869", 2.2), x, y + 0.1, z)));
}
function basinUnit(g: THREE.Group, x: number, z: number) {
  const p = new THREE.Group(); p.position.set(x, 0, z);
  p.add(box(0.62, 0.78, 0.5, M.anthracite(), 0, 0.39, 0, 0.03));
  const bowl = cyl(0.27, 0.16, M.paint("#1E2024", 0.25), 0, 0.86, 0.02, 32, 0.3); p.add(bowl);
  p.add(cyl(0.012, 0.22, M.steel(), 0, 1.0, -0.2, 10));
  const sp = box(0.03, 0.03, 0.16, M.steel(), 0, 1.1, -0.13); p.add(sp);
  // shampoo chair in front, reclined towards the bowl
  p.add(box(0.6, 0.42, 0.62, fab("#3B3D44"), 0, 0.21, 0.7, 0.05));
  p.add(box(0.6, 0.14, 0.7, fab("#56585F"), 0, 0.49, 0.72, 0.06));
  const back = box(0.6, 0.12, 0.62, fab("#56585F"), 0, 0.7, 0.3, 0.06); back.rotation.x = 0.55; p.add(back);
  g.add(p);
}
function stylingChair(g: THREE.Group, x: number, z: number) {
  const p = new THREE.Group(); p.position.set(x, 0, z);
  p.add(cyl(0.24, 0.04, M.steel(), 0, 0.02, 0, 32), cyl(0.05, 0.36, M.steel(), 0, 0.2, 0, 16));
  p.add(box(0.58, 0.14, 0.56, fab("#2D2F35"), 0, 0.46, 0, 0.07));
  p.add(box(0.56, 0.6, 0.12, fab("#2D2F35"), 0, 0.8, 0.26, 0.06));
  p.add(box(0.08, 0.18, 0.46, fab("#2D2F35"), -0.3, 0.6, 0.02, 0.04), box(0.08, 0.18, 0.46, fab("#2D2F35"), 0.3, 0.6, 0.02, 0.04));
  g.add(p);
}
function treadmill(g: THREE.Group, x: number, z: number) {
  const p = new THREE.Group(); p.position.set(x, 0, z);
  p.add(box(0.75, 0.18, 1.8, M.dark(), 0, 0.12, 0, 0.04));
  p.add(box(0.55, 0.02, 1.5, M.paint("#111215", 0.9), 0, 0.22, 0.05));
  for (const s of [-1, 1]) { const u = box(0.05, 1.2, 0.05, M.anthracite(), s * 0.33, 0.75, -0.72); u.rotation.x = -0.15; p.add(u); }
  p.add(box(0.75, 0.32, 0.1, M.anthracite(), 0, 1.32, -0.82, 0.03));
  p.add(glow(new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.16), lit("#7FB8FF", 0.7)))); p.children[p.children.length - 1].position.set(0, 1.34, -0.765);
  g.add(p);
}

/* ---------------------------------------------------------------- one room */
function buildRoom(def: typeof ROOMS[number]): Room {
  const {id, x0, x1, z0, z1} = def;
  const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, w = x1 - x0, d = z1 - z0, front = z0 > 0;
  const g = new THREE.Group(); g.position.set(cx, 0, cz);
  const L = (x: number) => x - cx, Lz = (z: number) => z - cz;          // world -> local
  const floorMat = id === "shower" ? new THREE.MeshStandardMaterial({map: rep(stone("#8E8A84"), w / 2.4, d / 2.4), roughness: 0.55})
    : id === "gym" ? M.paint("#24262B", 0.85)
    : new THREE.MeshStandardMaterial({map: rep(oak(id === "salon" || id === "recep" ? "#8E6C50" : "#9C7A5A"), w / 3, d / 3), roughness: 0.6});
  g.add(slab(-w / 2 + 0.02, 0, -d / 2 + 0.02, w / 2 - 0.02, 0.12, d / 2 - 0.02, M.paint("#3A3A3C", 0.8)));
  const fl = slab(-w / 2 + 0.04, 0.12, -d / 2 + 0.04, w / 2 - 0.04, 0.14, d / 2 - 0.04, floorMat); fl.castShadow = false; g.add(fl);
  // a soft tint pool on the floor: blue when cooled, warm when the floor is heated
  const tint = new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,255,255,0.55)"], [1, "rgba(255,255,255,0)"]]), transparent: true, blending: THREE.AdditiveBlending,
    depthWrite: false, color: new THREE.Color(0, 0, 0)});
  const tp = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.05, d * 1.05), tint); tp.rotation.x = -Math.PI / 2; tp.position.y = 0.145; g.add(tp);
  // walls: the outer back wall full height, everything else cut at Y.wall; the street front is glass
  const wallMat = new THREE.MeshStandardMaterial({map: rep(plaster("#B8AE9F"), 2, 1), roughness: 0.92});
  const t = 0.1, hBack = !front ? Y.outer : Y.wall;
  const zFar = front ? -d / 2 : -d / 2;                                  // the wall away from the camera
  g.add(slab(-w / 2, 0.12, zFar, w / 2, hBack, zFar + t, wallMat));
  if (front) {
    g.add(slab(-w / 2, 0.12, d / 2 - 0.06, w / 2, 0.24, d / 2, M.anthracite()));
    const gm = M.glass(); gm.opacity = 0.05; const gl = slab(-w / 2 + 0.05, 0.24, d / 2 - 0.05, w / 2 - 0.05, Y.wall, d / 2 - 0.03, gm); gl.castShadow = false; g.add(gl);
    g.add(slab(-w / 2, Y.wall - 0.06, d / 2 - 0.07, w / 2, Y.wall, d / 2, M.anthracite()));
  } else {
    g.add(slab(-w / 2, 0.12, d / 2 - t, w / 2, 0.85, d / 2, wallMat));                 // corridor side, cut low so we see in
  }
  if (x0 <= -8.99) g.add(slab(-w / 2, 0.12, -d / 2, -w / 2 + t, Y.outer, d / 2, wallMat));
  else g.add(slab(-w / 2, 0.12, -d / 2 + t, -w / 2 + t / 2, Y.wall, d / 2 - (front ? 0.06 : t), wallMat));
  if (x1 >= 8.99) g.add(slab(w / 2 - t, 0.12, -d / 2, w / 2, Y.outer, d / 2, wallMat));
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
  const edge = front ? z0 : z1;                                     // the corridor side, where the services come in
  const inz = front ? edge + 0.15 : edge - 0.15;

  switch (id) {
    case "recep": {
      const desk = box(2.0, 1.0, 0.6, M.oak("#6E4F37"), L(-6.4), 0.62, Lz(2.4), 0.05); g.add(desk);
      g.add(box(2.1, 0.05, 0.7, M.paint("#E9E5DD", 0.3), L(-6.4), 1.13, Lz(2.4), 0.02));
      g.add(box(2.2, 0.42, 0.85, fab("#8C8478"), L(-7.4), 0.33, Lz(4.4), 0.08), box(2.2, 0.5, 0.18, fab("#8C8478"), L(-7.4), 0.62, Lz(4.75), 0.07));
      g.add(cyl(0.38, 0.36, M.oak("#5C4430"), L(-5.4), 0.3, Lz(4.2), 32));
      plant(g, L(-8.5), Lz(1.3), 1.2); plant(g, L(-4.7), Lz(4.8), 0.9);
      pendant(g, L(-6.9), Lz(2.4)); pendant(g, L(-5.9), Lz(2.4));
      casAt.push([-6.6, 3.0]);
      break;
    }
    case "salon": {
      for (const x of [-3.4, -2.3, -1.2]) basinUnit(g, L(x), Lz(1.12));
      g.add(box(3.0, 0.85, 0.42, M.anthracite(), L(1.0), 0.55, Lz(2.75), 0.03));
      g.add(slab(L(-0.5), 0.98, Lz(2.62), L(2.5), Y.wall - 0.05, Lz(2.68), new THREE.MeshPhysicalMaterial({color: "#9EB0C2", metalness: 1, roughness: 0.08})));
      for (const x of [0.0, 1.0, 2.0]) { stylingChair(g, L(x), Lz(3.75)); g.add(glow(slab(L(x) - 0.32, 1.9, Lz(2.6), L(x) + 0.32, 1.93, Lz(2.62), lit("#FFE7C4", 1.2)))); }
      plant(g, L(-3.9), Lz(4.8), 1.0);
      pendant(g, L(-2.3), Lz(3.2), 2.0);
      casAt.push([-2.3, 3.2], [1.0, 3.9]);
      // hot water: off the hot spine at x = -0.8, into the room, down the corridor wall, along to the three taps
      hotPath.push([[-0.8, Y.hot, edge], [-0.8, Y.hot, 0.86], [-0.8, 1.32, 0.86], [-3.4, 1.32, 0.86]]);
      for (const x of [-3.4, -2.3, -1.2]) {
        if (x > -3.3) hotPath.push([[x, 1.32, 0.86], [x, 1.12, 0.86], [x, 1.12, 0.94]]);
        const s = stream(28, V(L(x), 1.08, Lz(1.0)), 0.2, 0.025, C.gold, 1.6); g.add(s.points); water.push(s);
        steamAt(L(x), 0.95, Lz(1.12), 14);
      }
      break;
    }
    case "gym": {
      for (const x of [3.6, 4.7, 5.8]) treadmill(g, L(x), Lz(3.9));
      g.add(box(0.45, 0.45, 1.3, fab("#2B2D33"), L(7.6), 0.35, Lz(2.2), 0.05));
      for (const s of [-1, 1]) g.add(cyl(0.025, 1.4, M.steel(), L(7.6) + s * 0.45, 0.82, Lz(1.6), 10));
      const bar = cyl(0.018, 1.6, M.steel(), L(7.6), 1.4, Lz(1.6), 10); bar.rotation.z = Math.PI / 2; g.add(bar);
      for (const s of [-1, 1]) { const pl = cyl(0.2, 0.05, M.dark(), L(7.6) + s * 0.62, 1.4, Lz(1.6), 32); pl.rotation.z = Math.PI / 2; g.add(pl); }
      for (let i = 0; i < 3; i++) g.add(slab(L(3.3 + i * 0.9), 0.141, Lz(1.3), L(4.0 + i * 0.9), 0.16, Lz(2.6), M.paint(["#4B5D6E", "#5B4E6A", "#3F6159"][i], 0.9)));
      g.add(slab(L(8.7), 0.4, Lz(3.5), L(8.85), 1.6, Lz(4.8), M.anthracite()));
      casAt.push([4.6, 2.6], [7.3, 3.6]);
      break;
    }
    case "treatA": case "treatB": {
      bed(g, L(cx), Lz(-3.3));
      g.add(box(0.5, 0.7, 0.4, M.oak("#6E4F37"), L(cx + 1.15), 0.47, Lz(-4.8), 0.03));
      candle(g, L(cx + 1.05), 0.82, Lz(-4.8)); candle(g, L(cx + 1.25), 0.82, Lz(-4.75));
      plant(g, L(cx - 1.3), Lz(-4.75), 0.9);
      g.add(slab(L(cx - 1.3), 0.141, Lz(-4.3), L(cx + 1.3), 0.15, Lz(-2.2), fab("#6B5A4A")));
      g.add(glow(slab(L(cx - 1.0), 1.6, Lz(-5.14), L(cx + 1.0), 1.62, Lz(-5.12), lit("#FFB46A", 0.9))));
      casAt.push([cx, -3.0]);
      hotPath.push([[cx + 1.4, Y.hot, edge], [cx + 1.4, Y.hot, -0.86], [cx + 1.4, 0.2, -0.86]]);
      break;
    }
    case "relax": {
      lounger(g, L(-1.3), Lz(-3.4), 0, "#B7AA98"); lounger(g, L(-0.1), Lz(-3.4), 0, "#A69A8A"); lounger(g, L(1.1), Lz(-3.4), 0, "#B7AA98");
      g.add(cyl(0.3, 0.4, M.oak("#5C4430"), L(0.5), 0.34, Lz(-1.6), 32));
      plant(g, L(2.2), Lz(-4.8), 1.2); plant(g, L(-1.9), Lz(-1.3), 0.8);
      for (const x of [-1.3, -0.1, 1.1]) pendant(g, L(x), Lz(-4.4), 1.8);
      g.add(slab(L(1.4), 0.12, Lz(-5.26), L(2.3), 2.1, Lz(-5.14), M.anthracite()));        // the back door to the yard
      casAt.push([0.2, -2.9]);
      break;
    }
    case "shower": {
      const xs = [3.5, 4.8, 6.1, 7.4];
      for (const x of xs) {
        g.add(slab(L(x - 0.62), 0.14, Lz(-2.3), L(x - 0.58), 2.1, Lz(-0.8), M.glass()));
        g.add(slab(L(x - 0.6), 0.14, Lz(-2.32), L(x + 0.6), 2.1, Lz(-2.28), M.glass()));
        g.add(slab(L(x - 0.55), 0.14, Lz(-2.2), L(x + 0.55), 0.17, Lz(-0.85), new THREE.MeshStandardMaterial({map: rep(stone("#6E6A64"), 1, 1), roughness: 0.5})));
        g.add(cyl(0.12, 0.02, M.steel(), L(x), 2.1, Lz(-1.2), 24));
        const s = stream(60, V(L(x), 2.08, Lz(-1.2)), 1.95, 0.11, C.gold, 1.5); g.add(s.points); water.push(s);
        steamAt(L(x), 1.2, Lz(-1.4), 22);
      }
      g.add(slab(L(8.0), 0.14, Lz(-2.3), L(8.05), 2.1, Lz(-0.8), M.glass()));
      for (let i = 0; i < 8; i++) g.add(box(0.48, 1.85, 0.5, M.paint(i % 2 ? "#4A4F57" : "#535963", 0.5), L(3.4 + i * 0.52), 1.07, Lz(-4.9), 0.02));
      g.add(box(3.0, 0.42, 0.42, M.oak("#7A5A3E"), L(5.2), 0.35, Lz(-3.5), 0.03));
      casAt.push([4.4, -3.4], [7.2, -3.4]);
      hotPath.push([[3.0, Y.hot, edge], [3.0, Y.hot, -0.86], [3.0, 2.3, -0.86], [7.4, 2.3, -0.86]]);
      for (const x of xs) hotPath.push([[x, 2.3, -0.86], [x, 2.3, -1.2], [x, 2.12, -1.2]]);
      break;
    }
  }

  // cassettes and their chilled pair (supply at x - 0.08, return at x + 0.08), from the corridor edge into the room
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
  // a heated floor: hot water loop under the treatment bed
  let warm: Flow | undefined, warmGlow: THREE.Mesh | undefined;
  if (id === "treatA" || id === "treatB") {
    const xs = [0, 1, 2, 3, 4, 5].map((i) => cx + 1.25 - i * 0.5), ze = (i: number) => (i % 2 ? -1.2 : -4.9);
    const pts: P3[] = [[cx + 1.4, 0.2, -0.86], [cx + 1.4, 0.155, -0.86], [xs[0], 0.155, -0.86]];
    xs.forEach((x, i) => { pts.push([x, 0.155, ze(i)]); if (i < 5) pts.push([xs[i + 1], 0.155, ze(i)]); });
    const loc = pts.map(([x, y, z]) => V(L(x), y, Lz(z)));
    warm = flowPipe(plumb(loc.map((v) => [v.x, v.y, v.z] as P3), 0.2), 0.025, C.amber, {density: 2.2}); g.add(warm.group);
    warmGlow = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.85, d * 0.85), new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,150,70,0.5)"], [1, "rgba(0,0,0,0)"]]),
      transparent: true, blending: THREE.AdditiveBlending, depthWrite: false})); warmGlow.rotation.x = -Math.PI / 2; warmGlow.position.set(0, 0.15, -0.3); g.add(warmGlow);
  }
  // cool air: slow pale motes spilling out of each cassette and sinking
  const cool = particles(34 * casAt.length, (i, tt, o) => {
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

/* ---------------------------------------------------------------- the venue */
export type Venue = {
  group: THREE.Group; base: THREE.Group; fadeBase: (o: number) => void; rooms: Room[];
  spine: {k: "sup" | "ret" | "hot"; f: Flow}[]; yard: {k: "sup" | "ret" | "hot" | "loop"; f: Flow}[]; yardPhys: THREE.Group;
};
export function buildVenue(): Venue {
  const group = new THREE.Group(), base = new THREE.Group(); group.add(base);
  // plinth, corridor, the yard
  base.add(slab(-9.25, -0.35, -10.2, 9.45, 0.0, 5.5, M.paint("#2A2C31", 0.85), 0.04));
  base.add(slab(-9.0, 0.0, -0.7, 9.0, 0.14, 0.7, new THREE.MeshStandardMaterial({map: rep(stone("#8F8A82"), 6, 0.5), roughness: 0.7})));
  base.add(slab(-2.4, 0.0, -10.0, 9.25, 0.05, -5.3, new THREE.MeshStandardMaterial({map: rep(stone("#4E4B47"), 5, 2), roughness: 0.85})));
  const bw = M.render("#5E5952");
  base.add(slab(-2.4, 0, -10.2, 9.45, 1.6, -10.0, bw), slab(9.25, 0, -10.2, 9.45, 1.6, -5.3, bw));
  base.add(slab(-2.6, 0, -10.2, -2.4, 1.6, -5.3, bw));
  plant(base, -1.6, -9.4, 1.3); plant(base, 0.0, -9.5, 1.0);
  const yardLamp = new THREE.PointLight("#FFD6A8", 0, 8, 1.8); yardLamp.position.set(5.5, 2.4, -5.6); base.add(yardLamp); (base as any).lamp = yardLamp;
  glow(base.add(sphere(0.06, lit("#FFD9A6", 1.6), 5.5, 2.45, -5.38)));
  // street side: a kerb and a dark pavement strip
  base.add(slab(-9.25, 0, 5.5, 9.45, 0.06, 6.4, M.paint("#3A3C41", 0.9)));
  const rooms = ROOMS.map(buildRoom);
  for (const r of rooms) group.add(r.group);
  // services: spines + risers (physical pipe + flow), and the yard runs (insulated pipe + flow)
  const phys = new THREE.MeshStandardMaterial({color: "#5E636B", roughness: 0.6});
  const ins = new THREE.MeshStandardMaterial({color: "#1E2024", roughness: 0.95});
  const spine: Venue["spine"] = [], yard: Venue["yard"] = [];
  const yardPhys = new THREE.Group(); base.add(yardPhys);
  const BLUE = new THREE.MeshStandardMaterial({color: "#2C5BC4", roughness: 0.75}), RED = new THREE.MeshStandardMaterial({color: "#C2352B", roughness: 0.75});
  const add = (list: any[], k: string, pts: P3[], _mat: THREE.Material, r: number, parent: THREE.Group) => {
    const v = plumb(pts, 0.14);
    parent.add(tube(v, r, k === "hot" || k === "loop" ? RED : BLUE, 160));
    const col = k === "hot" || k === "loop" ? C.red : k === "sup" ? C.blue : C.ice;
    const f = flowPipe(v, r + 0.004, col); parent.add(f.group); list.push({k, f});
  };
  const u = UNIT_AT, px = u.x + (AV.W / 2 + 0.09) * YS, pz = u.z - 0.07 * YS;     // ports face +x (unit turned to face the yard)
  // chilled supply and return (blue): ports -> along x -> along z to the back wall -> up -> over the wall -> corridor -> spine
  const runs: [("sup" | "ret"), number, number][] = [["sup", 0.86 * YS, RISER.sup], ["ret", 0.72 * YS, RISER.ret]];
  for (const [k, y, xr] of runs) add(yard, k, [[px, y, pz], [xr, y, pz], [xr, y, -5.42], [xr, Y[k], -5.42], [xr, Y[k], Z[k]]], ins, 0.06, base);
  // hot (red): AVITOR <-> tank, the heating loop
  const tz = TANK_AT.z - 0.3 * YS - 0.01;
  add(yard, "loop", [[px, 0.42 * YS, pz], [TANK_AT.x - 0.14, 0.42 * YS, pz], [TANK_AT.x - 0.14, 0.42 * YS, tz]], ins, 0.055, base);
  add(yard, "loop", [[px, 0.28 * YS, pz], [TANK_AT.x + 0.14, 0.28 * YS, pz], [TANK_AT.x + 0.14, 0.28 * YS, tz]], ins, 0.055, base);
  // hot supply to the spa: tank top -> riser -> spine
  const top = 1.17 * YS;
  add(yard, "hot", [[TANK_AT.x, top - 0.02, TANK_AT.z], [TANK_AT.x, top + 0.3, TANK_AT.z], [RISER.hot, top + 0.3, TANK_AT.z], [RISER.hot, top + 0.3, -5.42], [RISER.hot, Y.hot, -5.42], [RISER.hot, Y.hot, Z.hot]], ins, 0.055, base);
  // spines along the corridor, ending at the last room's branch
  add(spine, "ret", [[RISER.ret, Y.ret, Z.ret], [-7.6, Y.ret, Z.ret]], phys, 0.034, base);
  add(spine, "sup", [[RISER.sup, Y.sup, Z.sup], [-7.6, Y.sup, Z.sup]], phys, 0.034, base);
  add(spine, "hot", [[RISER.hot, Y.hot, Z.hot], [-6.1, Y.hot, Z.hot]], phys, 0.034, base);
  // branches from each spine to each room's edge
  const branch = (k: "sup" | "ret" | "hot", x: number, edge: number) => add(spine, k, [[x, Y[k], Z[k]], [x, Y[k], edge]], phys, 0.03, base);
  for (const def of ROOMS) {
    const edge = def.z0 > 0 ? def.z0 : def.z1;
    const r = rooms.find((q) => q.id === def.id)!;
    for (const c of r.cas) {
      const x = c.group.position.x + r.cx;
      branch("sup", x - 0.08, edge); branch("ret", x + 0.08, edge);
    }
  }
  branch("hot", -0.8, 0.7); branch("hot", -7.3 + 1.4 - 0.0, -0.7); branch("hot", -3.9 + 1.4, -0.7); branch("hot", 3.0, -0.7);
  return {group, base, fadeBase: prepFade(base), rooms, spine, yard, yardPhys};
}
