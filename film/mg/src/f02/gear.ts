/* Film 02 v3 gear, all new: AVITOR (to the product renders), its hot-water tank (0.9 x its height), a ceiling cassette,
   a standard top-discharge VRF outdoor unit, commercial water heaters, a salon hair dryer, a phone, small buildings. */
import * as THREE from "three";
import {C, M, box, slab, cyl, sphere, radial, contactShadow, prepFade, glow, V} from "../world/kit";
import {particles, hash, Particles} from "../world/fx";

const panel = (c = "#D9D6CF") => new THREE.MeshPhysicalMaterial({color: c, roughness: 0.42, clearcoat: 0.45, clearcoatRoughness: 0.3});

/* ---------------------------------------------------------------- AVITOR
   Tall cabinet: fan in the upper front panel, a seam below it, rounded corner posts, a cap that overhangs a little,
   the finned coil behind a square grille at the back, four pipe ports on the left side. Origin at the floor, centre. */
export const AV = {W: 1.0, D: 0.46, H: 1.3};
export type Avitor = {group: THREE.Group; fade: (o: number) => void; fan: THREE.Group; led: THREE.MeshBasicMaterial; ports: THREE.Vector3[]};
let wm: THREE.Texture | null = null;
function wordmark() {
  if (wm) return wm;
  const c = document.createElement("canvas"); c.width = 1024; c.height = 200;
  const x = c.getContext("2d")!;
  x.font = `700 132px "SF Pro Display"`; x.textAlign = "center"; x.textBaseline = "middle";
  x.fillStyle = "#30333A"; x.fillText("AVITOR", 512, 96);
  wm = new THREE.CanvasTexture(c); wm.colorSpace = THREE.SRGBColorSpace; wm.anisotropy = 8; return wm;
}
export function buildAvitor(): Avitor {
  const g = new THREE.Group();
  const {W, D, H} = AV;
  const body = panel(), post = panel("#E4E1DA"), dark = M.dark();
  g.add(slab(-W / 2 + 0.03, 0.06, -D / 2 + 0.02, W / 2 - 0.03, H - 0.03, D / 2 - 0.02, body, 0.01));
  for (const [x, z] of [[-1, -1], [-1, 1], [1, -1], [1, 1]]) g.add(box(0.06, H - 0.09, 0.06, post, x * (W / 2 - 0.03), 0.06 + (H - 0.09) / 2, z * (D / 2 - 0.03), 0.025));
  g.add(box(W + 0.03, 0.04, D + 0.03, panel("#ECEAE4"), 0, H - 0.01, 0, 0.015));
  g.add(slab(-W / 2 + 0.06, 0, -D / 2 + 0.05, -W / 2 + 0.16, 0.07, D / 2 - 0.05, dark), slab(W / 2 - 0.16, 0, -D / 2 + 0.05, W / 2 - 0.06, 0.07, D / 2 - 0.05, dark));
  const seam = M.paint("#A9A69F", 0.6);
  g.add(slab(-W / 2 + 0.06, 0.6, D / 2 - 0.019, W / 2 - 0.06, 0.607, D / 2 - 0.012, seam));
  g.add(slab(-W / 2 - 0.0, 0.6, -D / 2 + 0.06, -W / 2 + 0.031, 0.607, D / 2 - 0.06, seam));
  // fan, upper front
  const fy = 0.96, R = 0.27, fz = D / 2 - 0.015;
  const ring = new THREE.Mesh(new THREE.TorusGeometry(R + 0.012, 0.016, 10, 72), M.paint("#2C2E33", 0.5)); ring.position.set(0, fy, fz); g.add(ring);
  const hole = new THREE.Mesh(new THREE.CircleGeometry(R, 64), M.black()); hole.position.set(0, fy, fz - 0.002); g.add(hole);
  const fan = new THREE.Group();
  for (let k = 0; k < 4; k++) {
    const sh = new THREE.Shape(); sh.moveTo(0.03, -0.02); sh.bezierCurveTo(0.12, -0.06, 0.24, -0.02, 0.26, 0.07); sh.bezierCurveTo(0.17, 0.11, 0.07, 0.08, 0.02, 0.03);
    const bl = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, {depth: 0.006, bevelEnabled: false}), M.paint("#8D9096", 0.35));
    bl.rotation.z = (k * Math.PI) / 2; fan.add(bl);
  }
  const hub = cyl(0.055, 0.04, M.paint("#9A9DA3", 0.3), 0, 0, 0.01, 24); hub.rotation.x = Math.PI / 2; fan.add(hub);
  fan.position.set(0, fy, fz - 0.03); g.add(fan);
  const wire = M.steel();
  for (let i = 1; i <= 8; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(R * (i / 8), 0.0035, 5, 64), wire); r.position.set(0, fy, fz + 0.012); g.add(r); }
  for (const a of [Math.PI / 4, -Math.PI / 4]) { const b = box(0.01, R * 2.05, 0.008, wire, 0, fy, fz + 0.016); b.rotation.z = a; g.add(b); }
  // coil grille, upper back
  const coil = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.16, 0.62), new THREE.MeshStandardMaterial({color: "#8F98A3", metalness: 0.6, roughness: 0.35}));
  coil.rotation.y = Math.PI; coil.position.set(0, 0.97, -D / 2 + 0.005); g.add(coil);
  for (let i = 0; i <= 10; i++) g.add(slab(-W / 2 + 0.08 + i * (W - 0.16) / 10 - 0.006, 0.66, -D / 2 - 0.004, -W / 2 + 0.08 + i * (W - 0.16) / 10 + 0.006, 1.28, -D / 2 + 0.004, wire));
  for (let j = 0; j <= 8; j++) g.add(slab(-W / 2 + 0.08, 0.66 + j * 0.0775 - 0.006, -D / 2 - 0.004, W / 2 - 0.08, 0.66 + j * 0.0775 + 0.006, -D / 2 + 0.004, wire));
  // wordmark, lower front
  const logo = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.059), new THREE.MeshBasicMaterial({map: wordmark(), transparent: true}));
  logo.position.set(0, 0.42, D / 2 - 0.018); g.add(logo);
  const led = M.glow(C.green, 2.4) as THREE.MeshBasicMaterial;
  g.add(glow(box(0.1, 0.01, 0.006, led, W / 2 - 0.16, 1.22, D / 2 - 0.016)));
  // four ports, left side: chilled out/in (blue rings), hot out/in (red rings)
  const ports: THREE.Vector3[] = [];
  for (const [y, z, col] of [[0.86, 0.07, "#2F6BFF"], [0.72, 0.07, "#2F6BFF"], [0.42, 0.07, "#E0102A"], [0.28, 0.07, "#E0102A"]] as [number, number, string][]) {
    const p = cyl(0.032, 0.09, M.paint("#ECEBE6", 0.4), -W / 2 - 0.045, y, z, 24); p.rotation.z = Math.PI / 2; g.add(p);
    const t = cyl(0.036, 0.018, M.paint(col, 0.4), -W / 2 - 0.02, y, z, 24); t.rotation.z = Math.PI / 2; g.add(t);
    ports.push(V(-W / 2 - 0.09, y, z));
  }
  g.add(contactShadow(1.7, 1.0, 0.8));
  return {group: g, fade: prepFade(g), fan, led, ports};
}

/* ---------------------------------------------------------------- hot-water tank: 0.9 x AVITOR's height, red band */
export const TK = {R: 0.3, H: 1.17};
export type Tank = {group: THREE.Group; fade: (o: number) => void; setFill: (f: number, t: number) => void};
export function buildTank(): Tank {
  const g = new THREE.Group();
  const {R, H} = TK;
  const legH = 0.08, bodyH = H - legH - R * 0.28;
  const shell = new THREE.Mesh(new THREE.CylinderGeometry(R, R, bodyH, 64, 1, true, 0.75, Math.PI * 2 - 1.5), panel("#E6E3DC"));
  (shell.material as THREE.Material).side = THREE.DoubleSide; shell.position.y = legH + bodyH / 2; shell.castShadow = true; g.add(shell);
  const win = new THREE.Mesh(new THREE.CylinderGeometry(R, R, bodyH, 32, 1, true, -0.75, 1.5), M.glass());
  (win.material as THREE.MeshPhysicalMaterial).opacity = 0.14; win.position.y = shell.position.y; g.add(win);
  const dome = sphere(R, panel("#E6E3DC"), 0, legH + bodyH, 0); dome.scale.y = 0.28; g.add(dome);
  g.add(cyl(R + 0.004, 0.03, panel("#D2CFC8"), 0, legH + 0.015, 0, 64));
  const band = new THREE.Mesh(new THREE.CylinderGeometry(R + 0.005, R + 0.005, 0.07, 64, 1, true, 0.75, Math.PI * 2 - 1.5), M.paint("#C8142B", 0.4));
  (band.material as THREE.Material).side = THREE.DoubleSide; band.position.y = legH + bodyH * 0.8; g.add(band);
  for (const a of [0.4, 2.5, 4.6]) g.add(slab(Math.cos(a) * 0.2 - 0.02, 0, Math.sin(a) * 0.2 - 0.02, Math.cos(a) * 0.2 + 0.02, legH, Math.sin(a) * 0.2 + 0.02, M.dark()));
  const water = new THREE.Mesh(new THREE.CylinderGeometry(R - 0.025, R - 0.025, 1, 48), new THREE.MeshBasicMaterial({color: C.amber.clone().multiplyScalar(0.42), toneMapped: false, transparent: true, opacity: 0.88}));
  g.add(water);
  const surf = new THREE.Mesh(new THREE.CircleGeometry(R - 0.025, 48), new THREE.MeshBasicMaterial({color: C.gold.clone().multiplyScalar(1.0), toneMapped: false, transparent: true}));
  surf.rotation.x = -Math.PI / 2; g.add(glow(surf));
  let fillH = 0.001;
  const bub = particles(30, (i, t, o) => {
    const ph = (hash(i) + t * (0.25 + 0.3 * hash(i, 2))) % 1, a = hash(i, 1) * 6.28, r = (R - 0.07) * Math.sqrt(hash(i, 3));
    o[0] = Math.cos(a) * r; o[1] = legH + 0.03 + ph * fillH; o[2] = Math.sin(a) * r; o[3] = 0.7 * Math.sin(ph * Math.PI); o[4] = 0.22;
  }, C.gold);
  g.add(bub.points);
  g.add(contactShadow(0.9, 0.9, 0.8));
  return {group: g, fade: prepFade(g), setFill: (f, t) => {
    fillH = Math.max(0.001, f * (bodyH - 0.04));
    water.visible = surf.visible = f > 0.005;
    water.scale.y = fillH; water.position.y = legH + 0.02 + fillH / 2;
    surf.position.y = legH + 0.021 + fillH + 0.003 * Math.sin(t * 3);
    bub.set(f > 0.02 ? 1 : 0, t);
  }};
}

/* ---------------------------------------------------------------- ceiling cassette (four-way), with its slice of ceiling */
export type Cassette = {group: THREE.Group; led: THREE.MeshBasicMaterial; vanes: THREE.Mesh[]};
export function buildCassette(): Cassette {
  const g = new THREE.Group();
  g.add(slab(-0.5, 0.0, -0.5, 0.5, 0.03, 0.5, M.paint("#55595F", 0.9)));        // a thin slice of ceiling
  g.add(box(0.84, 0.04, 0.84, panel("#EEEDE8"), 0, -0.02, 0, 0.01));
  g.add(box(0.36, 0.012, 0.36, M.paint("#D5D4CF", 0.6), 0, -0.042, 0));
  const vanes: THREE.Mesh[] = [];
  for (let k = 0; k < 4; k++) {
    const v = box(0.5, 0.008, 0.06, M.paint("#2A2D33", 0.5), 0, -0.045, 0.33); const p = new THREE.Group(); p.add(v); p.rotation.y = (k * Math.PI) / 2; g.add(p); vanes.push(v);
  }
  const led = M.glow(C.ice, 2.2) as THREE.MeshBasicMaterial;
  g.add(glow(box(0.04, 0.006, 0.012, led, 0.3, -0.046, 0.3)));
  return {group: g, led, vanes};
}

/* ---------------------------------------------------------------- standard VRF outdoor unit: tall, two fans on top */
export type VRF = {group: THREE.Group; fade: (o: number) => void; fans: THREE.Group[]; vent: Particles};
export function buildVRF(): VRF {
  const g = new THREE.Group();
  const W = 1.24, D = 0.76, H = 1.68;
  const body = M.paint("#BFC2C6", 0.5);
  g.add(slab(-W / 2, 0.08, -D / 2, W / 2, H, D / 2, body, 0.012));
  g.add(slab(-W / 2 + 0.05, 0, -D / 2 + 0.05, W / 2 - 0.05, 0.08, D / 2 - 0.05, M.dark()));
  const grille = new THREE.MeshStandardMaterial({color: "#6E747B", metalness: 0.5, roughness: 0.5});
  for (let i = 0; i < 22; i++) g.add(slab(-W / 2 + 0.06, 0.55 + i * 0.045, D / 2 - 0.004, W / 2 - 0.06, 0.565 + i * 0.045, D / 2 + 0.006, grille));
  for (let i = 0; i < 22; i++) g.add(slab(-W / 2 - 0.006, 0.55 + i * 0.045, -D / 2 + 0.06, -W / 2 + 0.004, 0.565 + i * 0.045, D / 2 - 0.06, grille));
  g.add(slab(-W / 2 + 0.06, 0.12, D / 2 - 0.002, W / 2 - 0.06, 0.5, D / 2 + 0.004, M.paint("#B3B6BA", 0.5)));
  const fans: THREE.Group[] = [];
  for (const x of [-0.3, 0.3]) {
    const rim = cyl(0.27, 0.06, M.paint("#9DA1A6", 0.5), x, H + 0.03, 0, 48); g.add(rim);
    const hole = cyl(0.25, 0.062, M.black(), x, H + 0.031, 0, 48); g.add(hole);
    const f = new THREE.Group();
    for (let k = 0; k < 3; k++) { const b = box(0.22, 0.008, 0.07, M.paint("#3A3D42", 0.5), 0.12, 0, 0); const p = new THREE.Group(); p.add(b); p.rotation.y = (k * Math.PI * 2) / 3; f.add(p); }
    f.position.set(x, H + 0.04, 0); g.add(f); fans.push(f);
    for (let i = 1; i <= 5; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.05 * i, 0.004, 4, 48), M.steel()); r.rotation.x = Math.PI / 2; r.position.set(x, H + 0.066, 0); g.add(r); }
  }
  // hot air thrown up and away: the heat it took out of the rooms
  const vent = particles(160, (i, t, o) => {
    const ph = (hash(i) + t * (0.35 + 0.2 * hash(i, 1))) % 1, side = hash(i, 2) < 0.5 ? -0.3 : 0.3;
    const a = hash(i, 3) * 6.28, r = 0.22 * Math.sqrt(hash(i, 4)) * (1 + ph * 2.2);
    o[0] = side + Math.cos(a) * r + ph * 0.5; o[1] = H + 0.1 + ph * 2.2; o[2] = Math.sin(a) * r;
    o[3] = 0.55 * Math.sin(ph * Math.PI) * (1 - ph * 0.3); o[4] = 0.5 + ph * 0.9;
    o[5] = 1.0; o[6] = 0.48 + 0.2 * (1 - ph); o[7] = 0.2;
  }, C.amber);
  g.add(vent.points);
  g.add(contactShadow(2.0, 1.4, 0.8));
  return {group: g, fade: prepFade(g), fans, vent};
}

/* ---------------------------------------------------------------- commercial electric water heater (floor-standing) */
export type Heater = {group: THREE.Group; fade: (o: number) => void; glowMat: THREE.MeshBasicMaterial};
export function buildHeater(): Heater {
  const g = new THREE.Group();
  const R = 0.27, H = 1.45;
  g.add(cyl(R, H - 0.2, M.paint("#E9E9E6", 0.4), 0, 0.12 + (H - 0.2) / 2, 0, 48));
  const cap = sphere(R, M.paint("#E9E9E6", 0.4), 0, H - 0.08, 0); cap.scale.y = 0.3; g.add(cap);
  g.add(cyl(R + 0.005, 0.1, M.paint("#5A5E64", 0.5), 0, 0.17, 0, 48));
  g.add(cyl(0.012, 0.3, M.steel(), -0.1, H + 0.05, 0, 12), cyl(0.012, 0.3, M.steel(), 0.1, H + 0.05, 0, 12));
  const dial = new THREE.Mesh(new THREE.CircleGeometry(0.05, 32), M.paint("#2A2D33", 0.4)); dial.position.set(0, 0.42, R + 0.002); g.add(dial);
  const glowMat = M.glow(C.red, 2.0) as THREE.MeshBasicMaterial;
  const el = new THREE.Mesh(new THREE.PlaneGeometry(0.16, 0.025), glowMat); el.position.set(0, 0.26, R + 0.004); g.add(glow(el));
  for (let k = 0; k < 3; k++) g.add(slab(Math.cos(k * 2.1) * 0.18 - 0.02, 0, Math.sin(k * 2.1) * 0.18 - 0.02, Math.cos(k * 2.1) * 0.18 + 0.02, 0.12, Math.sin(k * 2.1) * 0.18 + 0.02, M.dark()));
  g.add(contactShadow(0.8, 0.8, 0.8));
  return {group: g, fade: prepFade(g), glowMat};
}

/* ---------------------------------------------------------------- salon hair dryer, standing on its nozzle-forward pose */
export type Dryer = {group: THREE.Group; fade: (o: number) => void; glowMat: THREE.MeshBasicMaterial; halo: THREE.Mesh};
export function buildDryer(): Dryer {
  const g = new THREE.Group();
  const body = M.paint("#23262C", 0.35), acc = M.paint("#B9BCC2", 0.3);
  const b = cyl(0.11, 0.34, body, 0, 0.42, 0, 40); b.rotation.z = Math.PI / 2; g.add(b);
  const back = cyl(0.115, 0.04, acc, -0.18, 0.42, 0, 40); back.rotation.z = Math.PI / 2; g.add(back);
  const noz = cyl(0.07, 0.16, body, 0.24, 0.42, 0, 32, 0.055); noz.rotation.z = -Math.PI / 2; g.add(noz);
  const h = box(0.075, 0.3, 0.06, body, -0.03, 0.24, 0, 0.03); h.rotation.z = -0.12; g.add(h);
  g.add(cyl(0.012, 0.12, acc, -0.05, 0.06, 0, 12));
  const glowMat = M.glow(C.green, 1.8) as THREE.MeshBasicMaterial;
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.055, 0.008, 8, 40), glowMat); ring.rotation.y = Math.PI / 2; ring.position.set(0.325, 0.42, 0); g.add(glow(ring));
  const halo = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.9), new THREE.MeshBasicMaterial({map: radial([[0, "rgba(61,224,168,0.45)"], [1, "rgba(0,0,0,0)"]]), transparent: true,
    blending: THREE.AdditiveBlending, depthWrite: false}));
  halo.rotation.x = -Math.PI / 2; halo.position.y = 0.005; g.add(halo);
  g.add(contactShadow(0.7, 0.4, 0.7));
  return {group: g, fade: prepFade(g), glowMat, halo};
}

/* ---------------------------------------------------------------- phone with a drawn screen (the AVITOR app) */
export type Phone = {group: THREE.Group; fade: (o: number) => void; draw: (state: number, press: number, t: number) => void};
export function buildPhone(): Phone {
  const g = new THREE.Group();
  g.add(box(0.78, 1.6, 0.075, M.paint("#1B1D22", 0.3), 0, 0, 0, 0.11));
  g.add(box(0.8, 1.62, 0.06, M.steel(), 0, 0, -0.005, 0.12));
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
    x.font = `500 32px "SF Pro Display"`; x.fillStyle = "#8E939C"; x.fillText("The Wellness Club · 7 rooms", 60, 272);
    const rooms = ["Reception", "Salon", "Gym", "Treatment A", "Treatment B", "Relax lounge", "Showers"];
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
      x.font = `500 34px "SF Pro Display"`; x.fillStyle = "#C9CDD3"; x.fillText("Today · 4:30 pm · One team", 360, by + 152); x.textAlign = "left";
    }
    tex.needsUpdate = true;
    void t;
  };
  draw(0, 0, 0);
  return {group: g, fade: prepFade(g), draw};
}

/* ---------------------------------------------------------------- small buildings for "where it fits" (each with its AVITOR) */
export type Bld = {group: THREE.Group; fade: (o: number) => void};
function lit(c = "#FFC98A", k = 0.9) { return new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(k), toneMapped: false}); }
function miniAv(g: THREE.Group, x: number, y: number, z: number, s = 0.32, ry = 0) {
  const a = buildAvitor(); a.group.scale.setScalar(s); a.group.position.set(x, y, z); a.group.rotation.y = ry; g.add(a.group);
}
export function buildPlaces(): Bld[] {
  const out: Bld[] = [];
  const wall = M.render("#D8D2C7"), darkWall = M.anthracite(), glass = lit("#FFC98A", 0.75), dim = lit("#E7B57D", 0.35);
  { // day spa: low courtyard bungalow, timber screen, lit glass
    const g = new THREE.Group();
    g.add(slab(-1.4, 0, -0.9, 1.4, 0.95, 0.9, wall, 0.01));
    g.add(slab(-1.5, 0.95, -1.0, 1.5, 1.03, 1.0, M.paint("#2D3036", 0.6)));
    g.add(slab(-1.1, 0.12, 0.9, 0.6, 0.8, 0.905, glass));
    for (let i = 0; i < 9; i++) g.add(slab(0.7 + i * 0.07, 0.05, 0.92, 0.73 + i * 0.07, 0.9, 0.96, M.timber()));
    miniAv(g, 1.15, 0, -1.25);
    g.add(contactShadow(3.6, 2.6, 0.7)); out.push({group: g, fade: prepFade(g)});
  }
  { // salon: shopfront at the foot of a 3-storey block
    const g = new THREE.Group();
    g.add(slab(-0.9, 0, -0.8, 0.9, 2.7, 0.8, wall, 0.01));
    g.add(slab(-0.8, 0.08, 0.8, 0.8, 0.78, 0.805, glass));
    for (const y of [1.05, 1.9]) for (const x of [-0.5, 0.0, 0.5]) g.add(slab(x - 0.17, y, 0.8, x + 0.17, y + 0.5, 0.805, dim));
    g.add(slab(-0.92, 0.8, 0.8, 0.92, 0.9, 0.95, M.paint("#2D3036", 0.6)));
    miniAv(g, 0.55, 2.7, -0.45);
    g.add(contactShadow(2.4, 2.2, 0.7)); out.push({group: g, fade: prepFade(g)});
  }
  { // gym: dark box, tall glass, a row of treadmill silhouettes
    const g = new THREE.Group();
    g.add(slab(-1.2, 0, -0.8, 1.2, 1.45, 0.8, darkWall, 0.01));
    g.add(slab(-1.1, 0.1, 0.8, 1.1, 1.3, 0.805, lit("#BFD8FF", 0.55)));
    for (let i = 0; i < 6; i++) g.add(slab(-0.95 + i * 0.36, 0.1, 0.62, -0.75 + i * 0.36, 0.42, 0.78, M.dark()));
    miniAv(g, -0.7, 1.45, -0.4);
    g.add(contactShadow(3.0, 2.2, 0.7)); out.push({group: g, fade: prepFade(g)});
  }
  { // hotel tower: one wellness floor lit warm
    const g = new THREE.Group();
    g.add(slab(-0.8, 0, -0.8, 0.8, 4.6, 0.8, M.render("#CFC9BF"), 0.01));
    for (let f = 0; f < 12; f++) {
      const y = 0.3 + f * 0.36, well = f === 3;
      g.add(slab(-0.7, y, 0.8, 0.7, y + 0.22, 0.805, well ? lit("#FFC98A", 1.0) : f % 3 === 0 ? dim : lit("#8FA6C6", 0.18)));
    }
    miniAv(g, 0.4, 4.6, -0.35); miniAv(g, -0.15, 4.6, -0.35);
    g.add(contactShadow(2.2, 2.2, 0.7)); out.push({group: g, fade: prepFade(g)});
  }
  return out;
}
