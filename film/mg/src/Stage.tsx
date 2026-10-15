/* The 3D stage: light ribbons in AVITOR red and blue, glass tokens, the unit, a filling tank, a house of light.
   Everything is a pure function of time, so every frame renders deterministically. */
import React, {useMemo} from "react";
import * as THREE from "three";
import {useThree} from "@react-three/fiber";
import {ThreeCanvas} from "@remotion/three";
import {RoomEnvironment} from "three/examples/jsm/environments/RoomEnvironment.js";
import {RoundedBoxGeometry} from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import {TL, Scene, beat, EASE, SOFT, clamp} from "./ui";

const V = (x: number, y: number, z = 0) => new THREE.Vector3(x, y, z);
const BLUE = new THREE.Color("#4F8DFF");
const RED = new THREE.Color("#FF4A2A");
const AMBER = new THREE.Color("#FF8A2A");

/* ------------------------------------------------------------------ state per scene */
type P = number[];                                  // control points flattened [x,y,z,...]
type State = {
  blue: P; red: P; bo: number; ro: number; brev: number; rrev: number; bspd: number; rspd: number;
  unit: P; uo: number; tank: P; to: number; fill: number; tok: P; tko: number; house: P; ho: number; cam: P;
};
const line = (x0: number, y0: number, x1: number, y1: number, bend = 0.4, z = 0): P => {
  const out: number[] = [];
  for (let i = 0; i < 6; i++) {
    const u = i / 5;
    out.push(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + Math.sin(u * Math.PI) * bend, z + Math.sin(u * Math.PI * 2) * 0.4);
  }
  return out;
};
const loop = (cx: number, cy: number, r: number, ph: number, tilt = 0.35): P => {
  const out: number[] = [];
  for (let i = 0; i < 6; i++) {
    const a = ph + (i / 5) * Math.PI * 1.7;
    out.push(cx + Math.cos(a) * r, cy + Math.sin(a) * r * tilt, Math.sin(a) * r);
  }
  return out;
};
const BASE: State = {
  blue: line(-6, 0.4, 6, 0.4, 0.3), red: line(-6, -0.4, 6, -0.4, -0.3), bo: 0, ro: 0, brev: 1, rrev: 1, bspd: 2, rspd: 2,
  unit: [0, -0.2, 0, 0, 1], uo: 0, tank: [3, -0.4, 0, 1], to: 0, fill: 0, tok: [-2.6, 0, 0, 0, 0, 0, 2.6, 0, 0, 1], tko: 0,
  house: [-3, -0.2, 0], ho: 0, cam: [0, 0, 10],
};

function sceneState(s: Scene, lt: number): State {
  const st: State = JSON.parse(JSON.stringify(BASE));
  const d = s.end - s.start;
  const p = clamp(lt / d);
  switch (s.name) {
    case "intro":
      st.blue = line(-6, 0.55, 6, 0.55, 0.35); st.red = line(-6, -0.6, 6, -0.6, -0.35);
      st.bo = clamp((lt - beat(s, 0.5)) / 1.2) * 0.9; st.ro = clamp((lt - beat(s, 0.7)) / 1.2) * 0.9;
      st.brev = clamp((lt - beat(s, 0.5)) / 1.6); st.rrev = clamp((lt - beat(s, 0.7)) / 1.6);
      st.cam = [0, 0, 10.4 - 0.4 * p];
      break;
    case "waste":                                   // heat leaves the AC and is thrown away, off to the right
      st.blue = line(-6, 0.9, 6, 0.9, 0.2); st.bo = 0.25;
      st.red = [-2.6, -0.2, 0, -1.2, 0.2, 0.6, 0.4, 0.9, 1, 2.2, 1.6, -0.5, 4.2, 2.4, -1.5, 7.5, 3.6, -3];
      st.ro = 0.95 * (1 - 0.6 * clamp((lt - beat(s, 0.8)) / 1.2)); st.rspd = 5;
      st.cam = [0.3 * p, 0, 10];
      break;
    case "twice":                                   // heat made again, flickering
      st.blue = line(-6, 0.9, 6, 0.9, 0.2); st.bo = 0.2;
      st.red = line(-6, -1.6, 0.8, -0.2, 0.8); st.ro = 0.6 + 0.35 * Math.abs(Math.sin(lt * 7)); st.rspd = 6;
      st.rrev = clamp(lt / 1.4);
      break;
    case "three":
    case "again": {
      const shown = s.name === "three" ? [beat(s, 0.41), beat(s, 0.58), beat(s, 0.74)] : [0, 0, 0];
      st.tko = 1;
      const spin = s.name === "again" ? lt * 2.2 : 0;
      const pos: number[] = [];
      for (let i = 0; i < 3; i++) {
        const a = spin + (i - 1) * 0.0;
        const x = s.name === "again" ? Math.sin(spin + i * 2.094) * 2.7 : (i - 1) * 2.7;
        const z = s.name === "again" ? Math.cos(spin + i * 2.094) * 1.2 - 0.6 : 0;
        const sc = EASE(clamp((lt - shown[i]) / 0.8)) * (s.name === "again" ? 0.9 + 0.12 * Math.cos(spin + i * 2.094) : 1);
        pos.push(x, 0.35, z + a * 0, sc);
      }
      st.tok = [pos[0], pos[1], pos[2], pos[3], pos[4], pos[5], pos[6], pos[8], pos[9], pos[11]].length ? pos.filter((_, k) => k % 4 !== 3).concat([1]) : st.tok;
      st.tok = [pos[0], pos[1], pos[2], pos[4], pos[5], pos[6], pos[8], pos[9], pos[10], 1];
      (st as any).toks = [pos[3], pos[7], pos[11]];
      st.blue = line(-6, -1.7, 6, -1.7, 0.2); st.red = line(-6, -1.9, 6, -1.9, -0.2); st.bo = 0.3; st.ro = 0.3;
      st.cam = [0, 0.1, 10 - 0.5 * p];
      break;
    }
    case "one": {
      const m = SOFT(clamp((lt - beat(s, 0.42)) / 1.3));            // the three merge into one
      st.tko = 1 - clamp((lt - beat(s, 0.42) - 1.0) / 0.4);
      st.tok = [-2.7 * (1 - m), 0.35, 0, 0, 0.35, 0, 2.7 * (1 - m), 0.35, 0, 1];
      (st as any).toks = [1 - 0.4 * m, 1 - 0.4 * m, 1 - 0.4 * m];
      const u = EASE(clamp((lt - beat(s, 0.42) - 1.0) / 1.6));
      st.uo = u; st.unit = [0, -0.35, 0, -0.55 + 0.9 * u + 0.08 * lt, 0.75 + 0.25 * u];
      st.blue = loop(0, -0.1, 2.0, lt * 0.6); st.red = loop(0, -0.1, 2.0, lt * 0.6 + Math.PI);
      st.bo = 0.85 * u; st.ro = 0.85 * u; st.bspd = 3; st.rspd = 3;
      st.cam = [0, 0, 10.2 - 0.6 * p];
      break;
    }
    case "how1": case "how2": case "how3": {
      st.uo = 1; st.unit = [0, -0.45, 0, 0.35 + 0.04 * lt, 0.62];
      st.ho = 1; st.house = [-3.25, -0.5, 0];
      st.to = s.name === "how3" ? EASE(clamp(lt / 0.9)) : (s.name === "how2" ? 0 : 0); st.tank = [3.2, -0.55, 0, 1];
      st.blue = line(-0.6, -0.1, -2.6, -0.2, 0.7, 0.3);
      st.red = s.name === "how3" ? line(0.6, -0.1, 2.8, -0.4, 0.6, 0.3) : line(-2.6, -0.6, -0.6, -0.4, -0.6, 0.3);
      st.bo = s.name === "how1" ? 0.95 : 0.35; st.ro = s.name === "how1" ? 0 : 0.95;
      st.brev = s.name === "how1" ? clamp((lt - beat(s, 0.6)) / 1.2) : 1;
      st.rrev = s.name === "how1" ? 0 : clamp((lt - beat(s, 0.25)) / 1.2);
      st.fill = s.name === "how3" ? clamp((lt - beat(s, 0.4)) / 2.2) * 0.85 : 0;
      st.bspd = 4; st.rspd = 4;
      st.cam = [0, 0.1, 10.6];
      break;
    }
    case "liters": case "power": case "temps": case "compare": case "who":
      st.blue = line(-6, -2.3, 6, -2.1, 0.3, -2); st.red = line(-6, -2.5, 6, -2.4, -0.3, -2);
      st.bo = 0.22; st.ro = 0.22; st.bspd = 1.2; st.rspd = 1.2;
      break;
    case "recap":
      { const m = SOFT(clamp((lt - beat(s, 0.76)) / 1.0));
        st.tko = 1 - clamp((lt - beat(s, 0.76) - 0.7) / 0.4);
        st.tok = [-2.7 * (1 - m), 0.75, 0, 0, 0.75, 0, 2.7 * (1 - m), 0.75, 0, 1]; }
      (st as any).toks = [EASE(clamp((lt - beat(s, 0.28)) / 0.8)), EASE(clamp((lt - beat(s, 0.44)) / 0.8)), EASE(clamp((lt - beat(s, 0.6)) / 0.8))];
      st.blue = line(-6, -1.9, 6, -1.9, 0.2); st.red = line(-6, -2.1, 6, -2.1, -0.2); st.bo = 0.3; st.ro = 0.3;
      break;
    case "omt": case "promise":
      break;
    case "close": {
      const u = EASE(clamp(lt / 1.8));
      st.uo = u; st.unit = [0, -0.4, 0, -0.5 + 0.07 * lt, 0.58];
      const flat = SOFT(clamp((lt - beat(s, 0.9)) / 1.4));
      st.blue = line(0, -1.3, 1.9, -1.3, 0.25 * (1 - flat), 0.4); st.red = line(-1.9, -1.3, 0, -1.3, -0.25 * (1 - flat), 0.4);
      st.bo = 0.9 * u * (1 - clamp((lt - (d - 2.2)) / 1.2)); st.ro = st.bo; st.bspd = 2; st.rspd = 2;
      st.cam = [0, 0, 10.4 - 0.4 * p];
      break;
    }
  }
  if ((st as any).toks === undefined) (st as any).toks = [0, 0, 0];
  return st;
}

function lerpState(a: any, b: any, k: number): any {
  if (typeof a === "number") return a + (b - a) * k;
  if (Array.isArray(a)) return a.map((v: number, i: number) => v + ((b[i] ?? v) - v) * k);
  const o: any = {};
  for (const key of Object.keys(a)) o[key] = lerpState(a[key], b[key] ?? a[key], k);
  return o;
}

export function stateAt(t: number) {
  const i = Math.max(0, TL.scenes.findIndex((s) => t >= s.start && t < s.end));
  const s = TL.scenes[i];
  const cur = sceneState(s, t - s.start);
  if (i > 0 && t - s.start < 1.1) {
    const ps = TL.scenes[i - 1];
    const prev = sceneState(ps, ps.end - ps.start);
    return lerpState(prev, cur, SOFT(clamp((t - s.start) / 1.1)));
  }
  return cur;
}

/* ------------------------------------------------------------------ elements */
const glowMat = (color: THREE.Color) => new THREE.ShaderMaterial({
  uniforms: {color: {value: color}, opacity: {value: 1}, time: {value: 0}, reveal: {value: 1}, speed: {value: 2}},
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `uniform vec3 color; uniform float opacity, time, reveal, speed; varying vec2 vUv;
    void main(){ float u = vUv.x; if (u > reveal) discard;
      float pulse = 0.62 + 0.38 * sin(u * 16.0 - time * speed);
      float edge = smoothstep(0.0, 0.05, u) * smoothstep(reveal, reveal - 0.07, u);
      gl_FragColor = vec4(color * pulse, opacity * edge); }`,
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
});

const Ribbon: React.FC<{pts: P; color: THREE.Color; opacity: number; reveal: number; speed: number; t: number; r?: number}> =
  ({pts, color, opacity, reveal, speed, t, r = 0.035}) => {
    const mats = useMemo(() => [glowMat(color), glowMat(color), glowMat(color.clone().lerp(new THREE.Color("#ffffff"), 0.6))], [color]);
    if (opacity < 0.005 || reveal < 0.005) return null;
    const vs: THREE.Vector3[] = [];
    for (let i = 0; i < pts.length; i += 3) vs.push(V(pts[i], pts[i + 1], pts[i + 2]));
    const curve = new THREE.CatmullRomCurve3(vs, false, "centripetal");
    const shells: [number, number][] = [[r * 6, 0.07], [r * 2.4, 0.25], [r * 0.6, 1.0]];
    return (
      <group>
        {shells.map(([rad, op], k) => {
          const m = mats[k];
          m.uniforms.opacity.value = opacity * op; m.uniforms.time.value = t; m.uniforms.reveal.value = reveal; m.uniforms.speed.value = speed;
          return <mesh key={k} geometry={new THREE.TubeGeometry(curve, 180, rad, 14, false)} material={m} />;
        })}
      </group>
    );
  };

function Env() {
  const gl = useThree((s) => s.gl);
  const scene = useThree((s) => s.scene);
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    gl.toneMapping = THREE.ACESFilmicToneMapping;
    gl.toneMappingExposure = 1.0;
  }, [gl, scene]);
  return null;
}

function Cam({p}: {p: P}) {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  cam.position.set(p[0], p[1], p[2]);
  cam.fov = 30;
  cam.lookAt(p[0] * 0.5, p[1] * 0.5, 0);
  cam.updateProjectionMatrix();
  return null;
}

/* AVITOR unit: deep cabinet, big fan behind a ring-and-X guard, posts and cap */
const Unit: React.FC<{u: P; o: number; t: number}> = ({u, o, t}) => {
  const g = useMemo(() => {
    const body = new RoundedBoxGeometry(1.98, 2.54, 1.2, 6, 0.06);
    const panel = new THREE.MeshPhysicalMaterial({color: "#dcd9d2", roughness: 0.42, clearcoat: 0.25, clearcoatRoughness: 0.3});
    const dark = new THREE.MeshStandardMaterial({color: "#0b0c0e", roughness: 0.7});
    const wire = new THREE.MeshStandardMaterial({color: "#c9cacc", metalness: 0.85, roughness: 0.32});
    const blade = new THREE.MeshStandardMaterial({color: "#2a2c30", metalness: 0.4, roughness: 0.45});
    const red = new THREE.MeshStandardMaterial({color: "#E0102A", roughness: 0.4});
    const blue = new THREE.MeshStandardMaterial({color: "#1A4FF0", roughness: 0.4});
    return {body, panel, dark, wire, blade, red, blue};
  }, []);
  if (o < 0.005) return null;
  for (const m of [g.panel, g.dark, g.wire, g.blade, g.red, g.blue]) { m.transparent = o < 0.999; m.opacity = o; }
  const [x, y, z, ry, s] = u;
  const fanY = 0.44, R = 0.62;
  return (
    <group position={[x, y, z]} rotation={[0.04, ry, 0]} scale={s}>
      <mesh geometry={g.body} material={g.panel} />
      <mesh position={[0, fanY, 0.6]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[R + 0.02, R + 0.02, 0.02, 96]} /><primitive object={g.dark} attach="material" /></mesh>
      <group position={[0, fanY, 0.58]} rotation={[0, 0, t * 5.5]}>
        {[0, 1, 2].map((k) => (
          <mesh key={k} rotation={[0, 0, (k * Math.PI * 2) / 3]} position={[0, 0, 0]}>
            <boxGeometry args={[0.2, R * 1.75, 0.012]} /><primitive object={g.blade} attach="material" />
          </mesh>
        ))}
      </group>
      {Array.from({length: 11}).map((_, i) => (
        <mesh key={i} position={[0, fanY, 0.625 - 0.02 * (1 - (i / 10) ** 2)]}>
          <torusGeometry args={[0.09 + (R - 0.09) * (i / 10), 0.005, 6, 96]} /><primitive object={g.wire} attach="material" />
        </mesh>
      ))}
      {[Math.PI / 4, -Math.PI / 4].map((a, i) => (
        <mesh key={i} position={[0, fanY, 0.63]} rotation={[0, 0, a]}><boxGeometry args={[0.012, (R + 0.14) * 2, 0.012]} /><primitive object={g.wire} attach="material" /></mesh>
      ))}
      <mesh position={[0, fanY, 0.64]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.07, 0.07, 0.03, 32]} /><primitive object={g.wire} attach="material" /></mesh>
      <mesh position={[0, -0.12, 0.601]}><boxGeometry args={[1.86, 0.008, 0.004]} /><primitive object={g.dark} attach="material" /></mesh>
      <mesh position={[-0.2, -0.55, 0.603]}><boxGeometry args={[0.4, 0.018, 0.004]} /><primitive object={g.red} attach="material" /></mesh>
      <mesh position={[0.2, -0.55, 0.603]}><boxGeometry args={[0.4, 0.018, 0.004]} /><primitive object={g.blue} attach="material" /></mesh>
    </group>
  );
};

const Tank: React.FC<{p: P; o: number; fill: number}> = ({p, o, fill}) => {
  const m = useMemo(() => ({
    glass: new THREE.MeshPhysicalMaterial({color: "#d9e2ee", roughness: 0.15, metalness: 0.1, clearcoat: 1, transparent: true, side: THREE.DoubleSide, depthWrite: false}),
    cap: new THREE.MeshStandardMaterial({color: "#c9ccd2", metalness: 0.8, roughness: 0.3, transparent: true}),
    hot: new THREE.MeshBasicMaterial({color: AMBER, transparent: true, toneMapped: false}),
    ring: new THREE.MeshStandardMaterial({color: "#E0102A", roughness: 0.35}),
  }), []);
  if (o < 0.005) return null;
  m.glass.opacity = 0.22 * o; m.cap.opacity = o; m.hot.opacity = 0.9 * o;
  const H = 2.0;
  return (
    <group position={[p[0], p[1], p[2]]} scale={p[3]}>
      <mesh material={m.glass}><cylinderGeometry args={[0.48, 0.48, H, 64, 1, true]} /></mesh>
      {fill > 0.01 && <mesh material={m.hot} position={[0, -H / 2 + (H * fill) / 2, 0]}><cylinderGeometry args={[0.45, 0.45, H * fill, 64]} /></mesh>}
      {[-H / 2, H / 2].map((yy, i) => <mesh key={i} material={m.cap} position={[0, yy, 0]}><cylinderGeometry args={[0.5, 0.5, 0.06, 64]} /></mesh>)}
      <mesh material={m.ring} position={[0, 0.45, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.49, 0.03, 8, 96]} /></mesh>
    </group>
  );
};

/* unlit graphite face: soft top-left sheen falling off to the rim, identical under any angle */
let puckTex: THREE.Texture | null = null;
function puckTexture() {
  if (puckTex) return puckTex;
  const c = document.createElement("canvas"); c.width = c.height = 256;
  const x = c.getContext("2d")!;
  const g = x.createRadialGradient(100, 90, 10, 128, 128, 140);
  g.addColorStop(0, "#3a3f49"); g.addColorStop(0.55, "#1d2027"); g.addColorStop(1, "#0c0d11");
  x.fillStyle = g; x.fillRect(0, 0, 256, 256);
  puckTex = new THREE.CanvasTexture(c); puckTex.colorSpace = THREE.SRGBColorSpace;
  return puckTex;
}

/* glass token with a glowing symbol: 0 = snowflake (cooling), 1 = drop (water heater), 2 = bolt (energy) */
const Token: React.FC<{kind: number; x: number; y: number; z: number; s: number; o: number; t: number}> = ({kind, x, y, z, s, o, t}) => {
  const m = useMemo(() => {
    const col = kind === 0 ? new THREE.Color("#7FB4FF") : kind === 1 ? new THREE.Color("#FF7A3D") : new THREE.Color("#5FF0A0");
    const glyph = new THREE.MeshBasicMaterial({color: col.clone().multiplyScalar(1.6), toneMapped: false, transparent: true});
    const glass = new THREE.MeshBasicMaterial({map: puckTexture(), transparent: true});
    const rim = new THREE.MeshBasicMaterial({color: col.clone().multiplyScalar(0.9), toneMapped: false, transparent: true});
    const shapes: THREE.BufferGeometry[] = [];
    const ext = {depth: 0.06, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 2};
    if (kind === 0) {
      for (let k = 0; k < 3; k++) {
        const b = new THREE.BoxGeometry(0.07, 0.9, 0.06); b.rotateZ((k * Math.PI) / 3); shapes.push(b);
        for (const sgn of [1, -1]) for (const side of [1, -1]) {
          const tw = new THREE.BoxGeometry(0.05, 0.2, 0.05); tw.rotateZ(side * 0.7); tw.translate(0, sgn * 0.3, 0); tw.rotateZ((k * Math.PI) / 3); shapes.push(tw);
        }
      }
    } else if (kind === 1) {
      const sh = new THREE.Shape(); sh.moveTo(0, 0.48); sh.bezierCurveTo(0.12, 0.25, 0.34, 0.02, 0.32, -0.16);
      sh.bezierCurveTo(0.3, -0.36, 0.16, -0.46, 0, -0.46); sh.bezierCurveTo(-0.16, -0.46, -0.3, -0.36, -0.32, -0.16);
      sh.bezierCurveTo(-0.34, 0.02, -0.12, 0.25, 0, 0.48); const geo = new THREE.ExtrudeGeometry(sh, ext); geo.translate(0, 0, -0.03); shapes.push(geo);
    } else {
      const sh = new THREE.Shape(); sh.moveTo(0.08, 0.5); sh.lineTo(-0.26, -0.04); sh.lineTo(-0.02, -0.04); sh.lineTo(-0.1, -0.5);
      sh.lineTo(0.26, 0.06); sh.lineTo(0.02, 0.06); sh.lineTo(0.08, 0.5); const geo = new THREE.ExtrudeGeometry(sh, ext); geo.translate(0, 0, -0.03); shapes.push(geo);
    }
    return {glyph, glass, rim, shapes};
  }, [kind]);
  if (o * s < 0.005) return null;
  m.glyph.opacity = o; m.glass.opacity = 0.92 * o; m.rim.opacity = 0.75 * o;
  return (
    <group position={[x, y, z]} scale={s} rotation={[0.1 * Math.sin(t * 0.7 + kind), 0.22 * Math.sin(t * 0.5 + kind * 2), 0]}>
      <mesh material={m.glass} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.78, 0.78, 0.22, 96]} /></mesh>
      <mesh material={m.rim} position={[0, 0, 0.11]}><torusGeometry args={[0.78, 0.012, 8, 128]} /></mesh>
      <group position={[0, 0, 0.16]} scale={0.82}>{m.shapes.map((geo, i) => <mesh key={i} geometry={geo} material={m.glyph} />)}</group>
    </group>
  );
};

const House: React.FC<{p: P; o: number; t: number}> = ({p, o, t}) => {
  if (o < 0.005) return null;
  const outline = [-1.1, -1.0, 0, 1.1, -1.0, 0, 1.1, 0.35, 0, 0, 1.25, 0, -1.1, 0.35, 0, -1.1, -1.0, 0].map((v, i) => v + (i % 3 === 0 ? p[0] : i % 3 === 1 ? p[1] : p[2]));
  const floor = [-1.1, -0.2, 0, 1.1, -0.2, 0].map((v, i) => v + (i % 3 === 0 ? p[0] : i % 3 === 1 ? p[1] : p[2]));
  const wall = [0, -1.0, 0, 0, -0.2, 0].map((v, i) => v + (i % 3 === 0 ? p[0] : i % 3 === 1 ? p[1] : p[2]));
  const c = new THREE.Color("#DDE8FF");
  const seg = (pts: number[]): P => pts;
  return (
    <group>
      {[outline, floor, wall].map((pts, i) => {
        const vs: THREE.Vector3[] = [];
        for (let k = 0; k < pts.length; k += 3) vs.push(V(pts[k], pts[k + 1], pts[k + 2]));
        const path = new THREE.CurvePath<THREE.Vector3>();
        for (let k = 0; k < vs.length - 1; k++) path.add(new THREE.LineCurve3(vs[k], vs[k + 1]));
        const m = glowMat(c); m.uniforms.opacity.value = o * (i === 0 ? 0.9 : 0.5); m.uniforms.time.value = t; m.uniforms.speed.value = 0.6;
        const m2 = glowMat(c); m2.uniforms.opacity.value = o * 0.12; m2.uniforms.time.value = t; m2.uniforms.speed.value = 0.6;
        return (
          <group key={i}>
            <mesh geometry={new THREE.TubeGeometry(path as any, 200, 0.012, 8, false)} material={m} />
            <mesh geometry={new THREE.TubeGeometry(path as any, 200, 0.05, 8, false)} material={m2} />
          </group>
        );
      })}
    </group>
  );
};

export const Stage: React.FC<{t: number}> = ({t}) => {
  const st = stateAt(t);
  const toks: number[] = st.toks;
  return (
    <ThreeCanvas width={1280} height={720} gl={{antialias: true, alpha: false}} style={{position: "absolute", inset: 0}}>
      <color attach="background" args={["#000000"]} />
      <Env />
      <Cam p={st.cam} />
      <ambientLight intensity={0.15} />
      <directionalLight position={[-4, 5, 6]} intensity={2.2} color="#fff4e6" />
      <directionalLight position={[5, 2, -4]} intensity={1.6} color="#9cc0ff" />
      <Ribbon pts={st.blue} color={BLUE} opacity={st.bo} reveal={st.brev} speed={st.bspd} t={t} />
      <Ribbon pts={st.red} color={RED} opacity={st.ro} reveal={st.rrev} speed={st.rspd} t={t} />
      <House p={st.house} o={st.ho} t={t} />
      <Unit u={st.unit} o={st.uo} t={t} />
      <Tank p={st.tank} o={st.to} fill={st.fill} />
      {[0, 1, 2].map((k) => (
        <Token key={k} kind={k} x={st.tok[k * 3]} y={st.tok[k * 3 + 1]} z={st.tok[k * 3 + 2]} s={toks[k] ?? 0} o={st.tko} t={t} />
      ))}
    </ThreeCanvas>
  );
};
