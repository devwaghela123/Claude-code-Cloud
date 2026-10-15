/* Effects: flowing pipes, particle fields, light ribbons. Everything is a pure function of time. */
import * as THREE from "three";
import {C, glow} from "./kit";

/* ---------------------------------------------------------------- flow pipe
   A pipe whose contents travel: a dim core, bright pulses moving along it, and a soft additive halo.
   reveal (0..1) draws the pipe from its start, like water arriving. */
const flowVS = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`;
const flowFS = `uniform vec3 color; uniform float opacity, time, reveal, speed, density, base, len;
  varying vec2 vUv;
  void main(){
    float u = vUv.x;
    if (u > reveal) discard;
    float ph = u * len * density - time * speed;
    float pulse = pow(0.5 + 0.5 * sin(ph * 6.2831), 6.0);
    float head = smoothstep(reveal - 0.04, reveal, u) * step(reveal, 0.999);
    float k = base + (1.0 - base) * pulse + head * 1.5;
    float edge = smoothstep(0.0, 0.015, u);
    gl_FragColor = vec4(color * k, opacity * edge * clamp(k, 0.0, 1.0));
  }`;

export type Flow = {group: THREE.Group; set: (p: {o: number; reveal?: number; t: number; speed?: number; color?: THREE.Color}) => void};

export function flowPipe(pts: THREE.Vector3[], r: number, color: THREE.Color, opts: {density?: number; base?: number; halo?: number} = {}): Flow {
  const curve = new THREE.CatmullRomCurve3(pts, false, "catmullrom", 0.05);
  const len = curve.getLength();
  const segs = Math.max(40, Math.round(len * 40));
  const mk = (rad: number, gain: number, add: boolean) => new THREE.Mesh(new THREE.TubeGeometry(curve, segs, rad, 10, false),
    new THREE.ShaderMaterial({
      uniforms: {color: {value: color.clone().multiplyScalar(gain)}, opacity: {value: 1}, time: {value: 0}, reveal: {value: 1},
        speed: {value: 1.2}, density: {value: opts.density ?? 1.6}, base: {value: opts.base ?? 0.35}, len: {value: len}},
      vertexShader: flowVS, fragmentShader: flowFS, transparent: true, depthWrite: false, toneMapped: false,
      blending: add ? THREE.AdditiveBlending : THREE.NormalBlending,
    }));
  const core = mk(r, 2.4, false);
  const halo = mk(r * (opts.halo ?? 3.2), 0.5, true);
  const group = new THREE.Group();
  group.add(halo, core);
  glow(group);
  const mats = [core.material as THREE.ShaderMaterial, halo.material as THREE.ShaderMaterial];
  const gains = [2.4, 0.5];
  return {
    group,
    set: ({o, reveal = 1, t, speed = 1.2, color: col}) => {
      group.visible = o > 0.003 && reveal > 0.003;
      mats.forEach((m, i) => {
        m.uniforms.opacity.value = o * (i ? 0.55 : 1);
        m.uniforms.time.value = t;
        m.uniforms.reveal.value = reveal;
        m.uniforms.speed.value = speed;
        if (col) m.uniforms.color.value.copy(col).multiplyScalar(gains[i]);
      });
    },
  };
}

/* ---------------------------------------------------------------- particles
   N soft glowing points. A user function places particle i at time t (writes x,y,z, alpha, size). */
const ptsVS = `attribute float alpha; attribute float psize; attribute vec3 pcolor;
  varying float vA; varying vec3 vC;
  uniform float scale;
  void main(){ vA = alpha; vC = pcolor; vec4 mv = modelViewMatrix * vec4(position, 1.0);
    gl_PointSize = psize * scale / max(0.1, -mv.z); gl_Position = projectionMatrix * mv; }`;
const ptsFS = `varying float vA; varying vec3 vC; uniform float opacity;
  void main(){ vec2 d = gl_PointCoord - 0.5; float r = length(d) * 2.0; if (r > 1.0) discard;
    float a = exp(-r * r * 3.5) * vA * opacity; gl_FragColor = vec4(vC * a * 1.6, a); }`;

export type Place = (i: number, t: number, out: Float32Array) => void; // out = [x,y,z,alpha,size,r,g,b]
export type Particles = {points: THREE.Points; set: (o: number, t: number) => void};

export function particles(n: number, place: Place, color: THREE.Color, add = true): Particles {
  const g = new THREE.BufferGeometry();
  const pos = new Float32Array(n * 3), al = new Float32Array(n), sz = new Float32Array(n), col = new Float32Array(n * 3);
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  g.setAttribute("alpha", new THREE.BufferAttribute(al, 1));
  g.setAttribute("psize", new THREE.BufferAttribute(sz, 1));
  g.setAttribute("pcolor", new THREE.BufferAttribute(col, 3));
  const mat = new THREE.ShaderMaterial({uniforms: {opacity: {value: 1}, scale: {value: 360}}, vertexShader: ptsVS, fragmentShader: ptsFS,
    transparent: true, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, toneMapped: false});
  const points = new THREE.Points(g, mat);
  points.frustumCulled = false;
  glow(points);
  const tmp = new Float32Array(8);
  return {
    points,
    set: (o, t) => {
      points.visible = o > 0.003;
      if (!points.visible) return;
      mat.uniforms.opacity.value = o;
      for (let i = 0; i < n; i++) {
        tmp[3] = 1; tmp[4] = 1; tmp[5] = color.r; tmp[6] = color.g; tmp[7] = color.b;
        place(i, t, tmp);
        pos[i * 3] = tmp[0]; pos[i * 3 + 1] = tmp[1]; pos[i * 3 + 2] = tmp[2];
        al[i] = tmp[3]; sz[i] = tmp[4];
        col[i * 3] = tmp[5]; col[i * 3 + 1] = tmp[6]; col[i * 3 + 2] = tmp[7];
      }
      for (const k of ["position", "alpha", "psize", "pcolor"]) (g.attributes[k] as THREE.BufferAttribute).needsUpdate = true;
    },
  };
}

/* deterministic hash noise */
export const hash = (i: number, k = 0) => {
  const s = Math.sin(i * 127.1 + k * 311.7) * 43758.5453;
  return s - Math.floor(s);
};

/* a falling water stream (shower, tap): bright drops in a cone, plus a splash ring */
export function stream(n: number, from: THREE.Vector3, h: number, spread: number, color: THREE.Color, rate = 1.7): Particles {
  return particles(n, (i, t, o) => {
    const ph = (hash(i) + t * rate * (0.8 + 0.4 * hash(i, 3))) % 1;
    const a = hash(i, 1) * Math.PI * 2, r = spread * Math.sqrt(hash(i, 2)) * (0.25 + ph);
    o[0] = from.x + Math.cos(a) * r; o[1] = from.y - ph * ph * h; o[2] = from.z + Math.sin(a) * r;
    o[3] = 0.9 * Math.min(1, ph * 8) * (1 - ph * 0.4); o[4] = 0.35 + 0.35 * hash(i, 4);
    o[5] = color.r; o[6] = color.g; o[7] = color.b;
  }, color);
}

export {C};
