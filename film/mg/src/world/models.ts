/* Procedural models: an architectural cutaway home, the AVITOR unit, its tank, glass tokens, city typologies. */
import * as THREE from "three";
import {RoundedBoxGeometry} from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import {M, C, box, slab, cyl, sphere, tube, plumb, contactShadow, radial, prepFade, textTexture, V, glow} from "./kit";
import {flowPipe, Flow, particles, Particles, hash, stream} from "./fx";
import {artPrint} from "./tex";

/* ================================================================ the home
   Two floors, front wall cut away. Ground: living (left), kitchen (right). First: bedroom (left), bathroom (right).
   Flat roof carries AVITOR and its tank. Old-way props: a split AC on the right wall, a geyser in the bathroom, a meter. */
export const ROOF = 6.1;
export const UNIT_AT = V(1.05, ROOF, -1.05);
export const TANK_AT = V(2.35, ROOF, -1.2);
export const SHOWER_AT = V(2.45, 5.12, -1.55);
export const TAP_AT = V(1.6, 1.3, -1.72);

function wallX(x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, win: [number, number, number, number], mat: THREE.Material, glass: THREE.Material,
  frame?: THREE.Material, outerMat?: THREE.Material) {
  const g = new THREE.Group();
  const [wy0, wy1, wz0, wz1] = win;
  g.add(slab(x0, y0, z0, x1, wy0, z1, mat), slab(x0, wy1, z0, x1, y1, z1, mat),
    slab(x0, wy0, z0, x1, wy1, wz0, mat), slab(x0, wy0, wz1, x1, wy1, z1, mat));
  const gl = slab(x0 + 0.03, wy0, wz0, x1 - 0.03, wy1, wz1, glass);
  gl.castShadow = false;
  g.add(gl);
  const out = x0 < 0 ? x0 : x1, sgn = x0 < 0 ? -1 : 1;
  if (outerMat) {                                    // cladding skin on the outside face only, around the opening
    const o0 = out, o1 = out + sgn * 0.035, lo = Math.min(o0, o1), hi = Math.max(o0, o1);
    g.add(slab(lo, y0, z0, hi, wy0, z1, outerMat), slab(lo, wy1, z0, hi, y1, z1, outerMat),
      slab(lo, wy0, z0, hi, wy1, wz0, outerMat), slab(lo, wy0, wz1, hi, wy1, z1, outerMat));
  }
  if (frame) {                                       // anthracite window frame + mullion
    const f0 = out + sgn * (outerMat ? 0.035 : 0), f1 = f0 + sgn * 0.05, lo = Math.min(f0, f1), hi = Math.max(f0, f1), t = 0.06;
    g.add(slab(lo, wy0 - t, wz0 - t, hi, wy0, wz1 + t, frame), slab(lo, wy1, wz0 - t, hi, wy1 + t, wz1 + t, frame),
      slab(lo, wy0, wz0 - t, hi, wy1, wz0, frame), slab(lo, wy0, wz1, hi, wy1, wz1 + t, frame),
      slab(lo, wy0, (wz0 + wz1) / 2 - 0.02, hi, wy1, (wz0 + wz1) / 2 + 0.02, frame));
  }
  return g;
}

export type House = {
  group: THREE.Group; fade: (o: number) => void;
  tint: Record<"living" | "kitchen" | "bed" | "bath", THREE.MeshBasicMaterial>; lamps: THREE.PointLight[];
  windows: THREE.MeshBasicMaterial;
  ac: THREE.Group; acFan: THREE.Object3D; acFade: (o: number) => void;
  geyser: THREE.Group; geyserGlow: THREE.MeshBasicMaterial; geyserFade: (o: number) => void;
  meter: THREE.Group; meterFade: (o: number) => void; meterScreen: {tex: THREE.CanvasTexture; ctx: CanvasRenderingContext2D};
  cassettes: THREE.Vector3[];
};

export function buildHouse(): House {
  const g = new THREE.Group();
  const clay = M.render(), wood = M.oak(), furn = M.paint("#B08661", 0.55), glass = M.glass(), darkc = M.anthracite(), frame = M.anthracite();
  const inner = M.render("#EFE9E0"), timber = M.timber(), plinth = M.stone("#8F8A82");
  // structure: stone plinth, rendered walls, timber skin on the right, anthracite frames and roof edge
  g.add(slab(-3.25, 0, -2.4, 3.25, 0.15, 2.4, plinth));
  g.add(slab(-3.0, 0.15, -2.15, -0.06, 0.18, 2.3, wood));
  g.add(slab(0.06, 0.15, -2.15, 3.0, 0.17, 2.3, M.stone("#CFC8BC")));
  g.add(slab(-3.1, 0.15, -2.35, 3.1, ROOF, -2.15, inner));                             // back wall
  g.add(wallX(-3.1, -2.95, 0.15, 2.9, -2.35, 2.3, [0.95, 2.35, -1.3, 1.1], clay, glass, frame));
  g.add(wallX(-3.1, -2.95, 3.1, 5.85, -2.35, 2.3, [3.95, 5.3, -1.3, 1.1], clay, glass, frame));
  g.add(wallX(2.95, 3.1, 0.15, 2.9, -2.35, 2.3, [0.95, 2.35, -0.6, 1.4], inner, glass, frame, timber));
  g.add(wallX(2.95, 3.1, 3.1, 5.85, -2.35, 2.3, [4.2, 5.3, 0.2, 1.4], inner, glass, frame, timber));
  g.add(slab(-3.1, 2.9, -2.35, 3.1, 3.1, 2.35, clay));                                  // first floor slab
  g.add(slab(-3.0, 3.1, -2.15, -0.06, 3.12, 2.3, wood));
  g.add(slab(0.06, 3.1, -2.15, 3.0, 3.12, 2.3, M.stone("#E2DDD4")));
  g.add(slab(-3.25, 5.85, -2.5, 3.25, ROOF, 2.5, clay));                                // roof with a slim overhang
  g.add(slab(-3.27, 5.83, -2.52, 3.27, 5.9, 2.52, darkc));                              // anthracite fascia
  for (const [a2, b2, c2, d2] of [[-3.25, -2.5, 3.25, -2.4], [-3.25, 2.4, 3.25, 2.5], [-3.25, -2.5, -3.15, 2.5], [3.15, -2.5, 3.25, 2.5]])
    g.add(slab(a2, ROOF, b2, c2, ROOF + 0.3, d2, clay), slab(a2 - 0.01, ROOF + 0.3, b2 - 0.01, c2 + 0.01, ROOF + 0.34, d2 + 0.01, darkc));
  g.add(slab(-0.06, 0.15, -2.15, 0.06, 2.9, 1.0, inner), slab(-0.06, 3.1, -2.15, 0.06, 5.85, 1.0, inner)); // partitions
  // living room: oak slat feature wall, oatmeal sofa, terracotta cushions, sage rug, oak table, plant, lamp
  g.add(slab(-2.92, 0.18, -2.15, -0.1, 2.9, -2.12, M.timber("#A87C55")));
  const sofa = M.fabric("#CDBFAB"), terra = M.fabric("#B9674A");
  g.add(slab(-2.6, 0.18, -1.2, -0.5, 0.195, 0.9, M.fabric("#8E9A8B")));
  g.add(slab(-2.55, 0.18, -2.05, -0.75, 0.58, -1.25, sofa, 0.06), slab(-2.55, 0.5, -2.1, -0.75, 1.02, -1.83, sofa, 0.06));
  g.add(slab(-2.7, 0.18, -2.05, -2.5, 0.76, -1.25, sofa, 0.05), slab(-0.8, 0.18, -2.05, -0.6, 0.76, -1.25, sofa, 0.05));
  g.add(slab(-2.35, 0.58, -1.86, -1.95, 0.92, -1.72, terra, 0.06), slab(-1.35, 0.58, -1.86, -0.95, 0.92, -1.72, terra, 0.06));
  g.add(slab(-2.0, 0.46, -0.65, -1.1, 0.52, 0.05, furn, 0.02));
  for (const [x, z] of [[-1.95, -0.6], [-1.15, -0.6], [-1.95, 0.0], [-1.15, 0.0]]) g.add(cyl(0.022, 0.3, darkc, x, 0.33, z, 8));
  g.add(cyl(0.11, 0.05, M.paint("#2F4A63", 0.4), -1.75, 0.545, -0.3, 24), sphere(0.06, M.paint("#C9A45C", 0.5), -1.35, 0.58, -0.25));
  g.add(cyl(0.17, 0.4, M.paint("#B9674A", 0.8), -0.42, 0.38, -1.85, 24));
  for (const [dx, dy, r] of [[0, 0.95, 0.3], [0.12, 1.18, 0.22], [-0.12, 1.12, 0.2], [0.03, 1.36, 0.16]]) g.add(sphere(r, M.leaf("#5E7A57"), -0.42 + dx, dy, -1.85));
  g.add(cyl(0.012, 1.5, darkc, -2.75, 0.93, -0.6, 8), sphere(0.13, M.glow(new THREE.Color("#FFD9A8"), 1.4), -2.75, 1.72, -0.6));
  // kitchen: sage fronts, oak tops, island with pendant lights, stools
  const sage = M.paint("#8C9A86", 0.6), top = M.stone("#E7E1D6");
  g.add(slab(0.25, 0.17, -2.12, 2.85, 0.96, -1.5, sage), slab(0.22, 0.96, -2.14, 2.88, 1.02, -1.45, top));
  g.add(slab(1.35, 0.9, -2.0, 1.85, 1.025, -1.6, M.dark()));
  g.add(tube(plumb([[1.6, 1.02, -1.98], [1.6, 1.42, -1.98], [1.6, 1.42, -1.72], [1.6, 1.32, -1.72]], 0.08), 0.022, M.steel()));
  g.add(slab(0.25, 1.8, -2.12, 2.85, 2.5, -1.78, sage, 0.02));
  g.add(slab(0.25, 1.05, -2.15, 2.85, 1.8, -2.12, M.stone("#D9D2C6")));               // splashback
  g.add(slab(0.9, 0.17, -0.3, 2.45, 0.93, 0.45, sage, 0.03), slab(0.85, 0.93, -0.35, 2.5, 0.99, 0.5, furn, 0.01));
  for (const x of [1.15, 1.65, 2.15]) g.add(cyl(0.15, 0.04, furn, x, 0.72, 0.85, 24), cyl(0.02, 0.55, darkc, x, 0.45, 0.85, 8));
  for (const x of [1.25, 2.05]) {
    g.add(cyl(0.006, 1.2, darkc, x, 2.3, 0.07, 6));
    const shade = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.17, 0.2, 32, 1, true), M.paint("#2C3036", 0.4));
    (shade.material as THREE.Material).side = THREE.DoubleSide; shade.position.set(x, 1.62, 0.07); g.add(shade);
    g.add(glow(sphere(0.05, M.glow(new THREE.Color("#FFD9A8"), 2.0), x, 1.55, 0.07)));
  }
  // bedroom: oak headboard, linen, dusty-blue throw, art print, wardrobe
  const linen = M.fabric("#F2EEE6"), blanket = M.fabric("#7F90A6");
  g.add(slab(-2.65, 3.12, -2.12, -0.95, 4.25, -2.0, furn, 0.02));
  g.add(slab(-2.6, 3.12, -2.0, -1.0, 3.45, -0.05, M.fabric("#D9D2C6"), 0.04), slab(-2.58, 3.45, -1.98, -1.02, 3.62, -0.08, linen, 0.06));
  g.add(slab(-2.6, 3.5, -1.15, -1.0, 3.66, -0.03, blanket, 0.05));
  g.add(slab(-2.45, 3.62, -1.95, -1.9, 3.78, -1.6, linen, 0.06), slab(-1.7, 3.62, -1.95, -1.15, 3.78, -1.6, linen, 0.06));
  g.add(slab(-0.9, 3.12, -2.1, -0.45, 3.6, -1.65, furn, 0.02), cyl(0.09, 0.3, M.paint("#E9DFCF", 0.6), -0.67, 3.75, -1.88, 20));
  const art = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 1.0), new THREE.MeshStandardMaterial({map: artPrint(), roughness: 0.8}));
  art.position.set(-1.8, 4.85, -2.13); g.add(art, slab(-2.23, 4.33, -2.15, -1.37, 5.37, -2.135, darkc));
  g.add(slab(-2.92, 3.12, 0.4, -2.35, 5.3, 1.6, M.paint("#C9A47C", 0.6), 0.02));
  // bathroom: stone tiles, glass screen, shower, basin, mirror
  g.add(slab(0.08, 3.12, -2.14, 2.94, 5.84, -2.12, M.stone("#D8D2C8")));
  g.add(slab(1.95, 3.12, -2.12, 2.95, 3.18, -0.85, M.paint("#F4F4F2", 0.3)));
  const pane = slab(1.93, 3.18, -0.88, 1.96, 5.3, -0.85, glass); pane.castShadow = false; g.add(pane);
  const pane2 = slab(1.93, 3.18, -2.12, 1.96, 5.3, -0.9, glass); pane2.castShadow = false; g.add(pane2);
  g.add(tube(plumb([[2.45, 5.85, -1.55], [2.45, 5.2, -1.55]], 0.05), 0.02, M.steel()));
  g.add(cyl(0.17, 0.035, M.steel(), SHOWER_AT.x, 5.17, SHOWER_AT.z, 40));
  g.add(slab(0.3, 3.12, -2.1, 1.45, 3.95, -1.6, furn, 0.02), cyl(0.2, 0.08, M.paint("#FAFAF8", 0.25), 0.88, 3.99, -1.86, 32));
  g.add(slab(0.4, 4.3, -2.11, 1.35, 5.2, -2.09, M.paint("#9FB0BF", 0.06)));
  // ceiling cassettes (AVITOR indoor units)
  const cassettes = [V(-1.5, 2.86, -0.3), V(1.55, 2.86, -0.6), V(-1.6, 5.81, 0.35)];
  for (const p of cassettes) {
    const c = new THREE.Group();
    c.add(box(0.66, 0.08, 0.66, M.panel(), 0, 0, 0, 0.02));
    c.add(box(0.36, 0.02, 0.36, M.paint("#D5D3CE", 0.5), 0, -0.045, 0));
    for (let k = 0; k < 4; k++) {
      const s = box(0.4, 0.012, 0.05, M.dark(), 0, -0.042, 0.25);
      const piv = new THREE.Group(); piv.rotation.y = (k * Math.PI) / 2; piv.add(s); c.add(piv);
    }
    c.position.copy(p);
    g.add(c);
  }
  // room tints: air you can see (cool blue / warm amber), additive volumes
  const tintMat = () => new THREE.MeshBasicMaterial({color: "#000000", transparent: true, opacity: 1, blending: THREE.AdditiveBlending, depthWrite: false});
  const tint = {living: tintMat(), kitchen: tintMat(), bed: tintMat(), bath: tintMat()};
  const lamps = [V(-1.5, 2.2, -0.7), V(1.5, 2.2, -0.7), V(-1.5, 5.15, -0.7), V(1.4, 5.15, -0.9)].map((p) => {
    const l = new THREE.PointLight("#ffffff", 0, 4.8, 2); l.position.copy(p); g.add(l); return l; });
  const vol = (m: THREE.Material, a: number[]) => { const b = slab(a[0], a[1], a[2], a[3], a[4], a[5], m); b.castShadow = b.receiveShadow = false; b.renderOrder = 5; b.userData.noOcclude = true; g.add(b); };
  vol(tint.living, [-2.94, 0.2, -2.1, -0.08, 2.88, 2.25]);
  vol(tint.kitchen, [0.08, 0.2, -2.1, 2.94, 2.88, 2.25]);
  vol(tint.bed, [-2.94, 3.14, -2.1, -0.08, 5.83, 2.25]);
  vol(tint.bath, [0.08, 3.14, -2.1, 2.94, 5.83, 2.25]);
  // windows glow at night
  const windows = new THREE.MeshBasicMaterial({color: "#000000", transparent: true, blending: THREE.AdditiveBlending, depthWrite: false});
  for (const [x, y0, y1, z0, z1] of [[-3.13, 0.95, 2.35, -1.3, 1.1], [-3.13, 3.95, 5.3, -1.3, 1.1], [3.13, 0.95, 2.35, -0.6, 1.4], [3.13, 4.2, 5.3, 0.2, 1.4]]) {
    const w = new THREE.Mesh(new THREE.PlaneGeometry(z1 - z0, y1 - y0), windows);
    w.position.set(x, (y0 + y1) / 2, (z0 + z1) / 2);
    w.rotation.y = x < 0 ? -Math.PI / 2 : Math.PI / 2;
    g.add(w);
  }
  // ---- old way: split AC outdoor unit on the right wall
  const ac = new THREE.Group();
  ac.add(box(0.32, 0.6, 0.85, M.paint("#E9E8E4", 0.5), 0, 0, 0, 0.03));
  ac.add(cyl(0.21, 0.02, M.dark(), 0.165, 0.0, -0.1, 40));
  (ac.children[1] as THREE.Mesh).rotation.z = Math.PI / 2;
  const acFan = new THREE.Group();
  for (let k = 0; k < 3; k++) { const b = box(0.012, 0.36, 0.09, M.paint("#2A2C30"), 0, 0, 0); b.rotation.x = (k * Math.PI * 2) / 3; acFan.add(b); }
  acFan.position.set(0.17, 0, -0.1); ac.add(acFan);
  for (let k = 0; k < 6; k++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.04 + k * 0.034, 0.004, 6, 48), M.steel()); r.rotation.y = Math.PI / 2; r.position.set(0.185, 0, -0.1); ac.add(r); }
  for (let k = 0; k < 8; k++) ac.add(box(0.01, 0.025, 0.2, M.dark(), 0.165, -0.2 + k * 0.055, 0.27));
  ac.add(slab(-0.2, -0.36, -0.42, 0.25, -0.32, -0.38, M.steel()), slab(-0.2, -0.36, 0.38, 0.25, -0.32, 0.42, M.steel()));
  ac.position.set(3.27, 4.55, 0.85);
  g.add(ac);
  const acFade = prepFade(ac);
  // ---- old way: geyser on the bathroom wall
  const geyser = new THREE.Group();
  geyser.add(cyl(0.24, 0.8, M.panel(), 0, 0, 0, 40));
  geyser.add(sphere(0.24, M.panel(), 0, 0.4, 0), sphere(0.24, M.panel(), 0, -0.4, 0));
  (geyser.children[1] as THREE.Mesh).scale.y = 0.35; (geyser.children[2] as THREE.Mesh).scale.y = 0.35;
  const geyserGlow = M.glow(C.red, 3) as THREE.MeshBasicMaterial;
  const coil: THREE.Vector3[] = [];
  for (let k = 0; k <= 80; k++) { const a = (k / 80) * Math.PI * 12; coil.push(V(Math.cos(a) * 0.12, -0.3 + 0.6 * (k / 80), Math.sin(a) * 0.12 + 0.13)); }
  geyser.add(glow(tube(coil, 0.012, geyserGlow, 300)));
  const win = new THREE.Mesh(new THREE.CylinderGeometry(0.245, 0.245, 0.66, 40, 1, true, -0.6, 1.2), M.glass());
  geyser.add(win);
  geyser.add(cyl(0.05, 0.02, M.steel(), 0.0, 0.1, 0.25, 24));
  (geyser.children[geyser.children.length - 1] as THREE.Mesh).rotation.x = Math.PI / 2;
  geyser.position.set(0.42, 4.75, -0.95);
  g.add(geyser);
  const geyserFade = prepFade(geyser);
  // ---- electricity meter on the right wall, low
  const meter = new THREE.Group();
  meter.add(box(0.1, 0.55, 0.42, M.paint("#E7E6E2", 0.5), 0, 0, 0, 0.02));
  const mc = document.createElement("canvas"); mc.width = 512; mc.height = 160;
  const ctx = mc.getContext("2d")!;
  const tex = new THREE.CanvasTexture(mc); tex.colorSpace = THREE.SRGBColorSpace;
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.36, 0.11), new THREE.MeshBasicMaterial({map: tex, toneMapped: false, transparent: true}));
  scr.rotation.y = Math.PI / 2; scr.position.set(0.051, 0.08, 0);
  meter.add(scr);
  meter.position.set(3.16, 1.55, 1.7);
  g.add(meter);
  const meterFade = prepFade(meter);

  const fade = prepFade(g);
  return {group: g, fade, tint, lamps, windows, ac, acFan, acFade, geyser, geyserGlow, geyserFade, meter, meterFade, meterScreen: {tex, ctx}, cassettes};
}

export function drawMeter(s: {tex: THREE.CanvasTexture; ctx: CanvasRenderingContext2D}, value: number, hot: number) {
  const x = s.ctx;
  x.fillStyle = "#0b0d10"; x.fillRect(0, 0, 512, 160);
  x.font = `700 104px "SF Pro Display"`; x.textAlign = "center"; x.textBaseline = "middle";
  const r = 255, gg = Math.round(200 - 110 * hot), b = Math.round(120 - 80 * hot);
  x.fillStyle = `rgb(${r},${gg},${b})`;
  x.fillText(value.toFixed(1).padStart(7, "0"), 256, 84);
  s.tex.needsUpdate = true;
}

/* ================================================================ AVITOR unit (outdoor), base on y=0, front +z */
export type Unit = {group: THREE.Group; fade: (o: number) => void; fan: THREE.Group; led: THREE.MeshBasicMaterial; sweep: THREE.Mesh};
let logoTex: THREE.Texture | null = null;
function unitLogo() {
  if (logoTex) return logoTex;
  const c = document.createElement("canvas"); c.width = 1024; c.height = 256;
  const x = c.getContext("2d")!;
  x.font = `800 150px "SF Pro Display"`; x.textAlign = "center"; x.textBaseline = "middle";
  x.fillStyle = "#1A1C22"; x.fillText("AVITOR", 512, 112);
  x.fillStyle = "#E0102A"; x.fillRect(250, 196, 262, 14);
  x.fillStyle = "#1A4FF0"; x.fillRect(512, 196, 262, 14);
  logoTex = new THREE.CanvasTexture(c); logoTex.colorSpace = THREE.SRGBColorSpace; logoTex.anisotropy = 8;
  return logoTex;
}
export function buildUnit(): Unit {
  const g = new THREE.Group();
  const panel = M.panel();
  const W = 0.99, D = 0.6, H = 1.27;
  g.add(box(W, H - 0.08, D, panel, 0, 0.08 + (H - 0.08) / 2, 0, 0.035));
  g.add(box(W + 0.02, 0.035, D + 0.02, M.paint("#D9D7D1", 0.35), 0, H + 0.0, 0, 0.012));
  g.add(slab(-W / 2 + 0.04, 0, -D / 2 + 0.03, -W / 2 + 0.12, 0.09, D / 2 - 0.03, M.dark()), slab(W / 2 - 0.12, 0, -D / 2 + 0.03, W / 2 - 0.04, 0.09, D / 2 - 0.03, M.dark()));
  const fy = 0.86, R = 0.33, fz = D / 2;
  const shroud = new THREE.Mesh(new THREE.CylinderGeometry(R + 0.02, R + 0.02, 0.02, 64), M.black());
  shroud.rotation.x = Math.PI / 2; shroud.position.set(0, fy, fz); g.add(shroud);
  const fan = new THREE.Group();
  for (let k = 0; k < 3; k++) {
    const sh = new THREE.Shape(); sh.moveTo(0, 0.03); sh.bezierCurveTo(0.12, 0.08, 0.24, 0.2, 0.3, 0.3); sh.bezierCurveTo(0.2, 0.3, 0.06, 0.2, -0.02, 0.05);
    const bl = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, {depth: 0.01, bevelEnabled: false}), M.paint("#2A2C31", 0.45));
    bl.rotation.z = (k * Math.PI * 2) / 3; fan.add(bl);
  }
  fan.add(cyl(0.06, 0.05, M.dark(), 0, 0, 0, 24)); (fan.children[3] as THREE.Mesh).rotation.x = Math.PI / 2;
  fan.position.set(0, fy, fz + 0.015); g.add(fan);
  const wire = M.steel();
  for (let i = 0; i < 11; i++) {
    const r = new THREE.Mesh(new THREE.TorusGeometry(0.05 + (R - 0.05) * (i / 10), 0.0045, 6, 64), wire);
    r.position.set(0, fy, fz + 0.045 - 0.02 * (i / 10) ** 2); g.add(r);
  }
  for (const a of [Math.PI / 4, -Math.PI / 4]) { const b = box(0.012, (R + 0.08) * 2, 0.012, wire, 0, fy, fz + 0.05); b.rotation.z = a; g.add(b); }
  g.add(slab(-W / 2 + 0.02, 0.5, fz - 0.005, W / 2 - 0.02, 0.506, fz + 0.002, M.dark()));
  const logo = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.105), new THREE.MeshBasicMaterial({map: unitLogo(), transparent: true}));
  logo.position.set(0, 0.32, fz + 0.004); g.add(logo);
  const led = M.glow(C.green, 2.5) as THREE.MeshBasicMaterial;
  g.add(glow(box(0.16, 0.012, 0.01, led, W / 2 - 0.16, 1.18, fz + 0.002)));
  for (const [y, col] of [[0.3, "#1A4FF0"], [0.42, "#E0102A"], [0.62, "#1A4FF0"], [0.74, "#E0102A"]] as [number, string][]) {
    const p = cyl(0.03, 0.14, M.steel(), -W / 2 - 0.07, y, 0.08, 20); p.rotation.z = Math.PI / 2; g.add(p);
    const t = cyl(0.033, 0.035, M.paint(col, 0.4), -W / 2 - 0.1, y, 0.08, 20); t.rotation.z = Math.PI / 2; g.add(t);
  }
  for (let i = 0; i < 9; i++) g.add(slab(W / 2 - 0.003, 0.2 + i * 0.1, -D / 2 + 0.06, W / 2 + 0.003, 0.22 + i * 0.1, D / 2 - 0.06, M.paint("#CFCDC7", 0.5)));
  // a light sweep (specular band) used on the reveal
  const sweep = new THREE.Mesh(new THREE.PlaneGeometry(0.25, 2.2), new THREE.MeshBasicMaterial({map: radial([[0, "rgba(255,255,255,0.9)"], [1, "rgba(255,255,255,0)"]]),
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false}));
  sweep.position.set(0, 0.65, fz + 0.06); sweep.rotation.z = 0.35; sweep.visible = false; g.add(sweep);
  g.add(contactShadow(1.6, 1.1, 0.8));
  return {group: g, fade: prepFade(g), fan, led, sweep};
}

/* ================================================================ hot water tank: white body, red band, cutaway window with the water level */
export type Tank = {group: THREE.Group; fade: (o: number) => void; setFill: (f: number, t: number) => void};
export function buildTank(): Tank {
  const g = new THREE.Group();
  const R = 0.34, H = 1.3;
  const shell = new THREE.Mesh(new THREE.CylinderGeometry(R, R, H, 64, 1, true, 0.7, Math.PI * 2 - 1.4), M.panel());
  (shell.material as THREE.Material).side = THREE.DoubleSide;
  shell.position.y = 0.1 + H / 2; shell.castShadow = true; g.add(shell);
  const glassC = new THREE.Mesh(new THREE.CylinderGeometry(R, R, H, 32, 1, true, -0.7, 1.4), M.glass());
  (glassC.material as THREE.MeshPhysicalMaterial).opacity = 0.12;
  glassC.position.y = 0.1 + H / 2; g.add(glassC);
  g.add(cyl(R + 0.005, 0.04, M.panel(), 0, 0.1 + H, 0, 64), cyl(R + 0.005, 0.04, M.panel(), 0, 0.1, 0, 64));
  g.add(sphere(R, M.panel(), 0, 0.1 + H, 0)); (g.children[g.children.length - 1] as THREE.Mesh).scale.y = 0.3;
  const band = new THREE.Mesh(new THREE.CylinderGeometry(R + 0.006, R + 0.006, 0.09, 64, 1, true, 0.7, Math.PI * 2 - 1.4), M.paint("#D3122A", 0.4));
  (band.material as THREE.Material).side = THREE.DoubleSide; band.position.y = 0.1 + H * 0.78; g.add(band);
  for (const a of [0, 2.1, 4.2]) g.add(slab(Math.cos(a) * 0.24 - 0.02, 0, Math.sin(a) * 0.24 - 0.02, Math.cos(a) * 0.24 + 0.02, 0.1, Math.sin(a) * 0.24 + 0.02, M.dark()));
  const water = new THREE.Mesh(new THREE.CylinderGeometry(R - 0.03, R - 0.03, 1, 48), new THREE.MeshBasicMaterial({color: C.amber.clone().multiplyScalar(0.46), toneMapped: false, transparent: true, opacity: 0.9}));
  g.add(water);
  const surf = new THREE.Mesh(new THREE.CircleGeometry(R - 0.03, 48), new THREE.MeshBasicMaterial({color: C.gold.clone().multiplyScalar(1.1), toneMapped: false, transparent: true}));
  surf.rotation.x = -Math.PI / 2; g.add(glow(surf));
  const bubbles = particles(40, (i, t, o) => {
    const ph = (hash(i) + t * (0.3 + 0.3 * hash(i, 2))) % 1;
    const a = hash(i, 1) * 6.28, r = (R - 0.08) * Math.sqrt(hash(i, 3));
    o[0] = Math.cos(a) * r; o[1] = 0.12 + ph * fillH; o[2] = Math.sin(a) * r; o[3] = 0.8 * Math.sin(ph * Math.PI); o[4] = 0.25;
  }, C.gold);
  g.add(bubbles.points);
  let fillH = 0;
  g.add(contactShadow(1.0, 1.0, 0.8));
  const fade = prepFade(g);
  return {
    group: g, fade,
    setFill: (f, t) => {
      fillH = Math.max(0.001, f * (H - 0.04));
      water.visible = surf.visible = f > 0.005;
      water.scale.y = fillH; water.position.y = 0.12 + fillH / 2;
      surf.position.y = 0.121 + fillH + 0.004 * Math.sin(t * 3);
      bubbles.set(f > 0.02 ? 1 : 0, t);
    },
  };
}

/* ================================================================ glass token with a glowing glyph */
let puckTex: THREE.Texture | null = null;
function puckTexture() {
  if (puckTex) return puckTex;
  puckTex = radial([[0, "#3a3f49"], [0.55, "#1d2027"], [1, "#0c0d11"]]);
  return puckTex;
}
export type Glyph = "snow" | "drop" | "bolt" | "sun" | "ice" | "floor" | "pool" | "check";
function glyphShapes(kind: Glyph): THREE.BufferGeometry[] {
  const out: THREE.BufferGeometry[] = [];
  const ext = {depth: 0.05, bevelEnabled: true, bevelSize: 0.01, bevelThickness: 0.01, bevelSegments: 2};
  const drop = () => { const sh = new THREE.Shape(); sh.moveTo(0, 0.48); sh.bezierCurveTo(0.12, 0.25, 0.34, 0.02, 0.32, -0.16);
    sh.bezierCurveTo(0.3, -0.36, 0.16, -0.46, 0, -0.46); sh.bezierCurveTo(-0.16, -0.46, -0.3, -0.36, -0.32, -0.16);
    sh.bezierCurveTo(-0.34, 0.02, -0.12, 0.25, 0, 0.48); return sh; };
  const wave = (y: number, w = 0.42, amp = 0.06) => { const pts: THREE.Vector3[] = []; for (let k = 0; k <= 30; k++) { const u = k / 30; pts.push(V(-w + 2 * w * u, y + Math.sin(u * Math.PI * 3) * amp, 0)); }
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, 0.035, 8, false); };
  if (kind === "snow") {
    for (let k = 0; k < 3; k++) {
      const b = new THREE.BoxGeometry(0.07, 0.9, 0.06); b.rotateZ((k * Math.PI) / 3); out.push(b);
      for (const sg of [1, -1]) for (const sd of [1, -1]) { const tw = new THREE.BoxGeometry(0.05, 0.2, 0.05); tw.rotateZ(sd * 0.7); tw.translate(0, sg * 0.3, 0); tw.rotateZ((k * Math.PI) / 3); out.push(tw); }
    }
  } else if (kind === "drop" || kind === "ice") {
    const geo = new THREE.ExtrudeGeometry(drop(), ext); geo.translate(0, 0, -0.025); out.push(geo);
  } else if (kind === "bolt") {
    const sh = new THREE.Shape(); sh.moveTo(0.08, 0.5); sh.lineTo(-0.26, -0.04); sh.lineTo(-0.02, -0.04); sh.lineTo(-0.1, -0.5);
    sh.lineTo(0.26, 0.06); sh.lineTo(0.02, 0.06); sh.lineTo(0.08, 0.5);
    const geo = new THREE.ExtrudeGeometry(sh, ext); geo.translate(0, 0, -0.025); out.push(geo);
  } else if (kind === "sun") {
    out.push(new THREE.CylinderGeometry(0.17, 0.17, 0.06, 40).rotateX(Math.PI / 2));
    for (let k = 0; k < 8; k++) { const r = new THREE.BoxGeometry(0.05, 0.13, 0.05); r.translate(0, 0.32, 0); r.rotateZ((k * Math.PI) / 4); out.push(r); }
  } else if (kind === "floor") {
    for (const y of [0.22, 0, -0.22]) out.push(wave(y));
  } else if (kind === "pool") {
    for (const y of [0.05, -0.2]) out.push(wave(y, 0.42, 0.07));
    for (const x of [-0.16, 0.16]) { const r = new THREE.BoxGeometry(0.045, 0.5, 0.045); r.translate(x, 0.3, 0); out.push(r); }
  } else if (kind === "check") {
    const sh = new THREE.Shape(); sh.moveTo(-0.36, 0.02); sh.lineTo(-0.24, 0.14); sh.lineTo(-0.08, -0.02); sh.lineTo(0.3, 0.36); sh.lineTo(0.42, 0.24); sh.lineTo(-0.08, -0.26); sh.lineTo(-0.36, 0.02);
    const geo = new THREE.ExtrudeGeometry(sh, ext); geo.translate(0, 0, -0.025); out.push(geo);
  }
  return out;
}
export type Token = {group: THREE.Group; fade: (o: number) => void; inner: THREE.Group};
export function buildToken(kind: Glyph, color: THREE.Color): Token {
  const g = new THREE.Group();
  const inner = new THREE.Group();
  const face = new THREE.Mesh(new THREE.CylinderGeometry(0.78, 0.78, 0.22, 96), new THREE.MeshBasicMaterial({map: puckTexture(), transparent: true}));
  face.rotation.x = Math.PI / 2; inner.add(face);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.78, 0.013, 8, 128), new THREE.MeshBasicMaterial({color: color.clone().multiplyScalar(1.1), toneMapped: false, transparent: true, opacity: 0.85}));
  rim.position.z = 0.11; inner.add(glow(rim));
  const glyph = new THREE.MeshBasicMaterial({color: color.clone().multiplyScalar(1.8), toneMapped: false, transparent: true});
  const gg = new THREE.Group(); gg.position.z = 0.16; gg.scale.setScalar(0.82);
  for (const geo of glyphShapes(kind)) gg.add(new THREE.Mesh(geo, glyph));
  inner.add(glow(gg));
  g.add(inner);
  const halo = new THREE.Mesh(new THREE.PlaneGeometry(2.5, 2.5), new THREE.MeshBasicMaterial({map: radial([[0, `rgba(${Math.round(color.r * 255)},${Math.round(color.g * 255)},${Math.round(color.b * 255)},0.35)`], [1, "rgba(0,0,0,0)"]]),
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}));
  halo.position.z = -0.2; g.add(halo);
  return {group: g, fade: prepFade(g), inner};
}

/* ================================================================ city typologies (white clay) */
export type Building = {group: THREE.Group; fade: (o: number) => void; label: string};
export function buildBuildings(): Building[] {
  const mk = (label: string, fill: (g: THREE.Group) => void): Building => {
    const g = new THREE.Group(); fill(g); g.add(contactShadow(3.2, 2.6, 0.7)); return {group: g, fade: prepFade(g), label};
  };
  const clay = M.clay, win = () => M.paint("#2B2F36", 0.25);
  return [
    mk("Homes", (g) => {
      g.add(slab(-0.9, 0, -0.7, 0.9, 1.2, 0.7, clay(), 0.02), slab(-0.95, 1.2, -0.75, 0.95, 1.3, 0.75, clay()));
      g.add(slab(-0.2, 1.3, -0.6, 0.8, 2.1, 0.6, clay(), 0.02), slab(-0.25, 2.1, -0.65, 0.85, 2.18, 0.65, clay()));
      g.add(slab(-0.7, 0.3, 0.69, -0.1, 1.0, 0.72, win()), slab(0.15, 0.0, 0.69, 0.6, 0.95, 0.72, M.wood()), slab(0.0, 1.5, 0.59, 0.6, 1.95, 0.62, win()));
    }),
    mk("Hotels", (g) => {
      g.add(slab(-0.75, 0, -0.65, 0.75, 4.2, 0.65, clay(), 0.02));
      for (let i = 0; i < 9; i++) g.add(slab(-0.82, 0.5 + i * 0.42, -0.2, 0.82, 0.54 + i * 0.42, 0.78, clay()), slab(-0.7, 0.58 + i * 0.42, 0.64, 0.7, 0.86 + i * 0.42, 0.66, win()));
      g.add(slab(-1.2, 0, -0.9, 1.2, 0.45, 0.9, clay(), 0.02));
    }),
    mk("Hospitals", (g) => {
      g.add(slab(-1.3, 0, -0.7, 1.3, 1.9, 0.7, clay(), 0.02), slab(-0.5, 1.9, -0.6, 0.5, 2.6, 0.6, clay(), 0.02));
      for (let r = 0; r < 3; r++) g.add(slab(-1.15, 0.3 + r * 0.5, 0.69, 1.15, 0.55 + r * 0.5, 0.72, win()));
      const red = M.glow(C.red, 1.6);
      g.add(glow(slab(-0.08, 2.0, 0.6, 0.08, 2.45, 0.64, red)), glow(slab(-0.23, 2.15, 0.6, 0.23, 2.3, 0.64, red)));
    }),
    mk("Offices", (g) => {
      g.add(slab(-0.7, 0, -0.7, 0.7, 5.2, 0.7, M.paint("#3A4250", 0.12)));
      for (let i = 0; i < 16; i++) g.add(slab(-0.72, 0.3 + i * 0.31, -0.72, 0.72, 0.33 + i * 0.31, 0.72, clay()));
      for (const x of [-0.71, -0.24, 0.24, 0.71]) g.add(slab(x - 0.015, 0, 0.7, x + 0.015, 5.2, 0.73, clay()));
    }),
    mk("Industry", (g) => {
      g.add(slab(-1.4, 0, -0.8, 1.4, 1.1, 0.8, clay(), 0.02));
      for (let i = 0; i < 4; i++) { const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(0.7, 0); sh.lineTo(0.7, 0.45); sh.lineTo(0, 0);
        const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, {depth: 1.6, bevelEnabled: false}), clay()); m.position.set(-1.4 + i * 0.7, 1.1, -0.8); m.castShadow = true; g.add(m); }
      g.add(cyl(0.13, 2.6, clay(), 0.9, 1.3, -0.4, 24), cyl(0.11, 2.2, clay(), 1.2, 1.1, 0.2, 24));
      g.add(slab(-1.2, 0, 0.79, -0.5, 0.8, 0.82, win()));
    }),
    mk("Defence", (g) => {
      const hang = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 2.0, 48, 1, false, -Math.PI / 2, Math.PI), M.paint("#C9C9BE", 0.85));
      hang.rotation.x = Math.PI / 2; hang.rotation.z = Math.PI / 2; hang.rotation.y = 0; hang.position.set(0, 0, 0);
      hang.rotation.set(Math.PI / 2, 0, 0); hang.castShadow = true;
      const hg = new THREE.Group(); hg.add(hang); hg.rotation.y = Math.PI / 2; g.add(hg);
      g.add(slab(-0.55, 0, 0.98, 0.55, 0.8, 1.02, win()));
      g.add(cyl(0.02, 2.4, M.steel(), 1.4, 1.2, 0.6, 8), slab(1.42, 2.0, 0.59, 1.95, 2.35, 0.61, M.paint("#5E6B4A", 0.8)));
    }),
  ];
}

/* ================================================================ VRF box (generic competitor, grey, no brand) */
export function buildVRF() {
  const g = new THREE.Group();
  g.add(box(1.0, 1.3, 0.62, M.paint("#9EA2A8", 0.55), 0, 0.65, 0, 0.03));
  for (const x of [-0.24, 0.24]) {
    const d = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.02, 48), M.dark()); d.rotation.x = Math.PI / 2; d.position.set(x, 0.85, 0.31); g.add(d);
    for (let k = 0; k < 5; k++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.04 + k * 0.04, 0.004, 6, 48), M.steel()); r.position.set(x, 0.85, 0.33); g.add(r); }
  }
  g.add(contactShadow(1.6, 1.1, 0.8));
  return {group: g, fade: prepFade(g)};
}

export {flowPipe, particles, stream};
export type {Flow, Particles};

/* ================================================================ garden: lawn, deck, gravel path, hedges, trees, stepping stones */
export function buildGarden() {
  const g = new THREE.Group();
  const lawn = new THREE.Mesh(new THREE.CircleGeometry(11, 96), M.grass());
  (lawn.material as THREE.MeshStandardMaterial).transparent = true;
  (lawn.material as THREE.MeshStandardMaterial).alphaMap = radial([[0, "#ffffff"], [0.62, "#ffffff"], [1, "#000000"]], 512);
  lawn.rotation.x = -Math.PI / 2; lawn.position.y = 0.006; lawn.receiveShadow = true; g.add(lawn);
  const deck = M.oak("#9C7752");
  g.add(slab(-3.4, 0, 2.4, -0.2, 0.12, 4.0, deck));                                   // deck off the living room
  g.add(slab(0.2, 0.0, 2.45, 1.4, 0.03, 9.5, M.gravel()));                            // gravel path to the door
  for (let i = 0; i < 6; i++) g.add(slab(0.35, 0.02, 3.0 + i * 1.05, 1.25, 0.06, 3.55 + i * 1.05, M.stone("#A39C91")));
  const hedge = M.leaf("#3E5539");
  for (const [x0, z0, x1, z1, h] of [[-7.5, -3.2, -4.2, -2.4, 1.1], [4.4, -3.2, 7.6, -2.4, 1.1], [-7.4, -2.4, -6.6, 3.5, 0.9], [6.8, -2.4, 7.6, 2.0, 0.9]] as number[][])
    g.add(slab(x0, 0, z0, x1, h, z1, hedge, 0.3));
  const tree = (x: number, z: number, s: number, c: string) => {
    const t = new THREE.Group();
    t.add(cyl(0.09 * s, 1.6 * s, M.paint("#5A4636", 0.9), 0, 0.8 * s, 0, 12));
    const leaf = M.leaf(c);
    for (const [dx, dy, dz, r] of [[0, 2.2, 0, 1.0], [0.55, 1.9, 0.2, 0.7], [-0.5, 2.0, -0.2, 0.75], [0.1, 2.75, 0.1, 0.65], [-0.2, 2.5, 0.45, 0.55]])
      t.add(sphere(r * s, leaf, dx * s, dy * s, dz * s));
    t.position.set(x, 0, z); g.add(t);
  };
  tree(-6.2, -4.4, 1.25, "#4F6A49"); tree(6.0, -4.6, 1.1, "#5A7651"); tree(-5.6, 3.6, 0.8, "#647F5A");
  for (const [x, z] of [[-1.0, 3.2], [-2.6, 3.4]] as number[][]) g.add(cyl(0.22, 0.45, M.paint("#B9674A", 0.8), x, 0.34, z, 24), sphere(0.32, M.leaf("#5E7A57"), x, 0.82, z));
  return {group: g, fade: prepFade(g)};
}

/* ================================================================ the estate: what hot water reaches beyond the house
   underfloor heating in the rooms, a raised pool, an outdoor shower and a guest cabin. Each piece grows out of the ground. */
function serpentine() {
  const c = document.createElement("canvas"); c.width = c.height = 512;
  const x = c.getContext("2d")!;
  x.lineCap = "round"; x.lineJoin = "round";
  for (const [w, a] of [[26, 0.16], [12, 0.45], [5, 1.0]] as [number, number][]) {
    x.strokeStyle = `rgba(255,255,255,${a})`; x.lineWidth = w;
    x.beginPath(); x.moveTo(32, 24);
    for (let i = 0; i < 8; i++) { const y = 24 + i * 62; x.lineTo(480, y); x.arc(480, y + 31, 31, -Math.PI / 2, Math.PI / 2); x.lineTo(32, y + 62); if (i < 7) x.arc(32, y + 93, 31, -Math.PI / 2, Math.PI / 2, true); }
    x.stroke();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}
export function buildFloorHeat() {
  const g = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({map: serpentine(), color: C.amber.clone().multiplyScalar(0.9), transparent: true, opacity: 0, blending: THREE.AdditiveBlending,
    depthWrite: false, toneMapped: false});
  for (const [x0, x1, z0, z1, y] of [[-2.9, -0.12, -2.08, 2.2, 0.2], [0.12, 2.9, -2.08, 2.2, 0.185], [-2.9, -0.12, -2.08, 2.2, 3.135]]) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), mat);
    m.rotation.x = -Math.PI / 2; m.position.set((x0 + x1) / 2, y, (z0 + z1) / 2); m.renderOrder = 6; g.add(m);
  }
  glow(g);
  return {group: g, set: (o: number, t: number) => { g.visible = o > 0.003; mat.opacity = o * (0.8 + 0.2 * Math.sin(t * 2.2)); }};
}

export const POOL = {x0: 2.2, x1: 5.9, z0: 3.0, z1: 5.7, h: 0.34};
export const SHOWER_OUT = V(-3.0, 0, 5.3);
export const CABIN = {x0: -6.3, x1: -4.3, z0: -0.6, z1: 1.4};
export function buildEstate() {
  const parts: {g: THREE.Group; fade: (o: number) => void}[] = [];
  const part = (fill: (g: THREE.Group) => void) => { const g = new THREE.Group(); fill(g); parts.push({g, fade: prepFade(g)}); return g; };
  // raised pool: stone coping, deep teal water lit from inside, warm wisps above
  let water!: THREE.MeshStandardMaterial, caust!: THREE.MeshBasicMaterial;
  const pool = part((g) => {
    const {x0, x1, z0, z1, h} = POOL;
    const cope = M.stone("#CFC8BC");
    g.add(slab(x0, 0, z0, x1, h, z0 + 0.22, cope), slab(x0, 0, z1 - 0.22, x1, h, z1, cope), slab(x0, 0, z0, x0 + 0.22, h, z1, cope), slab(x1 - 0.22, 0, z0, x1, h, z1, cope));
    g.add(slab(x0 + 0.22, 0, z0 + 0.22, x1 - 0.22, 0.06, z1 - 0.22, M.paint("#2C6F7C", 0.6)));
    water = new THREE.MeshStandardMaterial({color: "#1F8FA3", emissive: new THREE.Color("#167C93"), emissiveIntensity: 0.55, roughness: 0.08, metalness: 0.1, transparent: true, opacity: 0.94});
    const w = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0 - 0.44, z1 - z0 - 0.44), water);
    w.rotation.x = -Math.PI / 2; w.position.set((x0 + x1) / 2, h - 0.04, (z0 + z1) / 2); g.add(w);
    const cc = document.createElement("canvas"); cc.width = cc.height = 256;
    const cx = cc.getContext("2d")!;
    cx.strokeStyle = "rgba(255,255,255,0.55)"; cx.lineWidth = 2.2;
    for (let i = 0; i < 46; i++) { cx.beginPath(); const px = hash(i) * 256, py = hash(i, 1) * 256, r = 10 + hash(i, 2) * 26; cx.ellipse(px, py, r, r * 0.7, hash(i, 3) * 3, 0, Math.PI * 2); cx.stroke(); }
    const ct = new THREE.CanvasTexture(cc); ct.wrapS = ct.wrapT = THREE.RepeatWrapping; ct.repeat.set(2.2, 1.6);
    caust = new THREE.MeshBasicMaterial({map: ct, color: new THREE.Color("#7FE8F0"), transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false});
    const cm = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0 - 0.44, z1 - z0 - 0.44), caust);
    cm.rotation.x = -Math.PI / 2; cm.position.set((x0 + x1) / 2, h - 0.035, (z0 + z1) / 2); g.add(glow(cm));
    g.add(slab(x0 - 0.5, 0, z0 - 0.4, x1 + 0.5, 0.025, z0, M.stone("#A39C91")));            // a stone apron
    g.add(contactShadow(x1 - x0 + 1.2, z1 - z0 + 1.0, 0.6));
    g.position.set(0, 0, 0);
  });
  const steam = particles(80, (i, t, o) => {
    const ph = (hash(i) + t * 0.1) % 1;
    o[0] = POOL.x0 + 0.4 + hash(i, 1) * (POOL.x1 - POOL.x0 - 0.8) + Math.sin(t * 0.7 + i) * 0.12; o[1] = POOL.h + ph * 1.3; o[2] = POOL.z0 + 0.4 + hash(i, 2) * (POOL.z1 - POOL.z0 - 0.8);
    o[3] = 0.22 * Math.sin(ph * Math.PI); o[4] = 0.7 + ph * 0.9; o[5] = 1; o[6] = 0.88; o[7] = 0.76;
  }, C.white);
  pool.add(steam.points);
  // outdoor shower on a stone pad by the deck
  let showerStream!: Particles;
  const shower = part((g) => {
    const {x, z} = SHOWER_OUT;
    g.add(slab(x - 0.6, 0, z - 0.6, x + 0.6, 0.05, z + 0.6, M.stone("#B9B2A6")));
    g.add(slab(x - 0.55, 0.05, z - 0.62, x + 0.55, 2.3, z - 0.5, M.timber("#8E6443")));
    g.add(cyl(0.03, 2.3, M.anthracite(), x, 1.2, z - 0.42, 12));
    g.add(tube(plumb([[x, 2.3, z - 0.42], [x, 2.38, z - 0.42], [x, 2.38, z - 0.05], [x, 2.3, z - 0.05]], 0.06), 0.025, M.anthracite()));
    g.add(cyl(0.15, 0.03, M.anthracite(), x, 2.27, z - 0.05, 32));
    showerStream = stream(90, V(x, 2.24, z - 0.05), 2.18, 0.12, C.amber, 1.4); g.add(showerStream.points);
  });
  // guest cabin: timber box, anthracite roof, a warm-lit window
  let cabinWin!: THREE.MeshBasicMaterial;
  const cabin = part((g) => {
    const {x0, x1, z0, z1} = CABIN;
    g.add(slab(x0 - 0.05, 0, z0 - 0.05, x1 + 0.05, 0.12, z1 + 0.05, M.stone("#8F8A82")));
    g.add(slab(x0, 0.12, z0, x1, 1.95, z1, M.timber("#7E5A3E")));
    g.add(slab(x0 - 0.15, 1.95, z0 - 0.15, x1 + 0.15, 2.08, z1 + 0.15, M.anthracite()));
    cabinWin = new THREE.MeshBasicMaterial({color: C.gold.clone().multiplyScalar(0.7), toneMapped: false});
    g.add(slab(x1 - 0.01, 0.45, z0 + 0.35, x1 + 0.02, 1.65, z1 - 0.35, cabinWin), slab(x1 + 0.02, 0.4, z0 + 0.3, x1 + 0.05, 1.7, z1 - 0.3, M.anthracite()));
    g.add(slab(x0 + 0.3, 0.12, z1 - 0.01, x0 + 1.0, 1.75, z1 + 0.02, M.anthracite()));
    g.add(contactShadow(3, 3, 0.7));
  });
  return {pool, shower, cabin, parts, steam, showerStream, water, caust, cabinWin};
}

/* ================================================================ homes of India: flat, bungalow, villa, row houses, penthouse.
   Real materials (render, timber, terracotta, glass), each with an AVITOR sized for it. Base at y=0, front +z. */
export type Home = {group: THREE.Group; fade: (o: number) => void; units: Unit[]; label: string; unitAt: THREE.Vector3};
export function buildHomes(): Home[] {
  let wi = 0;                                                     // windows: dark glass, about half of them lit warm
  const glassW = () => { const lit = hash(wi++, 11) > 0.45;
    return new THREE.MeshStandardMaterial({color: "#1C2330", roughness: 0.12, metalness: 0.4, emissive: new THREE.Color(lit ? "#FFB45E" : "#3A4A66"), emissiveIntensity: lit ? 0.6 : 0.25}); };
  const mk = (label: string, fill: (g: THREE.Group, put: (x: number, y: number, z: number, s: number, ry?: number) => void) => void): Home => {
    const g = new THREE.Group(); const units: Unit[] = []; let at = V(0, 0, 0);
    fill(g, (x, y, z, s, ry = 0) => { const u = buildUnit(); u.group.position.set(x, y, z); u.group.scale.setScalar(s); u.group.rotation.y = ry; g.add(u.group); units.push(u); at = V(x, y + 1.27 * s, z); });
    g.add(contactShadow(3.4, 2.8, 0.7));
    return {group: g, fade: prepFade(g), units, label, unitAt: at};
  };
  const render = (c = "#E6DFD3") => M.render(c), frame = () => M.anthracite();
  return [
    mk("Flats", (g, put) => {                                    // a mid-rise apartment block with balconies
      g.add(slab(-0.9, 0, -0.7, 0.9, 5.4, 0.7, render("#DCD3C6")));
      g.add(slab(-0.95, 5.4, -0.75, 0.95, 5.5, 0.75, frame()));
      for (let i = 0; i < 7; i++) {
        const y = 0.55 + i * 0.7;
        g.add(slab(-0.82, y, 0.7, 0.82, y + 0.05, 1.05, render("#EFEAE2")));                      // balcony slab
        g.add(slab(-0.82, y + 0.05, 1.02, 0.82, y + 0.3, 1.05, M.glass()));                        // glass rail
        g.add(slab(-0.62, y + 0.1, 0.69, 0.1, y + 0.55, 0.71, glassW()), slab(0.25, y + 0.1, 0.69, 0.65, y + 0.55, 0.71, M.timber("#8E6443")));
      }
      g.add(slab(-0.3, 0, 0.7, 0.3, 0.45, 0.75, frame()));
      put(0.5, 0.55 + 4 * 0.7 + 0.05, 0.86, 0.3);              // on one family's balcony
    }),
    mk("Bungalows", (g, put) => {                                // single storey, terracotta hip roof, veranda
      g.add(slab(-1.4, 0, -0.9, 1.4, 0.12, 1.15, M.stone("#8F8A82")));
      g.add(slab(-1.3, 0.12, -0.8, 1.3, 1.25, 0.7, render("#E9DCC6")));
      const roof = new THREE.Mesh(new THREE.ConeGeometry(2.05, 0.85, 4, 1), M.paint("#A9573A", 0.75));
      roof.rotation.y = Math.PI / 4; roof.scale.set(1.0, 1, 0.78); roof.position.set(0, 1.25 + 0.42, -0.05); roof.castShadow = true; g.add(roof);
      for (const x of [-1.2, -0.4, 0.4, 1.2]) g.add(cyl(0.05, 1.13, M.paint("#F2EEE6", 0.6), x, 0.68, 1.0, 16));
      g.add(slab(-1.3, 1.22, 0.7, 1.3, 1.28, 1.12, M.paint("#A9573A", 0.75)));
      g.add(slab(-1.0, 0.4, 0.69, -0.35, 1.0, 0.72, glassW()), slab(0.35, 0.4, 0.69, 1.0, 1.0, 0.72, glassW()), slab(-0.18, 0.12, 0.69, 0.18, 1.0, 0.72, M.oak("#8C6A48")));
      put(1.85, 0.0, 0.0, 0.5, -Math.PI / 2);                  // on a pad beside the house
      g.add(slab(1.55, 0, -0.45, 2.2, 0.04, 0.45, M.stone("#A39C91")));
    }),
    mk("Villas", (g, put) => {                                   // two storeys, cantilevered upper floor, a small pool
      g.add(slab(-1.4, 0, -0.9, 0.9, 1.25, 0.8, render("#ECE6DC")));
      g.add(slab(-1.1, 1.25, -0.9, 1.45, 2.4, 0.95, M.timber("#8E6443")));
      g.add(slab(-1.15, 2.4, -0.95, 1.5, 2.5, 1.0, frame()));
      g.add(slab(-1.2, 0.2, 0.79, 0.6, 1.1, 0.82, glassW()), slab(-0.8, 1.45, 0.94, 1.2, 2.2, 0.97, glassW()));
      g.add(slab(0.95, 0, 0.9, 1.75, 0.18, 1.5, M.stone("#CFC8BC")));
      const pw = new THREE.Mesh(new THREE.PlaneGeometry(0.66, 0.46), new THREE.MeshStandardMaterial({color: "#1F8FA3", emissive: new THREE.Color("#167C93"), emissiveIntensity: 0.6, roughness: 0.1}));
      pw.rotation.x = -Math.PI / 2; pw.position.set(1.35, 0.185, 1.2); g.add(pw);
      put(0.75, 2.5, -0.35, 0.46);                                // on the roof
    }),
    mk("Row houses", (g, put) => {                               // three attached homes, mono-pitch roofs
      const tones = ["#E6DFD3", "#D9C8B1", "#E2D6CC"];
      for (let i = 0; i < 3; i++) {
        const x0 = -1.5 + i * 1.0, x1 = x0 + 1.0;
        g.add(slab(x0, 0, -0.8, x1, 1.9, 0.7, render(tones[i])));
        const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(1.6, 0); sh.lineTo(1.6, 0.35); sh.lineTo(0, 0);
        const r = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, {depth: 1.0, bevelEnabled: false}), frame());
        r.rotation.y = Math.PI / 2; r.position.set(x0, 1.9, 0.75); r.castShadow = true; g.add(r);
        g.add(slab(x0 + 0.15, 1.05, 0.69, x1 - 0.15, 1.6, 0.72, glassW()), slab(x0 + 0.3, 0, 0.69, x0 + 0.62, 0.8, 0.72, M.oak("#8C6A48")));
        g.add(slab(x0 + 0.04, 0, 0.7, x0 + 0.06, 1.9, 0.74, frame()));
        put(x0 + 0.5, 1.9, -0.45, 0.27);
      }
    }),
    mk("Penthouses", (g, put) => {                               // the top of a tower: a glass pavilion and its terrace
      g.add(slab(-0.85, 0, -0.75, 0.85, 4.4, 0.75, render("#D6CEC2")));
      for (let i = 0; i < 7; i++) g.add(slab(-0.87, 0.5 + i * 0.55, 0.74, 0.87, 0.53 + i * 0.55, 0.77, frame()), slab(-0.7, 0.6 + i * 0.55, 0.74, 0.7, 0.95 + i * 0.55, 0.76, glassW()));
      g.add(slab(-0.95, 4.4, -0.85, 0.95, 4.5, 0.85, frame()));
      g.add(slab(-0.75, 4.5, -0.7, 0.35, 5.2, 0.25, M.glass()), slab(-0.78, 5.2, -0.73, 0.38, 5.27, 0.28, frame()));
      g.add(slab(-0.7, 4.52, -0.65, 0.3, 5.15, 0.2, new THREE.MeshBasicMaterial({color: C.gold.clone().multiplyScalar(0.35), toneMapped: false})));
      g.add(slab(-0.95, 4.5, 0.82, 0.95, 4.72, 0.85, M.glass()));
      for (const x of [0.6, -0.1]) g.add(sphere(0.12, M.leaf("#5E7A57"), x, 4.65, 0.55));
      put(0.62, 4.5, -0.4, 0.32);
    }),
  ];
}
