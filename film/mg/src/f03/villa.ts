/* Film 03 (villas and gated communities) assets, all new: a modern two-storey glass villa you can see into without
   cutting it open (pool, deck, lawn, trees, a side service yard with AVITOR and its tank), a lighter villa for the
   community, a clubhouse with pool and gym, streets, product vignettes, and a blueprint (line-drawing) look. */
import * as THREE from "three";
import {C, M, box, slab, cyl, sphere, tube, plumb, radial, contactShadow, prepFade, glow, V} from "../world/kit";
import {particles, stream, hash, flowPipe, Flow, Particles} from "../world/fx";
import {oak, stone, plaster} from "../world/tex";
import {buildAvitor, buildTank, buildCassette, Avitor, Tank} from "../f02/gear";

type P3 = [number, number, number];
const rep = (t: THREE.Texture, rx: number, ry: number) => { const c = t.clone(); c.repeat.set(rx, ry); c.needsUpdate = true; return c; };
export const lit = (c: string, k = 1) => new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(k), toneMapped: false});
const glassM = (o = 0.12) => { const m = M.glass(); m.opacity = o; return m; };

export function tree(g: THREE.Group, x: number, z: number, s = 1, tone = "#3E5A3C") {
  const trunk = cyl(0.09 * s, 2.2 * s, M.paint("#4A3A2C", 0.9), x, 1.1 * s, z, 10, 0.06 * s); g.add(trunk);
  for (let i = 0; i < 16; i++) {
    const a = hash(i, x + z) * 6.28, r = (0.3 + 0.6 * hash(i, 3)) * s, y = (1.9 + 1.1 * hash(i, 5)) * s;
    const lf = new THREE.MeshStandardMaterial({color: new THREE.Color(tone).offsetHSL(0.01 * (hash(i, 9) - 0.5), 0.05 * (hash(i, 8) - 0.5), 0.06 * (hash(i, 4) - 0.5)), roughness: 0.9});
    const m = new THREE.Mesh(new THREE.IcosahedronGeometry((0.45 + 0.32 * hash(i, 7)) * s, 3), lf); m.scale.y = 0.8;
    m.position.set(x + Math.cos(a) * r, y, z + Math.sin(a) * r); m.castShadow = true; g.add(m);
  }
}
function hedge(g: THREE.Group, x0: number, z0: number, x1: number, z1: number, h = 0.9) {
  const m = new THREE.MeshStandardMaterial({color: "#334A33", roughness: 1});
  g.add(slab(x0, 0, z0, x1, h, z1, m, 0.15));
}
function sofa(g: THREE.Group, x: number, z: number, ry = 0, c = "#8C8478") {
  const p = new THREE.Group(); p.position.set(x, 0, z); p.rotation.y = ry;
  p.add(box(2.4, 0.42, 0.95, M.fabric(c), 0, 0.21, 0, 0.08), box(2.4, 0.5, 0.2, M.fabric(c), 0, 0.55, -0.38, 0.07));
  g.add(p);
}
function bed(g: THREE.Group, x: number, z: number, ry = 0) {
  const p = new THREE.Group(); p.position.set(x, 0, z); p.rotation.y = ry;
  p.add(box(1.9, 0.4, 2.1, M.oak("#6E4F37"), 0, 0.2, 0, 0.03), box(1.85, 0.22, 2.0, M.fabric("#ECE7DE"), 0, 0.5, 0.02, 0.06));
  p.add(box(1.9, 0.9, 0.08, M.fabric("#7E705F"), 0, 0.65, -1.05, 0.03), box(1.9, 0.06, 0.8, M.fabric("#B39C80"), 0, 0.62, 0.55, 0.02));
  g.add(p);
}
function pendant(g: THREE.Group, x: number, y: number, z: number) {
  g.add(cyl(0.004, 0.8, M.dark(), x, y + 0.4, z, 6), cyl(0.18, 0.12, M.paint("#2A2724", 0.5), x, y, z, 24, 0.06));
  g.add(glow(sphere(0.05, lit("#FFD9A0", 1.3), x, y - 0.05, z)));
}

/* ---------------------------------------------------------------- the villa */
export type Zone = {name: string; light: THREE.PointLight; cas: THREE.Vector3[]; tint: THREE.MeshBasicMaterial; c: THREE.Vector3};
export type Villa = {
  group: THREE.Group; unit: Avitor; tank: Tank; zones: Zone[]; pool: THREE.MeshStandardMaterial; poolSteam: Particles; showers: Particles[]; steam: Particles[];
  flows: {k: "sup" | "ret" | "hot"; f: Flow}[]; pipes: THREE.Group; floorLoop: Flow; lawn: THREE.MeshStandardMaterial; ghost: THREE.Mesh[]; windows: THREE.MeshBasicMaterial;
  shell: THREE.Group;
};
export function buildVilla(): Villa {
  const g = new THREE.Group(), shell = new THREE.Group(); g.add(shell);
  const lawn = new THREE.MeshStandardMaterial({color: "#33452E", roughness: 1, transparent: true});
  const lp = new THREE.Mesh(new THREE.PlaneGeometry(24, 22), lawn); lp.rotation.x = -Math.PI / 2; lp.position.set(0, 0, 1); lp.receiveShadow = true; g.add(lp);
  const render = new THREE.MeshStandardMaterial({map: rep(plaster("#E4DDD2"), 3, 1), roughness: 0.9});
  const stoneM = new THREE.MeshStandardMaterial({map: rep(stone("#8A8378"), 3, 2), roughness: 0.85});
  const dark = M.anthracite(), timber = M.timber("#7A5236");
  const floorM = new THREE.MeshStandardMaterial({map: rep(oak("#9C7A5A"), 4, 3), roughness: 0.6});
  // plinth, decks, drive
  shell.add(slab(-8, 0, -5.6, 7.6, 0.45, 3.6, M.paint("#3A3B3E", 0.85)));
  shell.add(slab(-7.4, 0.45, -4.9, 4.4, 0.5, 2.95, floorM));
  shell.add(slab(-7.8, 0, 3.6, 4.2, 0.42, 5.0, M.timber("#6B4A31")));
  shell.add(slab(6.2, 0, 3.6, 10.2, 0.04, 11, M.paint("#55524D", 0.9)));
  // ground floor: stone left wall, rendered back and right walls, the street front all glass with thin mullions
  shell.add(slab(-7.6, 0.45, -5.0, -7.3, 3.8, 3.0, stoneM));
  shell.add(slab(-7.6, 0.45, -5.2, 4.6, 3.8, -4.9, render));
  shell.add(slab(4.3, 0.45, -5.0, 4.6, 3.8, 3.0, render));
  const gl = glassM(0.1); const front = slab(-7.3, 0.5, 2.95, 4.3, 3.75, 3.0, gl); front.castShadow = false; shell.add(front);
  for (let x = -7.3; x <= 4.31; x += 1.45) shell.add(slab(x - 0.03, 0.5, 2.94, x + 0.03, 3.75, 3.02, dark));
  shell.add(slab(-7.7, 3.75, -5.3, 4.7, 4.05, 3.3, M.paint("#ECEAE5", 0.8)));             // first-floor slab, a thin white edge
  // first floor: cantilevers right over the drive, glass front half screened by timber fins
  shell.add(slab(-5.0, 4.05, -5.6, 7.6, 4.1, 2.2, floorM));
  shell.add(slab(-5.0, 4.05, -5.6, 7.6, 7.2, -5.3, render));
  shell.add(slab(-5.3, 4.05, -5.6, -5.0, 7.2, 2.2, render));
  shell.add(slab(7.3, 4.05, -5.6, 7.6, 7.2, 2.2, render));
  const gl2 = slab(-5.0, 4.1, 2.15, 7.3, 7.15, 2.2, glassM(0.1)); gl2.castShadow = false; shell.add(gl2);
  for (let i = 0; i < 24; i++) shell.add(slab(2.4 + i * 0.2, 4.15, 2.22, 2.46 + i * 0.2, 7.1, 2.4, timber));
  for (const x of [-0.8, 3.4]) shell.add(slab(x - 0.06, 4.1, -5.3, x + 0.06, 7.15, 2.1, render));    // bedroom partitions
  shell.add(slab(-5.5, 7.2, -6.0, 8.0, 7.5, 2.6, M.paint("#ECEAE5", 0.8)));               // roof, a deep overhang
  shell.add(slab(-7.7, 4.05, 2.2, -5.0, 4.15, 3.3, M.paint("#ECEAE5", 0.8)));
  const bal = slab(-5.0, 4.1, 2.95, 4.6, 5.1, 3.0, glassM(0.14)); bal.castShadow = false; shell.add(bal);
  // interior: living, dining and kitchen open plan; a bath at the back right; three bedrooms upstairs
  sofa(shell, -5.0, 0.4, 0); shell.add(box(1.1, 0.35, 0.7, M.oak("#5C4430"), -5.0, 0.68, 1.6, 0.03));
  shell.add(slab(-6.6, 0.5, -0.6, -3.4, 0.52, 2.4, M.fabric("#6E6152")));
  shell.add(box(2.2, 0.06, 1.0, M.oak("#6E4F37"), -1.2, 1.25, 0.2, 0.02), box(0.1, 0.72, 0.1, M.dark(), -1.2, 0.86, 0.2));
  for (const x of [-2.0, -1.2, -0.4]) for (const z of [-0.45, 0.85]) shell.add(box(0.42, 0.9, 0.42, M.fabric("#3B3D44"), x, 0.95, z, 0.05));
  shell.add(box(2.6, 0.95, 0.9, dark, 2.2, 0.98, -1.4, 0.03), box(2.7, 0.05, 1.0, M.paint("#E9E5DD", 0.3), 2.2, 1.47, -1.4, 0.02));
  shell.add(slab(0.4, 0.5, -4.9, 4.3, 2.8, -4.55, M.paint("#3A3A3D", 0.6)));                 // kitchen wall run
  for (const x of [-1.6, -0.8]) pendant(shell, x, 2.9, 0.2);
  for (const x of [1.6, 2.8]) pendant(shell, x, 2.9, -1.4);
  // the bath behind bedroom 2, fitted out (the camera goes in here)
  const tile = new THREE.MeshStandardMaterial({map: rep(stone("#B9B2A6"), 3, 2), roughness: 0.4});
  shell.add(slab(-0.7, 4.1, -5.28, 3.3, 7.1, -5.22, tile));
  shell.add(box(1.6, 0.85, 0.55, M.oak("#5C4430"), 2.3, 4.55, -4.95, 0.03), box(1.65, 0.05, 0.6, M.paint("#E9E5DD", 0.25), 2.3, 5.0, -4.95, 0.02));
  shell.add(cyl(0.22, 0.12, M.paint("#F2F0EB", 0.2), 2.3, 5.08, -4.95, 32, 0.25));
  shell.add(cyl(0.012, 0.25, M.steel(), 2.3, 5.2, -5.15, 10), box(0.03, 0.03, 0.14, M.steel(), 2.3, 5.32, -5.08));
  const mir = new THREE.MeshPhysicalMaterial({color: "#9EB0C2", metalness: 1, roughness: 0.06});
  shell.add(slab(1.6, 5.4, -5.2, 3.0, 6.6, -5.18, mir));
  const scr = M.glass(); scr.opacity = 0.16; shell.add(slab(1.35, 4.1, -5.25, 1.39, 6.6, -3.9, scr));
  shell.add(slab(-0.7, 4.1, -5.22, 1.35, 4.13, -3.9, new THREE.MeshStandardMaterial({map: rep(stone("#6E6A64"), 2, 1), roughness: 0.5})));
  shell.add(cyl(0.13, 0.02, M.steel(), 0.8, 6.62, -4.9, 24), cyl(0.012, 0.35, M.steel(), 0.8, 6.8, -5.1, 10));
  const tap = stream(26, V(2.3, 5.28, -5.02), 0.22, 0.02, C.gold, 1.6); shell.add(tap.points);
  // first-floor bedrooms
  for (const x of [-2.9, 1.3, 5.45]) bed(shell, x, -2.2);
  // ghosts: a frosted panel for each bath (glows warm when the shower runs)
  const ghost: THREE.Mesh[] = [];
  const bathGlow = (x0: number, y0: number, z: number, x1: number, y1: number) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, y1 - y0), lit("#FFB46A", 0.0)); m.position.set((x0 + x1) / 2, (y0 + y1) / 2, z); shell.add(m); ghost.push(m); };
  bathGlow(2.8, 1.0, -4.86, 4.2, 3.4); bathGlow(-4.6, 4.6, -5.27, -3.0, 6.8); bathGlow(0.0, 4.6, -5.27, 1.6, 6.8); bathGlow(4.2, 4.6, -5.27, 5.8, 6.8);
  for (const [x0, y0, x1, y1, z] of [[3.0, 2.2, 4.0, 3.2, -5.21], [-4.4, 5.6, -3.2, 6.6, -5.61], [0.2, 5.6, 1.4, 6.6, -5.61], [4.4, 5.6, 5.6, 6.6, -5.61]]) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, y1 - y0), lit("#FFB46A", 0)); m.rotation.y = Math.PI; m.position.set((x0 + x1) / 2, (y0 + y1) / 2, z); shell.add(m); ghost.push(m); }
  // pool, with a stone coping, the water lit from within
  shell.add(slab(-7.0, 0, 5.0, 4.0, 0.42, 5.4, stoneM), slab(-7.0, 0, 9.0, 4.0, 0.42, 9.4, stoneM), slab(-7.4, 0, 5.0, -7.0, 0.42, 9.4, stoneM), slab(4.0, 0, 5.0, 4.4, 0.42, 9.4, stoneM));
  const pool = new THREE.MeshStandardMaterial({color: "#0F4F5C", emissive: new THREE.Color("#167C93"), emissiveIntensity: 0.55, roughness: 0.1, metalness: 0.1});
  const water = slab(-7.0, 0.0, 5.4, 4.0, 0.32, 9.0, pool); water.castShadow = false; shell.add(water);
  const poolSteam = particles(60, (i, t, o) => { const ph = (hash(i) + t * 0.12) % 1;
    o[0] = -7 + 11 * hash(i, 1); o[1] = 0.35 + ph * 0.9; o[2] = 5.4 + 3.6 * hash(i, 2); o[3] = 0.22 * Math.sin(ph * Math.PI); o[4] = 1.4 + ph * 1.5; o[5] = 1; o[6] = 0.9; o[7] = 0.8; }, C.white);
  shell.add(poolSteam.points);
  // garden: trees, hedges, the boundary
  tree(shell, -9.5, 6.5, 1.1); tree(shell, 8.8, 8.5, 0.9, "#3A5536"); tree(shell, -9.8, -3.5, 1.2, "#41603F"); tree(shell, 0.5, 10.4, 0.8);
  hedge(shell, -11, 10.6, 5.8, 11.2); hedge(shell, -11.2, -7, -10.6, 11.2);
  const ctx = new THREE.MeshStandardMaterial({color: "#26331F", roughness: 1}); const cp = new THREE.Mesh(new THREE.CircleGeometry(90, 48), ctx); cp.rotation.x = -Math.PI / 2; cp.position.y = -0.02; g.add(cp);
  for (let i = 0; i < 26; i++) { const a = hash(i, 11) * 6.28, r = 17 + 22 * hash(i, 12); tree(g, Math.cos(a) * r, Math.sin(a) * r - 4, 0.9 + 0.6 * hash(i, 13), i % 3 ? "#3E5A3C" : "#36503A"); }
  g.add(slab(-26, 0, -12, 26, 2.2, -11.6, new THREE.MeshStandardMaterial({map: rep(plaster("#9A9288"), 8, 1), roughness: 0.95})));
  // the side service yard: open to the sky, a timber screen to the street, AVITOR and its tank
  shell.add(slab(8.0, 0, -6.0, 11.2, 0.06, 0.4, M.stone("#5E5A55")));
  for (let i = 0; i < 16; i++) shell.add(slab(8.0 + i * 0.2, 0, 0.4, 8.06 + i * 0.2, 1.9, 0.5, timber));
  const unit = buildAvitor(); unit.group.position.set(9.9, 0.06, -3.6); unit.group.rotation.y = Math.PI / 2; g.add(unit.group);   // fan faces +x (open yard), ports face +z, towards the tank
  const tank = buildTank(); tank.group.position.set(8.8, 0.06, -1.4); g.add(tank.group);
  // zones with their lights, a tint pool on the floor, and cassette positions
  const zones: Zone[] = [];
  const zone = (name: string, x: number, y: number, z: number, cas: [number, number][], w: number, d: number, ceil: number) => {
    const light = new THREE.PointLight("#FFC890", 0, Math.max(w, d) * 0.9, 2); light.position.set(x, y + 1.9, z); g.add(light);
    const tint = new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,255,255,0.5)"], [1, "rgba(255,255,255,0)"]]), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, color: new THREE.Color(0, 0, 0)});
    const tp = new THREE.Mesh(new THREE.PlaneGeometry(w, d), tint); tp.rotation.x = -Math.PI / 2; tp.position.set(x, y + 0.03, z); g.add(tp);
    const cv: THREE.Vector3[] = [];
    for (const [cx, cz] of cas) { const c = buildCassette(); c.group.position.set(cx, ceil, cz); shell.add(c.group); cv.push(V(cx, ceil, cz)); }
    zones.push({name, light, cas: cv, tint, c: V(x, y, z)});
  };
  zone("Living", -4.6, 0.5, 0.8, [[-4.6, 0.6]], 5.5, 6, 3.55);
  zone("Kitchen", 1.6, 0.5, -1.0, [[1.4, -1.0]], 5.5, 6, 3.55);
  zone("Bedroom 1", -2.9, 4.1, -1.5, [[-2.9, -0.8]], 4, 7, 7.0);
  zone("Bedroom 2", 1.3, 4.1, -1.5, [[1.3, -0.8]], 4, 7, 7.0);
  zone("Bedroom 3", 5.45, 4.1, -1.5, [[5.45, -0.8]], 4, 7, 7.0);
  // showers behind the frosted panels
  const showers: Particles[] = [], steam: Particles[] = [];
  for (const [x, y, z] of [[3.5, 2.9, -4.4], [-3.8, 6.6, -4.9], [0.8, 6.6, -4.9], [5.0, 6.6, -4.9]] as P3[]) {
    const s = stream(40, V(x, y, z), 2.1, 0.1, C.gold, 1.5); shell.add(s.points); showers.push(s);
    const st = particles(24, (i, t, o) => { const ph = (hash(i) + t * 0.2) % 1; o[0] = x + (hash(i, 2) - 0.5) * 0.6; o[1] = y - 1.6 + ph * 1.4; o[2] = z + 0.3; o[3] = 0.3 * Math.sin(ph * Math.PI); o[4] = 1 + ph; o[5] = 1; o[6] = 0.88; o[7] = 0.75; }, C.white);
    shell.add(st.points); steam.push(st);
  }
  // pipework: under the yard and the lawn (seen when the ground goes see-through), up a riser in the kitchen wall,
  // through the ceiling voids to every cassette; hot water to the baths, the kitchen, the pool and a floor loop
  const pipes = new THREE.Group(); g.add(pipes);
  const flows: Villa["flows"] = [];
  const BLUE = new THREE.MeshStandardMaterial({color: "#2C5BC4", roughness: 0.7}), RED = new THREE.MeshStandardMaterial({color: "#C2352B", roughness: 0.7});
  const run = (k: "sup" | "ret" | "hot", pts: P3[], r = 0.05) => { const v = plumb(pts, 0.18); pipes.add(tube(v, r, k === "hot" ? RED : BLUE, 120));
    const f = flowPipe(v, r + 0.006, k === "hot" ? new THREE.Color("#FF5C3A") : k === "sup" ? C.blue : C.ice); pipes.add(f.group); flows.push({k, f}); };
  const pu = (y: number) => [9.97, y, -3.6 + 0.59] as P3;            // ports, after the unit's turn
  run("sup", [pu(0.86), [9.97, 0.86, -2.6], [9.97, -0.35, -2.6], [4.2, -0.35, -2.6], [4.2, 3.64, -2.6], [-4.6, 3.64, -2.6], [-4.6, 3.64, 0.6], [-4.6, 3.58, 0.6]]);
  run("ret", [pu(0.72), [10.1, 0.72, -3.01], [10.1, 0.72, -2.4], [10.1, -0.5, -2.4], [4.05, -0.5, -2.4], [4.05, 3.64, -2.4], [1.4, 3.64, -2.4], [1.4, 3.64, -1.0], [1.4, 3.58, -1.0]]);
  run("sup", [[4.2, 3.64, -2.6], [4.2, 7.1, -2.6], [-2.9, 7.1, -2.6], [-2.9, 7.1, -0.8], [-2.9, 7.03, -0.8]]);
  run("ret", [[4.05, 3.64, -2.4], [4.05, 7.1, -2.4], [5.45, 7.1, -2.4], [5.45, 7.1, -0.8], [5.45, 7.03, -0.8]]);
  run("ret", [[4.05, 7.1, -2.4], [1.3, 7.1, -2.4], [1.3, 7.1, -0.8], [1.3, 7.03, -0.8]]);
  run("hot", [[8.8, 1.16, -1.4], [8.8, 1.4, -1.4], [8.8, 1.4, -0.9], [8.8, -0.65, -0.9], [3.9, -0.65, -0.9], [3.9, 2.9, -0.9], [3.9, 2.9, -4.4]]);
  run("hot", [[3.9, 2.9, -4.4], [3.9, 6.9, -4.4], [-3.8, 6.9, -4.4]]);
  run("hot", [[3.9, -0.65, -0.9], [3.9, -0.65, 4.6], [3.0, -0.65, 4.6], [3.0, 0.1, 5.6]]);                   // to the pool's heat exchanger
  const lp2: P3[] = [[3.9, -0.65, -0.9], [-0.5, -0.65, -0.9], [-0.5, 0.53, -0.9], [-0.5, 0.53, -0.6]];
  for (let i = 0; i < 6; i++) { const z = -0.6 + i * 0.6, xa = i % 2 ? -6.8 : -0.5, xb = i % 2 ? -0.8 : -6.8; lp2.push([xb, 0.53, z]); if (i < 5) lp2.push([xb, 0.53, z + 0.6]); void xa; }
  const floorLoop = flowPipe(plumb(lp2, 0.2), 0.035, new THREE.Color("#FF5C3A"), {density: 2.0}); pipes.add(floorLoop.group);
  const windows = lit("#FFC98A", 0.0);
  g.add(contactShadow(20, 18, 0.5));
  return {group: g, unit, tank, zones, pool, poolSteam, showers: [...showers, tap], steam, flows, pipes, floorLoop, lawn, ghost, windows, shell};
}

/* ---------------------------------------------------------------- a lighter villa for the community (seen from the air) */
export type MiniVilla = {group: THREE.Group; win: THREE.MeshBasicMaterial; pool: THREE.MeshStandardMaterial; unit: Avitor; ring: THREE.Mesh};
export function buildMiniVilla(seed: number): MiniVilla {
  const g = new THREE.Group();
  const v = hash(seed, 3), tone = v < 0.5 ? "#E4DDD2" : "#D6CCBE";
  const render = new THREE.MeshStandardMaterial({map: rep(plaster(tone), 2, 1), roughness: 0.9});
  g.add(slab(-6.5, 0, -6, 6.5, 0.02, 6, new THREE.MeshStandardMaterial({color: "#33452E", roughness: 1})));
  g.add(slab(-4, 0, -3.2, 3, 3.3, 2.0, render), slab(-2.5 + v, 3.3, -3.6, 4.0 + v, 6.4, 1.4, render));
  g.add(slab(-4.2, 3.3, -3.4, 3.2, 3.45, 2.2, M.paint("#ECEAE5", 0.8)), slab(-2.7 + v, 6.4, -3.8, 4.2 + v, 6.6, 1.6, M.paint("#ECEAE5", 0.8)));
  const win = lit("#FFC98A", 0.7);
  g.add(slab(-3.8, 0.3, 2.0, 2.8, 3.0, 2.04, win), slab(-2.3 + v, 3.6, 1.4, 3.8 + v, 6.1, 1.44, win));
  g.add(slab(-2.5 + v, 4.0, 1.44, 3.9 + v, 6.0, 1.5, M.timber("#7A5236")));
  const pool = new THREE.MeshStandardMaterial({color: "#0F4F5C", emissive: new THREE.Color("#167C93"), emissiveIntensity: 0.6, roughness: 0.1});
  g.add(slab(-4.3, 0, 3.0, 1.6, 0.25, 5.2, M.stone("#8A8378")), slab(-4.0, 0, 3.3, 1.3, 0.27, 4.9, pool));
  g.add(slab(-4.4, 0, 2.0, 3.2, 0.2, 3.0, M.timber("#6B4A31")));
  const rail = M.glass(); rail.opacity = 0.18; g.add(slab(-4.2, 3.45, 2.15, 3.2, 4.3, 2.2, rail));
  for (let i = 0; i < 10; i++) g.add(slab(-3.9 + i * 0.7, 0.3, 2.04, -3.84 + i * 0.7, 3.0, 2.1, M.anthracite()));
  g.add(slab(-6.4, 0, 5.6, 6.4, 0.8, 6.0, new THREE.MeshStandardMaterial({color: "#334A33", roughness: 1}), 0.12));
  g.add(slab(3.6, 0, -3.4, 6.2, 0.04, -0.6, M.stone("#5E5A55")));
  tree(g, 4.8, 4.0, 0.7); tree(g, -5.5, -4.5, 0.8, "#3A5536");
  const unit = buildAvitor(); unit.group.position.set(4.6, 0, -2.0); unit.group.rotation.y = -Math.PI / 2; g.add(unit.group);
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.9, 1.0, 48), new THREE.MeshBasicMaterial({color: "#3DE0A8", transparent: true, opacity: 0, toneMapped: false, depthWrite: false}));
  ring.rotation.x = -Math.PI / 2; ring.position.set(4.6, 0.05, -2.0); g.add(ring);
  return {group: g, win, pool, unit, ring};
}

/* ---------------------------------------------------------------- the clubhouse: pool, gym, two AVITORs */
export function buildClubhouse() {
  const g = new THREE.Group();
  g.add(slab(-12, 0, -9, 12, 0.02, 9, new THREE.MeshStandardMaterial({color: "#33452E", roughness: 1})));
  const render = new THREE.MeshStandardMaterial({map: rep(plaster("#DDD5C9"), 4, 1), roughness: 0.9});
  g.add(slab(-9, 0, -6, 6, 0.4, -1, M.paint("#3A3B3E", 0.85)), slab(-9, 0.4, -6, 6, 4.2, -5.7, render), slab(-9.3, 4.2, -6.3, 6.3, 4.5, -0.7, M.paint("#ECEAE5", 0.8)));
  g.add(slab(-8.8, 0.45, -1.05, 5.8, 4.15, -1.0, lit("#FFC98A", 0.55)));
  for (let x = -8.8; x <= 5.81; x += 1.2) g.add(slab(x - 0.03, 0.45, -1.06, x + 0.03, 4.15, -0.98, M.anthracite()));
  for (let i = 0; i < 6; i++) g.add(slab(-8 + i * 1.0, 0.45, -2.6, -7.3 + i * 1.0, 0.9, -1.4, M.dark()));        // gym machines behind the glass
  const pool = new THREE.MeshStandardMaterial({color: "#0F4F5C", emissive: new THREE.Color("#167C93"), emissiveIntensity: 0.6, roughness: 0.1});
  g.add(slab(-8, 0, 1.0, 5, 0.3, 6.5, M.stone("#8A8378")), slab(-7.6, 0, 1.4, 4.6, 0.32, 6.1, pool));
  for (let i = 0; i < 5; i++) g.add(box(0.7, 0.3, 1.8, M.oak("#8A6A4C"), 6.5 + (i % 2) * 1.0, 0.25, 1.5 + i * 1.0, 0.03));
  tree(g, -10.5, 3, 1.1); tree(g, 9.5, -4, 1.0); tree(g, 9.8, 6.5, 0.9, "#3A5536");
  for (const x of [7.6, 8.9]) { const u = buildAvitor(); u.group.position.set(x, 0, -4.5); g.add(u.group); }
  const t = buildTank(); t.group.position.set(10.2, 0, -4.4); t.group.scale.setScalar(1.15); g.add(t.group);
  return {group: g, pool};
}

/* ---------------------------------------------------------------- the community: streets, villas, the clubhouse */
export function buildCommunity() {
  const g = new THREE.Group();
  g.add(slab(-80, -0.05, -80, 80, 0, 80, new THREE.MeshStandardMaterial({color: "#2B3A28", roughness: 1})));
  const road = M.paint("#2F3033", 0.95), kerb = M.paint("#6B6862", 0.9);
  const villas: MiniVilla[] = [];
  const cols = [-42, -28, -14, 14, 28, 42], rows = [-36, -18, 0, 18, 36];
  for (const z of [-27, -9, 9, 27]) { g.add(slab(-56, 0, z - 2.2, 56, 0.03, z + 2.2, road)); g.add(slab(-56, 0, z - 2.5, 56, 0.06, z - 2.2, kerb), slab(-56, 0, z + 2.2, 56, 0.06, z + 2.5, kerb)); }
  g.add(slab(-3, 0, -50, 3, 0.03, 50, road));
  let n = 0;
  for (const z of rows) for (const x of cols) {
    if (Math.abs(x) < 20 && Math.abs(z) < 10) continue;                       // the clubhouse sits in the middle
    const v = buildMiniVilla(n++); v.group.position.set(x, 0, z); v.group.rotation.y = z > 0 ? Math.PI : 0; g.add(v.group); villas.push(v);
  }
  for (const z of [-27, -9, 9, 27]) for (let x = -52; x <= 52; x += 8) {           // street lights
    g.add(cyl(0.05, 4, M.dark(), x, 2, z - 2.8, 8)); g.add(glow(sphere(0.14, lit("#FFD9A6", 1.5), x, 4.0, z - 2.8)));
  }
  const club = buildClubhouse(); club.group.scale.setScalar(0.85); g.add(club.group);
  return {group: g, villas, club};
}

/* ---------------------------------------------------------------- blueprint look: every edge drawn as a line */
export function blueprint(root: THREE.Object3D, color = "#9FD4FF") {
  const lines = new THREE.Group();
  const mat = new THREE.LineBasicMaterial({color: new THREE.Color(color), transparent: true, opacity: 0.85});
  root.updateMatrixWorld(true);
  root.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh || !m.geometry || (m.material as any)?.blending === THREE.AdditiveBlending) return;
    const e = new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry, 25), mat);
    e.applyMatrix4(m.matrixWorld); lines.add(e);
  });
  return {lines, mat};
}

/* ---------------------------------------------------------------- product vignettes: what AVITOR feeds, each on a plinth */
export function buildVignettes() {
  const out: {group: THREE.Group; fx: Particles[]; label: string}[] = [];
  const plinth = (g: THREE.Group) => g.add(box(1.6, 0.12, 1.6, M.paint("#1C1E23", 0.4), 0, 0.06, 0, 0.03));
  { const g = new THREE.Group(); plinth(g);                                        // a shower
    g.add(slab(-0.7, 0.12, -0.7, 0.7, 2.0, -0.62, M.stone("#7A766F")), slab(-0.7, 0.12, -0.7, -0.62, 2.0, 0.6, M.stone("#7A766F")));
    g.add(cyl(0.015, 0.5, M.steel(), 0, 1.8, -0.4, 10), cyl(0.12, 0.02, M.steel(), 0, 1.78, -0.25, 24));
    const s = stream(60, V(0, 1.76, -0.25), 1.6, 0.1, C.gold, 1.5); g.add(s.points); out.push({group: g, fx: [s], label: "Hot showers"}); }
  { const g = new THREE.Group(); plinth(g);                                        // a bed under a ceiling unit
    g.add(box(1.2, 0.3, 1.4, M.oak("#6E4F37"), 0, 0.27, 0, 0.03), box(1.15, 0.16, 1.35, M.fabric("#ECE7DE"), 0, 0.5, 0.02, 0.05));
    const c = buildCassette(); c.group.position.set(0, 2.0, 0); g.add(c.group);
    const cool = particles(70, (i, t, o) => { const ph = (hash(i) + t * 0.12) % 1, a = Math.floor(hash(i, 2) * 4) * Math.PI / 2 + (hash(i, 3) - 0.5) * 0.8, r = 0.3 + ph * 0.8;
      o[0] = Math.cos(a) * r; o[1] = 1.9 - ph * ph * 1.4; o[2] = Math.sin(a) * r; o[3] = 0.35 * Math.sin(ph * Math.PI); o[4] = 0.9 + ph; }, C.ice);
    g.add(cool.points); out.push({group: g, fx: [cool], label: "Cool bedrooms"}); }
  { const g = new THREE.Group(); plinth(g);                                        // a pool corner
    g.add(slab(-0.7, 0.12, -0.7, 0.7, 0.5, 0.7, M.stone("#8A8378")));
    const w = slab(-0.55, 0.12, -0.55, 0.55, 0.47, 0.55, new THREE.MeshStandardMaterial({color: "#0F4F5C", emissive: new THREE.Color("#2BA8A0"), emissiveIntensity: 0.7, roughness: 0.1})); g.add(w);
    const s = particles(30, (i, t, o) => { const ph = (hash(i) + t * 0.15) % 1; o[0] = (hash(i, 1) - 0.5) * 1.0; o[1] = 0.5 + ph * 0.8; o[2] = (hash(i, 2) - 0.5) * 1.0; o[3] = 0.3 * Math.sin(ph * Math.PI); o[4] = 1.2 + ph; o[5] = 1; o[6] = 0.9; o[7] = 0.8; }, C.white);
    g.add(s.points); out.push({group: g, fx: [s], label: "A warm pool"}); }
  { const g = new THREE.Group(); plinth(g);                                        // a heated floor, opened up
    g.add(slab(-0.7, 0.12, -0.7, 0.7, 0.3, 0.7, M.paint("#3A3A3D", 0.8)));
    g.add(slab(-0.7, 0.3, -0.7, 0.1, 0.34, 0.7, new THREE.MeshStandardMaterial({map: rep(oak("#9C7A5A"), 1, 1), roughness: 0.6})));
    const pts: P3[] = [[0.6, 0.32, -0.6]]; for (let i = 0; i < 5; i++) { const z = -0.6 + i * 0.3; pts.push([i % 2 ? 0.15 : 0.6, 0.32, z], [i % 2 ? 0.15 : 0.6, 0.32, z + 0.3]); }
    const f = flowPipe(plumb(pts, 0.1), 0.025, new THREE.Color("#FF5C3A"), {density: 2.5}); g.add(f.group);
    out.push({group: g, fx: [], label: "Warm floors"}); (g as any).flow = f; }
  return out;
}
export {buildAvitor, buildTank};
