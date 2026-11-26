# 01 — The New AVITOR Rendering Methodology

This document captures the exact technical & artistic workflow used to produce [`renders/standalone/`](renders/standalone/) — taking AVITOR renders from a flat "2017 Android game" look to an *Architectural Digest* / Apple / Daikin commercial standard within the same 1080p budget.

---

## 1. Material & Texture Discipline (Fixing the "Muddy Game" Look)

1. **Calibrated Physical Albedos (Never Multiply Dark Maps by Dark Tints):**
   - Interior limewash plaster walls & ceilings must sit at **`0.68–0.74` linear albedo** (never `0.18` brown cave from multiplying a grey 1K JPEG by `(0.80, 0.76, 0.70)`).
   - Deep painted metals & pipe jackets stay rich and refined (`#143A69` navy-slate CHW, `#781B18` oxide-crimson HW) instead of loud toy neon.
2. **2K PNG/EXR Maps + Real Metric UVs (Never UV-less Box Projection with Normal Maps):**
   - Every architectural box (`lib/new_method.py:make_box`) generates **true metric cube-projected UVs** (`1 UV unit = 1 metre × uv_scale`) so Tangent-Space `NormalMap` works physically without smearing.
   - Per-tile / per-slat UV offsets prevent visual tiling across stone floors and fluted timber walls.
   - Low-frequency `Object`-space macro noise (`scale 0.30–0.45`) subtly modulates albedo (`±5%`) and roughness (`±0.05`) to break up CG uniformity.
3. **Stretched Specular Roughness & Fabric Sheen:**
   - Every PBR roughness map passes through `ShaderNodeMapRange` (`clamp=True`) calibrated to real physical ranges:
     - Honed travertine / marble floor: `0.14 – 0.34` (+ subtle `Coat Weight = 0.18`)
     - Wet shower stone: `0.04 – 0.14` (+ `Coat Weight = 0.88`, `Coat Roughness = 0.04`)
     - Limewash plaster: `0.58 – 0.86`
     - Satin Burma teak: `0.26 – 0.48`
     - Linen / bouclé / rugs: `0.78 – 0.96` + **`Sheen Weight = 0.55–0.72`**
4. **Universal Micro-Bevels (`BEVEL` + `WEIGHTED_NORMAL`):**
   - Nothing in the built world has a razor-sharp 90° CG edge. Every wall reveal, stone tile (`2 mm`), timber slat (`3 mm`), countertop (`4 mm`), and equipment plinth (`8 mm`) carries real bevels that catch crisp grazing specular highlights.

---

## 2. Lighting Architecture (Warm Practicals vs. Cool Natural Daylight)

1. **Shadow/Diffuse-Transparent Architectural Glass (`make_arch_glass`):**
   - Standard `Principled BSDF(Transmission=1.0)` with `caustics_refractive=False` casts a **solid pitch-black shadow**, starving interiors of daylight.
   - **Fix:** Mix `Principled BSDF` with `Transparent BSDF(0.96, 0.985, 0.975)` using `Fac = Maximum(Is Shadow Ray, Is Diffuse Ray)`. Result: real room reflections on the glass + 100% real sky daylight pouring onto the floor.
2. **Cycles Window Light Portals (`is_portal=True`):**
   - Place a Cycles `AREA` Light Portal flush on every exterior window opening facing inward. Speeds up interior convergence by **15–25%** while eliminating blotchy denoiser noise.
3. **Cool/Warm Colour-Temperature Contrast:**
   - **Outside:** Cool blue-hour / late-dusk Mumbai sky (`6000–6800 K`, HDRI + subtle camera-invisible sky fill).
   - **Inside:** Motivated warm practicals (`2650–2950 K`) — recessed architectural LED coves (`2700 K`), ceramic linen table lamps (`2650 K`), backlit halo mirrors (`2700 K`), illuminated stone niches (`2700 K`), and **real physical recessed dark-baffle downlights with LM-63 `.ies` photometric profiles** (`ies/downlight_36deg.ies`, `ies/downlight_55deg.ies`, `ies/sconce_updown.ies`).
   - **Zero giant invisible `1.2 m` floating ceiling area sheets.**
   - *Critical IES Calibration Note:* Blender's `ShaderNodeTexIES` multiplies by the raw candela value inside the `.ies` file (e.g., `1000 cd`). Always normalize `ies.inputs["Strength"].default_value = 0.0025` so `power = 40–140 W` behaves like real architectural LED fixtures instead of `40,000 W` floodlights.
4. **Architectural Depth & Real Enclosures:**
   - Every room is **4-wall enclosed** (including the wall behind the camera, dressed with fluted wood / stone / clerestory so mirrors never reflect empty outdoor sky!).
   - Every exterior window looks out onto real veranda geometry, compound walls, and instanced tropical foliage (`tree_small_02`, `shrub_01`, `shrub_02`) — never an empty green plane.
   - Recessed `25 mm` perimeter ceiling shadow gaps and `95 mm` skirting ground every wall junction.

---

## 3. Physical Air & Water Flow Visualisation (Retiring 2D Paint Hacks)

| Subject | Old Naive Method | New Physical Method |
| :--- | :--- | :--- |
| **Cool Airflow (`cassette_4way`)** | 8 blurred 2D blue ovals painted over video (`edit_film.py:cool_air`) | 4 curved Coandă `Principled Volume` discharge sleeves aligned to the **4 real louver slots** (`Anisotropy=0.72`, `Volume Bounces=0`, `visible_diffuse=False`, `visible_shadow=False`) + wispy density-locked subtle cool luminance + backlit airborne motes. |
| **Pipe Water Flow (`mep.py`)** | 14 flat orange 2D dots floating off-pipe (`edit_film.py:flow`) | Asymmetric directional comet-tail waves driven directly by `mep.py`'s **`flow` UV (`pu`) and `pd` (`+1` supply / `-1` return)** inside the satin pipe shader (while still writing `pu/pk/pd` AOVs). Zero AOV edge aliasing, 100% real 3D occlusion behind valves/clamps, plus genuine soft cyan/amber micro-bounce light on the wall & brass fittings. |
| **Hot Shower Water & Steam** | Dry opaque white shower stall (`after_bathroom.jpg`) | Frameless shadow-transparent glass partition + 72 tapered refractive water jets & elongated falling droplets (`IOR=1.333`, `Is Shadow Ray -> Transparent`) + dark wet floor (`roughness 0.04–0.14`, `Coat=0.88`) + warm backlit rising steam volume (`Anisotropy=0.66`, `Volume Bounces=0`, `visible_diffuse=False`). |

---

## 4. Linear HDR Compositing & Colour Management

Never grade a clipped 8-bit PNG in post. Run the finish **in linear HDR inside Blender's Compositor BEFORE `AgX`**:
1. `Render Layers (linear HDR)`
2. `Glare (FOG_GLOW, quality=HIGH, threshold=1.15–1.35, mix=-0.84 to -0.88, size=7)` — natural halation around warm lamps, sconces, and flow wave crests
3. `Lens Distortion (Distortion=-0.002, Dispersion=0.0010–0.0012, use_fit=True)` — subtle real glass optic character
4. Soft radial vignette (`12–14%`)
5. Display transform: **`AgX`** + **`AgX - Medium High Contrast`**, `exposure` calibrated per scene so hero products never clip (`< 0.5%` at RGB 255).

---

## 5. The Mandatory Lookdev & Audit Loop (Why Quality Jumped)

Never send a blind scene straight to final render. Every shot passes **3 cheap gates** before full rendering:
1. **Asset Hygiene (`append_blend_asset`):** Automatically strips hidden Poly Haven stash/calibration objects (`*stash*`), lower LOD duplicates (`_LOD1/_LOD2/_LOD3`), and auto-grounds `bbox.min.z == ground_z`.
2. **Fast `check` Pass (`480×270 @ 12 spp`, ~25 s CPU / <1 s GPU):** Inspect both the image *and* automated `audit_frame()` telemetry (`p2`, `p50`, `p98`, `clipped_pct`, `crushed_pct`, colourfulness `C`, `mep.check() == []`).
3. **Final Hero Pass (`1280×720` lookdev still → `1920×1080` GPU production):** On GPU (OptiX `RTX 4090/5090` or `L40S`), use `48–64 spp` adaptive `0.015`, `Light Tree`, `Light Portals`, `OIDN GPU`, `persistent_data=True`, and drop `ShaderNodeAmbientOcclusion` (real 5-bounce GI already handles crevices for free).
