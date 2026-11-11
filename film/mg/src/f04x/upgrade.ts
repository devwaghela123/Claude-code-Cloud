/* Film 04 "X" test: the same world, with real surfaces. Nothing here changes Film 04; it re-skins the built scene.
   What it does: CC0 PBR maps (Poly Haven) on every big surface, a sky HDRI for ambient light and reflections (the
   painted sky dome stays, so the palette stays), soft shadows, and a few CC0 props by the dock so the yard is lived-in. */
import * as THREE from "three";
import {RGBELoader} from "three/examples/jsm/loaders/RGBELoader.js";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import {staticFile} from "remotion";

export const HDRI = "qwantani_dusk_2_puresky_1k.hdr";
type Set = {map: THREE.Texture; normalMap: THREE.Texture; roughnessMap: THREE.Texture; aoMap: THREE.Texture};
const sets: Record<string, Set> = {};
let hdr: THREE.DataTexture | null = null;
const props: Record<string, THREE.Group> = {};

const tl = new THREE.TextureLoader();
async function tex(path: string, srgb = false) {
  const t = await tl.loadAsync(staticFile(path));
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
async function loadSet(name: string) {
  const [map, normalMap, roughnessMap, aoMap] = await Promise.all([
    tex(`pbr/${name}/Diffuse.jpg`, true), tex(`pbr/${name}/nor_gl.jpg`), tex(`pbr/${name}/Rough.jpg`), tex(`pbr/${name}/AO.jpg`)]);
  sets[name] = {map, normalMap, roughnessMap, aoMap};
}
const PROPS = ["Barrel_01", "metal_jerrycan", "hand_truck", "industrial_storage_cart", "concrete_road_barrier", "ladder_sectioned_01", "cardboard_box_01", "plastic_crate_01", "metal_trash_can"];
export const upgradeReady = Promise.all([
  ...["asphalt_02", "concrete_floor_02", "corrugated_iron_02", "metal_plate", "painted_concrete", "rusty_metal_02", "concrete_wall_008"].map(loadSet),
  new RGBELoader().loadAsync(staticFile(`pbr/${HDRI}`)).then((t) => { hdr = t; }),
  ...PROPS.map((p) => new GLTFLoader().loadAsync(staticFile(`props/${p}/${p}.gltf`)).then((g) => { props[p] = g.scene; }).catch(() => {})),
]).catch((e) => console.error("upgrade assets", e));

/* re-skin one mesh: keep its colour as a tint, add the maps, tile them by the mesh's real size */
function skin(m: THREE.Mesh, name: string, tile: number, opt: {tint?: number; normal?: number; metal?: number; rough?: number} = {}) {
  const old = m.material as THREE.MeshStandardMaterial; if (!old || !(old as any).isMeshStandardMaterial) return;
  const s = sets[name]; if (!s) return;
  m.geometry.computeBoundingBox(); const b = m.geometry.boundingBox!; const d = b.getSize(new THREE.Vector3()).multiply(m.getWorldScale(new THREE.Vector3()));
  const dims = [d.x, d.y, d.z].sort((a, c) => c - a);
  const rep = new THREE.Vector2(Math.max(0.25, dims[0] / tile), Math.max(0.25, dims[1] / tile));
  const clone = (t: THREE.Texture) => { const c = t.clone(); c.repeat.copy(rep); c.needsUpdate = true; return c; };
  if (!m.geometry.getAttribute("uv1") && m.geometry.getAttribute("uv")) m.geometry.setAttribute("uv1", m.geometry.getAttribute("uv"));
  const tint = old.color.clone().lerp(new THREE.Color("#ffffff"), opt.tint ?? 0.35);
  const nm = new THREE.MeshStandardMaterial({color: tint, map: clone(s.map), normalMap: clone(s.normalMap), roughnessMap: clone(s.roughnessMap), aoMap: clone(s.aoMap),
    aoMapIntensity: 0.8, roughness: opt.rough ?? 1.0, metalness: opt.metal ?? old.metalness, normalScale: new THREE.Vector2(opt.normal ?? 0.8, opt.normal ?? 0.8),
    transparent: old.transparent, opacity: old.opacity, alphaMap: old.alphaMap, envMapIntensity: 0.6, side: old.side});
  nm.userData = old.userData; m.material = nm;
}

export function upgradeWorld(w: any, scene: THREE.Scene, gl: THREE.WebGLRenderer, key: THREE.DirectionalLight) {
  // ---- light: the sky HDRI lights and reflects; the painted dome is still what the camera sees
  if (hdr) { const pm = new THREE.PMREMGenerator(gl); scene.environment = pm.fromEquirectangular(hdr).texture; scene.environmentRotation = new THREE.Euler(0, 2.2, 0); }
  gl.shadowMap.type = THREE.PCFSoftShadowMap; key.shadow.radius = 4; key.shadow.mapSize.set(2048, 2048);
  // ---- the ground: wet asphalt
  skin(w.floor, "asphalt_02", 5, {tint: 0.0, normal: 0.6, rough: 0.9});
  // ---- buildings: cladding, roofs, plinths, the office, the boiler house. Only big architectural surfaces; small parts stay.
  gl.toneMappingExposure = 1.15;
  const skinGroup = (g: THREE.Object3D, boiler = false) => g.traverse((o) => {
    const m = o as THREE.Mesh; if (!m.isMesh) return;
    const mat = m.material as THREE.MeshStandardMaterial; if (!mat || !(mat as any).isMeshStandardMaterial || (mat as any).isMeshPhysicalMaterial) return;
    m.geometry.computeBoundingBox(); const d = m.geometry.boundingBox!.getSize(new THREE.Vector3()); const dims = [d.x, d.y, d.z].sort((a, c) => c - a);
    const wallish = dims[0] >= 2.5 && dims[1] >= 1.5, thin = dims[2] <= 0.3, isCyl = (m.geometry as any).type === "CylinderGeometry";
    if (mat.map) { skin(m, "concrete_floor_02", 4, {tint: 0.7, normal: 0.3, rough: 0.8}); return; }                                  // plinths, the road, floor slabs
    if (boiler && isCyl && dims[0] >= 1.5) { skin(m, "rusty_metal_02", 2.5, {tint: 0.55, normal: 0.7, metal: 0.5}); return; }   // the boiler and its stack
    if (isCyl) return;                                                                                                    // tanks, ducts, columns: leave clean
    if (mat.metalness >= 0.5 && wallish && thin) { skin(m, "corrugated_iron_02", 2.2, {tint: 0.9, normal: 1.0, metal: 0.45, rough: 0.75}); return; }   // walls + roof planes
    if (mat.metalness >= 0.5 && wallish) { skin(m, "metal_plate", 1.5, {tint: 0.6, normal: 0.5}); return; }                                           // the AHU, ridge vent
    if (wallish) { skin(m, "concrete_wall_008", 3, {tint: 0.6, normal: 0.5}); return; }                                                                // office, roofs, heavy plants
  });
  for (const g of [w.hero.shed.group, w.chiller.group, w.estate.group, w.meter.group, w.genset.group]) skinGroup(g);
  skinGroup(w.boiler.group, true);
  // ---- props by the dock and the office (metres; CC0 Poly Haven)
  const put = (name: string, x: number, z: number, ry = 0, s = 1) => { const p = props[name]; if (!p) return;
    const c = p.clone(); c.position.set(x, 0.25, z); c.rotation.y = ry; c.scale.setScalar(s);
    c.traverse((o) => { const mm = o as THREE.Mesh; if (mm.isMesh) { mm.castShadow = true; mm.receiveShadow = true; } (o as any).userData.heat = 0.42; });
    w.hero.shed.group.add(c); };
  const F = 16 / 2;   // the hero shed's front face
  put("Barrel_01", 3.2, F + 1.6, 0.4); put("Barrel_01", 3.9, F + 2.1, 1.3); put("Barrel_01", 2.9, F + 2.4, 2.2);
  put("metal_jerrycan", 4.7, F + 1.2, 0.6); put("plastic_crate_01", 9.6, F + 1.5, 0.2); put("plastic_crate_01", 9.6, F + 1.5 + 0.55, 0.2);
  put("cardboard_box_01", 10.4, F + 1.9, 0.9); put("hand_truck", 7.2, F + 1.4, -0.4); put("industrial_storage_cart", -1.8, F + 2.2, 1.57);
  put("concrete_road_barrier", 12.6, F + 4.4, 0.0); put("concrete_road_barrier", 14.6, F + 4.4, 0.0);
  put("ladder_sectioned_01", -4.2, F + 0.6, 0.0); put("metal_trash_can", -3.6, F + 6.2, 0.3); put("metal_trash_can", 11.9, F + 1.3, 0.0);
}
