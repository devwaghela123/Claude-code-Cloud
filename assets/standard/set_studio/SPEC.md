# Asset Specification: `set_studio` (Product Keynote Studio Stage Set)

- **Asset ID:** `#115` (`set_studio`)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets
- **Stage Dimensions:** 14.0 m wide x 10.3 m deep x 6.0 m high seamless curved cyclorama sweep with 3.7 m diameter illuminated turntable podium
- **Output Files:**
  - `set_studio.blend` (1363.9 KB, compressed, limit < 25 MB)
  - `set_studio.glb` (7338.8 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp AgX contact sheet)
  - `SPEC.md`
- **Render Performance:** 137.70 s total Cycles AgX render on Apple M-series CPU (~45.9 s/view)
- **Triangle Density:** ~57,441 tris (instanced via Blender Collection Instances from `assets/standard/`)

---

## Stage Architecture & Hero Product Composition
Engineered for flagship keynote launches, product reveal films, and technical cutaway animations:
1. **Infinite Cyclorama Sweep (`Cyclorama_Sweep`):**
   - 14.0 m x 10.3 m x 6.0 m L-curve studio sweep with a continuous 2.2 m radius tangent cove eliminating horizon seams.
2. **Illuminated Turntable Podium (`Podium_Main_Platter`):**
   - 3.70 m diameter multi-tiered circular turntable featuring an anodized metallic outer bevel ring, recessed 360-degree LED halo ring, and brushed slate/stone platter surface.
   - Includes a dedicated architectural totem stand for the wall controller panel and a cylindrical display plinth for the smartphone companion app.
3. **Overhead Truss & Scrim Softbox Rig (`Lighting_Rig`):**
   - Black anodized box-truss gantry at Z = 4.4 m suspending a 3.6 m x 1.8 m main overhead scrim softbox directly above the hero products, flanked by two angled 1.0 m x 1.1 m side key/fill scrim softboxes.
4. **Vertical Rim Light Towers (`RimTower_*`):**
   - 4x 2.85 m tall freestanding vertical LED diffuser towers arranged in an arc behind the turntable to carve crisp specular rim highlights along the AVITOR chassis and 300 L cylinder.
5. **Hero Ecosystem Staged on the Sweep (`avitor`, `hw_tank`, `controller_panel`, `phone`):**
   - 1x `avitor` 5 TR unit (`STD_avitor__5tr_closed` / `5tr_open`) + 1x `hw_tank` 300 L thermal storage tank (`STD_hw_tank__L300`) interconnected via exhibition-grade polished copper and brushed chrome manifolds.
   - 1x `controller_panel` (`STD_controller_panel__black` / `white`) mounted at eye/hand level on the presentation totem.
   - 1x `phone` (`STD_phone__titanium_dark` / `light`) angled toward the camera on the foreground display plinth.

---

## 3 Production Variants
1. `dark_obsidian_keynote`:
   - Satin obsidian cyclorama sweep, brushed slate turntable platter with warm amber LED halo, dramatic low-key rim and overhead softbox lighting, black glass controller + dark titanium phone.
2. `architectural_travertine_gallery`:
   - Warm sand-plaster cyclorama sweep, honed Roman travertine turntable podium with champagne bronze trim, warm 4200K gallery skylight wash, white glass controller + light titanium phone.
3. `high_key_engineering_lab`:
   - Pure matte white clinical cyclorama sweep, ceramic white turntable platter with cyan LED telemetry halo, 5600K high-key softbox lighting, featuring the open-panel `STD_avitor__5tr_open` cutaway unit for internal compressor/hydro-box showcases.

---

## 5 Named Production Cameras
- `Cam_Hero_Keynote_Center`: 50mm flagship keynote center framing of AVITOR, 300L tank, smart controller totem, and smartphone on the turntable podium.
- `Cam_Low_Angle_Monolith`: 35mm dramatic low-angle hero perspective looking up at the AVITOR chassis against the overhead scrim softbox and vertical rim light towers.
- `Cam_UI_Controller_Phone_Macro`: 60mm close-up product framing of the smart controller panel and smartphone companion app with the AVITOR unit in soft background focus.
- `Cam_ThreeQuarter_System_Loop`: 45mm three-quarter system view highlighting the polished copper and chrome demonstration manifold connecting AVITOR to the 300L tank.
- `Cam_Studio_Wide_Rig`: 28mm wide production view capturing the entire cyclorama stage, overhead lighting truss, softboxes, and rim light towers.

---

## Invariants & Compliance
- Local Apple M-series CPU render ($0 compute spend).
- Strictly NO human figures.
- All standard components linked via Blender Collection Instances.
- File sizes strictly within limits (.blend < 25 MB, .glb < 20 MB).
