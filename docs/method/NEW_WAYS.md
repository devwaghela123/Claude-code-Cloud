# New Ways of Working (`docs/method/NEW_WAYS.md`)

Every rule here includes **why it works** (the physical/perceptual reason), **the exact code to call**, **documented constants**, and **contextual links to measured proofs** so future agents never revert to guessing.

---

## 1. Materials, Albedo Calibration & Metric UVs

**Why:** Real interior white lime plaster reflects ~`0.68–0.74` linear light. Multiplying a dark 1K photo (`white_plaster_02`, mean linear `0.24`) by a `0.76` tint drops bounce reflectance to `0.14–0.21` — killing 70% of secondary GI bounce and turning rooms brown. Without real UVs, `ShaderNodeNormalMap` (`TANGENT` space) produces smeared gradients on boxes.

**Code to call:**
```python
import std
mat = std.pbr_mat(
    "Room_Plaster", tex_id="white_plaster_02", uv_scale=(0.55, 0.55),
    base_tint=(0.98, 0.95, 0.90), target_albedo=0.70,
    rough_from=(0.15, 0.85), rough_to=(0.68, 0.90),
    normal_strength=0.24, macro_var=0.06, ao_dist=0.35, ao_dark=0.14,
)
ob = std.rbox("Wall", (4.0, 0.2, 3.0), (0, 0, 1.5), mat=mat, bev=0.004)
```
- **2K-first resolution:** `std.find_tex_map()` checks 2K PNG/EXR first (`assets/library/polyhaven/tex_2k/`, `$AVITOR_WORK_DIR/ph/tex/`), falling back cleanly to repo 1K JPGs.
- **Auto-calibration:** Passing `target_albedo` measures the diffuse texture's linear mean once and normalizes `HueSaturation.Value` so dark 1K maps never collapse.
- **Anti-tiling & grounding:** Dual-scale object-space noise (`macro_var=0.06`, `macro_scale=0.35`) breaks tiling across large walls; 2-sample local crevice AO (`only_local=True`) grounds furniture & architectural corners without slowing GPU path tracing.
- **Proof:** Living room before ([`after_living.jpg`](../films/img/keynote_v2/after_living.jpg)) vs. after ([`01_living.png`](../films/img/antigravity_renders_720p/01_living.png) & [`living_merged.png`](proofs/living_merged.png)).

---

## 2. Daylight-Passing Glass & Window Light Portals

**Why:** Cycles disables refractive caustics (`caustics_refractive = False`) to avoid fireflies. A plain Principled `Transmission = 1.0` window pane therefore casts an opaque shadow and blocks 100% of HDRI sky & sunlight from entering a room.

**Code to call:**
```python
glass = std.arch_glass("Win_Glass", tint=(0.94, 0.97, 0.98), rough=0.014, ior=1.52)
lookdev.add_window_portal("Win_Portal", loc=(-2.6, 0.0, 1.4), size_xy=(3.1, 2.6),
                          rot_euler=(0.0, math.radians(-90), 0.0), coll=coll)
```
- `std.arch_glass()` mixes Principled glass with `ShaderNodeBsdfTransparent` whenever `max(Is Shadow Ray, Is Diffuse Ray) == 1`. Camera & glossy reflections remain 100% physical while 100% of sky daylight floods the interior.
- `archkit.window()` and `archkit.slider()` now build `std.arch_glass()` and attach a Cycles Light Portal automatically.
- **Proof:** Cool blue-hour sky light mixing naturally with warm `2850 K` indoor practicals in [`01_living.png`](../films/img/antigravity_renders_720p/01_living.png) and [`06_bedroom.png`](../films/img/antigravity_renders_720p/06_bedroom.png).

---

## 3. Motivated IES Practicals & Warm/Cool Contrast

**Why:** Giant `1.2–2.5 m` invisible ceiling area slabs light every corner uniformly and destroy architectural depth. Real interiors have pools of warm practical light (`2700–3000 K`) falling off into shaded corners, contrasted against cooler exterior daylight (`6000–7500 K`).

**Code to call:**
```python
lookdev.add_recessed_downlight(
    "DL_Art_1", loc=(-1.2, 2.0, 3.05),
    ies_name="downlight_36deg.ies", power=125.0, temp_k=2850.0, coll=coll,
)
```
- **Documented constant (`IES_STRENGTH = 0.0025`):** Canonical LM-63 profiles in [`assets/standard/_lib/ies/`](../../assets/standard/_lib/ies/README.md) peak at `1000 cd`. Cycles multiplies the raw candela value into `Emission.Strength`, so `2.5 / 1000.0 = 0.0025` normalizes peak intensity to `2.5` and keeps `Point.energy` in intuitive lamp-wattage equivalents (`35–140 W` indoor, `100–280 W` accent/shower). Verified by `lookdev.verify_ies_calibration()`.
- **Proof:** Sculpted wall scallops & dark-baffle fixtures in [`01_living.png`](../films/img/antigravity_renders_720p/01_living.png) and [`03_bathroom.png`](../films/img/antigravity_renders_720p/03_bathroom.png).

---

## 4. Physical Cool Airflow (No Arrows, No 2D Ovals)

**Why:** Real chilled air from a ceiling cassette or linear slot clings to the ceiling (Coandă effect) before sinking gently. Glowing arrows, solid tubes, and 2D blurred blue ovals instantly read as amateur game HUDs.

**Code to call:**
```python
lookdev.add_coanda_airflow(coll, "Room_CoolAir", center=(-1.3, 3.6, 2.76), size_xyz=(2.4, 2.4, 0.72), density=0.10)
```
- Uses `ShaderNodeVolumePrincipled` with forward-scattering anisotropy (`Anisotropy = 0.62`), stretched laminar noise, soft 3-axis bell falloff (zero box edge ever visible), and `volume_bounces = 0` (single scattering = clean & 3× faster).
- **Proof:** [`01_living.png`](../films/img/antigravity_renders_720p/01_living.png) and [`06_bedroom.png`](../films/img/antigravity_renders_720p/06_bedroom.png).

---

## 5. Physical & AOV Water Flow (Pipes + Taps / Showers)

**Why:** 2D post-render dots float over foreground objects and ignore lighting. Standalone neon pipes disconnect from real plumbing.

**Code to call (MEP Pipes — always through `film/lib/mep.py`):**
```python
mat_cold_s = lookdev.pipe_flow_material("cold", "S", phase_t=0.38)
mat_hot_s  = lookdev.pipe_flow_material("hot",  "S", phase_t=0.38)
mep.run(coll, "CHW_S", "cold", "S", pts, 0.026, "AV_chw_supply", "IN_chw_supply", mat_cold_s)
```
- **Documented constants:** Driven directly by `mep.py`'s `flow` UV (`U = pu` in metres along the network) and direction `pd = +1/-1`, while still emitting exact `pu`, `pk`, `pd` AOVs. Evaluating the comet-tail wave inside the pipe shader eliminates sub-pixel AOV edge aliasing and lets moving wave crests cast real micro-bounce onto adjacent walls & brass valves. `wavelength = 0.72 m` gives 2–3 readable pulses per metre at 1080p; `glow_amp = 2.6–2.8` sits above linear Glare threshold (`1.15`) without washing out the satin jacket.
- **Proof:** [`02_court.png`](../films/img/antigravity_renders_720p/02_court.png) (`mep.check() == 0`), [`08_cutaway.png`](../films/img/antigravity_renders_720p/08_cutaway.png) (`mep.check() == 0`), and [`court_merged.png`](proofs/court_merged.png).

**Code to call (Taps, Showers & Heated Pools):**
```python
lookdev.add_water_stream_and_steam(coll, "Shower", top_loc=(x, y, 2.44), bot_z=0.01, stream_r=0.020, steam_density=0.95)
```
- Real sculpted refractive geometry (`IOR = 1.333`, `Transmission = 0.98`, `Roughness = 0.015`) + low-density backlit steam volume (`Anisotropy = 0.52`).
- **Proof:** [`03_bathroom.png`](../films/img/antigravity_renders_720p/03_bathroom.png), [`07_kitchen.png`](../films/img/antigravity_renders_720p/07_kitchen.png), [`05_bungalow_pool.png`](../films/img/antigravity_renders_720p/05_bungalow_pool.png).

---

## 6. Linear HDR Optical Compositor (Before AgX)

**Why:** Post-render 8-bit filters cannot bloom true HDR highlights without halation around white walls. Evaluating Glare and subtle lens optics in Cycles' linear HDR buffer *before* AgX display transform mimics a real cinema lens & sensor.

**Code to call:**
```python
lookdev.setup_compositor(sc, bloom_thresh=1.35, bloom_mix=-0.88, bloom_size=7, dispersion=0.0012, vignette=0.12)
```
- **Documented constant (`bloom_mix = -0.88`):** Blender's `CompositorNodeGlare.mix` maps `[-1.0 .. +1.0]` to `[0% .. 100%]` glare blend; `-0.88` = `(1 - 0.88) / 2 = 6%` optical `FOG_GLOW` bloom.

---

## 7. Enforced Preflight & Frame Audit (Code Gates, Not Eyeballing)

**Why:** Visual defects (Z-fighting floors, missing back walls showing sky in mirrors, screen bars crossing AVITOR, blown highlights) slipped past human review when the same agent built and judged a scene.

**Code to call:**
```python
preflight.run_preflight(sc, mode="interior", subjects=("Sofa",), check_mep=False, strict=True)
# ... render ...
light_check.audit_frame(out_path, mode="interior")
```
- **Dark-stage exception (`mode="stage"`):** Dark obsidian cyclorama reveals (`04_studio_reveal.png`, `08_cutaway.png`) intentionally carry ~25–30% near-black background. `mode="stage"` enforces `clipped < 1.0%` and `p2 < 10` globally while checking tonal range on the **subject ROI (`luma > 0.04`)**, so dark studio shots pass cleanly without weakening interior/exterior gates.
- **Temporal boiling:** `python film/tools/light_check.py --boiling f001.png f002.png f003.png` enforces `< 0.30` grey levels mean frame-to-frame diff on static shots.

---

## 8. Lookdev Loop, Builder ≠ Reviewer & Asset Sourcing

1. **Reference photo first:** Every room/shot picks a real architectural reference photo (Mumbai contemporary luxury, not generic CGI) before modelling.
2. **Golden lookdev room first:** Lock plaster/stone/wood shaders, HDRI, IES practicals, and AgX exposure in ONE room before cloning across shots.
3. **Cheap check → audit → fix → GPU:** Run `480×270 @ 10 spp` (~15–30 s CPU, \$0) + `preflight` + `light_check` before spending GPU credits.
4. **Builder ≠ Reviewer:** A separate reviewer pass inspects `1920×1080` stills + 1:1 crops before GPU batching.
5. **Asset sourcing & proofs:** Load CC0 Poly Haven `.blend`s only via `std.load_polyhaven_blend()` (strips hidden `Sphere_stash_0` & duplicate `LOD1–3` meshes, auto-grounds). Every standard asset proof (`std.proof()`) renders **one variant per file** under a real HDRI + a **1:1 material close-up crop** tile.
6. **AVITOR Rule 7b:** Always `STD_avitor__5tr_closed` (or `STD_avitor__5tr_open` for cutaways), 1:1 scale, real decals from `assets/standard/avitor/tex/`, sited inside its own dedicated paved court with walls & louver gate in every home shot.
