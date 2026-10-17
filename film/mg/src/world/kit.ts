/* Shared building blocks for the keynote world: materials, textures, small geometry helpers, fades. */
import * as THREE from "three";
import {RoundedBoxGeometry} from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import {plaster, oak, cladding, grass, gravel, stone} from "./tex";

export const C = {
  blue: new THREE.Color("#4F8DFF"),
  ice: new THREE.Color("#8FC2FF"),
  red: new THREE.Color("#FF4A2A"),
  amber: new THREE.Color("#FF9A3D"),
  gold: new THREE.Color("#FFC56B"),
  green: new THREE.Color("#3DE0A8"),
  volt: new THREE.Color("#FFE27A"),
  white: new THREE.Color("#ffffff"),
};

/* materials are cloned per model so each model can fade on its own */
export const M = {
  clay: () => new THREE.MeshStandardMaterial({color: "#ECEAE5", roughness: 0.88}),
  clayWarm: () => new THREE.MeshStandardMaterial({color: "#E3DBD0", roughness: 0.85}),
  clayDark: () => new THREE.MeshStandardMaterial({color: "#9A9DA3", roughness: 0.8}),
  wood: () => new THREE.MeshStandardMaterial({color: "#C7AE90", roughness: 0.7}),
  fabric: (c = "#C9CCD2") => new THREE.MeshStandardMaterial({color: c, roughness: 0.95}),
  glass: () => { const m = new THREE.MeshPhysicalMaterial({color: "#bcd3ea", roughness: 0.05, metalness: 0, transparent: true, opacity: 0.22,
    clearcoat: 1, depthWrite: false, side: THREE.DoubleSide}); m.userData.noOcclude = true; return m; },
  panel: () => new THREE.MeshPhysicalMaterial({color: "#E6E4DF", roughness: 0.38, clearcoat: 0.6, clearcoatRoughness: 0.25}),
  steel: () => new THREE.MeshStandardMaterial({color: "#C9CBCF", metalness: 0.9, roughness: 0.3}),
  dark: () => new THREE.MeshStandardMaterial({color: "#141519", roughness: 0.6}),
  black: () => new THREE.MeshStandardMaterial({color: "#07080a", roughness: 0.5}),
  paint: (c: string, r = 0.45) => new THREE.MeshStandardMaterial({color: c, roughness: r}),
  glow: (c: THREE.Color, k = 2.2) => new THREE.MeshBasicMaterial({color: c.clone().multiplyScalar(k), toneMapped: false, transparent: true}),
  render: (base = "#E6DFD3") => new THREE.MeshStandardMaterial({map: plaster(base), roughness: 0.93}),
  oak: (tone = "#B98E63") => new THREE.MeshStandardMaterial({map: oak(tone), roughness: 0.55}),
  timber: (tone = "#8E6443") => new THREE.MeshStandardMaterial({map: cladding(tone), roughness: 0.72}),
  anthracite: () => new THREE.MeshStandardMaterial({color: "#2C3036", roughness: 0.45, metalness: 0.35}),
  grass: () => new THREE.MeshStandardMaterial({map: grass(), roughness: 1.0}),
  gravel: () => new THREE.MeshStandardMaterial({map: gravel(), roughness: 1.0}),
  stone: (tone = "#B9B2A6") => new THREE.MeshStandardMaterial({map: stone(tone), roughness: 0.8}),
  leaf: (c = "#56704F") => new THREE.MeshStandardMaterial({color: c, roughness: 0.9}),
};

export const box = (w: number, h: number, d: number, mat: THREE.Material, x = 0, y = 0, z = 0, r = 0) => {
  const g = r > 0 ? new RoundedBoxGeometry(w, h, d, 3, Math.min(r, Math.min(w, h, d) / 2 - 1e-4)) : new THREE.BoxGeometry(w, h, d);
  const m = new THREE.Mesh(g, mat);
  m.position.set(x, y, z);
  m.castShadow = true; m.receiveShadow = true;
  return m;
};
/* box from min corner to max corner (easier for architecture) */
export const slab = (x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, mat: THREE.Material, r = 0) =>
  box(x1 - x0, y1 - y0, z1 - z0, mat, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, r);
export const cyl = (r: number, h: number, mat: THREE.Material, x = 0, y = 0, z = 0, seg = 48, rTop?: number) => {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rTop ?? r, r, h, seg), mat);
  m.position.set(x, y, z);
  m.castShadow = true; m.receiveShadow = true;
  return m;
};
export const sphere = (r: number, mat: THREE.Material, x = 0, y = 0, z = 0) => {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 20), mat);
  m.position.set(x, y, z);
  m.castShadow = true; m.receiveShadow = true;
  return m;
};
export const tube = (pts: THREE.Vector3[], r: number, mat: THREE.Material, seg = 120, closed = false) => {
  const curve = new THREE.CatmullRomCurve3(pts, closed, "catmullrom", 0.05);
  const m = new THREE.Mesh(new THREE.TubeGeometry(curve, seg, r, 12, closed), mat);
  m.castShadow = true;
  return m;
};
/* polyline with rounded corners: pipes that look plumbed, not spaghetti */
export function plumb(pts: [number, number, number][], bend = 0.18): THREE.Vector3[] {
  const v = pts.map((p) => new THREE.Vector3(...p));
  const out: THREE.Vector3[] = [v[0]];
  for (let i = 1; i < v.length - 1; i++) {
    const a = v[i].clone().sub(v[i - 1]), b = v[i + 1].clone().sub(v[i]);
    const ra = Math.min(bend, a.length() / 2), rb = Math.min(bend, b.length() / 2);
    const p0 = v[i].clone().sub(a.normalize().multiplyScalar(ra));
    const p1 = v[i].clone().add(b.normalize().multiplyScalar(rb));
    for (let k = 0; k <= 6; k++) {
      const u = k / 6;
      const q = p0.clone().multiplyScalar((1 - u) ** 2).add(v[i].clone().multiplyScalar(2 * u * (1 - u))).add(p1.clone().multiplyScalar(u * u));
      out.push(q);
    }
  }
  out.push(v[v.length - 1]);
  return out;
}

/* radial gradient canvas texture (light pools, contact shadows, sprites) */
const texCache = new Map<string, THREE.Texture>();
export function radial(stops: [number, string][], size = 256): THREE.Texture {
  const key = JSON.stringify(stops) + size;
  if (texCache.has(key)) return texCache.get(key)!;
  const c = document.createElement("canvas");
  c.width = c.height = size;
  const x = c.getContext("2d")!;
  const g = x.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  for (const [o, col] of stops) g.addColorStop(o, col);
  x.fillStyle = g;
  x.fillRect(0, 0, size, size);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  texCache.set(key, t);
  return t;
}
/* soft contact shadow under an object */
export function contactShadow(w: number, d: number, strength = 0.75) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({
    map: radial([[0, `rgba(0,0,0,${strength})`], [0.45, `rgba(0,0,0,${strength * 0.55})`], [1, "rgba(0,0,0,0)"]]),
    transparent: true, depthWrite: false}));
  m.rotation.x = -Math.PI / 2;
  m.position.y = 0.004;
  m.renderOrder = 1;
  return m;
}
/* canvas text texture (labels inside the 3D world) */
export function textTexture(text: string, opt: {size?: number; weight?: number; color?: string; w?: number; h?: number} = {}) {
  const {size = 120, weight = 700, color = "#ffffff", w = 1024, h = 256} = opt;
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  const x = c.getContext("2d")!;
  x.font = `${weight} ${size}px "SF Pro Display"`;
  x.fillStyle = color;
  x.textAlign = "center";
  x.textBaseline = "middle";
  x.fillText(text, w / 2, h / 2);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}

/* fade a whole model: every material is owned by the model, so opacity can be set per model.
   Opaque materials switch to transparent only while fading, so sorting stays clean at rest. */
export function prepFade(root: THREE.Object3D) {
  const mats: {m: THREE.Material & {opacity: number}; base: number; tr: boolean; dw: boolean}[] = [];
  root.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.material) return;
    const list = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    for (const m of list as any[]) if (!mats.find((e) => e.m === m)) mats.push({m, base: m.opacity ?? 1, tr: m.transparent, dw: m.depthWrite});
  });
  let last = -1;
  return (o: number) => {
    root.visible = o > 0.004;
    if (Math.abs(o - last) < 1e-4) return;
    last = o;
    for (const e of mats) {
      e.m.opacity = e.base * o;
      e.m.transparent = e.tr || o < 0.999;
      e.m.needsUpdate = e.m.transparent !== e.tr;
    }
  };
}

export const clamp = (x: number) => Math.min(1, Math.max(0, x));
export const smooth = (x: number) => { const t = clamp(x); return t * t * (3 - 2 * t); };
export const ease = (x: number) => 1 - (1 - clamp(x)) ** 3;
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

/* selective bloom: objects on layer 1 glow; objects flagged noOcclude never hide a glow behind them */
export function glow<T extends THREE.Object3D>(o: T): T {
  o.traverse((c) => { c.layers.enable(1); c.userData.glow = true; });
  return o;
}
