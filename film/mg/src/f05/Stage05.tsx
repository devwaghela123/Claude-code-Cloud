/* Film 05 stage: renderer, light, the world's state per frame, and the finish (ambient occlusion, bloom on bright light,
   vignette, a cool winter grade, fades through black). */
import React, {useMemo, useState, useEffect} from "react";
import * as THREE from "three";
import {useThree, useFrame} from "@react-three/fiber";
import {ThreeCanvas} from "@remotion/three";
import {continueRender, delayRender} from "remotion";
import {EffectComposer} from "three/examples/jsm/postprocessing/EffectComposer.js";
import {RenderPass} from "three/examples/jsm/postprocessing/RenderPass.js";
import {UnrealBloomPass} from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import {OutputPass} from "three/examples/jsm/postprocessing/OutputPass.js";
import {ShaderPass} from "three/examples/jsm/postprocessing/ShaderPass.js";
import {RoomEnvironment} from "three/examples/jsm/environments/RoomEnvironment.js";
import {glow} from "../world/kit";
import {buildWorld, assetsReady, World} from "./world05";
import {stateAt, S} from "./dir05";

export const GRADE = {winter: 0, dark: 0};
const ENV: {tex: THREE.Texture | null} = {tex: null};
const W3 = 1024, H3 = 576;                  // the 3D layer's render size (cost); shown at 1280 x 720
let shadowSig = "";
/* the fans turn: blades + hub re-hung on a pivot at the fan centre, spinning about the unit's front axis */
function fanRig(g: THREE.Object3D) {
  const parts: THREE.Object3D[] = []; g.traverse((o) => { if (/^(blade\d|hub)/.test(o.name)) parts.push(o); });
  const hub = parts.find((p) => p.name.startsWith("hub")); if (!hub) return null;
  g.updateMatrixWorld(true);
  const parent = hub.parent!, pivot = new THREE.Group(); pivot.position.copy(hub.position); parent.add(pivot);
  for (const p of parts) { pivot.attach(p); }
  const axis = new THREE.Vector3(0, 0, 1);                                // the hub cylinder lies along local y-in-blender = front axis
  return {pivot, axis};
}
function apply(w: World, st: S, t: number, key: THREE.DirectionalLight, hemi: THREE.HemisphereLight, inside: THREE.PointLight[], scene: THREE.Scene,
  fans: ({pivot: THREE.Group; axis: THREE.Vector3} | null)[], beacon: THREE.Mesh) {
  const day = new THREE.Color("#93A9BD").lerp(new THREE.Color("#0A1019"), st.night), doll = new THREE.Color("#1B1E23"), studio = new THREE.Color("#0B0C0E");
  const bg = st.studio > 0.5 ? studio : st.cut > 0.5 ? doll : day;
  (scene.background as THREE.Color).copy(bg); (scene.fog as THREE.Fog).color.copy(bg);
  (scene.fog as THREE.Fog).near = st.studio > 0.5 ? 14 : 60; (scene.fog as THREE.Fog).far = st.studio > 0.5 ? 38 : 170;
  key.intensity = (st.studio > 0.5 ? 1.5 : 1.9 * (1 - 0.85 * st.night)) * (1 - 0.3 * st.winter);
  key.color.set(st.winter > 0.5 ? "#CFE0FF" : "#FFF0DC");
  hemi.intensity = st.studio > 0.5 ? 0.25 : 0.4 * (1 - 0.6 * st.night);
  inside.forEach((l) => (l.intensity = (st.studio > 0.5 ? 0 : 3.6 + 6 * st.night) * (st.winter > 0.5 ? 0.85 : 1)));
  scene.environmentIntensity = 0.45; const want = st.studio > 0.5 ? ENV.tex : null; if (scene.environment !== want) scene.environment = want;
  const c = st.studio > 0.5 ? new THREE.Vector3(st.cam[3], 0, st.cam[5]) : new THREE.Vector3(0, 0, -8);
  key.target.position.copy(c); key.position.set(c.x + 9, 18, c.z + 7); key.target.updateMatrixWorld();
  // ---- the salon
  const salonOn = st.studio < 0.5;
  w.salon.visible = salonOn;
  const P = w.parts, cut = st.cut;
  w.fade.upper(1 - cut); w.fade.slab(1 - cut); w.fade.ceiling(1 - cut);
  P.shutter.scale.y = Math.max(0.03, 1 - st.shutter * 0.97); P.shutter.position.y = 2.95 * st.shutter * 0.97;
  w.fade.heaters.forEach((f) => f(st.heaters));
  w.oduFade(st.odu); w.unitFade(st.unitO * (salonOn ? 1 : 0)); w.tankFade(st.tankO * (salonOn ? 1 : 0));
  w.pipesFade(st.pipesO * (salonOn ? 1 : 0));
  w.flowsC.forEach((f) => f.set({o: st.chillF * st.pipesO, t, speed: 1.0})); w.flowsH.forEach((f) => f.set({o: st.hotF * st.pipesO, t, speed: 1.0}));
  w.air.set(st.air * (salonOn ? 1 : 0), t); w.warm.set(st.warm * (salonOn ? 1 : 0), t); w.steam.set(st.steam * (salonOn ? 1 : 0), t);
  w.dryHeat.set(st.dryers * (salonOn ? 1 : 0), t); w.haze.set(st.haze * st.odu * (salonOn ? 1 : 0), t);
  (w.grey.material as THREE.MeshBasicMaterial).opacity = st.grey * 0.62; w.grey.visible = st.grey > 0.01 && salonOn;
  beacon.visible = st.blink > 0.01 && salonOn; (beacon.material as THREE.MeshBasicMaterial).opacity = st.blink * (0.55 + 0.45 * Math.sign(Math.sin(t * 6)));
  // ---- the studio sets
  const so = st.studio > 0.5;
  w.studioFade[0](so ? st.sUnit : 0); w.studioFade[1](so ? st.sTank : 0);
  w.stage.visible = so && (st.sUnit > 0.01 || st.phoneO > 0.01); w.lineStage.visible = so && st.line7.some((v) => v > 0.01);
  w.line7.forEach((u, i) => { u.fade(so ? st.line7[i] : 0); u.g.position.y = -0.3 * (1 - st.line7[i]); });
  w.phoneFade(0); w.phone.visible = false;
  w.platesFade(so ? st.platesO : 0);
  w.plateFlowsL.forEach((f) => f.set({o: st.plateL * st.platesO * (so ? 1 : 0), t, speed: 1.1}));
  w.plateFlowsR.forEach((f) => f.set({o: st.plateR * st.platesO * (so ? 1 : 0), t, speed: 1.1}));
  fans.forEach((f) => { if (f) f.pivot.setRotationFromAxisAngle(f.axis, -t * 9); });
  if (w.led) ((w.led.material as THREE.MeshStandardMaterial).emissive).set(st.blink > 0.5 ? "#FFA640" : "#2BE89C");
  GRADE.winter = st.winter; GRADE.dark = st.dark;
}

function WorldR({t}: {t: number}) {
  const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene);
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const rig = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    ENV.tex = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environment = null;
    scene.background = new THREE.Color("#000"); scene.fog = new THREE.Fog(0x000000, 60, 170);
    gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 0.82;
    gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFShadowMap; gl.shadowMap.autoUpdate = false;
    const key = new THREE.DirectionalLight("#FFF0DC", 2.6); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
    const sc = key.shadow.camera as THREE.OrthographicCamera; sc.left = -14; sc.right = 14; sc.top = 14; sc.bottom = -14; sc.near = 1; sc.far = 60;
    key.shadow.bias = -0.0004; key.shadow.normalBias = 0.03; key.shadow.radius = 3;
    const hemi = new THREE.HemisphereLight("#DCE8F5", "#5A4A3C", 0.55);
    scene.add(key, key.target, hemi);
    const w = buildWorld(scene);
    const inside = [[0, 2.6, -2.5], [0, 2.6, -7.5], [0, 2.6, -12.5]].map(([x, y, z]) => {
      const l = new THREE.PointLight("#FFE2BF", 8, 12, 1.4); l.position.set(x, y, z); scene.add(l); return l; });
    const fans = [w.unit, w.sUnit, ...w.line7.map((u) => u.g)].map((g) => fanRig(g));
    const beacon = glow(new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.035, 12, 64), new THREE.MeshBasicMaterial({color: "#FFA640", transparent: true, toneMapped: false})));
    beacon.rotation.x = Math.PI / 2; beacon.position.set(w.casXZ[3].x, 2.7, w.casXZ[3].z); scene.add(beacon);
    return {w, key, hemi, inside, fans, beacon};
  }, [gl, scene]);
  const {st, s} = stateAt(t);
  apply(rig.w, st, t, rig.key, rig.hemi, rig.inside, scene, rig.fans, rig.beacon);
  const q = (v: number) => Math.round(v * 25);
  const sig = [s.name, q(st.studio), q(st.cut), q(st.shutter), q(st.heaters), q(st.odu), q(st.unitO), q(st.tankO), q(st.pipesO), q(st.sUnit), q(st.sTank),
    q(st.platesO), q(st.phoneO), q(st.grey), ...st.line7.map(q), rig.key.position.toArray().map((v) => v.toFixed(2)).join(",")].join("|");
  if (sig !== shadowSig) { gl.shadowMap.needsUpdate = true; shadowSig = sig; }
  camera.position.set(st.cam[0], st.cam[1], st.cam[2]); camera.fov = st.cam[6]; camera.near = 0.05; camera.far = 400;
  camera.lookAt(st.cam[3], st.cam[4], st.cam[5]); camera.updateProjectionMatrix();
  return null;
}

function Post() {
  const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene), camera = useThree((s) => s.camera);
  const comp = useMemo(() => {
    const fin = new EffectComposer(gl); fin.setSize(W3, H3);
    fin.addPass(new RenderPass(scene, camera));
    fin.addPass(new UnrealBloomPass(new THREE.Vector2(W3, H3), 0.22, 0.4, 2.4));
    fin.addPass(new OutputPass());
    const grade = new ShaderPass(new THREE.ShaderMaterial({
      uniforms: {tDiffuse: {value: null}, winter: {value: 0}, dark: {value: 0}},
      vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
      fragmentShader: `uniform sampler2D tDiffuse; uniform float winter, dark; varying vec2 vUv;
        void main(){ vec3 c = texture2D(tDiffuse, vUv).rgb; vec2 d = vUv - 0.5; c *= 1.0 - 0.34 * dot(d, d) * 2.2;
          float l = dot(c, vec3(0.299, 0.587, 0.114)); vec3 cold = mix(vec3(l), c, 0.8) * vec3(0.9, 0.98, 1.1);
          c = mix(c * vec3(1.02, 1.0, 0.97), cold, winter); c *= 1.0 - dark; gl_FragColor = vec4(c, 1.0); }`}));
    fin.addPass(grade);
    return {fin, grade};
  }, [gl, scene, camera]);
  useFrame(() => { comp.grade.uniforms.winter.value = GRADE.winter; comp.grade.uniforms.dark.value = GRADE.dark; comp.fin.render(); }, 1);
  return null;
}

export const Stage05: React.FC<{t: number}> = ({t}) => {
  const [ready, setReady] = useState(false);
  const [h] = useState(() => delayRender("film05 models"));
  useEffect(() => { assetsReady.then(() => setReady(true)); }, []);
  useEffect(() => { if (ready) continueRender(h); }, [ready, h]);
  if (!ready) return null;
  return <div style={{position: "absolute", left: 0, top: 0, width: W3, height: H3, transform: `scale(${1280 / W3})`, transformOrigin: "0 0"}}>
    <ThreeCanvas width={W3} height={H3} gl={{antialias: true, alpha: false, powerPreference: "high-performance"}} style={{position: "absolute", inset: 0}}>
      <WorldR t={t} />
      <Post />
    </ThreeCanvas></div>;
};
