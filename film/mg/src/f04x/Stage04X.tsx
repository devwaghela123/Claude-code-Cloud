/* Film 04 stage. Palette (its own): an industrial estate at dusk going to night: graphite sky, sodium-orange horizon,
   wet-dark asphalt, safety-yellow trims. And a second look, the thermal camera: every surface is drawn by its temperature
   in the ironbow palette (cold = deep blue-violet, warm = red-orange, hot = white), revealed by a scan line. */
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
import {GTAOPass} from "three/examples/jsm/postprocessing/GTAOPass.js";
import {Pass} from "three/examples/jsm/postprocessing/Pass.js";
import {RoomEnvironment} from "three/examples/jsm/environments/RoomEnvironment.js";
import {C, M, box, cyl, radial, prepFade, clamp, lerp, glow} from "../world/kit";
import {particles, hash} from "../world/fx";
import {buildAvitor, buildTank} from "../f02/gear";
import {buildTesla, evCarReady} from "../f01/gear01";
import {buildHero, buildChiller, buildBoilerHouse, buildCycle, buildMeter, buildGenset, buildEstate, buildFridge, buildIdea, setHeat, YARD} from "../f04/plant";
import {upgradeReady, upgradeWorld} from "./upgrade";
import {stateAt, S, STUDIO, ESTATE_Z, METER_AT, GENSET_AT, CAR_AT, MODELS7, FRIDGE_AT} from "../f04/dir04";

export const THERMAL = {k: 0, t: 0};
const lit = (c: string, k = 1) => new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(k), toneMapped: false});

function buildWorld(scene: THREE.Scene) {
  const root = new THREE.Group(); scene.add(root);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(90, 96), new THREE.MeshStandardMaterial({color: "#232527", roughness: 0.62, metalness: 0.1, envMapIntensity: 0.5,
    transparent: true, alphaMap: radial([[0, "#ffffff"], [0.55, "#ffffff"], [1, "#000000"]], 512)}));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -0.003; floor.receiveShadow = true; floor.renderOrder = -5; floor.userData.heat = 0.36; root.add(floor);
  scene.fog = new THREE.Fog(0x000000, 45, 140);
  const skyMat = new THREE.ShaderMaterial({
    uniforms: {top: {value: new THREE.Color("#0B1015")}, hor: {value: new THREE.Color("#262B31")}, band: {value: new THREE.Color("#7A4A24")}, k: {value: 1}, night: {value: 0}},
    vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
    fragmentShader: `uniform vec3 top, hor, band; uniform float k, night; varying vec3 vP;
      void main(){ float h = clamp(vP.y * 1.4, 0.0, 1.0); vec3 c = mix(hor, top, pow(h, 0.55));
        c += band * exp(-abs(vP.y - 0.01) * 11.0) * (1.0 - 0.55 * night);
        c *= 1.0 - 0.3 * night; gl_FragColor = vec4(c * k, 1.0); }`,
    side: THREE.BackSide, depthWrite: false, fog: false});
  const sky = new THREE.Mesh(new THREE.SphereGeometry(200, 48, 24), skyMat); sky.userData.heat = 0.02; root.add(sky);
  // far estate lights on the horizon (sodium)
  const lights = particles(220, (i, t, o) => { const a = hash(i) * 6.28, r = 150 + 25 * hash(i, 1);
    o[0] = Math.cos(a) * r; o[1] = 0.4 + Math.pow(hash(i, 2), 2) * 3; o[2] = Math.sin(a) * r; o[3] = 0.2 + 0.3 * hash(i, 3); o[4] = 1.4 + 2 * hash(i, 5); o[5] = 1; o[6] = 0.66; o[7] = 0.32; }, C.gold);
  (lights.points.material as THREE.ShaderMaterial).fog = false; root.add(lights.points);
  // ---- the hero plant, the old way, the yard
  const hero = buildHero(); root.add(hero.shed.group);
  const chiller = buildChiller(); chiller.group.position.copy(YARD.chiller); root.add(chiller.group);
  const boiler = buildBoilerHouse(); boiler.group.position.copy(YARD.boiler); root.add(boiler.group);
  const unit = buildAvitor(); root.add(unit.group); setHeat(unit.group, 0.45);
  const tank = buildTank(); root.add(tank.group); setHeat(tank.group, 0.7);
  const rings = [0, 1, 2].map(() => { const m = new THREE.Mesh(new THREE.TorusGeometry(0.6, 0.012, 8, 96), new THREE.MeshBasicMaterial({color: C.amber.clone().multiplyScalar(2), transparent: true, toneMapped: false, depthWrite: false}));
    m.rotation.x = Math.PI / 2; root.add(glow(m)); return m; });
  const yardLamp = new THREE.PointLight("#FFC27A", 0, 22, 1.6); yardLamp.position.set(21, 7, 4); root.add(yardLamp);
  const officeLamp = new THREE.PointLight("#FFD3A0", 0, 18, 1.6); officeLamp.position.set(-8, 4, 16); root.add(officeLamp);
  const insideLamps = [[-8, 6, 0], [0, 6, 0], [8, 6, 0]].map(([x, y, z]) => { const l = new THREE.PointLight("#FFF1DC", 0, 16, 1.5); l.position.set(x, y, z); root.add(l); return l; });
  // ---- studio: the machine, its cycle, the seven models
  const cycle = buildCycle(); cycle.group.position.copy(STUDIO); root.add(cycle.group);
  const models = MODELS7.map(([x, s]) => { const u = buildAvitor(); u.group.position.set(STUDIO.x + x, 0, STUDIO.z); u.group.scale.setScalar(s); u.group.rotation.y = -0.35; root.add(u.group); setHeat(u.group, 0.45); return u; });
  // ---- the bill: the meter and the genset by the office; the car by the office
  const meter = buildMeter(); meter.group.position.set(METER_AT[0], 0, METER_AT[2]); root.add(meter.group);
  const genset = buildGenset(); genset.group.position.set(GENSET_AT[0], 0, GENSET_AT[2]); genset.group.rotation.y = -0.3; root.add(genset.group);
  const car = buildTesla({clean: true}); car.group.position.set(CAR_AT[0], 0, CAR_AT[2]); car.group.rotation.y = 0.35; root.add(car.group); setHeat(car.group, 0.4);
  // ---- the fridge and the studio "idea"
  const fridge = buildFridge(); fridge.group.position.set(FRIDGE_AT[0], 0, FRIDGE_AT[2]); fridge.group.rotation.y = 0.0; root.add(fridge.group);
  const idea = buildIdea(STUDIO); root.add(idea.group);
  // ---- the estate
  const estate = buildEstate(); estate.group.position.set(0, 0, ESTATE_Z); root.add(estate.group);
  // every mesh keeps its nearest heat (for the thermal pass)
  root.traverse((o) => { let h: number | undefined = (o as any).userData.heat, q: THREE.Object3D | null = o;
    while (h === undefined && q) { q = q.parent; h = q ? (q as any).userData.heat : undefined; } (o as any).userData.h0 = h ?? 0.42; });
  // the parts that are cut away for the inside: their own materials, set every frame from their base opacity
  const cutMats: {m: any; base: number}[] = [];
  [hero.shed.roof, hero.shed.front, hero.office].forEach((g) => g.traverse((o) => { const m = (o as THREE.Mesh).material as any;
    if (m && !cutMats.find((e) => e.m === m)) cutMats.push({m, base: m.opacity ?? 1}); }));
  return {fridge, idea, cutMats, root, floor, sky, skyMat, lights, hero, chiller, boiler, unit, tank, rings, yardLamp, officeLamp, insideLamps, cycle, models, meter, genset, car, estate};
}
type World = ReturnType<typeof buildWorld>;
const heat = (o: THREE.Object3D, h: number) => o.traverse((c) => { (c as any).userData.h0 = h; });

function apply(w: World, st: S, t: number, key: THREE.DirectionalLight, rim: THREE.DirectionalLight, scene: THREE.Scene) {
  const dk = 1 - 0.85 * st.dark;
  THERMAL.k = st.therm; THERMAL.t = t;
  w.floor.position.x = st.cam[3]; w.floor.position.z = st.cam[5];
  w.skyMat.uniforms.k.value = dk; w.skyMat.uniforms.night.value = st.night;
  (scene.fog as THREE.Fog).color.set("#1C2024").multiplyScalar(dk);
  w.lights.set((0.5 + 0.5 * st.night) * dk, t);
  key.intensity = 1.1 * dk * (1 - 0.45 * st.night); rim.intensity = 0.7 * dk;
  scene.environmentIntensity = 0.3 * dk * (1 - 0.35 * st.night);
  key.target.position.set(st.cam[3], 0, st.cam[5]); key.position.set(st.cam[3] + 14, 22, st.cam[5] + 10); key.target.updateMatrixWorld();
  w.yardLamp.intensity = 30 * dk * (0.4 + 0.6 * st.night) * st.shedO; w.officeLamp.intensity = 40 * dk * (0.3 + 0.7 * st.night) * st.shedO;
  w.insideLamps.forEach((l) => (l.intensity = 55 * dk * st.cut * st.insideO));
  // ---- the hero plant: roof, front wall and office cut away for the inside
  const H = w.hero;
  H.shed.fade(st.shedO * dk); H.shed.group.visible = st.shedO > 0.003;
  const cut = 1 - st.cut;
  const co = cut * st.shedO * dk;
  w.cutMats.forEach(({m, base}) => { m.opacity = base * co; m.transparent = co < 0.999 || base < 1; m.depthWrite = co > 0.5; });
  H.shed.roof.visible = cut > 0.01; H.shed.front.visible = cut > 0.01; H.office.visible = cut > 0.01;
  H.insideFade(st.insideO * st.shedO * dk);
  H.pipesFade(st.pipesO * st.shedO * dk);
  H.flowsC.forEach((f) => f.set({o: st.chillF * st.pipesO * dk, t, speed: 1.0}));
  H.flowsH.forEach((f) => f.set({o: st.hotF * st.pipesO * dk, t, speed: 1.0}));
  H.wash.set(st.wash * st.insideO * dk, t); H.showers.set(st.showers * st.insideO * dk, t); H.air.set(st.air * st.insideO * st.cut * dk, t);
  heat(H.washBay, 0.45 + 0.35 * st.wash);
  // ---- the old way
  w.chiller.fade(st.chillerO * dk); w.chiller.vrf.fans.forEach((f) => (f.rotation.y = t * 9)); w.chiller.vrf.vent.set(st.plume * st.chillerO * dk, t);
  w.boiler.fade(st.boilerO * dk); w.boiler.flue.set(st.flue * st.boilerO * dk, t);
  // ---- AVITOR + tank
  const [ux, uy, uz, us, ury] = st.unit;
  w.unit.group.position.set(ux, uy, uz); w.unit.group.scale.setScalar(us); w.unit.group.rotation.y = ury; w.unit.fade(st.unitO * dk);
  w.unit.fan.rotation.z = -t * 9;
  const blink = st.blink > 0.01 ? 0.5 + 0.5 * Math.sign(Math.sin(t * 7)) : 1;
  w.unit.led.color.copy(C.green).lerp(C.amber, st.blink).multiplyScalar(2.4 * blink);
  const [tx, ty, tz, ts] = st.tank;
  w.tank.group.position.set(tx, ty, tz); w.tank.group.scale.setScalar(ts); w.tank.fade(st.tankO * dk); w.tank.setFill(st.fill, t);
  heat(w.tank.group, 0.5 + 0.32 * st.fill * st.hotF);
  w.rings.forEach((m, i) => { const ph = (t * 0.7 + i / 3) % 1; m.visible = st.signal > 0.01;
    m.position.set(ux, 1.45 * us, uz); m.scale.setScalar(0.6 + 4 * ph); (m.material as THREE.MeshBasicMaterial).opacity = st.signal * (1 - ph) * 0.8 * dk; });
  // ---- studio
  w.cycle.fade(st.cycleO * dk);
  w.cycle.loop.forEach((f) => f.set({o: st.gasF * st.cycleO * dk, t, speed: 1.2}));
  w.cycle.water.forEach((f) => f.set({o: st.waterF * st.cycleO * dk, t, speed: 0.9}));
  w.models.forEach((u, i) => { const k = st.models7[i]; u.group.position.y = -0.4 * (1 - k); u.fade(k * dk); u.fan.rotation.z = -t * 9; u.group.visible = k > 0.003; });
  // ---- meter, genset, car, estate
  w.meter.fade(st.meterO * dk); w.genset.fade(st.gensetO * dk); w.car.fade(st.carO * dk);
  w.estate.fade(st.estateO * dk); w.estate.heavyFade(st.heavyO * st.estateO * dk);
  w.estate.units.forEach((u, i) => { u.led.color.copy(C.green).multiplyScalar(1.2 + 2.2 * st.ledsO * (0.75 + 0.25 * Math.sin(t * 2 + i))); u.fan.rotation.z = -t * 8; });
  w.fridge.fade(st.fridgeO * dk);
  w.idea.fade(st.ideaO * dk); w.idea.flows.forEach((f) => f.set({o: st.ideaF * st.ideaO * dk, t, speed: 1.0}));
  heat(w.idea.vessel, st.procHeat); if (st.ideaO > 0.01) heat(w.tank.group, st.hotHeat);
}

function World({t}: {t: number}) {
  const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene);
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const rig = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 0.95;
    gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFShadowMap;
    const key = new THREE.DirectionalLight("#CFDCEB", 1.2); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
    const sc = key.shadow.camera as THREE.OrthographicCamera; sc.left = -30; sc.right = 30; sc.top = 30; sc.bottom = -30; sc.near = 1; sc.far = 90;
    key.shadow.bias = -0.0004; key.shadow.normalBias = 0.04;
    const rim = new THREE.DirectionalLight("#FFB066", 0.7); rim.position.set(-20, 8, -30);
    scene.add(key, key.target, rim, new THREE.AmbientLight("#ffffff", 0.05));
    const w = buildWorld(scene);
    upgradeWorld(w, scene, gl, key);
    THERMAL_SCENE.root = w.root;
    return {w, key, rim};
  }, [gl, scene]);
  const {st} = stateAt(t);
  apply(rig.w, st, t, rig.key, rig.rim, scene);
  camera.position.set(st.cam[0], st.cam[1], st.cam[2]); camera.fov = st.cam[6]; camera.near = 0.1; camera.far = 400;
  camera.lookAt(st.cam[3], st.cam[4], st.cam[5]); camera.updateProjectionMatrix();
  return null;
}
const THERMAL_SCENE: {root: THREE.Object3D | null} = {root: null};

/* ---------------------------------------------------------------- the thermal camera: every mesh drawn by its heat */
const IRON = `vec3 iron(float h){ h = clamp(h, 0.0, 1.0);
  vec3 a = vec3(0.01, 0.0, 0.06), b = vec3(0.17, 0.03, 0.42), c = vec3(0.55, 0.06, 0.48), d = vec3(0.88, 0.22, 0.14), e = vec3(0.99, 0.62, 0.08), f = vec3(1.0, 0.97, 0.84);
  if (h < 0.2) return mix(a, b, h / 0.2); if (h < 0.4) return mix(b, c, (h - 0.2) / 0.2); if (h < 0.6) return mix(c, d, (h - 0.4) / 0.2);
  if (h < 0.8) return mix(d, e, (h - 0.6) / 0.2); return mix(e, f, (h - 0.8) / 0.2); }`;
const thermMat = new THREE.ShaderMaterial({
  uniforms: {heat: {value: 0.4}},
  vertexShader: `varying vec3 vN; varying float vD; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); vN = normalize(normalMatrix * normal); vD = -mv.z; gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `uniform float heat; varying vec3 vN; varying float vD; ${IRON}
    void main(){ float T = heat * 70.0 + 2.5 * vN.y + 1.5 * vN.z; T = mix(T, 14.0, smoothstep(60.0, 160.0, vD)); float d = (T - 18.0) / 42.0; gl_FragColor = vec4(iron(d), 1.0); }   // auto-range 18..60 °C, like a real camera`,
  side: THREE.DoubleSide,
});
const thermRT = new THREE.WebGLRenderTarget(1280, 720, {samples: 4});
let thermSized = false;
let hooked = false;
function hookThermal(root: THREE.Object3D) {
  root.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return;
    const prev = m.onBeforeRender;
    m.onBeforeRender = function (r, s, c, g, mat, grp) { if (mat === thermMat) { thermMat.uniforms.heat.value = (m as any).userData.h0 ?? 0.42; thermMat.uniformsNeedUpdate = true; } else prev.call(this, r, s, c, g, mat, grp); };
  });
}
function renderThermal(r: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.Camera) {
  const hidden: THREE.Object3D[] = [];
  scene.traverse((o) => { const m = (o as THREE.Mesh).material as any;
    if (o.visible && ((o as THREE.Points).isPoints || (o as any).isLine || (o as any).isLineSegments || (m && (m.blending === THREE.AdditiveBlending || (m.transparent && (m.opacity < 0.05 || m.depthWrite === false)))))) { hidden.push(o); o.visible = false; } });
  const bg = scene.background, fog = scene.fog; scene.background = null; scene.fog = null; scene.overrideMaterial = thermMat;
  r.setRenderTarget(thermRT); r.setClearColor(0x02010a, 1); r.clear(); camera.layers.enableAll(); r.render(scene, camera); camera.layers.set(0);
  scene.overrideMaterial = null; scene.background = bg; scene.fog = fog; for (const o of hidden) o.visible = true;
}

const BLACK = new THREE.MeshBasicMaterial({color: "#000000"});
class GlowPass extends Pass {
  constructor(private scene: THREE.Scene, private camera: THREE.Camera) { super(); this.needsSwap = false; }
  render(r: THREE.WebGLRenderer, _w: THREE.WebGLRenderTarget, read: THREE.WebGLRenderTarget) {
    const hidden: THREE.Object3D[] = [];
    this.scene.traverse((o) => {
      const m = (o as THREE.Mesh).material as THREE.Material | undefined;
      if (o.visible && (o.userData.glow || o.userData.noOcclude || (m && (m.userData?.noOcclude || (m.transparent && (m as any).opacity < 0.5))) || (o as THREE.Points).isPoints)) {
        if ((o as THREE.Mesh).isMesh || (o as THREE.Points).isPoints || (o as THREE.LineSegments).isLineSegments) { hidden.push(o); o.visible = false; }
      }
    });
    const bg = this.scene.background, fog = this.scene.fog;
    this.scene.background = null; this.scene.fog = null; this.scene.overrideMaterial = BLACK;
    r.setRenderTarget(read); r.setClearColor(0x000000, 1); r.clear();
    this.camera.layers.set(0); r.render(this.scene, this.camera);
    this.scene.overrideMaterial = null;
    for (const o of hidden) o.visible = true;
    const ac = r.autoClear; r.autoClear = false;
    this.camera.layers.set(1); r.render(this.scene, this.camera);
    r.autoClear = ac; this.camera.layers.set(0);
    this.scene.background = bg; this.scene.fog = fog;
  }
}
function Post() {
  const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene), camera = useThree((s) => s.camera);
  const comp = useMemo(() => {
    const bloom = new EffectComposer(gl); bloom.renderToScreen = false; bloom.setSize(1280, 720);
    bloom.addPass(new GlowPass(scene, camera));
    bloom.addPass(new UnrealBloomPass(new THREE.Vector2(1280, 720), 0.45, 0.4, 0.0));
    const fin = new EffectComposer(gl); fin.setSize(1280, 720);
    fin.addPass(new RenderPass(scene, camera));
    const ao = new GTAOPass(scene, camera, 1280, 720);
    ao.updateGtaoMaterial({radius: 0.6, distanceExponent: 1.4, thickness: 1.2, scale: 1.0, samples: 8});
    ao.updatePdMaterial({lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 5, rings: 2, samples: 8});
    ao.blendIntensity = 0.8;
    (ao as any)._overrideVisibility = function () {
      const cache = this._visibilityCache;
      this.scene.traverse((o: any) => { const m = o.material;
        const soft = o.userData.glow || o.userData.noOcclude || (m && (m.userData?.noOcclude || m.blending === THREE.AdditiveBlending || (m.transparent && m.opacity < 0.6)));
        if ((o.isPoints || o.isLine || o.isLineSegments || (o.isMesh && soft)) && o.visible) { o.visible = false; cache.push(o); } });
    };
    fin.addPass(ao);
    const mixPass = new ShaderPass(new THREE.ShaderMaterial({
      uniforms: {baseTexture: {value: null}, bloomTexture: {value: bloom.renderTarget2.texture}, thermTexture: {value: thermRT.texture}, therm: {value: 0}, time: {value: 0}},
      vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
      fragmentShader: `uniform sampler2D baseTexture, bloomTexture, thermTexture; uniform float therm, time; varying vec2 vUv;
        float hs(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
        void main(){ vec4 b = texture2D(baseTexture, vUv); vec3 bl = texture2D(bloomTexture, vUv).rgb;
          vec2 d = vUv - 0.5; float vig = 1.0 - 0.32 * dot(d, d) * 2.2;
          vec3 c = (b.rgb + bl * 0.85) * vig;
          vec3 th = texture2D(thermTexture, vUv).rgb * (1.0 - 0.25 * dot(d, d) * 2.2) + bl * 0.55;
          th += (hs(vUv * vec2(1280.0, 720.0) + time) - 0.5) * 0.035;
          float edge = therm * 1.12 - 0.06; float m = smoothstep(edge + 0.004, edge - 0.004, vUv.x);
          float on = step(0.001, therm) * step(therm, 0.999);
          c = mix(c, th, m) + vec3(1.0, 0.86, 0.6) * exp(-abs(vUv.x - edge) * 240.0) * 0.55 * on;
          gl_FragColor = vec4(c, b.a); }`}), "baseTexture");
    fin.addPass(new OutputPass());
    fin.addPass(mixPass);                                              // after tone mapping: the thermal palette is shown as drawn
    return {bloom, fin, mixPass};
  }, [gl, scene, camera]);
  useFrame(() => {
    if (!hooked && THERMAL_SCENE.root) { hookThermal(THERMAL_SCENE.root); hooked = true; }
    if (!thermSized) { const v = gl.getDrawingBufferSize(new THREE.Vector2()); thermRT.setSize(v.x, v.y); thermSized = true; }
    if (THERMAL.k > 0.001) renderThermal(gl, scene, camera);
    comp.mixPass.uniforms.therm.value = THERMAL.k; comp.mixPass.uniforms.time.value = THERMAL.t;
    comp.bloom.render(); comp.fin.render();
  }, 1);
  return null;
}

export const Stage04X: React.FC<{t: number}> = ({t}) => {
  const [ready, setReady] = useState(false);
  const [h] = useState(() => delayRender("ev car"));
  useEffect(() => { Promise.all([evCarReady, upgradeReady]).then(() => setReady(true)); }, []);
  useEffect(() => { if (ready) continueRender(h); }, [ready, h]);
  if (!ready) return null;
  return <ThreeCanvas width={1280} height={720} gl={{antialias: true, alpha: false, powerPreference: "high-performance"}} style={{position: "absolute", inset: 0}}>
    <color attach="background" args={["#000000"]} />
    <World t={t} />
    <Post />
  </ThreeCanvas>;
};
void box; void cyl; void M; void clamp; void lerp; void lit; void prepFade;
