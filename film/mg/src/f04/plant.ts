/* Film 04 (factories) world: a real-looking portal-frame factory shed with its office block and loading dock, the old way
   (an air-cooled chiller on a plinth, a boiler house with its stack), the inside of the plant (process tanks, a line, a wash
   bay, an air handler, a clean room, a canteen and showers), AVITOR's yard with one tank and the pipework, the machine's
   cycle as a cut-open diagram, an energy meter, a diesel genset, and an industrial estate of twelve plants.
   Every mesh carries userData.heat (0 = 0 °C ... 1 = 70 °C+) for the thermal camera view. */
import * as THREE from "three";
import {M, box, slab, cyl, sphere, tube, plumb, contactShadow, prepFade, glow, V} from "../world/kit";
import {particles, hash, flowPipe, Flow, Particles} from "../world/fx";
import {buildAvitor, buildTank, buildVRF} from "../f02/gear";

export const HEAT = {cold: 0.1, chilled: 0.12, amb: 0.42, warm: 0.5, hot: 0.8, fire: 1.0};
export function setHeat(o: THREE.Object3D, h: number) { o.traverse((c) => { (c as any).userData.heat = h; }); return o; }
const lit = (c: string, k = 1) => new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(k), toneMapped: false});
const metal = (c: string, r = 0.45) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: 0.55});
const paint = (c: string, r = 0.7) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: 0.05});

/* ---------------------------------------------------------------- a portal-frame shed: ribbed cladding, a pitched roof
   with a ridge vent, gutters, columns showing at the cut edge. Origin at floor centre; length along X, depth along Z. */
export type Shed = {group: THREE.Group; roof: THREE.Group; front: THREE.Group; body: THREE.Group; fade: (o: number) => void};
export function buildShed(L: number, D: number, H: number, rise: number, wall = "#B9BDBF", roofC = "#8E9396", seed = 1): Shed {
  const g = new THREE.Group(), body = new THREE.Group(), roof = new THREE.Group(), front = new THREE.Group();
  g.add(body, roof, front);
  const wm = metal(wall, 0.55), dark = paint("#3B3F42", 0.8), trim = paint("#2A2D30", 0.6);
  body.add(slab(-L / 2, 0, -D / 2, L / 2, 0.25, D / 2, M.stone("#5E5F5C"), 0.0));                        // plinth/floor slab
  // back and side walls with vertical ribs (the cladding reads as metal sheet, not a box)
  body.add(slab(-L / 2, 0.25, -D / 2, L / 2, H, -D / 2 + 0.08, wm));
  for (const sx of [-1, 1]) body.add(slab(sx * L / 2 - (sx > 0 ? 0.08 : 0), 0.25, -D / 2, sx * L / 2 + (sx > 0 ? 0 : 0.08), H, D / 2, wm));
  for (const sx of [-1, 1]) { // gable triangles
    const s = new THREE.Shape(); s.moveTo(-D / 2, 0); s.lineTo(D / 2, 0); s.lineTo(0, rise); s.closePath();
    const m = new THREE.Mesh(new THREE.ExtrudeGeometry(s, {depth: 0.08, bevelEnabled: false}), wm); m.rotation.y = Math.PI / 2; m.position.set(sx * L / 2 - 0.04, H, 0); m.castShadow = true; body.add(m);
  }
  for (let x = -L / 2 + 0.6; x < L / 2; x += 0.6) body.add(box(0.05, H - 0.3, 0.05, wm, x, 0.25 + (H - 0.3) / 2, -D / 2 - 0.02, 0));
  for (const sx of [-1, 1]) for (let z = -D / 2 + 0.6; z < D / 2; z += 0.6) body.add(box(0.05, H - 0.3, 0.05, wm, sx * (L / 2 + 0.02), 0.25 + (H - 0.3) / 2, z, 0));
  // columns + rafters inside (seen when the roof is cut away)
  const steel = paint("#5A6A7A", 0.5);
  for (let x = -L / 2 + 0.2; x <= L / 2 - 0.1; x += L / Math.max(2, Math.round(L / 6))) {
    for (const sz of [-1, 1]) body.add(box(0.3, H, 0.3, steel, x, H / 2, sz * (D / 2 - 0.3), 0));
    const rl = Math.hypot(D / 2, rise);
    for (const sz of [-1, 1]) { const r = box(0.22, 0.4, rl, steel, x, H + rise / 2, sz * D / 4, 0); r.rotation.x = sz * Math.atan2(rise, D / 2); body.add(r); }
  }
  // front wall: dock shutters, a door, a strip of high windows
  const wmF = metal(wall, 0.55);                                                                   // its own material: the front can be cut away alone
  front.add(slab(-L / 2, 0.25, D / 2 - 0.08, L / 2, H, D / 2, wmF));
  for (let x = -L / 2 + 0.6; x < L / 2; x += 0.6) front.add(box(0.05, H - 0.3, 0.05, wmF, x, 0.25 + (H - 0.3) / 2, D / 2 + 0.02, 0));
  const nSh = Math.max(1, Math.round(L / 9));
  for (let i = 0; i < nSh; i++) { const x = -L / 2 + (i + 0.5) * (L / nSh);
    front.add(box(3.4, 3.8, 0.06, paint("#6E7579", 0.5), x, 0.25 + 1.9, D / 2 + 0.06, 0));
    for (let y = 0.5; y < 3.9; y += 0.18) front.add(box(3.4, 0.02, 0.02, dark, x, y, D / 2 + 0.1, 0));
    front.add(box(3.8, 0.12, 0.3, paint("#F2B705", 0.5), x, 4.2, D / 2 + 0.15, 0));             // the yellow lintel band (safety)
  }
  for (let x = -L / 2 + 1; x < L / 2 - 0.5; x += 1.6) front.add(box(1.3, 0.55, 0.05, lit("#FFD39A", 0.35 + 0.4 * hash(x * 7, seed)), x, H - 0.7, D / 2 + 0.05, 0));
  // pitched roof (two planes), a ridge vent, gutters
  const rl = Math.hypot(D / 2, rise) + 0.3;
  for (const sz of [-1, 1]) { const p = box(L + 0.5, 0.1, rl, metal(roofC, 0.5), 0, H + rise / 2, sz * D / 4, 0); p.rotation.x = sz * Math.atan2(rise, D / 2); roof.add(p);
    for (let x = -L / 2; x < L / 2; x += 0.5) { const rb = box(0.04, 0.05, rl, metal(roofC, 0.5), x, H + rise / 2 + 0.07, sz * D / 4, 0); rb.rotation.x = p.rotation.x; roof.add(rb); }
    roof.add(box(L + 0.5, 0.18, 0.22, trim, 0, H - 0.05, sz * (D / 2 + 0.15), 0)); }
  roof.add(box(L * 0.8, 0.5, 0.9, metal("#7C8285", 0.5), 0, H + rise + 0.25, 0, 0));
  g.add(contactShadow(L + 3, D + 3, 0.6));
  setHeat(g, HEAT.amb); setHeat(roof, 0.5);
  return {group: g, roof, front, body, fade: prepFade(g)};
}

/* ---------------------------------------------------------------- the hero plant */
export const HERO = {L: 28, D: 16, H: 7, rise: 1.6};
export const YARD = {chiller: V(17.4, 0, 2.6), unit: V(18.6, 0, -3.0), tank: V(16.4, 0, -5.6), boiler: V(-17.8, 0, -3.6)};
export const YS = 1.9;   // the yard unit and its tank are drawn at 1.9x (a 20 TR-class machine)
export type Hero = {
  shed: Shed; office: THREE.Group; inside: THREE.Group; insideFade: (o: number) => void;
  wash: Particles; showers: Particles; air: Particles; flowsC: Flow[]; flowsH: Flow[]; pipesG: THREE.Group; pipesFade: (o: number) => void;
  procTanks: THREE.Object3D[]; washBay: THREE.Object3D; ahu: THREE.Object3D; ahuReheat: THREE.Object3D;
  pins: Record<string, [number, number, number]>;
};
export function buildHero(): Hero {
  const {L, D, H, rise} = HERO;
  const shed = buildShed(L, D, H, rise, "#AEB3B5", "#878C8F", 3);
  // the office block in front: two floors, glass, a canopy and the name band
  const office = new THREE.Group(); shed.group.add(office);
  const oX0 = -L / 2, oX1 = -L / 2 + 9, oZ0 = D / 2, oZ1 = D / 2 + 5;
  office.add(slab(oX0, 0, oZ0, oX1, 6.4, oZ1, paint("#D8D6D0", 0.8)));
  for (const y of [0.9, 3.9]) office.add(slab(oX0 + 0.3, y, oZ1, oX1 - 0.3, y + 2.1, oZ1 + 0.06, new THREE.MeshPhysicalMaterial({color: "#1B2A33", roughness: 0.08, metalness: 0.3, clearcoat: 1})));
  for (const y of [0.9, 3.9]) for (let x = oX0 + 0.8; x < oX1 - 0.4; x += 1.1) office.add(box(0.05, 2.1, 0.08, paint("#2A2E31"), x, y + 1.05, oZ1 + 0.05, 0));
  office.add(box(9.2, 0.14, 2.0, paint("#2A2E31"), (oX0 + oX1) / 2, 3.2, oZ1 + 1.0, 0));
  office.add(box(4.2, 0.55, 0.08, lit("#F2B705", 0.9), (oX0 + oX1) / 2, 5.9, oZ1 + 0.06, 0));
  setHeat(office, 0.45);
  // ---- inside (seen with the roof and the front wall cut away)
  const inside = new THREE.Group(); shed.group.add(inside);
  const ss = metal("#C9CED1", 0.3), yel = paint("#F2B705", 0.5);
  // floor markings (yellow walkways)
  for (const z of [-1.0, 1.0]) inside.add(box(L - 1.5, 0.01, 0.12, yel, 0, 0.26, z, 0));
  // process: three jacketed tanks on legs with a gantry
  const procTanks: THREE.Object3D[] = [];
  for (const x of [-9.5, -6.8, -4.1]) { const tg = new THREE.Group(); tg.position.set(x, 0.25, -4.4);
    tg.add(cyl(1.0, 2.6, ss, 0, 2.3, 0, 40)); tg.add(cyl(1.0, 0.6, ss, 0, 0.75, 0, 40, 0.2)); tg.add(cyl(0.98, 0.2, ss, 0, 3.7, 0, 40, 0.5));
    for (const a of [0.6, 2.7, 4.8]) tg.add(box(0.08, 1.1, 0.08, ss, Math.cos(a) * 0.8, 0.55, Math.sin(a) * 0.8, 0));
    tg.add(cyl(1.04, 1.6, metal("#8FB6D6", 0.4), 0, 2.3, 0, 40));                                   // the cooling jacket band
    inside.add(tg); procTanks.push(tg); setHeat(tg, HEAT.chilled); }
  inside.add(box(8.2, 0.12, 1.2, yel, -6.8, 4.25, -4.4, 0));
  // a conveyor line with product
  inside.add(box(12, 0.12, 0.9, ss, -2.5, 1.0, 2.6, 0));
  for (let x = -8.2; x < 3.5; x += 1.4) inside.add(box(0.08, 0.9, 0.08, ss, x, 0.6, 2.6, 0));
  for (let x = -8; x < 3.5; x += 0.7) inside.add(box(0.35, 0.3, 0.35, paint("#C88B3A", 0.6), x, 1.22, 2.6, 0));
  // the wash bay: a stainless trough, a hose reel, a drain grating and a curtain
  const washBay = new THREE.Group(); washBay.position.set(8.5, 0.25, -5.2); inside.add(washBay);
  washBay.add(box(3.2, 0.9, 1.0, ss, 0, 0.45, 0, 0.02)); washBay.add(box(3.4, 0.02, 1.6, paint("#2E3134", 0.4), 0, 0.01, 1.2, 0));
  washBay.add(cyl(0.35, 0.18, paint("#C2352B", 0.5), 1.9, 1.4, -0.45, 24)); washBay.add(box(3.6, 2.6, 0.03, new THREE.MeshPhysicalMaterial({color: "#E8EEF2", transparent: true, opacity: 0.35, roughness: 0.2}), 0, 1.6, -0.6, 0));
  setHeat(washBay, 0.55);
  // the air handler on the back wall, with its duct and a reheat coil section
  const ahu = new THREE.Group(); ahu.position.set(0.8, 0.25, -6.9); inside.add(ahu);
  ahu.add(box(4.2, 2.0, 1.4, paint("#9AA3A8", 0.6), 0, 1.0, 0, 0.03)); ahu.add(box(4.6, 0.6, 0.6, metal("#B5BDC2", 0.4), 0.2, 6.15, 1.2, 0));
  ahu.add(box(0.6, 4.1, 0.6, metal("#B5BDC2", 0.4), 1.6, 4.05, 1.2, 0));     // duct rises in front of the pipe headers
  const ahuReheat = box(0.5, 1.6, 1.42, paint("#C2352B", 0.6), 1.6, 1.0, 0, 0.02); ahu.add(ahuReheat);
  setHeat(ahu, 0.2); setHeat(ahuReheat, 0.6);
  // the clean room: a glass box with a pass box and a gowned figure's bench
  const clean = new THREE.Group(); clean.position.set(9.5, 0.25, 3.2); inside.add(clean);
  const glass = new THREE.MeshPhysicalMaterial({color: "#DCEBF5", transparent: true, opacity: 0.28, roughness: 0.05, metalness: 0.1});
  clean.add(slab(-3.2, 0, -2.3, 3.2, 3.0, -2.25, glass)); clean.add(slab(-3.2, 0, 2.25, 3.2, 3.0, 2.3, glass));
  clean.add(slab(-3.2, 0, -2.3, -3.15, 3.0, 2.3, glass)); clean.add(slab(3.15, 0, -2.3, 3.2, 3.0, 2.3, glass));
  clean.add(slab(-3.2, 3.0, -2.3, 3.2, 3.08, 2.3, paint("#E9ECEE", 0.5)));
  for (const x of [-1.6, 0.6]) clean.add(box(1.6, 0.9, 0.8, ss, x, 0.45, -1.2, 0.02));
  setHeat(clean, 0.3);
  // canteen + showers at the left end
  const can = new THREE.Group(); can.position.set(-11.2, 0.25, 3.4); inside.add(can);
  for (const [x, z] of [[-1.3, -1.2], [1.0, -1.2], [-1.3, 1.0], [1.0, 1.0]]) { can.add(box(1.6, 0.06, 0.8, paint("#C9A27A", 0.6), x, 0.75, z, 0)); can.add(box(0.06, 0.75, 0.06, paint("#333"), x, 0.37, z, 0));
    for (const s of [-0.6, 0.6]) can.add(box(1.4, 0.05, 0.3, paint("#6B7378", 0.6), x, 0.45, z + s, 0)); }
  const sh = new THREE.Group(); sh.position.set(-11.6, 0.25, -1.9); inside.add(sh);
  for (let i = 0; i < 3; i++) { sh.add(box(1.0, 2.2, 0.05, paint("#CFD6DA", 0.5), -1.2 + i * 1.1, 1.1, -0.5, 0)); sh.add(cyl(0.08, 0.04, ss, -1.2 + i * 1.1, 2.1, -0.2, 16)); }
  setHeat(can, 0.45); setHeat(sh, 0.5);
  const insideFade = prepFade(inside);
  // ---- particles: hot water at the wash bay and the showers, air through the AHU (cooled, then reheated)
  const wash = particles(90, (i, t, o) => { const ph = (hash(i) + t * 1.2) % 1;
    o[0] = 8.5 + (hash(i, 1) - 0.5) * 2.6; o[1] = 0.25 + 1.7 - ph * 1.2; o[2] = -5.2 + (hash(i, 2) - 0.5) * 0.4;
    o[3] = 0.5 * (1 - ph); o[4] = 0.5; o[5] = 1.0; o[6] = 0.55; o[7] = 0.35; }, new THREE.Color("#FF8A5A"));
  const showers = particles(60, (i, t, o) => { const k = i % 3, ph = (hash(i) + t * 1.4) % 1;
    o[0] = -12.8 + k * 1.1 + (hash(i, 1) - 0.5) * 0.3; o[1] = 2.3 - ph * 2.0; o[2] = -1.9 + (hash(i, 2) - 0.5) * 0.3;
    o[3] = 0.45 * (1 - ph); o[4] = 0.4; o[5] = 1.0; o[6] = 0.6; o[7] = 0.4; }, new THREE.Color("#FF8A5A"));
  const air = particles(140, (i, t, o) => { const ph = (hash(i) + t * 0.35) % 1;              // in from the left, through the coil, out of the duct
    const x = -2.6 + ph * 5.2, cool = ph > 0.35 ? 1 : 0, heat = ph > 0.75 ? 1 : 0;
    o[0] = 0.8 + x; o[1] = 0.25 + 0.4 + hash(i, 1) * 1.2; o[2] = -6.9 + (hash(i, 2) - 0.5) * 1.1;
    o[3] = 0.55 * Math.sin(ph * Math.PI); o[4] = 0.45;
    o[5] = heat ? 1.0 : cool ? 0.45 : 0.85; o[6] = heat ? 0.62 : cool ? 0.75 : 0.85; o[7] = heat ? 0.35 : cool ? 1.0 : 0.85; }, new THREE.Color("#FFFFFF"));
  for (const p of [wash, showers, air]) shed.group.add(p.points);
  // ---- pipework: AVITOR yard (right) -> through the right wall at high level -> along the back wall to the process,
  //      the AHU and the wash bay; hot water from the tank to the wash bay, canteen and showers. Two blue, two red.
  const pipesG = new THREE.Group(); shed.group.add(pipesG);
  const BLUE = new THREE.MeshStandardMaterial({color: "#2C5BC4", roughness: 0.6}), RED = new THREE.MeshStandardMaterial({color: "#C2352B", roughness: 0.6});
  const U = YARD.unit, T = YARD.tank;
  const run = (pts: [number, number, number][], mat: THREE.Material, col: THREE.Color, heat: number) => {
    const p = plumb(pts, 0.25); const m = tube(p, 0.07, mat, 200); setHeat(m, heat); pipesG.add(m);
    const f = flowPipe(p, 0.075, col, {density: 1.2}); setHeat(f.group, heat); pipesG.add(f.group);
    // hangers every 1.5 m on the long high runs
    for (let i = 0; i + 1 < pts.length; i++) { const a = V(...pts[i]), b = V(...pts[i + 1]); const len = a.distanceTo(b);
      if (a.y > 3 && b.y > 3 && Math.abs(a.y - b.y) < 0.01) for (let s = 0.75; s < len; s += 1.5) { const q = a.clone().lerp(b, s / len);
        const rod = box(0.03, H - q.y + 0.2, 0.03, M.steel(), q.x, q.y + (H - q.y + 0.2) / 2, q.z, 0); setHeat(rod, HEAT.amb); pipesG.add(rod); } }
    return f;
  };
  const cB = new THREE.Color("#4F8BFF"), cI = new THREE.Color("#9CC8FF"), cH = new THREE.Color("#FF6B4A");
  // chilled loop: supply header (y 5.4, z -6.2) and return header (y 5.0, z -6.5) along the back wall, a supply drop and a
  // return drop to each process tank jacket and to the AHU; both leave and reach AVITOR's chilled ports (left side).
  const px = U.x - 0.59 * YS, pz = U.z + 0.07 * YS;
  const cons: [number, number, number][] = [[-9.5, -5.45, 3.0], [-6.8, -5.45, 3.0], [-4.1, -5.45, 3.0], [0.8, -6.3, 2.3]];   // x, landing z, landing y
  const flowsC = [
    run([[px, 0.86 * YS, pz], [15.2, 0.86 * YS, pz], [15.2, 5.4, pz], [12.8, 5.4, pz], [12.8, 5.4, -6.2], [-9.65, 5.4, -6.2]], BLUE, cB, HEAT.cold),
    run([[-9.35, 5.0, -6.5], [13.2, 5.0, -6.5], [13.2, 5.0, pz], [15.6, 5.0, pz], [15.6, 0.72 * YS, pz], [px, 0.72 * YS, pz]], BLUE, cI, 0.22),
  ];
  for (const [cx, lz, ly] of cons) {
    run(cx === 0.8 ? [[cx - 0.15, 5.4, -6.2], [cx - 0.15, ly, -6.2]] : [[cx - 0.15, 5.4, -6.2], [cx - 0.15, ly, -6.2], [cx - 0.15, ly, lz]], BLUE, cB, HEAT.cold);
    run(cx === 0.8 ? [[cx + 0.15, ly, -6.5], [cx + 0.15, 5.0, -6.5]] : [[cx + 0.15, ly - 0.6, lz], [cx + 0.15, ly - 0.6, -6.5], [cx + 0.15, 5.0, -6.5]], BLUE, cI, 0.22);
  }
  // the machine's hot side to its tank (two red), then the tank's hot supply + return loop to the wash bay and the showers
  const hx = U.x - 0.59 * YS;
  run([[hx, 0.42 * YS, pz], [T.x + 0.12, 0.42 * YS, pz], [T.x + 0.12, 0.42 * YS, T.z + 0.555]], RED, cH, HEAT.hot);
  run([[T.x - 0.12, 0.28 * YS, T.z + 0.555], [T.x - 0.12, 0.28 * YS, pz - 0.0], [hx, 0.28 * YS, pz]], RED, cH, 0.6);
  const tl = T.x - 0.3 * YS;
  const flowsH = [
    run([[tl, 1.6, T.z], [14.9, 1.6, T.z], [14.9, 4.6, T.z], [12.0, 4.6, T.z], [12.0, 4.6, -7.3], [-11.4, 4.6, -7.3], [-11.4, 2.4, -7.3], [-11.4, 2.4, -2.45]], RED, cH, HEAT.hot),
    run([[-11.0, 2.4, -2.45], [-11.0, 2.4, -7.55], [-11.0, 4.2, -7.55], [11.6, 4.2, -7.55], [11.6, 4.2, T.z - 0.15], [14.5, 4.2, T.z - 0.15], [14.5, 1.0, T.z - 0.15], [tl + 0.02, 1.0, T.z - 0.15]], RED, cH, 0.62),
  ];
  run([[8.5, 4.6, -7.3], [8.5, 1.9, -7.3], [8.5, 1.9, -5.85]], RED, cH, HEAT.hot);                    // the wash-bay drop
  const pipesFade = prepFade(pipesG);
  return {shed, office, inside, insideFade, wash, showers, air, flowsC, flowsH, pipesG, pipesFade, procTanks, washBay, ahu, ahuReheat,
    pins: {process: [-6.8, 5.0, -4.4], ahu: [0.8, 3.0, -6.9], wash: [8.5, 2.6, -5.2], clean: [9.5, 3.6, 3.2], canteen: [-11.2, 1.8, 3.4], showers: [-11.6, 3.0, -1.9]}};
}

/* ---------------------------------------------------------------- the old way: an air-cooled chiller and a boiler house */
export function buildChiller() {
  const v = buildVRF(); v.group.scale.set(1.7, 1.25, 1.5);
  const g = new THREE.Group(); g.add(v.group); g.add(slab(-1.4, -0.02, -0.9, 1.4, 0.2, 0.9, M.stone("#6A6A66")));
  const BL = new THREE.MeshStandardMaterial({color: "#2C5BC4", roughness: 0.6});
  for (const [y, z] of [[1.1, 0.25], [0.8, -0.25]] as [number, number][]) g.add(tube(plumb([[-1.45, y, z], [-3.3, y, z]], 0.1), 0.07, BL, 20));
  setHeat(g, 0.5); setHeat(v.vent.points, 0.9);
  return {group: g, vrf: v, fade: prepFade(g)};
}
export function buildBoilerHouse() {
  const g = new THREE.Group();
  for (const [x, z] of [[-2.6, -2.2], [2.6, -2.2], [-2.6, 2.2], [2.6, 2.2]]) g.add(box(0.25, 4.2, 0.25, paint("#6E7174", 0.7), x, 2.1, z, 0));   // an open boiler shed
  g.add(slab(-2.8, 4.2, -2.4, 2.8, 4.4, 2.4, paint("#3A3D40", 0.6))); g.add(slab(-2.6, 0, -2.4, 2.6, 0.15, 2.4, M.stone("#6A6A66")));
  const boiler = cyl(1.0, 3.2, metal("#B8B2A6", 0.5), -0.2, 1.25, 0.3, 40); boiler.rotation.z = Math.PI / 2; g.add(boiler);
  g.add(tube(plumb([[1.4, 1.25, 0.3], [1.5, 1.25, 0.3], [1.5, 4.0, -1.2]], 0.2), 0.3, paint("#5B5E60", 0.6), 20));   // boiler to stack
  g.add(cyl(0.35, 9.0, paint("#5B5E60", 0.6), 1.5, 4.5, -1.2, 24));                               // the stack
  for (let y = 1.5; y < 9; y += 1.6) g.add(cyl(0.38, 0.06, paint("#E2E2DE", 0.5), 1.5, y, -1.2, 24));
  setHeat(g, 0.55); setHeat(boiler, 0.9);
  const stack = g.children[g.children.length - 1]; void stack;
  const flue = particles(160, (i, t, o) => { const ph = (hash(i) + t * 0.25) % 1, a = hash(i, 3) * 6.28, r = 0.2 + ph * 1.4 * hash(i, 4);
    o[0] = 1.5 + Math.cos(a) * r + ph * 1.6; o[1] = 9.1 + ph * 4.5; o[2] = -1.2 + Math.sin(a) * r;
    o[3] = 0.5 * Math.sin(ph * Math.PI) * (1 - ph * 0.4); o[4] = 0.9 + ph * 1.6; o[5] = 1.0; o[6] = 0.55 + 0.25 * (1 - ph); o[7] = 0.3; }, new THREE.Color("#FFB070"));
  g.add(flue.points);
  return {group: g, fade: prepFade(g), flue};
}

/* ---------------------------------------------------------------- the cycle, cut open: cold plate, compressor, hot plate,
   expansion valve; chilled water on the left, hot water on the right. Units: metres, about 4 m wide. */
export function buildCycle() {
  const g = new THREE.Group();
  const plate = (x: number, c: string) => { const p = new THREE.Group(); for (let i = 0; i < 9; i++) p.add(box(0.06, 1.4, 0.7, metal(c, 0.35), x - 0.26 + i * 0.065, 1.1, 0, 0.01)); return p; };
  const cold = plate(-1.6, "#8FB6D6"), hot = plate(1.6, "#D9A07A"); g.add(cold, hot);
  const comp = new THREE.Group(); comp.add(cyl(0.38, 0.9, paint("#2E3236", 0.4), 0, 0.75, -0.9, 32)); comp.add(sphere(0.38, paint("#2E3236", 0.4), 0, 1.2, -0.9)); g.add(comp);
  const valve = box(0.22, 0.22, 0.22, metal("#C9A64A", 0.3), 0, 1.9, 0.9, 0.04); g.add(valve);
  setHeat(cold, 0.05); setHeat(hot, 0.82); setHeat(comp, 0.6); setHeat(valve, 0.2);
  // the gas loop: cold plate -> compressor (low pressure, cool) -> hot plate (high pressure, hot) -> valve -> cold plate
  const loop = [
    {p: [[-1.6, 1.85, 0], [-1.6, 2.2, 0], [-0.6, 2.2, -0.9], [0, 1.6, -0.9]], c: "#7FB7FF", h: 0.08},
    {p: [[0, 1.6, -0.9], [0.6, 2.2, -0.9], [1.6, 2.2, 0], [1.6, 1.85, 0]], c: "#FF7A4A", h: 0.9},
    {p: [[1.6, 0.35, 0], [1.6, 0.1, 0.4], [0.3, 0.1, 0.9], [0.0, 1.9, 0.9]], c: "#FFB38A", h: 0.62},
    {p: [[0.0, 1.9, 0.9], [-0.5, 0.1, 0.9], [-1.6, 0.1, 0.4], [-1.6, 0.35, 0]], c: "#9FD0FF", h: 0.04},
  ].map(({p, c, h}) => { const pts = p.map((q) => V(q[0], q[1], q[2])); const f = flowPipe(pts, 0.045, new THREE.Color(c), {density: 2.0}); setHeat(f.group, h); g.add(f.group); return f; });
  // the water sides: chilled water in/out on the left, hot water in/out on the right
  const water = [
    {p: [[-3.6, 1.5, 0], [-1.95, 1.5, 0]], c: "#9CC8FF", h: 0.17}, {p: [[-1.95, 0.8, 0], [-3.6, 0.8, 0]], c: "#4F8BFF", h: 0.1},
    {p: [[3.6, 0.8, 0], [1.95, 0.8, 0]], c: "#FFB38A", h: 0.42}, {p: [[1.95, 1.5, 0], [3.6, 1.5, 0]], c: "#FF6B4A", h: 0.79},
  ].map(({p, c, h}) => { const pts = p.map((q) => V(q[0], q[1], q[2])); const f = flowPipe(pts, 0.06, new THREE.Color(c), {density: 1.5}); setHeat(f.group, h); g.add(f.group); return f; });
  g.add(contactShadow(8, 3, 0.6));
  return {group: g, fade: prepFade(g), loop, water};
}

/* ---------------------------------------------------------------- an HT energy meter panel and a diesel genset */
export function buildMeter() {
  const g = new THREE.Group();
  g.add(box(1.4, 2.0, 0.5, paint("#C9CBC6", 0.6), 0, 1.4, 0, 0.03)); g.add(box(1.5, 0.08, 0.6, paint("#2A2D30"), 0, 2.44, 0, 0));
  g.add(box(0.9, 0.38, 0.03, lit("#0E2A1C", 1), 0, 1.75, 0.26, 0));
  g.add(glow(box(0.06, 0.06, 0.03, lit("#FF3B2A", 1.5), 0.55, 2.15, 0.26, 0)));
  g.add(box(0.12, 0.4, 0.12, paint("#3A3D40"), 0, 0.2, 0, 0));
  g.add(contactShadow(2, 1.2, 0.6)); setHeat(g, 0.47);
  return {group: g, fade: prepFade(g)};
}
export function buildGenset() {
  const g = new THREE.Group();
  g.add(box(3.4, 1.9, 1.4, paint("#2F5D3A", 0.55), 0, 1.0, 0, 0.05));
  for (let x = -1.5; x < 1.6; x += 0.12) g.add(box(0.04, 1.2, 0.02, paint("#1C2A20"), x, 1.0, 0.71, 0));
  g.add(cyl(0.12, 0.8, paint("#333"), 1.2, 2.3, -0.3, 16)); g.add(slab(-1.9, 0, -0.9, 1.9, 0.08, 0.9, M.stone("#6A6A66")));
  g.add(contactShadow(4.2, 2.2, 0.6)); setHeat(g, 0.75);
  return {group: g, fade: prepFade(g)};
}

/* ---------------------------------------------------------------- the estate: twelve plants along one road, then three
   heavy plants (steel, cement, glass) at its end that AVITOR is not for */
export const SECTORS = ["Food processing", "Bakeries", "Beverages", "Pharma", "Electronics", "Auto components",
  "Plastics", "Textiles & garments", "Cosmetics", "Seafood & meat", "Specialty chemicals", "Leather"];
export const ESTATE_X = SECTORS.map((_, i) => -44 + i * 8);
export const HEAVY_X = [56, 66, 76];
export function buildEstate() {
  const g = new THREE.Group();
  g.add(slab(-52, 0.0, 6.6, 84, 0.02, 12.6, M.stone("#232527")));                                    // the road
  for (let x = -50; x < 84; x += 4) g.add(box(2, 0.005, 0.12, new THREE.MeshBasicMaterial({color: "#BDB7A8"}), x, 0.025, 9.6, 0));
  const pal = [["#B7BBBD", "#7E8387"], ["#C9C1B2", "#8A8378"], ["#9FAAB2", "#6E7A82"], ["#D2D4D2", "#868A8C"]];
  const sheds: THREE.Group[] = []; const units: ReturnType<typeof buildAvitor>[] = [];
  ESTATE_X.forEach((x, i) => {
    const [w, r] = pal[i % 4]; const s = buildShed(6.2, 8.5, 4.2 + 0.8 * hash(i, 4), 1.0, w, r, i + 5);
    s.group.position.set(x, 0, 0); g.add(s.group); sheds.push(s.group);
    const u = buildAvitor(); u.group.scale.setScalar(0.85); u.group.position.set(x + 2.0, 0, 5.2); u.group.rotation.y = -0.4; g.add(u.group); setHeat(u.group, 0.45); units.push(u);
    const t = buildTank(); t.group.scale.setScalar(0.95); t.group.position.set(x + 0.7, 0, 5.4); g.add(t.group); setHeat(t.group, 0.78);
    g.add(cyl(0.05, 4.6, paint("#3A3D40"), x - 3.3, 2.3, 6.2, 8)); g.add(glow(box(0.5, 0.06, 0.2, lit("#FFC98A", 1.4), x - 3.0, 4.55, 6.4, 0)));
  });
  // heavy plants: a steel mill hall with stacks, a cement silo pair, a glass furnace hall
  const heavy = new THREE.Group(); g.add(heavy);
  const dull = paint("#6C6E6E", 0.85);
  heavy.add(slab(HEAVY_X[0] - 4, 0, -4.5, HEAVY_X[0] + 4, 9, 4.5, dull)); for (const dx of [-2, 0.5, 3]) heavy.add(cyl(0.5, 16, dull, HEAVY_X[0] + dx, 8, -2.5, 20));
  for (const dx of [-1.6, 1.6]) heavy.add(cyl(1.6, 14, dull, HEAVY_X[1] + dx, 7, 0, 32)); heavy.add(slab(HEAVY_X[1] - 3.5, 0, 1.5, HEAVY_X[1] + 3.5, 5, 4, dull));
  heavy.add(slab(HEAVY_X[2] - 4, 0, -4, HEAVY_X[2] + 4, 7, 4, dull)); heavy.add(cyl(0.7, 13, dull, HEAVY_X[2] + 2.5, 6.5, -2, 20));
  heavy.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) (m as any).userData.heat = (m.geometry as any).type === "CylinderGeometry" ? 1.0 : 0.74; });
  return {group: g, fade: prepFade(g), heavy, heavyFade: prepFade(heavy), sheds, units};
}

/* ---------------------------------------------------------------- a canteen fridge, door open: cold inside, warm coil at the back */
export function buildFridge() {
  const g = new THREE.Group();
  const white = new THREE.MeshPhysicalMaterial({color: "#E9EAE6", roughness: 0.35, clearcoat: 0.5});
  const W = 0.78, Hh = 1.85, D = 0.68;
  // the shell: back, sides, top, bottom (open at the front)
  g.add(slab(-W / 2, 0.06, -D / 2, W / 2, Hh, -D / 2 + 0.05, white)); g.add(slab(-W / 2, 0.06, -D / 2, -W / 2 + 0.05, Hh, D / 2, white));
  g.add(slab(W / 2 - 0.05, 0.06, -D / 2, W / 2, Hh, D / 2, white)); g.add(slab(-W / 2, Hh - 0.05, -D / 2, W / 2, Hh, D / 2, white));
  g.add(slab(-W / 2, 0.06, -D / 2, W / 2, 0.3, D / 2, white));
  const inside = new THREE.Group(); g.add(inside);
  const inner = new THREE.MeshStandardMaterial({color: "#F4F7F8", roughness: 0.5});
  inside.add(slab(-W / 2 + 0.05, 0.3, -D / 2 + 0.05, W / 2 - 0.05, Hh - 0.05, -D / 2 + 0.07, inner));
  for (const y of [0.75, 1.15, 1.5]) inside.add(box(W - 0.12, 0.02, D - 0.14, new THREE.MeshPhysicalMaterial({color: "#DDEBF0", transparent: true, opacity: 0.5, roughness: 0.1}), 0, y, 0, 0));
  for (const [x, y, c] of [[-0.18, 0.45, "#3C8D5A"], [0.12, 0.45, "#D9A441"], [-0.1, 0.86, "#E8E2D0"], [0.18, 1.25, "#B84A3A"], [-0.15, 1.6, "#4A78A8"]] as [number, number, string][])
    inside.add(box(0.16, 0.2, 0.16, paint(c, 0.6), x, y, 0.02, 0.02));
  setHeat(inside, 0.05);
  // the door, open on its left hinge
  const door = new THREE.Group(); door.position.set(-W / 2, 0, D / 2); door.rotation.y = -1.25; g.add(door);
  door.add(slab(0, 0.06, -0.05, W, Hh, 0.0, white)); door.add(box(0.03, 0.5, 0.04, M.steel(), W - 0.08, 1.2, 0.03, 0.01));
  setHeat(door, 0.3);
  // the back: the condenser coil (a zig-zag of tube on wires) and the compressor hump
  const coil = new THREE.Group(); g.add(coil); const blk = paint("#1C1D1F", 0.6);
  for (let y = 0.45; y < Hh - 0.15; y += 0.09) { const tb = cyl(0.008, W - 0.14, blk, 0, y, -D / 2 - 0.06, 8); tb.rotation.z = Math.PI / 2; coil.add(tb); }
  for (const x of [-0.25, 0, 0.25]) coil.add(box(0.01, Hh - 0.5, 0.01, blk, x, (Hh + 0.3) / 2, -D / 2 - 0.07, 0));
  coil.add(cyl(0.11, 0.24, blk, 0.15, 0.2, -D / 2 + 0.05, 20));
  setHeat(coil, 0.78); setHeat(g.children[0], 0.5);
  g.add(contactShadow(1.4, 1.2, 0.7));
  return {group: g, fade: prepFade(g), inside, coil};
}

/* ---------------------------------------------------------------- the studio "idea": a process vessel and the machine's two loops */
export function buildIdea(S: THREE.Vector3) {
  const g = new THREE.Group(); g.position.copy(S);
  const ss = metal("#C9CED1", 0.3);
  const vessel = new THREE.Group(); vessel.position.set(-3.4, 0, -1.4); g.add(vessel);
  vessel.add(cyl(0.55, 1.4, ss, 0, 1.2, 0, 40)); vessel.add(cyl(0.55, 0.35, ss, 0, 0.35, 0, 40, 0.15)); vessel.add(cyl(0.54, 0.15, ss, 0, 1.97, 0, 40, 0.3));
  for (const a of [0.6, 2.7, 4.8]) vessel.add(box(0.05, 0.55, 0.05, ss, Math.cos(a) * 0.45, 0.27, Math.sin(a) * 0.45, 0));
  const BLUE = new THREE.MeshStandardMaterial({color: "#2C5BC4", roughness: 0.6}), RED = new THREE.MeshStandardMaterial({color: "#C2352B", roughness: 0.6});
  const px = -0.59 * 1.6, pz = 0.07 * 1.6;
  const runs: [[number, number, number][], THREE.Material, string, number][] = [
    [[[px, 0.86 * 1.6, pz], [-1.6, 0.86 * 1.6, pz], [-1.6, 0.86 * 1.6, -1.4], [-2.85, 0.86 * 1.6, -1.4]], BLUE, "#4F8BFF", 0.1],
    [[[-2.87, 0.72 * 1.6, -1.25], [-1.8, 0.72 * 1.6, -1.25], [-1.8, 0.72 * 1.6, pz], [px, 0.72 * 1.6, pz]], BLUE, "#9CC8FF", 0.25],
    [[[px, 0.42 * 1.6, pz], [-1.5, 0.42 * 1.6, pz], [-1.5, 0.42 * 1.6, 1.3], [-2.21, 0.42 * 1.6, 1.3]], RED, "#FF6B4A", 0.82],
    [[[-2.24, 0.28 * 1.6, 1.15], [-1.75, 0.28 * 1.6, 1.15], [-1.75, 0.28 * 1.6, pz], [px, 0.28 * 1.6, pz]], RED, "#FFB38A", 0.6],
  ];
  const flows = runs.map(([pts, mat, c, h]) => { const p = plumb(pts, 0.12); const m = tube(p, 0.04, mat, 60); setHeat(m, h); g.add(m);
    const f = flowPipe(p, 0.045, new THREE.Color(c), {density: 1.6}); setHeat(f.group, h); g.add(f.group); return f; });
  g.add(contactShadow(6, 4, 0.6));
  return {group: g, fade: prepFade(g), vessel, flows};
}
