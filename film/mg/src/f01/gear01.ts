/* Film 01 v12 gear: a wall geyser (the home's second system), an electric car (what the saved power could drive),
   and the places a home AVITOR fits: a high-rise with balconies, a penthouse, row houses, a bungalow, and an office block
   with a clinic and shops at street level. Every place shows its machine where it really goes. */
import * as THREE from "three";
import {C, M, box, slab, cyl, sphere, contactShadow, prepFade, glow} from "../world/kit";
import {hash} from "../world/fx";
import {buildAvitor, buildTank, Phone} from "../f02/gear";
import {box as box2} from "../world/kit";
import {staticFile} from "remotion";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";

const lit = (c = "#FFC98A", k = 0.9) => new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(k), toneMapped: false});

/* ---------------------------------------------------------------- a residential storage geyser on a tiled wall panel */
export type Geyser = {group: THREE.Group; fade: (o: number) => void; glowMat: THREE.MeshBasicMaterial};
export function buildGeyser(): Geyser {
  const g = new THREE.Group();
  g.add(slab(-0.55, 0, -0.06, 0.55, 2.3, 0.0, M.render("#BDB6AA")));                       // a slice of bathroom wall
  const body = cyl(0.2, 0.62, new THREE.MeshPhysicalMaterial({color: "#EDEBE6", roughness: 0.3, clearcoat: 0.6}), 0, 1.75, 0.22, 48);
  body.rotation.z = Math.PI / 2; g.add(body);
  for (const s of [-1, 1]) { const cap = sphere(0.2, new THREE.MeshPhysicalMaterial({color: "#EDEBE6", roughness: 0.3, clearcoat: 0.6}), s * 0.31, 1.75, 0.22); cap.scale.set(0.35, 1, 1); g.add(cap); }
  g.add(box(0.16, 0.08, 0.02, M.paint("#2C2F35", 0.4), 0.0, 1.62, 0.42, 0.01));
  const glowMat = lit("#FF4A2A", 0.4); const led = sphere(0.016, glowMat, 0.05, 1.62, 0.435); g.add(glow(led));
  for (const x of [-0.12, 0.12]) g.add(cyl(0.012, 0.5, M.steel(), x, 1.3, 0.22, 10));
  g.add(contactShadow(1.4, 0.8, 0.5));
  return {group: g, fade: prepFade(g), glowMat};
}

/* ---------------------------------------------------------------- an electric hatchback, soft and simple */
export type Car = {group: THREE.Group; fade: (o: number) => void; wheels: THREE.Mesh[]; lamps: THREE.MeshBasicMaterial};
export function buildCar(): Car {
  const g = new THREE.Group();
  const paint = new THREE.MeshPhysicalMaterial({color: "#2E5D74", roughness: 0.32, metalness: 0.4, clearcoat: 1, clearcoatRoughness: 0.12});
  g.add(box(3.9, 0.62, 1.72, paint, 0, 0.62, 0, 0.2));
  const cab = box(2.3, 0.55, 1.56, paint, -0.25, 1.15, 0, 0.22); g.add(cab);
  const glassM = new THREE.MeshPhysicalMaterial({color: "#0D1218", roughness: 0.05, metalness: 0.2, clearcoat: 1});
  g.add(box(2.2, 0.42, 1.58, glassM, -0.25, 1.17, 0, 0.18));
  const wheels: THREE.Mesh[] = [];
  for (const x of [-1.25, 1.3]) for (const z of [-0.82, 0.82]) {
    const w = cyl(0.34, 0.24, M.paint("#151619", 0.7), x, 0.34, z, 32); w.rotation.x = Math.PI / 2; g.add(w); wheels.push(w);
    const hub = cyl(0.2, 0.25, M.steel(), x, 0.34, z, 24); hub.rotation.x = Math.PI / 2; g.add(hub);
  }
  const lamps = lit("#FFF4E0", 1.4);
  for (const z of [-0.6, 0.6]) g.add(glow(box(0.04, 0.08, 0.36, lamps, 1.96, 0.72, z, 0.02)));
  for (const z of [-0.6, 0.6]) g.add(glow(box(0.04, 0.07, 0.36, lit("#FF3B2A", 0.9), -1.96, 0.74, z, 0.02)));
  g.add(contactShadow(4.6, 2.3, 0.7));
  return {group: g, fade: prepFade(g), wheels, lamps};
}

/* ---------------------------------------------------------------- the electric car: Dev's Tesla model (SketchUp), cut from
   559k to 45k triangles (gltfpack) with its four wheels kept as separate nodes on their real axles so they can roll.
   Model: X = length (front at -X; the stage turns it to face +X), Y = up, Z = width, metres. Materials are ours, picked by the model's own colours. */
export type Tesla = {group: THREE.Group; fade: (o: number) => void; wheels: THREE.Object3D[]; front: number};
/* loaded once, at import; the stage waits for it and draws again when it lands */
export const evCarReady: Promise<THREE.Group | null> = fetch(staticFile("ev_car.glb")).then((r) => r.arrayBuffer())
  .then((buf) => new Promise<THREE.Group | null>((res) => new GLTFLoader().parse(buf, "", (gl) => res(gl.scene), () => res(null)))).catch(() => null)
  .then((scn) => { loadedCar = scn; return scn; });
let loadedCar: THREE.Group | null = null;
export function buildTesla(): Tesla {
  const g = new THREE.Group(), body = new THREE.Group(); g.add(body);
  const mats = {
    paint: new THREE.MeshPhysicalMaterial({color: "#E6E7EA", roughness: 0.22, metalness: 0.15, clearcoat: 1, clearcoatRoughness: 0.06}),
    glass: new THREE.MeshPhysicalMaterial({color: "#07090C", roughness: 0.04, metalness: 0.4, clearcoat: 1}),
    trim: new THREE.MeshStandardMaterial({color: "#2A2C30", roughness: 0.5, metalness: 0.3}),
    rim: new THREE.MeshStandardMaterial({color: "#9A9DA3", roughness: 0.3, metalness: 0.85}),
    tyre: new THREE.MeshStandardMaterial({color: "#141517", roughness: 0.9}),
    tail: new THREE.MeshBasicMaterial({color: new THREE.Color("#FF2A1C").multiplyScalar(1.3), toneMapped: false}),
  };
  const all: THREE.Material[] = Object.values(mats);
  for (const m of all) m.side = THREE.DoubleSide;          // SketchUp faces are not consistently wound
  const wheels: THREE.Object3D[] = [];
  const attach = (scn: THREE.Group | null) => {
    if (!scn) return;
    scn = scn.clone(true);
    const keep: THREE.Object3D[] = [];
    scn.traverse((o) => {
      const m = o as THREE.Mesh; if (!m.isMesh) return;
      const isWheel = /^wheel/.test(m.name) || /^wheel/.test(m.parent?.name ?? "");
      const mc = ((m.material as THREE.MeshStandardMaterial).color ?? new THREE.Color(0.5, 0.5, 0.5));
      const c = [mc.r, mc.g, mc.b];                       // the model's own colour (as stored), only used to pick our material
      const v = (c[0] + c[1] + c[2]) / 3, red = c[0] > 0.25 && c[1] < 0.08;
      m.material = red ? mats.tail : isWheel ? (v < 0.2 ? mats.tyre : mats.rim) : v > 0.8 ? mats.paint : v < 0.16 ? mats.glass : mats.trim;
      m.castShadow = true; m.receiveShadow = true; keep.push(m);
    });
    scn.updateMatrixWorld(true);
    // one pivot per wheel at its axle; the wheel meshes hang under it
    const piv = new Map<string, THREE.Group>();
    for (const m of keep) {
      const nm = (/^wheel(\d\d)/.exec(m.name) ?? /^wheel(\d\d)/.exec(m.parent?.name ?? ""))?.[1];
      const wp = new THREE.Vector3(); m.getWorldPosition(wp);
      const q = new THREE.Quaternion(); m.getWorldQuaternion(q);
      if (nm) {
        let p = piv.get(nm); if (!p) { p = new THREE.Group(); p.position.copy(wp); body.add(p); piv.set(nm, p); wheels.push(p); }
        m.position.set(0, 0, 0); m.quaternion.copy(q); p.add(m);
      } else { m.position.copy(wp); m.quaternion.copy(q); body.add(m); }
    }
  };
  if (loadedCar) attach(loadedCar); else evCarReady.then(attach);
  for (const z of [-0.56, 0.56]) { const l = glow(box(0.03, 0.05, 0.26, lit("#F4F7FF", 1.5), -2.33, 0.68, z, 0.01)); g.add(l); all.push(l.material as THREE.Material); }
  g.add(contactShadow(5.0, 2.3, 0.75));
  const fade0 = prepFade(g);
  const base = all.map((m) => (m as any).opacity ?? 1);
  return {group: g, wheels, front: 1, fade: (o: number) => {
    fade0(o);
    all.forEach((m, i) => { (m as any).opacity = base[i] * o; m.transparent = o < 0.999; m.depthWrite = o > 0.5; });
  }};
}

/* ---------------------------------------------------------------- places */
export type Bld = {group: THREE.Group; fade: (o: number) => void};
function mini(g: THREE.Group, x: number, y: number, z: number, s = 0.3, ry = 0, tank = true) {
  const a = buildAvitor(); a.group.scale.setScalar(s); a.group.position.set(x, y, z); a.group.rotation.y = ry; g.add(a.group);
  if (tank) { const t = buildTank(); t.group.scale.setScalar(s); t.group.position.set(x - 0.5 * s * 1.9, y, z + 0.05); g.add(t.group); }
}
function tree(g: THREE.Group, x: number, z: number, s = 1) {
  g.add(cyl(0.04 * s, 0.5 * s, M.paint("#4A3A2C", 0.9), x, 0.25 * s, z, 10));
  const lf = M.leaf("#40593F");
  for (let i = 0; i < 6; i++) { const a = i * 1.05, r = 0.12 * s; g.add(sphere(0.2 * s, lf, x + Math.cos(a) * r, (0.62 + 0.12 * (i % 2)) * s, z + Math.sin(a) * r)); }
}
function windows(g: THREE.Group, x0: number, x1: number, y0: number, y1: number, z: number, cols: number, rows: number, litK = 0.45, seed = 1) {
  const fw = (x1 - x0) / cols, fh = (y1 - y0) / rows, frame = M.paint("#2B2D31", 0.5);
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const on = hash(r * 7 + c * 3, seed);
    const xa = x0 + c * fw + 0.03, xb = x0 + (c + 1) * fw - 0.03, ya = y0 + r * fh + 0.04, yb = y0 + (r + 1) * fh - 0.04;
    g.add(slab(xa - 0.015, ya - 0.015, z, xb + 0.015, yb + 0.015, z + 0.012, frame));
    g.add(slab(xa, ya, z + 0.012, xb, yb, z + 0.016, on < litK ? lit("#FFC98A", 0.5 + 0.3 * on) : lit("#5D6F8A", 0.14)));
  }
}
function sign(text: string, w: number, h: number) {
  const c = document.createElement("canvas"); c.width = 512; c.height = Math.round(512 * h / w);
  const x = c.getContext("2d")!; x.fillStyle = "#1E2024"; x.fillRect(0, 0, c.width, c.height);
  x.font = `600 ${Math.round(c.height * 0.5)}px "SF Pro Display"`; x.textAlign = "center"; x.textBaseline = "middle";
  x.fillStyle = "#F2E6D2"; x.fillText(text, c.width / 2, c.height * 0.54);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({map: tex, toneMapped: false}));
}
export function buildPlaces(): Bld[] {
  const out: Bld[] = [];
  const done = (g: THREE.Group, w: number, d: number) => { g.add(contactShadow(w, d, 0.7)); out.push({group: g, fade: prepFade(g)}); };
  { // a residential high-rise: slab tower, a balcony on every floor, one utility recess per flat with its machine
    const g = new THREE.Group();
    g.add(slab(-0.95, 0, -0.7, 0.95, 5.6, 0.7, M.render("#CBC2B4"), 0.01));
    for (let i = 0; i < 12; i++) {
      const y = 0.3 + i * 0.44;
      g.add(slab(-0.95, y, 0.7, 0.95, y + 0.03, 0.92, M.paint("#B9B0A2", 0.6)));
      g.add(slab(-0.95, y + 0.03, 0.9, 0.95, y + 0.16, 0.92, Object.assign(M.glass(), {opacity: 0.18})));
      windows(g, -0.85, 0.85, y + 0.04, y + 0.4, 0.7, 4, 1, 0.55, i + 2);
    }
    for (let i = 0; i < 12; i += 3) mini(g, 0.98, 0.3 + i * 0.44 + 0.03, -0.3, 0.14, Math.PI / 2, false);
    tree(g, -1.3, 1.1, 1.0); tree(g, 1.3, 1.2, 0.8);
    done(g, 2.6, 2.2);
  }
  { // a penthouse: the top of a tower, a glass box and a terrace with its AVITOR in the corner
    const g = new THREE.Group();
    g.add(slab(-1.2, 0, -0.8, 1.2, 2.2, 0.8, M.render("#CBC2B4"), 0.01));
    windows(g, -1.1, 1.1, 0.1, 2.1, 0.8, 5, 4, 0.5, 9);
    g.add(slab(-1.25, 2.2, -0.85, 1.25, 2.28, 0.85, M.paint("#A89F92", 0.6)));
    g.add(slab(-1.1, 2.28, -0.7, 0.2, 3.1, 0.35, Object.assign(M.glass(), {opacity: 0.28})));
    g.add(slab(-1.08, 2.29, -0.68, 0.18, 2.7, 0.33, lit("#FFC98A", 0.35)));
    g.add(slab(-1.1, 3.1, -0.75, 0.25, 3.16, 0.4, M.paint("#2A2C31", 0.6)));
    g.add(slab(-1.25, 2.28, 0.82, 1.25, 2.6, 0.85, Object.assign(M.glass(), {opacity: 0.2})));
    mini(g, 0.85, 2.28, -0.4, 0.3, -0.4);
    tree(g, 0.6, 0.5, 0.45);
    done(g, 2.8, 2.2);
  }
  { // row houses: four attached two-storey homes, each with its machine on the roof
    const g = new THREE.Group();
    for (let i = 0; i < 4; i++) {
      const x = -1.8 + i * 1.2;
      g.add(slab(x - 0.58, 0, -0.6, x + 0.58, 1.55, 0.6, M.render(["#CFC6B8", "#C2B6A6", "#D3CABD", "#BFB3A3"][i]), 0.01));
      g.add(slab(x - 0.6, 1.55, -0.62, x + 0.6, 1.62, 0.62, M.paint("#2E3035", 0.6)));
      windows(g, x - 0.45, x + 0.45, 0.85, 1.45, 0.6, 2, 1, 0.6, 20 + i);
      g.add(slab(x - 0.2, 0, 0.6, x + 0.2, 0.75, 0.63, M.oak("#5C4430")));
      g.add(slab(x - 0.58, 0.78, 0.6, x + 0.58, 0.82, 0.8, M.paint("#3A3C41", 0.6)));
      mini(g, x + 0.2, 1.62, -0.25, 0.2, 0);
    }
    tree(g, -2.7, 0.9, 0.9); tree(g, 2.7, 0.9, 0.8);
    done(g, 5.4, 2.0);
  }
  { // a bungalow: low and wide, a deep roof, a lawn, the machine in the side yard
    const g = new THREE.Group();
    g.add(slab(-2.0, 0, -1.3, 2.0, 0.04, 1.6, M.grass()));
    g.add(slab(-1.3, 0.04, -0.8, 1.1, 1.05, 0.7, M.render("#D5CCBE"), 0.01));
    g.add(slab(-1.55, 1.05, -1.0, 1.35, 1.14, 0.95, M.paint("#2A2C31", 0.6)));
    windows(g, -1.1, 0.2, 0.25, 0.95, 0.7, 3, 1, 0.9, 31);
    for (let i = 0; i < 6; i++) g.add(slab(0.35 + i * 0.12, 0.05, 0.71, 0.4 + i * 0.12, 1.0, 0.75, M.timber()));
    g.add(slab(-0.2, 0.04, 0.7, 0.2, 0.06, 1.55, M.paint("#6E685F", 0.9)));
    mini(g, 1.6, 0.04, -0.3, 0.3, -Math.PI / 2);
    tree(g, -1.7, 1.2, 1.1); tree(g, 1.75, 1.2, 0.8);
    done(g, 4.2, 3.0);
  }
  { // commercial: an office block with a clinic and shops at street level, several machines side by side on the roof
    const g = new THREE.Group();
    g.add(slab(-1.4, 0, -0.85, 1.4, 0.8, 0.85, M.stone("#8C857A")));
    windows(g, -1.3, 1.3, 0.08, 0.72, 0.85, 6, 1, 0.95, 40);
    const s1 = sign("CLINIC", 0.7, 0.14); s1.position.set(-0.7, 0.86, 0.856); g.add(s1);
    const s2 = sign("CAFÉ", 0.5, 0.14); s2.position.set(0.75, 0.86, 0.856); g.add(s2);
    g.add(slab(-1.3, 0.8, -0.75, 1.3, 3.6, 0.75, Object.assign(M.glass(), {opacity: 0.35})));
    for (let i = 0; i < 7; i++) g.add(slab(-1.3, 0.8 + i * 0.4, -0.76, 1.3, 0.83 + i * 0.4, 0.76, M.paint("#3A3D44", 0.5)));
    for (let i = 0; i < 7; i++) g.add(slab(-1.25, 0.84 + i * 0.4, -0.7, 1.25, 1.15 + i * 0.4, 0.7, lit("#FFD9A6", 0.12 + 0.1 * hash(i, 41))));
    g.add(slab(-1.35, 3.6, -0.8, 1.35, 3.68, 0.8, M.paint("#2A2C31", 0.6)));
    for (const x of [-0.6, 0.0, 0.6]) mini(g, x + 0.1, 3.68, 0.0, 0.2, 0);
    tree(g, -1.8, 1.1, 0.9); tree(g, 1.8, 1.1, 0.9);
    done(g, 3.6, 2.4);
  }
  return out;
}

/* ---------------------------------------------------------------- the AVITOR app on a phone, for a home */
export function buildHomePhone(): Phone {
  const g = new THREE.Group();
  g.add(box2(0.78, 1.6, 0.075, M.paint("#1B1D22", 0.3), 0, 0, 0, 0.11));
  g.add(box2(0.8, 1.62, 0.06, M.steel(), 0, 0, -0.005, 0.12));
  const c = document.createElement("canvas"); c.width = 720; c.height = 1500;
  const x = c.getContext("2d")!;
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.72, 1.5), new THREE.MeshBasicMaterial({map: tex, toneMapped: false}));
  scr.position.z = 0.039; g.add(scr);
  let last = "";
  const rr = (X: number, Y: number, W: number, H: number, r: number) => { x.beginPath(); x.roundRect(X, Y, W, H, r); };
  const draw = (state: number, press: number, t: number) => {
    const key = `${state.toFixed(2)}|${press.toFixed(2)}`;
    if (key === last) return; last = key;
    const g1 = x.createLinearGradient(0, 0, 0, 1500); g1.addColorStop(0, "#10151F"); g1.addColorStop(1, "#06080D");
    x.fillStyle = g1; x.fillRect(0, 0, 720, 1500);
    x.fillStyle = "#F5F5F7"; x.font = `600 34px "SF Pro Display"`; x.textAlign = "left"; x.fillText("9:41", 60, 80);
    rr(250, 34, 220, 64, 32); x.fillStyle = "#000"; x.fill();
    x.font = `700 64px "SF Pro Display"`; x.fillStyle = "#F5F5F7"; x.fillText("AVITOR", 60, 220);
    x.font = `500 32px "SF Pro Display"`; x.fillStyle = "#8E939C"; x.fillText("My home · 3 BHK", 60, 272);
    const rooms = ["Living room", "Kitchen", "Bedroom 1", "Bedroom 2", "Bedroom 3", "Bathrooms", "Hot water"];
    const alert = state > 0.5;
    rooms.forEach((r, i) => {
      const y = 320 + i * 104;
      rr(48, y, 624, 88, 22); x.fillStyle = "rgba(255,255,255,0.06)"; x.fill();
      const bad = alert && i === 4 && state < 1.5;
      x.beginPath(); x.arc(92, y + 44, 12, 0, 6.29); x.fillStyle = bad ? "#FFB347" : "#3DE0A8"; x.fill();
      x.font = `600 34px "SF Pro Display"`; x.fillStyle = "#F5F5F7"; x.fillText(r, 124, y + 56);
      x.textAlign = "right"; x.font = `500 30px "SF Pro Display"`; x.fillStyle = bad ? "#FFB347" : "#8E939C";
      x.fillText(bad ? "Needs attention" : state >= 1.5 && i === 4 ? "Service booked" : "Running", 646, y + 55); x.textAlign = "left";
    });
    const by = 1120;
    if (state < 1.5) {
      const k = 1 - 0.08 * press;
      const w = 560 * k, h = 120 * k;
      rr(360 - w / 2, by + 60 - h / 2, w, h, h / 2); x.fillStyle = alert ? (press > 0.5 ? "#2E8CFF" : "#0A7AFF") : "rgba(255,255,255,0.08)"; x.fill();
      x.textAlign = "center"; x.font = `700 44px "SF Pro Display"`; x.fillStyle = alert ? "#FFFFFF" : "#5D626B"; x.fillText("Book service", 360, by + 76); x.textAlign = "left";
      if (press > 0.01) { x.beginPath(); x.arc(360, by + 60, 40 + 80 * press, 0, 6.29); x.fillStyle = `rgba(255,255,255,${0.25 * (1 - press)})`; x.fill(); }
    } else {
      rr(80, by, 560, 220, 40); x.fillStyle = "rgba(61,224,168,0.14)"; x.fill();
      x.textAlign = "center"; x.font = `700 46px "SF Pro Display"`; x.fillStyle = "#3DE0A8"; x.fillText("Technician booked", 360, by + 92);
      x.font = `500 34px "SF Pro Display"`; x.fillStyle = "#C9CDD3"; x.fillText("Tomorrow · 10:00 am · One team", 360, by + 152); x.textAlign = "left";
    }
    tex.needsUpdate = true;
    void t;
  };
  draw(0, 0, 0);
  return {group: g, fade: prepFade(g), draw};
}

