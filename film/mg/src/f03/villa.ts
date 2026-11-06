/* Film 03 (villas and gated communities) assets, all new: a modern two-storey glass villa you can see into without
   cutting it open (pool, deck, lawn, trees, a side service yard with AVITOR and its tank), a lighter villa for the
   community, a clubhouse with pool and gym, streets, product vignettes, and a blueprint (line-drawing) look. */
import * as THREE from "three";
import {C, M, box, slab, cyl, sphere, tube, plumb, radial, contactShadow, prepFade, glow, V} from "../world/kit";
import {particles, stream, hash, flowPipe, Flow, Particles} from "../world/fx";
import {oak, stone, plaster, grass} from "../world/tex";
import {buildAvitor, buildTank, buildCassette, Avitor, Tank} from "../f02/gear";

type P3 = [number, number, number];
const rep = (t: THREE.Texture, rx: number, ry: number) => { const c = t.clone(); c.repeat.set(rx, ry); c.needsUpdate = true; return c; };
export const lit = (c: string, k = 1) => new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(k), toneMapped: false});
const glassM = (o = 0.12) => { const m = M.glass(); m.opacity = o; return m; };

export function tree(g: THREE.Group, x: number, z: number, s = 1, tone = "#3E5A3C", lod = 3) {
  const trunk = cyl(0.09 * s, 2.2 * s, M.paint("#4A3A2C", 0.9), x, 1.1 * s, z, 10, 0.06 * s); g.add(trunk);
  for (let i = 0; i < (lod < 3 ? 9 : 16); i++) {
    const a = hash(i, x + z) * 6.28, r = (0.3 + 0.6 * hash(i, 3)) * s, y = (1.9 + 1.1 * hash(i, 5)) * s;
    const lf = new THREE.MeshStandardMaterial({color: new THREE.Color(tone).offsetHSL(0.01 * (hash(i, 9) - 0.5), 0.05 * (hash(i, 8) - 0.5), 0.06 * (hash(i, 4) - 0.5)), roughness: 0.9});
    const m = new THREE.Mesh(new THREE.IcosahedronGeometry((0.45 + 0.32 * hash(i, 7)) * s * (lod < 3 ? 1.25 : 1), lod), lf); m.scale.y = 0.8;
    m.position.set(x + Math.cos(a) * r, y, z + Math.sin(a) * r); m.castShadow = true; m.userData.noBP = true; g.add(m);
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


/* ---------------------------------------------------------------- a lived-in interior, so the glass never shows an empty box */
function potPlant(g: THREE.Group, x: number, y: number, z: number, s = 1) {
  g.add(cyl(0.18 * s, 0.4 * s, M.paint("#3A3632", 0.7), x, y + 0.2 * s, z, 20, 0.22 * s));
  const lf = new THREE.MeshStandardMaterial({color: "#3F5E3E", roughness: 0.9});
  for (let i = 0; i < 9; i++) { const a = hash(i, x * 7 + z) * 6.28, r = 0.15 * s * hash(i, 2);
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.16 * s, 12, 8), lf); m.scale.set(0.6, 1.5, 0.35); m.position.set(x + Math.cos(a) * r, y + (0.55 + 0.5 * hash(i, 4)) * s, z + Math.sin(a) * r);
    m.rotation.set(hash(i, 5) - 0.5, a, hash(i, 6) - 0.5); g.add(m); }
}
function art(g: THREE.Group, x: number, y: number, z: number, w: number, h: number, ry: number, tone: string) {
  const p = new THREE.Group(); p.position.set(x, y, z); p.rotation.y = ry;
  p.add(box(w + 0.06, h + 0.06, 0.03, M.paint("#1E1C1A", 0.5), 0, 0, 0), box(w, h, 0.035, M.paint(tone, 0.8), 0, 0, 0.005));
  g.add(p);
}
function curtain(g: THREE.Group, x0: number, x1: number, y0: number, y1: number, z: number, c = "#D9D0C2") {
  const m = M.fabric(c);
  for (let x = x0; x < x1 - 0.01; x += 0.12) g.add(box(0.1, y1 - y0, 0.06, m, x + 0.06, (y0 + y1) / 2, z + 0.03 * Math.sin(x * 9), 0.03));
}
function downlights(g: THREE.Group, xs: number[], zs: number[], y: number) {
  const m = lit("#FFE2B8", 1.2);
  for (const x of xs) for (const z of zs) { const d = new THREE.Mesh(new THREE.CircleGeometry(0.06, 16), m); d.rotation.x = Math.PI / 2; d.position.set(x, y, z); g.add(glow(d)); }
}
function furnish(sh: THREE.Group) {
  const walnut = M.oak("#5C4430"), dark = M.anthracite();
  // a false ceiling under the first-floor slab, with downlights and a warm cove
  sh.add(slab(-7.3, 3.55, -4.9, 4.3, 3.6, 2.9, M.paint("#EDEAE4", 0.9)));
  downlights(sh, [-6.2, -4.6, -3.0, -1.2, 0.6, 2.4, 3.8], [-3.8, -1.6, 0.6, 2.2], 3.548);
  sh.add(glow(slab(-7.25, 3.5, 2.75, 4.25, 3.54, 2.8, lit("#FFC98A", 0.6))));
  // living: an L sofa facing a TV wall on the stone side, armchairs, rug, lamp, shelves, art, plants, curtains
  sh.add(box(0.95, 0.42, 2.6, M.fabric("#8C8478"), -3.25, 0.71, 0.9, 0.08), box(0.2, 0.5, 2.6, M.fabric("#8C8478"), -2.85, 1.0, 0.9, 0.07));
  for (const z of [-1.4, 2.6]) sh.add(box(0.85, 0.75, 0.85, M.fabric("#5D5146"), -5.8, 0.88, z, 0.12));
  sh.add(box(0.12, 1.2, 2.6, dark, -7.24, 1.9, 0.6, 0.02), box(0.03, 0.85, 1.5, M.paint("#0B0C0E", 0.2), -7.17, 1.95, 0.6));
  sh.add(box(0.5, 0.45, 3.2, walnut, -7.0, 0.73, 0.6, 0.03));
  sh.add(cyl(0.02, 1.6, M.dark(), -3.1, 1.3, 2.7, 8), cyl(0.2, 0.3, M.fabric("#EDE3D1"), -3.1, 2.15, 2.7, 24, 0.14));
  sh.add(glow(sphere(0.07, lit("#FFD9A0", 1.2), -3.1, 2.1, 2.7)));
  // bedroom 4, on the ground floor: walls, a door gap, a bed, a side table
  const pw = new THREE.MeshStandardMaterial({map: rep(plaster("#DCD4C8"), 2, 1), roughness: 0.92});
  sh.add(slab(-5.0, 0.5, -4.9, -4.88, 3.55, -2.4, pw), slab(-7.3, 0.5, -2.52, -6.0, 3.55, -2.4, pw), slab(-5.3, 0.5, -2.52, -4.88, 3.55, -2.4, pw));
  bed(sh, -6.1, -3.75, Math.PI / 2); sh.add(box(0.45, 0.5, 0.4, walnut, -6.1, 0.75, -4.6, 0.03));
  art(sh, -1.6, 2.2, -4.86, 0.9, 1.2, 0, "#3F5B66");
  potPlant(sh, -6.9, 0.5, 2.5, 1.3); potPlant(sh, -0.5, 0.5, 2.5, 1.0); potPlant(sh, 4.0, 0.5, 2.4, 1.1);
  curtain(sh, -7.3, -6.2, 0.55, 3.5, 2.82); curtain(sh, 3.2, 4.3, 0.55, 3.5, 2.82);
  // a pooja niche: a lit alcove with a brass lamp in the back wall
  sh.add(slab(-4.7, 0.5, -4.9, -3.7, 2.3, -4.6, M.oak("#7A5236")), glow(slab(-4.55, 1.0, -4.62, -3.85, 1.9, -4.6, lit("#FFB869", 0.9))));
  sh.add(glow(sphere(0.04, lit("#FFC46B", 2.4), -4.2, 1.05, -4.5)));
  // the stair to the first floor, along the back wall, with a glass rail
  for (let i = 0; i < 16; i++) sh.add(box(1.1, 0.06, 0.32, walnut, -2.0 + i * 0.0, 0.53 + i * 0.225, -4.6 + 0.0, 0.01).translateX(0)), sh.children[sh.children.length - 1].position.set(-2.1 + i * 0.27, 0.53 + i * 0.225, -4.35);
  const rail = M.glass(); rail.opacity = 0.15; sh.add(slab(-2.1, 0.6, -3.79, 2.3, 4.4, -3.77, rail));
  // dining sideboard, kitchen uppers, a tall fridge, a hob and a hood
  sh.add(box(2.0, 0.8, 0.45, walnut, -1.2, 0.9, -2.2, 0.03));
  sh.add(slab(0.4, 2.0, -4.9, 4.3, 2.75, -4.55, M.paint("#2E2F33", 0.5)), slab(4.0, 0.5, -4.5, 4.3, 2.75, -3.3, M.steel()));
  sh.add(box(0.8, 0.04, 0.5, M.paint("#111214", 0.2), 2.6, 1.5, -1.4), box(0.9, 0.5, 0.5, M.steel(), 2.6, 2.6, -1.4, 0.03));
  for (const x of [1.4, 2.0, 3.0]) sh.add(cyl(0.18, 0.75, M.fabric("#2B2D33"), x, 0.88, -0.75, 20));
  // first floor: wardrobes, side tables and lamps, rugs, an armchair, curtains, a feature wall per room
  for (const [cx, x0, x1] of [[-2.9, -5.0, -0.8], [1.3, -0.8, 3.4], [5.45, 3.4, 7.3]]) {
    sh.add(slab(x0 + 0.1, 4.1, -3.45, x1 - 0.1, 6.6, -3.3, M.paint(cx < 0 ? "#6C5A4A" : cx < 4 ? "#4F5D63" : "#7A6A57", 0.8)));
    for (const s of [-1, 1]) { sh.add(box(0.5, 0.5, 0.45, walnut, cx + s * 1.25, 4.35, -2.95, 0.03)); sh.add(cyl(0.13, 0.25, M.fabric("#EDE3D1"), cx + s * 1.25, 4.85, -2.95, 20, 0.09)); sh.add(glow(sphere(0.05, lit("#FFD9A0", 1.2), cx + s * 1.25, 4.82, -2.95))); }
    sh.add(slab(cx - 1.4, 4.1, -2.9, cx + 1.4, 4.12, -0.2, M.fabric("#8A7A66")));
    sh.add(box(0.8, 0.72, 0.8, M.fabric("#5D5146"), x1 - 0.7, 4.46, 1.3, 0.12));
    potPlant(sh, x0 + 0.4, 4.1, 1.6, 0.9);
    curtain(sh, x0 + 0.1, x0 + 0.9, 4.15, 7.0, 1.95);
    downlights(sh, [cx - 1, cx + 1], [-1.6, 0.8], 7.15);
  }
}

/* ---------------------------------------------------------------- the land: lawn, beds, paths, compound wall, gate, car porch,
   the street and the neighbours, so the villa never sits in a void */
function landscape(g: THREE.Group) {
  const lawnTex = rep(grass(), 10, 10);
  const lawnM = new THREE.MeshStandardMaterial({map: lawnTex, color: "#7E9A68", roughness: 1});
  const wide = new THREE.Mesh(new THREE.CircleGeometry(160, 64), new THREE.MeshStandardMaterial({map: rep(grass(), 60, 60), color: "#6E8A5C", roughness: 1}));
  wide.rotation.x = -Math.PI / 2; wide.position.y = -0.03; wide.receiveShadow = true; g.add(wide);
  const wallM = new THREE.MeshStandardMaterial({map: rep(plaster("#CFC6B8"), 12, 1), roughness: 0.92}), cap = M.paint("#ECEAE5", 0.8);
  // compound wall with a gate on the street side (z = 11.6)
  g.add(slab(-11.6, 0, 11.4, 4.5, 1.7, 11.7, wallM), slab(8.6, 0, 11.4, 11.6, 1.7, 11.7, wallM));
  g.add(slab(-11.6, 1.7, 11.35, 4.5, 1.78, 11.75, cap), slab(8.6, 1.7, 11.35, 11.6, 1.78, 11.75, cap));
  for (let i = 0; i < 18; i++) g.add(slab(4.6 + i * 0.22, 0.05, 11.5, 4.64 + i * 0.22, 1.6, 11.56, M.anthracite()));
  g.add(slab(-11.6, 0, -11.8, -11.3, 1.7, 11.7, wallM), slab(11.3, 0, -11.8, 11.6, 1.7, 11.7, wallM), slab(-11.6, 0, -11.8, 11.6, 1.7, -11.5, wallM));
  g.add(glow(sphere(0.08, lit("#FFD9A6", 1.6), 4.4, 1.95, 11.55)), glow(sphere(0.08, lit("#FFD9A6", 1.6), 8.8, 1.95, 11.55)));
  // car porch: a slim canopy on two steel posts over the drive
  g.add(slab(6.3, 2.9, 4.0, 10.6, 3.05, 9.0, M.paint("#ECEAE5", 0.8)));
  for (const x of [10.4]) for (const z of [4.3, 8.7]) g.add(cyl(0.06, 2.9, M.anthracite(), x, 1.45, z, 12));
  // a stepping-stone path from the gate to the door, flower beds along the walls, low shrubs
  for (let i = 0; i < 6; i++) g.add(slab(4.3 - i * 0.0, 0.0, 10.6 - i * 1.0, 5.2, 0.05, 10.0 - i * 1.0, M.stone("#9A948A")));
  const bed = M.paint("#3B2E25", 1);
  g.add(slab(-11.2, 0, 10.4, -8.5, 0.12, 11.3, bed), slab(-11.2, 0, -11.3, -10.3, 0.12, 9.0, bed));
  const fl = ["#C9536B", "#E7C15A", "#F2EEE6", "#B9578E"];
  for (let i = 0; i < 70; i++) { const x = -11.0 + (i % 10) * 0.28 + 0.1 * hash(i, 1), z = i < 40 ? 10.5 + 0.7 * hash(i, 2) : -11 + 20 * hash(i, 3);
    const xx = i < 40 ? x : -11.0 + 0.6 * hash(i, 4);
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.09 + 0.06 * hash(i, 5), 10, 8), new THREE.MeshStandardMaterial({color: i % 3 ? "#3F6B3C" : fl[i % 4], roughness: 0.9})); m.position.set(xx, 0.2, z); g.add(m); }
  for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.45, 16, 12), new THREE.MeshStandardMaterial({color: "#3A5A3A", roughness: 0.95})); m.scale.y = 0.75;
    m.position.set(-10.6 + i * 1.05, 0.32, -11.0); g.add(m); }
  // the street outside the gate, kerbs, streetlights, avenue trees, and the neighbours on both sides and across
  g.add(slab(-90, 0, 12.0, 90, 0.03, 19.0, M.paint("#3A3B3E", 0.95)), slab(-90, 0, 11.8, 90, 0.12, 12.1, M.paint("#8C877E", 0.9)), slab(-90, 0, 18.9, 90, 0.12, 19.2, M.paint("#8C877E", 0.9)));
  g.add(slab(-90, 0, 12.1, 90, 0.04, 13.2, M.stone("#8A8378")));
  for (let x = -60; x <= 60; x += 12) { g.add(cyl(0.06, 4.6, M.dark(), x, 2.3, 12.6, 8)); g.add(glow(sphere(0.15, lit("#FFD9A6", 1.4), x, 4.6, 12.6))); tree(g, x + 6, 12.7, 0.9); }
  for (const [x, z, ry, k] of [[-26, 0, 0, 1], [26, 0, 0, 2], [-26, 34, Math.PI, 3], [0, 34, Math.PI, 4], [26, 34, Math.PI, 5], [-52, 0, 0, 6], [52, 0, 0, 7]] as [number, number, number, number][]) {
    const v = buildMiniVilla(k); v.group.position.set(x, 0, z); v.group.rotation.y = ry; v.group.scale.setScalar(1.15); g.add(v.group);
    g.add(slab(x - 11.5, 0, z + (ry ? -11.7 : 11.4), x + 11.5, 1.6, z + (ry ? -11.4 : 11.7), wallM));
  }
  return lawnM;
}

/* ---------------------------------------------------------------- the villa */
export type Zone = {name: string; light: THREE.PointLight; cas: THREE.Vector3[]; tint: THREE.MeshBasicMaterial; c: THREE.Vector3};
export type Villa = {
  group: THREE.Group; unit: Avitor; tank: Tank; zones: Zone[]; pool: THREE.MeshStandardMaterial; poolSteam: Particles; showers: Particles[]; steam: Particles[];
  flows: {k: "sup" | "ret" | "hot"; f: Flow}[]; pipes: THREE.Group; floorLoop: Flow; lawn: THREE.MeshStandardMaterial; ghost: THREE.Mesh[]; windows: THREE.MeshBasicMaterial;
  shell: THREE.Group; land: THREE.Group;
};
export function buildVilla(): Villa {
  const g = new THREE.Group(), shell = new THREE.Group(); g.add(shell);
  const land = new THREE.Group(); g.add(land);
  const lawn = landscape(land); lawn.transparent = true;
  const lp = new THREE.Mesh(new THREE.PlaneGeometry(22.6, 23.0), lawn); lp.rotation.x = -Math.PI / 2; lp.position.set(0, 0.005, -0.05); lp.receiveShadow = true; g.add(lp);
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
  const i0 = shell.children.length;                // everything from here to furnish() is the interior: it stays solid in the x-ray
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
  furnish(shell);
  for (let i = i0; i < shell.children.length; i++) shell.children[i].traverse((o) => (o.userData.interior = true));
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
  for (const [x, z, k] of [[-9.6, 3.0, 1.2], [9.6, -8.5, 1.0], [-6.0, -9.6, 1.1], [0.5, -9.8, 0.9]] as P3[]) tree(shell, x, z, k, "#41603F");
  const sideWin = lit("#FFC98A", 0.5), frameM = M.anthracite();
  for (const [x0, y0, x1, y1] of [[-6.6, 1.0, -5.2, 3.0], [-3.8, 1.0, -2.6, 3.0], [-4.4, 4.8, -3.0, 6.6], [4.6, 4.8, 6.4, 6.6]]) {
    shell.add(slab(x0 - 0.05, y0 - 0.05, y0 > 4 ? -5.66 : -5.26, x1 + 0.05, y1 + 0.05, y0 > 4 ? -5.62 : -5.22, frameM));
    const w = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, y1 - y0), sideWin); w.rotation.y = Math.PI; w.position.set((x0 + x1) / 2, (y0 + y1) / 2, y0 > 4 ? -5.67 : -5.27); shell.add(w); }
  for (const [z0, z1] of [[-3.6, -1.6], [0.0, 2.0]]) { shell.add(slab(4.6, 1.0, z0, 4.65, 3.0, z1, frameM)); const w = new THREE.Mesh(new THREE.PlaneGeometry(z1 - z0, 2.0), sideWin); w.rotation.y = Math.PI / 2; w.position.set(4.66, 2.0, (z0 + z1) / 2); shell.add(w); }
  // the staff room and utility: a small single-storey annex at the back, by the service yard
  shell.add(slab(4.8, 0, -9.4, 9.0, 2.9, -6.4, render), slab(4.6, 2.9, -9.6, 9.2, 3.05, -6.2, M.paint("#ECEAE5", 0.8)));
  shell.add(slab(5.4, 0.9, -6.39, 6.6, 2.2, -6.35, sideWin), slab(7.2, 0.05, -6.39, 8.2, 2.2, -6.35, M.oak("#6E4F37")));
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
  run("sup", [[-4.6, 3.64, -2.6], [-6.1, 3.64, -2.6], [-6.1, 3.64, -3.7], [-6.1, 3.58, -3.7]]);          // bedroom 4
  run("ret", [[1.4, 3.64, -2.4], [-6.25, 3.64, -2.4], [-6.25, 3.64, -3.7], [-6.25, 3.58, -3.7]]);
  { const c4 = buildCassette(); c4.group.position.set(-6.17, 3.55, -3.7); shell.add(c4.group); }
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
  return {group: g, unit, tank, zones, pool, poolSteam, showers: [...showers, tap], steam, flows, pipes, floorLoop, lawn, ghost, windows, shell, land};
}

/* ---------------------------------------------------------------- a community villa (seen from the air): real architecture, not boxes.
   L-shaped ground floor, a set-back first floor with a balcony, a roof terrace with a pergola, sloped tile roofs on half
   of them, framed windows on every side, a compound wall with a gate, a car porch, a lawn, trees, AVITOR + tank in the side yard. */
export type MiniVilla = {group: THREE.Group; win: THREE.MeshBasicMaterial; pool: THREE.MeshStandardMaterial; unit: THREE.Group; ring: THREE.Mesh};
/* stand-ins for AVITOR and its tank when they are tens of metres away: same size and look, a fraction of the parts */
const PROXY = {panel: new THREE.MeshStandardMaterial({color: "#E6E4DF", roughness: 0.4}), dark: new THREE.MeshStandardMaterial({color: "#111216", roughness: 0.5}),
  red: new THREE.MeshStandardMaterial({color: "#C8142B", roughness: 0.5})};
export function proxyAvitor() {
  const g = new THREE.Group();
  g.add(box(1.0, 1.24, 0.46, PROXY.panel, 0, 0.68, 0, 0.02));
  const d = new THREE.Mesh(new THREE.CircleGeometry(0.27, 24), PROXY.dark); d.position.set(0, 0.96, 0.232); g.add(d);
  return g;
}
export function proxyTank() {
  const g = new THREE.Group();
  g.add(cyl(0.3, 1.05, PROXY.panel, 0, 0.6, 0, 20), cyl(0.305, 0.07, PROXY.red, 0, 0.95, 0, 20));
  return g;
}
function winGrid(g: THREE.Group, face: "x" | "z", at: number, a0: number, a1: number, y0: number, y1: number, n: number, mat: THREE.Material, frame: THREE.Material, out = 1) {
  const step = (a1 - a0) / n;
  for (let i = 0; i < n; i++) {
    const c0 = a0 + i * step + step * 0.18, c1 = a0 + (i + 1) * step - step * 0.18;
    if (face === "z") { g.add(slab(c0 - 0.06, y0 - 0.06, at, c1 + 0.06, y1 + 0.06, at + 0.05 * out, frame)); g.add(slab(c0, y0, at + 0.05 * out, c1, y1, at + 0.06 * out, mat)); }
    else { g.add(slab(at, y0 - 0.06, c0 - 0.06, at + 0.05 * out, y1 + 0.06, c1 + 0.06, frame)); g.add(slab(at + 0.05 * out, y0, c0, at + 0.06 * out, y1, c1, mat)); }
  }
}
function tileRoof(g: THREE.Group, x0: number, x1: number, z0: number, z1: number, y: number, rise: number, mat: THREE.Material) {
  const w = x1 - x0, d = z1 - z0, slope = Math.hypot(d / 2, rise), ang = Math.atan2(rise, d / 2);
  for (const s of [-1, 1]) { const p = box(w + 0.5, 0.12, slope + 0.35, mat, (x0 + x1) / 2, y + rise / 2, (z0 + z1) / 2 + s * d / 4); p.rotation.x = s * ang; g.add(p); }
  const gable = new THREE.Shape(); gable.moveTo(-d / 2, 0); gable.lineTo(d / 2, 0); gable.lineTo(0, rise); gable.lineTo(-d / 2, 0);
  for (const x of [x0, x1]) { const m = new THREE.Mesh(new THREE.ExtrudeGeometry(gable, {depth: 0.12, bevelEnabled: false}), M.paint("#E8E2D8", 0.9)); m.rotation.y = -Math.PI / 2; m.position.set(x + (x === x0 ? 0.12 : 0), y, (z0 + z1) / 2); m.castShadow = true; g.add(m); }
}
export function buildMiniVilla(seed: number): MiniVilla {
  const g = new THREE.Group();
  const v = hash(seed, 3), pitched = hash(seed, 9) > 0.45;
  const tones = ["#EDE7DD", "#E2D7C7", "#D8D1C7", "#EFEAE2"];
  const render = new THREE.MeshStandardMaterial({map: rep(plaster(tones[seed % 4]), 2, 1), roughness: 0.9});
  const accent = hash(seed, 5) > 0.5 ? M.timber("#7A5236") : M.stone("#8A8378");
  const frame = M.anthracite(), white = M.paint("#F1EEE8", 0.8);
  const tile = M.paint(hash(seed, 6) > 0.5 ? "#8C4A36" : "#5E4A44", 0.75);
  const win = lit("#FFC98A", 0.7);
  // plot: lawn, a compound wall with a gate, the drive and a car porch
  g.add(slab(-6.6, 0, -6.2, 6.6, 0.02, 6.2, new THREE.MeshStandardMaterial({map: rep(grass(), 3, 3), color: "#7E9A68", roughness: 1})));
  const wallM = new THREE.MeshStandardMaterial({map: rep(plaster("#CFC6B8"), 4, 1), roughness: 0.92});
  g.add(slab(-6.6, 0, 5.95, 1.6, 1.2, 6.2, wallM), slab(4.6, 0, 5.95, 6.6, 1.2, 6.2, wallM), slab(-6.6, 0, -6.2, -6.35, 1.2, 6.2, wallM), slab(6.35, 0, -6.2, 6.6, 1.2, 6.2, wallM), slab(-6.6, 0, -6.2, 6.6, 1.2, -5.95, wallM));
  for (let i = 0; i < 12; i++) g.add(slab(1.7 + i * 0.24, 0.05, 6.0, 1.74 + i * 0.24, 1.1, 6.05, frame));
  g.add(slab(1.7, 0.02, 1.8, 4.5, 0.05, 6.0, M.paint("#6E6A64", 0.9)));
  g.add(slab(1.6, 2.6, 1.9, 4.6, 2.72, 4.9, white)); for (const z of [2.1, 4.7]) g.add(cyl(0.05, 2.6, frame, 4.4, 1.3, z, 10));
  // ground floor: main block + a wing (an L), stone or timber feature, framed glass on every side
  g.add(slab(-5.4, 0, -4.4, 1.4, 3.2, 1.8, render), slab(-5.4, 0, 1.8, -2.4, 3.2, 3.6, render));
  g.add(slab(-5.45, 0, 1.8, -5.3, 3.2, 3.62, accent));
  winGrid(g, "z", 1.8, -2.2, 1.3, 0.5, 2.7, 3, win, frame); winGrid(g, "z", 3.6, -5.1, -2.6, 0.6, 2.6, 2, win, frame);
  winGrid(g, "x", 1.4, -4.0, 1.4, 0.8, 2.5, 3, win, frame); winGrid(g, "x", -5.4, -4.0, 1.4, 0.9, 2.4, 3, win, frame, -1); winGrid(g, "z", -4.4, -5.0, 1.0, 1.0, 2.4, 3, win, frame, -1);
  g.add(slab(-5.6, 3.2, -4.6, 1.6, 3.4, 3.8, white));
  // first floor, set back: a balcony with a glass rail, framed windows all round
  const fx0 = -4.8 + v * 0.6, fx1 = 0.8 + v * 0.6;
  g.add(slab(fx0, 3.4, -4.0, fx1, 6.3, 0.9, render));
  winGrid(g, "z", 0.9, fx0 + 0.3, fx1 - 0.3, 3.9, 5.9, 3, win, frame); winGrid(g, "x", fx1, -3.6, 0.6, 4.1, 5.7, 2, win, frame); winGrid(g, "x", fx0, -3.6, 0.6, 4.1, 5.7, 2, win, frame, -1);
  winGrid(g, "z", -4.0, fx0 + 0.3, fx1 - 0.3, 4.2, 5.6, 3, win, frame, -1);
  g.add(slab(fx0 - 0.2, 3.4, 0.9, fx1 + 0.2, 3.55, 2.2, white));
  const rail = M.glass(); rail.opacity = 0.2; g.add(slab(fx0 - 0.2, 3.55, 2.15, fx1 + 0.2, 4.5, 2.2, rail));
  for (let i = 0; i < 6; i++) g.add(slab(fx1 - 0.15 - i * 0.18, 3.6, 0.92, fx1 - 0.11 - i * 0.18, 6.2, 1.02, accent));
  if (pitched) tileRoof(g, fx0 - 0.3, fx1 + 0.3, -4.4, 1.3, 6.3, 1.7, tile);
  else {
    g.add(slab(fx0 - 0.35, 6.3, -4.35, fx1 + 0.35, 6.5, 1.25, white), slab(fx0 - 0.35, 6.5, -4.35, fx1 + 0.35, 6.85, -4.2, white), slab(fx0 - 0.35, 6.5, 1.1, fx1 + 0.35, 6.85, 1.25, white));
    for (let i = 0; i < 7; i++) g.add(slab(fx0 + 0.3 + i * 0.6, 6.5, -1.0, fx0 + 0.36 + i * 0.6, 6.58, 0.9, M.timber("#7A5236")));     // a pergola over the roof terrace
  }
  // the terrace on the ground-floor roof: a parapet, two loungers, planters
  g.add(slab(fx1 + 0.1, 3.4, -4.4, 1.6, 3.9, -4.25, white), slab(1.45, 3.4, -4.4, 1.6, 3.9, 3.8, white));
  for (const z of [-2.5, -1.2]) g.add(box(0.55, 0.25, 1.4, M.fabric("#B7AA98"), 1.0, 3.55, z, 0.05));
  // pool (on most), trees, AVITOR + tank in the side yard
  const pool = new THREE.MeshStandardMaterial({color: "#0F4F5C", emissive: new THREE.Color("#167C93"), emissiveIntensity: 0.6, roughness: 0.1});
  if (hash(seed, 11) > 0.25) { g.add(slab(-5.8, 0, 4.0, -0.6, 0.22, 5.7, M.stone("#9A948A")), slab(-5.5, 0, 4.25, -0.9, 0.24, 5.45, pool)); }
  tree(g, 5.6, -4.8, 0.8, "#3E5A3C", 2); tree(g, -6.0, 5.4, 0.7, "#36503A", 2); tree(g, 5.4, 4.8, 0.6, "#3E5A3C", 2);
  const unit = proxyAvitor(); unit.position.set(4.9, 0, -2.6); unit.rotation.y = -Math.PI / 2; g.add(unit);
  const tk = proxyTank(); tk.position.set(4.9, 0, -0.9); g.add(tk);
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.9, 1.0, 48), new THREE.MeshBasicMaterial({color: "#3DE0A8", transparent: true, opacity: 0, toneMapped: false, depthWrite: false}));
  ring.rotation.x = -Math.PI / 2; ring.position.set(4.9, 0.05, -2.6); g.add(ring);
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
/* township pieces are injected by props.ts (avoids a circular import) */
export const extra: {rows: (n: number) => THREE.Group; tower: (f: number) => {group: THREE.Group; H: number}} = {rows: () => new THREE.Group(), tower: () => ({group: new THREE.Group(), H: 0})};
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
  // the township beyond the villas: a road, terraces of row houses, and apartment towers (one AVITOR per flat, in the shaft)
  g.add(slab(-70, 0, -47.2, 90, 0.03, -42.8, road), slab(55.8, 0, -60, 60.2, 0.03, 50, road));
  const terraces: THREE.Group[] = [];
  for (const x of [-36, -4, 28]) { const r = extra.rows(5); r.position.set(x, 0, -55); g.add(r); terraces.push(r); }
  const towers: THREE.Group[] = [];
  for (const z of [-28, 0, 28]) { const t = extra.tower(14); t.group.position.set(72, 0, z); t.group.rotation.y = -Math.PI / 2; g.add(t.group); towers.push(t.group); }
  return {group: g, villas, club, rows: terraces, towers};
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
