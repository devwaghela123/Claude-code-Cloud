# 2026-11-26 · Ruthless Review of the AVITOR Film Method & Pipeline

> **Reviewer:** Antigravity (outside review & advisory pass — zero renders, zero scene/asset edits, zero rule files modified pending Dev's review)
> **Scope audited:** `00_START_HERE/`, `CLAUDE.md`, `docs/` (`QUALITY_STANDARD.md`, `TECHNICALS.md`, `INSPECTION.md`, `TASTE.md`, `DECISIONS.md`, `reviews/2026-11-14`, `reviews/2026-11-25`, `films/06_keynote_v2_REDESIGN.md`), `film/keynote_v2/` (`concepts.py`, `home_v2.py`, `pairs.py`), `film/f05v4/` (`film_build.py`, `salon_build.py`, `edit_film.py`, `lookdev.py`, `gates.py`), `film/lib/mep.py`, `film/tools/light_check.py`, `assets/standard/` (all 245 asset folders + `_lib/std.py`, `_lib/craft.py`, `arch_kit/archkit.py`, `pipe_kit/style.py`), `assets/library/` (all 30 CC0 textures + 4 HDRIs), and finished media (`film/out/drafts/f05v4_enrich_1080p60.mp4`, `film/out/AVITOR_keynote_FINAL_1080p60.mp4`, plus all Keynote v2 and Enrich v4 stills).

---

## Executive Diagnosis: Why It Reads Like a "2017 Android Game"

The problem is **not** 1080p, **not** Blender Cycles, and **not** the Modal GPU budget. The core `avitor` v4 hero model (`assets/standard/avitor/proof.jpg`) and `film/lib/mep.py` pipe checker are genuinely strong engineering.

The "2017 Android game" look — especially in interiors — is caused by **four compounding physical/shader bugs in code**, amplified by **three systemic methodology failures**:

1. **You accidentally killed interior light bounce by 64×.** `archkit.py` multiplies already-dark CC0 diffuse maps (`white_plaster_02_diff_1k.jpg`, raw sRGB mean `[142, 135, 122]` ≈ `0.24` linear) by a `(0.80, 0.76, 0.70)` tint, dropping "white interior walls" to **`~0.18` linear albedo** (the reflectance of wet asphalt). Real lime/gypsum plaster is `0.68–0.76`. After 3 diffuse bounces, `0.18³ = 0.0058` vs `0.72³ = 0.373` (**64× less bounce light**), turning every room into a murky brown bunker.
2. **Every architectural window in `arch_kit` and `film_build.py` is a solid opaque shadow blocker in Cycles.** `kit_glass` (`archkit.py:111`) uses `Principled BSDF(Transmission=1.0)` with `caustics_refractive = False` (`concepts.py:126`) and **no `Light Path → Is Shadow Ray → Transparent BSDF` mix**. Visual smoking gun: the sliding glass door in `assets/standard/arch_kit/proof.jpg` casts a **solid pitch-black shadow** on the ground. Zero direct sky/sun/window-area light enters the living room, bedroom, or bathroom.
3. **Your PBR pipeline breaks normal maps and flattens roughness to plastic.** `archkit.box()` creates meshes with **zero UV maps**, yet `_tex_mat()` feeds `BOX`-projected 8-bit JPEG normal maps into Tangent-Space `ShaderNodeNormalMap` (which requires valid UV tangents). Meanwhile, `MapRange(0..1 → rough_min..rough_max)` maps narrow CC0 roughness histograms (`Travertine009` mean `9.4±2.9/255`; `concrete_wall_006` std `1.1/255`; `painted_plaster_wall` std `1.6/255`) into **±0.001–0.006 uniform plastic gloss**.
4. **98.8% of the 245 standard assets have zero PBR image textures, and asset proofs hide it.** Across `assets/standard/`, only **3 of 245** assets load an image texture (all logos/decals), only **6 of 245** have UVs, **0** use Ambient Occlusion / crevice wear, and **0** use cloth/sculpting. `std.proof()` squeezes all 3 variants into one `720×720` tile (`sofa_set/proof.jpg` renders a 2.9 m sofa at ~120×40 px), making untextured boxy geometry invisible at sign-off.
5. **The builder self-reviews with broken/unenforced gates.** Showcase "AFTER" concept frames shipped into `00_START_HERE/screenshots/` with a **pitch-black Z-fighting living room floor** (`RGB 0,0,0`), a **pitch-black Z-fighting corner wall** in the AVITOR court, a **floating nightstand in mid-air** in the bedroom, and an **open cloudy sky reflected in the bathroom mirror** (missing front wall). Meanwhile, shipped Enrich v4 frames clip up to **20.68% pure white** and boil at **0.44–0.86 grey levels** (failing Rule 3b's `< 0.30` gate on 6 of 6 sampled shots).

### Verdict on Dev's 8 Suspicions

| # | Suspicion | Verdict | Measured Evidence |
|---|---|---|---|
| 1 | 1K CC0 maps box-projected at arbitrary scales (mottled ceilings, smeared walls) | **Confirmed + worse than suspected** | All 30 maps in `assets/library/` are 1K 8-bit JPEGs; `PaintedPlaster017` is `1024×512` (2:1) stretched isotropically (`archkit.py:102`); `painted_plaster_wall` repeats visibly every `1.11 m` in `08_v4_cassette.jpg` & `09_v4_wash.jpg`; zero-UV `box()` breaks Tangent-Space Normal Maps. |
| 2 | Colour maps multiplied by a tint (kills variation) | **Confirmed — and causes catastrophic albedo collapse** | `white_plaster_02` (sRGB `[141.7, 135.3, 122.4]`) × `(0.80, 0.76, 0.70)` → linear `0.18`; `concrete_wall_006` × `(0.74, 0.72, 0.68)` → linear `0.059` (black slabs in `raw_home_dusk.jpg`); `wood_planks` × `(0.70, 0.47, 0.32)` → linear blue `0.013` (< 0.03 floor). |
| 3 | Many library assets are primitive (blocky sofas, cartoon trees) & lack bevels/UVs | **Confirmed (UVs/textures); Refined (bevels)** | **223/245** assets *do* call `std.bevel`/`rbox`, but **242/245 (98.8%)** have zero image textures, **239/245 (97.6%)** have zero UVs, only **7/245** use `SUBSURF`, and **0** use cloth/sculpt (`sofa_set`, `bed_set`, `tree_pack`, `backwash_unit`). Meanwhile `home_v2.py` interior room shells pass `bev=0.0` (razor-sharp). |
| 4 | Interiors lit by invisible area lights with no real window daylight | **Confirmed + root cause found** | `home_v2.py:141–157` places giant `1.2×1.2 m` & `2.5×1.6 m` invisible area lights in mid-air with zero ceiling downlight fixtures; AND `kit_glass` blocks 100% of direct window light in Cycles (`arch_kit/proof.jpg` black glass shadow). |
| 5 | 24–48 spp + denoiser wax | **Confirmed** | Enrich v4 ran 32 spp (main) / 24 spp (inserts) with `use_motion_blur=False`; `cassette_58s` Laplacian variance collapses to `18.1` (wax), `wash_68s` to `38.6`, while native 30 fps boiling measures `0.345–0.856` grey levels (vs `< 0.30` rule). |
| 6 | No lookdev scene or reference photo per room | **Confirmed** | Zero reference photo boards exist for Enrich v4 or Keynote v2 interiors; `concepts.py` jumps straight to multi-room renders without a calibrated golden room or linear HDR compositor. |
| 7 | Same agent that builds a scene also judges it | **Confirmed** | Four blatant geometric/camera defects (black Z-fighting floor, black Z-fighting wall, floating nightstand, open-sky mirror) passed into `00_START_HERE/screenshots/keynote_v2_before_after/00_before_after_board.jpg`. |
| 8 | Proofs at 640 px / low samples hide problems | **Confirmed + proof framing bug** | `std.proof()` renders 3 variants side-by-side in one `720×720` tile against a flat grey void (`sofa_set/proof.jpg`: ~120×40 px per sofa); `salon_build.py:414` previs runs `640×360` at `12 spp`. |

---

## 1. Top 15 Flaws, Ranked by Visual & Production Impact

### Flaw 1 — Albedo Collapse via `MULTIPLY` Tint on Already-Dark CC0 Maps (LOOK · Critical)
- **Where:** `assets/standard/arch_kit/archkit.py:39–52, 101–106`; `film/keynote_v2/concepts.py:28–41, 139–141`; `film/f05v4/film_build.py:55–76, 98–103`.
- **What happens:** Every interior plaster wall/ceiling reads like dirty brown bunker concrete (`raw_living.jpg`, `raw_bedroom.jpg`), concrete slabs turn black (`raw_home_dusk.jpg`), and wood turns muddy burnt orange.
- **Root cause:** The shader multiplies an sRGB-to-linear texture directly by a darkening RGB `tint` without normalizing the source map's mean luminance first.
- **Evidence (measured on `assets/library/`):**
  - `white_plaster_02_diff_1k.jpg`: raw sRGB mean `[141.7, 135.3, 122.4]` (already dark `0.24` linear, `std=12.2`). Multiplied by `(0.80, 0.76, 0.70)` → **linear `[0.214, 0.184, 0.136]`** (mean `0.18`). Ceiling in `raw_living.jpg` measures sRGB **`[107.6, 72.4, 36.1]`** (a 3:2:1 muddy orange-brown cast).
  - `concrete_wall_006_diff_1k.jpg`: raw sRGB mean `[91.6, 80.6, 69.1]` (linear `0.082`) × `(0.74, 0.72, 0.68)` → **linear `[0.079, 0.059, 0.041]`** (charcoal black fascia in `raw_home_dusk.jpg`).
  - `wood_planks_diff_1k.jpg`: raw sRGB mean `[120.5, 88.3, 56.8]` × `(0.70, 0.47, 0.32)` → linear blue **`0.013`** (violates Rule 5c's `0.03` floor).
- **Recommended fix:** Stop multiplying dark textures by dark tints. Source clean, neutral-albedo 2K–4K plaster/travertine/teak textures, or normalize in shader (`Base Color = clamp(target_albedo + (tex - tex_mean) * contrast, 0.03, 0.80)` using linear target albedos: warm white interior lime plaster `0.68–0.74`, honed travertine `0.42–0.55`, architectural concrete `0.28–0.38`, natural Burma teak `0.16–0.24`).
- **Cost to fix:** ~2 hours in `archkit.py` + `$0` local CPU lookdev check.

---

### Flaw 2 — Architectural Glass Casts Solid Opaque Shadows, Blocking 100% of Direct Window Daylight (LOOK · Critical)
- **Where:** `assets/standard/arch_kit/archkit.py:111` (`kit_glass`); `film/keynote_v2/concepts.py:126` (`caustics_refractive = False`), `:142`; `film/keynote_v2/home_v2.py:258, 271` (`Bath_Win` / `Bath_Window`); `film/f05v4/film_build.py:107` (`v4_glass`).
- **What happens:** Interiors receive zero direct sky/sunlight through windows (`raw_living.jpg`, `raw_bedroom.jpg`) and `Bath_Window` (placed outside `Bath_Win` at `ox + W_ + 0.6`) has 100% of its direct rays blocked by the frosted glass pane.
- **Root cause:** In Cycles, a `Principled BSDF` with `Transmission Weight = 1.0` requires refractive caustics to pass direct light through shadow rays. With `caustics_refractive = False` (or clamped caustics), Cycles treats the pane as an **opaque shadow caster** unless `Light Path → Is Shadow Ray` (and `Is Diffuse Ray`) routes to a `Transparent BSDF`.
- **Evidence:** Look directly at the 4th object from the left (the sliding glass door) in `assets/standard/arch_kit/proof.jpg`: the glass panels cast a **solid pitch-black rectangular shadow** across the floor behind them.
- **Recommended fix:** Replace `_plain("kit_glass", ...)` and `v4_glass` with a proper architectural glass node tree: `Mix Shader(Principled BSDF(IOR=1.52, Roughness=0.015, Transmission=1.0), Transparent BSDF(0.95, 0.97, 0.96), Fac = Maximum(Is Shadow Ray, Is Diffuse Ray))`. For frosted bathroom glass, keep `Roughness=0.35` on camera/glossy rays while passing shadow/diffuse rays through a slightly tinted `Transparent BSDF(0.88, 0.90, 0.92)`. Add `Area(is_portal=True)` flush inside every exterior window opening (`Living_Slider`, `FF_Ribbon`, `Bath_Win`).
- **Cost to fix:** 30 minutes in `archkit.py` + `home_v2.py`; `$0` CPU test.

---

### Flaw 3 — Premature, Naive 2D-Painted Flow Effects & Neon Museum-Diorama FX Assets (FLOW · Critical)
- **Where:** `film/f05v4/edit_film.py:156–194` (`heat_haze`, `flow`, `cool_air`); `assets/standard/fx_airflow/build.py`, `fx_waterflow/build.py`, `fx_thermal/build.py`, `flow_ribbons/build.py`; unused `pu/pk/pd` AOVs in `film/lib/mep.py:419–496` & `pipe_kit/style.py:103–107`.
- **What happens:**
  1. `heat_haze()` (`03_v4_yard_reg.jpg`): Paints **two razor-edged orange-brown rectangles** (`340×560 px`) onto the concrete wall above the split AC units, with integer nearest-neighbor horizontal scanline jitter (`astype(int)` at line 165).
  2. `flow()` (`06_v4_capture.jpg`): Draws **14 flat 21 px orange dots floating diagonally through mid-air** across the wall and white tank — completely off the pipe geometry, ignoring 3D occlusion and perspective, and moving **opposite** the printed `HW R -->` pipe arrows!
  3. `cool_air()` (`08_v4_cassette.jpg`, `30_v4insert_cas_air.jpg`): Paints 8 huge `360×78 px` blurred blue ovals sliding out of a 2D point — reading like dirty lens smudge/compression noise rather than 3D airflow.
  4. `fx_airflow`, `fx_waterflow`, `fx_thermal`, `flow_ribbons`: Built as standalone **neon museum dioramas on dark plinths** (`emis_s = 2.2–5.5`) with 3D glowing text (`"7C CHW SUPPLY pd:+1"`, `"AOVs: pu(m) pk(RGB) pd(+1/-1)"`) and literal cyan/amber 3D chevron rings — unusable in a realistic room.
- **Evidence:**
  - `03_v4_yard_reg.jpg` crop inside vs immediately left of the `heat_haze` box: `mean RGB [76.9, 48.6, 36.3]` vs `[30.5, 23.5, 20.1]` — a **+46.4 red step discontinuity (+152%)** at the hard vertical bounding box `x ± 170` because `exp(-(170/150)²)=0.277` never reaches zero at the box edge and the top edge clamps at `1.0`.
  - `film/lib/mep.py` and `pipe_kit/style.py` already write per-pixel `pu`, `pk`, `pd` AOVs, yet neither `film_build.py` nor `edit_film.py` outputs EXR AOVs or reads them!
- **Recommended fix:** Retire `heat_haze()`, `flow()`, `cool_air()` and quarantine `fx_airflow`/`fx_waterflow`/`flow_ribbons`. Adopt the physical/AOV flow architecture in **Section 3**.
- **Cost to fix:** 2–3 days R&D + `$1–2` calibration clips.

---

### Flaw 4 — Uncaught Geometric Collisions, Coplanar Z-Fighting, Missing Walls & Blocked Subjects in Showcase Frames (METHOD / LOOK · Critical)
- **Where:** `film/keynote_v2/home_v2.py:73, 78, 105, 121, 134–138, 152, 159, 183, 255–258`; visible in `00_START_HERE/screenshots/keynote_v2_after/raw_{living,bedroom,bathroom,court}.jpg`.
- **What happens & exact root cause + evidence:**
  1. **Pitch-black Z-fighting living room floor (`raw_living.jpg`):** `Plinth_Core` top is at `z = FFL0 = 0.45` (`home_v2.py:73`) and `Living_Floor` top is **also at `z = 0.45`** (`home_v2.py:121`). Exact coplanar faces in Cycles render solid black (`living: floor bottom-left` measures `min=(0,0,0), mean=[20.3, 15.7, 10.9]`). Same coplanar bug on `Lounge_Floor` vs `Slab1` at `z = 3.85` (`home_v2.py:159`).
  2. **Pitch-black Z-fighting corner wall (`raw_court.jpg`):** `GF_Right` (`x = 3.4..7.0, y = 0.0..0.23`) and `Side_7` (`x = 6.77..7.0, y = 0.0..10.0`) overlap on their outer faces (`home_v2.py:78, 105`). Measured vertical black stripe: **`RGB [0.1, 0.1, 0.2]`**.
  3. **Floating nightstand & wall sconce in mid-air (`raw_bedroom.jpg`):** `Bed` is placed with `rot_z = math.pi / 2` (`home_v2.py:152`), rotating its headboard off the back wall (`y=2.78`) into the middle of the room so the wall-mounted drawer and sconce float 1.5 m from any wall.
  4. **Open cloudy sky reflected in the bathroom mirror (`raw_bathroom.jpg`):** `bathroom()` builds `Bath_Back`, `Bath_Left`, `Bath_Right` (`home_v2.py:255–257`) and **omits `Bath_Front` (`y = oy`)**. The right mirror reflects open outdoor clouds (`mean RGB [88.5, 98.5, 102.8]`), and a vertical white light-leak crack runs down the left wall corner.
  5. **AVITOR jailed behind timber bars (`raw_court.jpg`):** `Court_Screen` (`home_v2.py:183`) sits directly between the camera and the AVITOR, slicing the `AVITOR` wordmark in half (direct violation of Rule 3 & Rule 3b).
  6. **Lamp pack merged into the sofa (`raw_living.jpg`):** `designer_lighting` is a multi-lamp cluster dumped at `(-2.6, 4.4)` right on top of `Sofa` at `(-1.4, 4.6)` (`home_v2.py:134, 137`), merging a white table-lamp pedestal directly into the sofa arm.
- **Recommended fix:** Fix all 6 in `home_v2.py` (offset finished floors by `+0.012 m`, trim side wall `y0 = T`, orient bed `rot_z = 0`, add `Bath_Front` wall, move court camera inside the open gate or remove bars in front of AVITOR, place individual lamps). Add automated **coplanar-face + room-enclosure + subject-raycast checks** to preflight.
- **Cost to fix:** 1 hour in `home_v2.py` + 3 hours for automated preflight checks.

---

### Flaw 5 — Giant Invisible Floating Area Lights, Missing Practicals, & Catastrophic Hero Highlight Clipping (LOOK · High)
- **Where:** `film/keynote_v2/home_v2.py:141–143, 156–160, 268–270`; `film/keynote_v2/concepts.py:238–242`; `film/f05v4/film_build.py:378, 474–488`.
- **What happens:**
  - Interiors are lit by giant floating invisible rectangles (`1.2×1.2 m` in living room, `2.5×1.6 m` in bedroom, `1.6×0.2 m` reflecting as a sharp white bar above the bathroom mirrors) with **zero physical downlight cans/trims in Keynote v2 interiors**, all tinted to a single muddy `WARM = (1.0, 0.74, 0.50)` (~2350 K).
  - Product/yard keys are grossly overpowered, blowing out the hero AVITOR cabinet (`#D6D3CB`) and tank into flat pure white RGB 255 and burning salon floor tiles.
- **Evidence (measured via script against Rule 5b `< 1% clipped`):**
  - `06_v4_capture.jpg`: **`20.68%` clipped**; AVITOR front panel = **`mean RGB [253.8, 254.2, 253.2], std = 3.5`**.
  - `30_v4insert_tank.jpg`: **`19.46%` clipped**.
  - `19_v4_lineup.jpg`: **`18.04%` clipped**, `p2 = 66.0/255` (no blacks), `colourfulness = 8.0`.
  - `05_v4_avitor.jpg`: **`12.84%` clipped**.
  - `raw_hero.jpg`: **`9.86%` clipped**, AVITOR front panel = **`[245.6, 245.4, 245.0]`**, `colourfulness = 14.3` (plus `Rim_Red` paints a floating brown spotlight puddle onto the flat backdrop plane `Backdrop` at `y=6`).
  - `09_v4_wash.jpg`: **`4.17%` clipped**; `02_v4_aisle.jpg`: **`3.98%` clipped** (floor hotspot `mean [220.1, 195.2, 161.6]`, max `255`).
- **Recommended fix:** Add physical recessed downlight trims/cans with real photometric LM-63 IES files (normalized cleanly, no synthetic `cos(a*6)` ripple), remove giant invisible ceiling rectangles, set key/fill exposure using a grey-card / false-color exposure pass so hero white surfaces peak at **sRGB 210–230 (linear ~0.65–0.80)** with **`< 0.5%` clipped**, and replace the flat `stage()` wall with a real curved infinity cyclorama.
- **Cost to fix:** 4–6 hours lookdev pass (`$0` local CPU).

---

### Flaw 6 — 98.8% of the 245 Standard Assets Have Zero PBR Textures & Rigid Low-Poly Soft Goods/Foliage (LOOK / ASSETS · High)
- **Where:** `assets/standard/` (audited all 245 asset directories); `assets/standard/_lib/std.py:129–186`; `sofa_set/build.py`, `bed_set/build.py`, `tree_pack/build.py`, `backwash_unit/build.py`.
- **What happens:** Every sofa, bed, pillow, dining chair, curtain, tree, and salon backwash chair looks like smooth untextured plastic blocks from a 2017 mobile game (`raw_living.jpg`, `raw_bedroom.jpg`, `09_v4_wash.jpg`, `raw_home_dusk.jpg`).
- **Evidence (automated audit of all 245 `assets/standard/*/build.py`):**
  - Uses image textures: **3 / 245 (1.2%)** — only `avitor`, `hw_tank`, `asm_bathroom_hot` (all decals/logos).
  - Has UV maps: **6 / 245 (2.4%)**.
  - Uses `ShaderNodeAmbientOcclusion` (crevice grounding): **0 / 245 (0%)**.
  - Uses `ShaderNodeBevel`: **0 / 245 (0%)**.
  - Uses `SUBSURF`: **7 / 245 (2.9%)**; cloth/sculpting: **0 / 245**.
  - `sofa_set/build.py:94–114` builds cushions and throw pillows exclusively from `std.rbox()` cubes with `std._principled` solid hex + `Noise(Scale=180)` roughness.
  - `bed_set/build.py:110–125` builds the duvet, folded cuff, runner, and pillows from rigid `std.rbox()` bricks.
  - `tree_pack/build.py:95–115, 448–483` builds Gulmohar canopies from `subdivisions=2` displaced icosphere blobs (`tree_pack/proof.jpg`).
  - `std.py:161–162` still has `white_abs` (`#EEEEEA` = `0.855` linear) and `white_gloss` (`#F2F2EF` = `0.888` linear) above Rule 5c's `0.80` cap.
- **Recommended fix:** Stop trying to procedurally code photoreal sofas, beds, curtains, and tropical trees from `bmesh` cubes. **Keep procedural `build.py` for hard-surface MEP/HVAC equipment** (AVITOR, tank, cassettes, pipes, valves, geysers — where it already excels), and **source CC0 / Poly Haven / BlenderKit / Sketchfab hero meshes** (Dev already tested free BlenderKit/Sketchfab keys on 10 Nov per `DECISIONS.md:145`) for hero organic/soft-goods assets (sofas, beds with cloth folds, real tropical palms/ficus, dining chairs, rugs). For remaining procedural assets, upgrade `std._principled()` with albedo clamping (`0.03–0.80`), subtle AO crevice darkening (`ShaderNodeAmbientOcclusion`), and real tiled CC0 micro-textures.
- **Cost to fix:** 1–2 days to curate & normalize 10–15 hero interior/exterior assets for Keynote v2 (`$0` CC0/free tier).

---

### Flaw 7 — Broken PBR Mapping: 1K 8-bit JPEGs, Zero-UV Tangent Normal Maps, Crushed Roughness Variance & Visible Tiling (LOOK · High)
- **Where:** `assets/library/{polyhaven,ambientcg}/tex/*_1k.jpg`; `assets/standard/arch_kit/archkit.py:39–57, 131–137`; `film/keynote_v2/concepts.py:28–46`; `film/f05v4/film_build.py:55–81`.
- **What happens:**
  1. **Zero-UV Tangent-Space Normal Map bug:** `archkit.box()` builds cubes via `bmesh.ops.create_cube()` with **no UV layer**. Feeding a `BOX`-projected normal map into `ShaderNodeNormalMap(space='TANGENT')` without UV tangents corrupts or nullifies normal perturbation across faces, while `projection_blend = 0.25–0.30` smears normals across bevels.
  2. **Crushed roughness variance (dead plastic sheen):** Measured standard deviations of the shipped 1K roughness maps are tiny (`Travertine009`: `mean=9.4, std=2.9/255`; `concrete_wall_006`: `mean=196.6, std=1.1/255`; `painted_plaster_wall`: `mean=234.3, std=1.6/255`). Mapping `[0..1] → [to_min..to_max]` collapses actual surface roughness variation to **`±0.001–0.006`**!
  3. **Aspect-ratio distortion & blatant tiling:** `PaintedPlaster017` is **`1024×512`** mapped at isotropic `(0.5, 0.5, 0.5)` (2× vertical stretch). `painted_plaster_wall` at `scale=0.9` tiles visibly every `1.11 m` (6 identical twin-smudge stamps across the 8 m wall in `08_v4_cassette.jpg` & `09_v4_wash.jpg`). `wood_planks` tiles horizontally with vertical butt seams on `Living_Panel` (`raw_living.jpg`) and runs sideways across vertical timber fins (`arch_kit/proof.jpg`).
  4. **1K 8-bit JPEG compression on Normal & Roughness maps:** 8-bit JPEG 4:2:0 chroma subsampling introduces 8×8 DCT block artifacts directly into surface normals and specular reflections; at `scale = 0.25–0.6`, 1024 px covers `1.67–4.0 m` (`2.5–6 px/cm`).
- **Recommended fix:**
  - Upgrade architectural hero maps to **2K–4K PNG (or EXR for Normal/Roughness)** from Poly Haven / ambientCG (`~5–15 MB` per material, kept in `assets/library/`).
  - Add metric box-UV generation (`1 UV unit = 1 metre`, correctly rotated per face orientation) inside `archkit.box()` / `wall()`, and use `FLAT` UV mapping for walls/floors/panels so Tangent-Space Normal Maps work mathematically cleanly (or use 16-bit height/displacement maps via `ShaderNodeBump` where box-projection is unavoidable).
  - Fix roughness mapping: normalize each roughness map around its actual `[p5, p95]` range AND layer a low-frequency procedural macro-variation (`Noise Scale=0.6–1.5`, ±0.08 roughness) + micro-variation so large walls/floors never repeat or read as uniform plastic.
  - Break tiling on large walls/floors with **dual-scale blended UVs** (offset + rotated second sample mixed via low-frequency noise) or clean subtle limewash/plaster maps without distinctive blotches.
- **Cost to fix:** 4 hours to download 8–10 clean 2K/4K PNG map sets + rewrite `archkit._tex_mat()`.

---

### Flaw 8 — 30→60 fps `minterpolate`, Disabled Cycles Motion Blur, 24–32 spp Denoiser Wax & 3× Lossy Recompression (PIPELINE · High)
- **Where:** `film/f05v4/film_build.py:491, 494`; `film/f05v4/edit_film.py:415–447`; verified on `film/out/drafts/f05v4_enrich_1080p60.mp4`.
- **What happens:**
  - `use_motion_blur = False` removes real camera shutter blur (classic CG/video-game tell).
  - Renders 30 fps at 24–32 spp → encodes lossy H.264 MP4 → runs FFmpeg CPU `minterpolate` → exports **8-bit JPG (`-q:v 2`)** → runs 8-bit PIL glare + text → overwrites **JPG (`quality=95`)** → re-encodes H.264 (`crf 17`). Three lossy 8-bit generations!
  - Even with 32 spp + OIDN, every sampled shot boils above Rule 3b's `< 0.30` limit and loses fine texture to denoiser wax.
- **Evidence (PyAV forensic measurement on `f05v4_enrich_1080p60.mp4`):**
  - Native 30 fps boiling (`|f_t - (f_{t-2}+f_{t+2})/2|`): `aisle_10s` = **`0.499`**, `yard_reg_19s` = **`0.445`**, `capture_43s` = **`0.498`**, `cassette_58s` = **`0.468`**, `wash_68s` = **`0.521`**, `stations_95s` = **`0.856`** — **6 of 6 shots fail Rule 3b's `< 0.30` gate**.
  - Interpolated odd-frame degradation: on `capture_43s`, `even_sharp = 156.8` vs `odd_sharp = 148.8` (**−5.1% sharpness pulsing at 30 Hz**); `boil60` alternates `[0.211, 0.329, 0.213, 0.218]`.
  - Denoiser wax: `cassette_58s` Laplacian variance collapses to **`18.1`** (vs `1081.1` on `stations_95s`); `wash_68s` collapses to **`38.6`**.
  - Final video bitrate is only `4.61 Mbps` at 1080p60 because fine texture was wiped out.
- **Recommended fix:** **Drop 60 fps interpolation entirely.** Deliver **native 30 fps** (or **24 fps** cinema standard, as Apple & product studios do) with **Cycles physical motion blur ON (`motion_blur_shutter = 0.5`)**. Keep the exact same frame count (~5,700 frames at 30 fps, or ~4,560 at 24 fps) and spend the saved complexity/budget on **96–128 spp** (`adaptive_threshold = 0.015`, OIDN `RGB_ALBEDO_NORMAL` + `PREFILTER_ACCURATE`) rendered to **16-bit half-float `OPEN_EXR_MULTILAYER`** (zero intermediate JPEG/MP4 generations!).
- **Cost to fix:** **Net `$0`–negative cost** (dropping 60 fps interpolation removes hours of CPU `minterpolate` and double-encoding; going 24 fps saves 20% GPU frames to fund higher spp).

---

### Flaw 9 — Self-Reviewing Builder & Broken Asset Proof Protocol (METHOD · High)
- **Where:** `assets/standard/_lib/std.py:239–291` (`_studio`, `proof`); `film/f05v4/salon_build.py:414` (`640×360 @ 12 spp`); workflow in `02_RECIPE.md` / `INSPECTION.md`.
- **What happens:** The same Claude Code session writes `home_v2.py`, renders `concepts.py`, builds `pairs.py`, and writes `03_STATUS_AND_OPEN_ITEMS.md` ("interiors a little dim") — completely blind to a **pitch-black floor**, **floating nightstand**, **open-sky bathroom mirror**, and **bars blocking the AVITOR logo**. Meanwhile, 240 of 245 asset proofs (`2160×720`) fit 3 variants into a single `720×720` grey-void frame, rendering hero furniture at **~120×40 px** (`sofa_set/proof.jpg`).
- **Root cause:** (1) Confirmation bias of a builder judging its own output; (2) proof cameras zoomed out to the bounding sphere of *all 3 variants combined* (`rad = (hi - lo).length / 2` in `std.py:276`), plus flat grey lighting that hides shader flaws; (3) no reference photo comparison side-by-side.
- **Recommended fix:** Enforce **strict Builder ≠ Reviewer separation** (a fresh reviewer pass/subagent inspects full-res `1920×1080` lookdev frames + 1:1 crops against a target reference photo using a pass/fail rubric, with zero shared context from the builder). Upgrade `std.proof()` (and `craft.render_variant_proof`) so every hero asset renders **1 variant per 1024×1024 frame** + a **1:1 material close-up crop** under a real architectural HDRI (not a grey void).
- **Cost to fix:** 2 hours script update + process rule change (`$0` compute).

---

### Flaw 10 — Missing Architectural Micro-Details, Interior Bevels, & Empty Infinite-Plane Exterior World (LOOK · Medium-High)
- **Where:** `film/keynote_v2/home_v2.py:121–130, 145–150`; `film/keynote_v2/concepts.py:286–299, 307`; `film/f05v4/film_build.py:150–151, 226, 374, 414`.
- **What happens:**
  - `home_v2.py:121–126, 145–149` builds EVERY interior wall, floor, ceiling, and rug with default **`bev = 0.0`** (razor-sharp CG edges), and `archkit._bevel()` sets `harden_normals = False` without smooth shading/weighted normals.
  - `Living_Skirting` (`home_v2.py:129`) is `100 mm` **thick** (`y = 6.2..6.3`) instead of `12 mm` — and exists on only 1 of 3 walls. `Gap_L` / `Gap_B` (`line 127`) are solid black boxes glued to corners rather than real recessed 25 mm ceiling channels.
  - `raw_home_dusk.jpg` & `raw_court.jpg` float in an infinite flat green plane (`Lawn 90×90 m`) with a sharp empty horizon, untrimmed protruding half-bricks on the left corner of `Brick_Feature`, and `dikhololo_night_2k.hdr` (blurry 2K South African winter bare deciduous trees — totally wrong for coastal Mumbai!).
  - In Enrich v4: `Staff_Door_In/Out` (`02_v4_aisle.jpg`, `03_v4_yard_reg.jpg`) is a plain brown rectangle with zero frame/handle/hinges; `hanging_picture_frame_02` (`09_v4_wash.jpg`) has a solid black void instead of art; `split_outdoor` units (`raw_regular.jpg`, `03_v4_yard_reg.jpg`) have **zero refrigerant pipes or electrical conduit** attached to their brass flare nuts.
- **Recommended fix:** Add `bev=0.003` + `WEIGHTED_NORMAL` (or `ShaderNodeBevel(samples=4, radius=0.003)`) to all interior architecture; recess `Living_Ceiling` properly for a real 25 mm perimeter shadow gap; put `100×12 mm` bevelled skirting on all walls; add real exterior Mumbai perimeter compound wall, layered palm/tropical foliage backdrop (CC0 real scanned trees/cards, not `tree_pack` blobs), neighbouring roofline silhouettes, and a 4K–8K tropical/coastal blue-hour sky HDRI (e.g. Poly Haven `puresky` at 4K + 3D/card treeline silhouettes instead of baked HDRI trees). Always connect `copper_lineset` + drain + conduit to every `split_outdoor`.
- **Cost to fix:** 4–6 hours scene dressing & `archkit.py` polish (`$0`).

---

### Flaw 11 — Missing Linear HDR Compositing & Optical Finishing (LOOK / PIPELINE · Medium-High)
- **Where:** `film/keynote_v2/concepts.py:122–131`; `film/f05v4/edit_film.py:415–418`; `film/keynote_v2/pairs.py:23–26`.
- **What happens:**
  - `concepts.py` has **no compositor enabled at all** — zero Fog Glow, zero mist/depth roll-off, zero grade.
  - `edit_film.py:415–418` fakes glare in **8-bit tone-mapped sRGB** (`hi = clip((a - 0.78) / 0.22)`). Because 8-bit sRGB caps at `1.0`, this blooms **every bright diffuse floor tile, white sofa, and white AVITOR panel** instead of only real super-white light sources and specular highlights (`> 1.0` linear)! That's why `02_v4_aisle.jpg` has radioactive glowing floor tiles.
- **Recommended fix:** Render `OPEN_EXR_MULTILAYER` (16-bit half-float, `ZIP` or `DWAA` lossless/high-quality) from Cycles and run **Blender Compositor Glare (`FOG_GLOW`, `threshold = 1.2–1.5`, `mix = -0.88`, `size = 7`) in scene-referred linear space BEFORE AgX view transform**, followed by subtle per-film colour-script lift/gamma/gain + slight lens vignette (`~4–6%`) + subtle fine monochromatic grain (`noise=alls=1.5:allf=t+u`) at final encode only.
- **Cost to fix:** 2 hours to build one reusable `film/lib/comp_finish.py` node graph.

---

### Flaw 12 — Thin Dual-Mono Synthesised Soundscape & Raw Sine-Wave Music Pad (SOUND · Medium)
- **Where:** `film/f05v4/edit_film.py:453–485`; verified on `film/out/drafts/f05v4_enrich_1080p60.mp4`.
- **What happens:** Sound feels noticeably "amateur / synthetic" even when visuals improve.
- **Evidence:**
  - `edit_film.py:482` writes a **1-channel MONO WAV** (`wf.setnchannels(1)`), then ffmpeg duplicates it to 2 channels (`-ac 2`). PyAV audit confirms `max_|L-R| = 0.053` (pure AAC quantization noise — zero real stereo width).
  - The "music bed" (`edit_film.py:475–478`) is literally **4 un-filtered raw `np.sin()` chords** looping every 8 seconds — sounding like an organ test tone.
  - **`18.3%` of Enrich v4 drops below `-40 dBFS`** (and `39.9%` of the old keynote), with overall RMS `-23.4 dBFS`, peak `-4.5 dBFS`.
  - Voice-over (`Lily`) runs on ElevenLabs free/starter tier without per-beat stereo Foley/room-tone continuity across cuts.
- **Recommended fix:** Use **ElevenLabs Sound Effects API** (already paid/available via `XI_KEY` — or a licensed CC0/Artlist/Epidemic stereo stem committed outside git / downloaded at build time) for real stereo Foley (4-way soft air whoosh, running hot shower water, subtle outdoor condenser hum, soft UI click) + a real minimal ambient score stem (warm low-passed piano/cello/pad in stereo, ducked `-10 dB` under VO) + continuous room-tone crossfades (`0.3 s` J/L-cuts across shot boundaries so audio never hard-chops on picture cuts). Master true stereo to `-16 LUFS`, true peak `≤ -1.0 dBTP`.
- **Cost to fix:** 3–4 hours audio pipeline upgrade (`< $2` ElevenLabs SFX credits or `$15/mo` licensed music).

---

### Flaw 13 — Rule Sprawl, Active Contradictions Across 7 Docs & Unenforced Code Gates (METHOD · Medium-High)
- **Where:** `CLAUDE.md`, `docs/QUALITY_STANDARD.md` (360 lines, 3 stacked Don'ts lists), `docs/TECHNICALS.md`, `docs/INSPECTION.md`, `docs/TASTE.md`, `film/tools/light_check.py`, `assets/standard/_lib/std.py`.
- **Evidence (active contradictions STILL live on 26 Nov, even after the 25 Nov cleanup):**
  1. `TECHNICALS.md:54, 59` requires `Lens 35–85 mm`, `DoF f/2–2.8` vs `QUALITY_STANDARD.md:58, 62` (`24–50 mm`, `f/4–5.6, never wider than f/4`).
  2. `QUALITY_STANDARD.md:77` says `asset v3` vs `:206` (`v4`).
  3. `QUALITY_STANDARD.md:359` says `Show only measured bodies (3, 5, 8 TR)` vs `:220` (`every shot uses avitor_5tr_closed 1:1; never swap in 3/8 TR`).
  4. `TECHNICALS.md:93` says `Final 60 fps, 64 spp` vs `02_RECIPE.md:67` (`30 fps interpolated to 60, 32 spp`) vs `TASTE.md:26` (`720p fine for 3D`).
  5. `TECHNICALS.md:100` & `TASTE.md:73` mandate `SF Pro` vs `DECISIONS.md:60, 175` (SF Pro banned for licensing; use Figtree / Clash Grotesk + General Sans).
  6. `TASTE.md:74` says `no delta symbol anywhere` vs `QUALITY_STANDARD.md:211` (colour delta logo top-right on AVITOR v4).
  7. `INSPECTION.md:51–52` has duplicate fact tag `F20` (both R134a and AVITOR app) and `:21` says `no humans` while `03_STATUS_AND_OPEN_ITEMS.md:18` treats people as open.
  8. **Unenforced code gates:** `film/tools/light_check.py:16–17` STILL enforces the retired cave-inducing `median < 0.45`, `shadow >= 15%`, `colour >= 30` thresholds (and wasn't run on Enrich v4 or Keynote v2 stills); `std.M()` still does NOT clamp albedo (`white_abs = 0.855`, `white_gloss = 0.888`); `home_v2.py` has zero layout/light/Z-fighting checks.
- **Recommended fix:** Consolidate into **one single source of truth per concern** (exact mapping and replacement rule text in **Section 5**), delete all superseded clauses instead of appending dated caveats, and enforce every numeric rule in one blocking `film/tools/preflight_check.py` + `frame_check.py`.
- **Cost to fix:** 3 hours doc cleanup + 3 hours unifying code gates (`$0`).

---

### Flaw 14 — Picture-vs-Words & Engineering Accuracy Leaks in Rendered Frames (STORY / INSPECTION · Medium)
- **Where:** `08_v4_cassette.jpg`, `09_v4_wash.jpg`, `06_v4_capture.jpg`, `30_v4insert_floor.jpg`, `19_v4_lineup.jpg` / `30_v4insert_lineup7.jpg`, `type_options.jpg`.
- **Evidence:**
  - `09_v4_wash.jpg`: Displays `"55 °C hot water at every basin, up to"` over **3 completely dry, empty basins** (breaks `QUALITY_STANDARD.md:252`: *"Show the water and the heat moving"*).
  - `08_v4_cassette.jpg` & `type_options.jpg` (Option C): Pins the `"16 °C cool air"` leader dot to the **central return-air intake grille** instead of the perimeter discharge louvre slot.
  - `06_v4_capture.jpg`: Orange `flow()` dots travel **left** (machine → tank) right above the pipe labelled **`HW R →`** pointing **right** (tank → machine).
  - `30_v4insert_floor.jpg`: Underfloor 18 mm PEX heating loop uses the HVAC cladding jacket shader with printed white `"HW S →"` text intended for 80 mm insulated risers.
  - `30_v4insert_lineup7.jpg`: Scales the 8 TR body `×1.06–1.32` for 10–20 TR (`film_build.py:424–426`), violating Rule 7b (now superseded by the 25 Nov 1:1 single-body rule).
- **Recommended fix:** Run the `INSPECTION.md` pass **visually on 1080p annotated lookdev frames** (checking every pin coordinate, arrow direction, and physical claim) before rendering any motion frames.
- **Cost to fix:** `$0` (process discipline).

---

### Flaw 15 — Hard-Constraint & Budget Friction Worth Flagging to Dev (STRATEGY · Medium)
Per the brief (*"flag any constraint you think is wrong"*), three current rules/habits hurt final quality without saving money:
1. **60 fps target (or 30→60 optical flow) for photoreal 3D product film:** High-end architectural & Apple/Dyson hardware films master at **24 fps or 30 fps** with 180° optical shutter blur. 60 fps looks like a video game ("soap opera effect") and forces you into 24–32 spp denoiser wax or `minterpolate` sharpness pulsing. Switching to **native 24 fps or 30 fps** doubles your sample budget (`64–128 spp`) at the **exact same `$6–8` Modal spend**. *(Keep 1080p; do not upscale to 4K.)*
2. **Rigid "no humans" vs "lived-in human realism" (`INSPECTION.md:21`, `TASTE.md:21`):** Keeping humans out of close-ups is smart (bad CGI faces ruin credibility), **but** totally static empty rooms feel sterile/abandoned when the script says *"every chair taken"*, *"a hot shower"*, or *"picture it at home"*. **Recommendation:** Keep faces out, but allow **living physical traces in motion** — steaming hot water running in the glass shower, sheer curtains gently breathing in the cassette draft, a steaming coffee cup on the dining table, soft out-of-focus silhouette movement behind frosted glass only if needed.
3. **US\$2.50 per-job approval threshold vs chunked lookdev:** The `$2.50` cap is good cost protection, but in practice it pushes agents to gamble on one cheap 24–32 spp full render instead of spending **`$0.80–$1.20` on a dedicated 1080p/96–128 spp hero lookdev + 3-second flow R&D calibration pass** before committing `$8–12` to final blocks. Explicitly budget a **`$1.50` pre-production GPU lookdev/R&D allowance** (under `$2.50`, pre-approved) for every film.

---

## 2. Benchmark Against the Real Thing

### A. Real Premium Mumbai / Alibaug Bungalow Interiors vs. `raw_living.jpg`

Studied against published architectural photography of contemporary Mumbai / Alibaug HNI residences — specifically **Case Design's *Villa Uma*** (Alibaug, *Architectural Digest India*, May 2023), **Architecture BRIO & Kunal Maniar's hillside villa** (Alibaug, *AD India*, Oct 2022), **SHROFFLEoN's *Aurelia House*** (Alibaug, *Buildofy*, 2018), and **Malik Architecture's weekend house** (Alibaug):

| Visual Dimension | What Real Mumbai / Alibaug Interior Photography Does | What Our `raw_living.jpg` Currently Does | Concrete Gap to Close |
|---|---|---|---|
| **Plaster & Wall Reflectance** | Hand-troweled limewash / matte gypsum plaster at **high warm-neutral albedo (`0.68–0.76` linear)**; subtle tonal clouding (`±3%`, not dirty stains) that **bounces daylight deep into ceilings and corners**. | `white_plaster_02` × dark tint = **`0.18` linear albedo**; ceiling measures `[107, 72, 36]` brown mud; bounce light dies by bounce 2. | Raise interior plaster albedo to `0.68–0.75` linear with delicate 4K micro-plaster bump and `±0.05` roughness variation. |
| **Daylight-to-Practical Contrast (Colour Temp Story)** | Deep cantilevered canopies filter bright **5500–6500 K cool coastal sky/blue-hour light** across honed Dholpur/travertine stone floors, contrasting cleanly against **2700–3000 K warm brass/linen practicals** (distinct cool shadows + warm pools). | **Zero sky light enters** (`kit_glass` blocks shadow rays); 100% monochromatic `~2400 K` amber mud from floating invisible ceiling rectangles. | Fix `kit_glass` shadow rays + add window portal + balance blue-hour exterior (`6500 K`) against warm interior pools (`2800 K`). |
| **Material Tactility & Specular Falloff** | Honed natural stone (Dholpur / travertine) shows soft, uneven **grazing Fresnel reflections** (`roughness 0.18–0.42` with real mineral variation) where window light skims across the floor; open-grain Burma teak has subtle satin pore sheen; linen sofas show soft weave, **gravity sag, seam puckering, and fabric sheen (`Sheen Weight 0.4–0.6`)**. | Floor is pitch-black Z-fighting (`0,0,0`); travertine roughness map crushed to `0.263±0.004`; sofa is smooth untextured white bevelled boxes with angular wedge pillows; rug is a flat cream rectangle. | Fix Z-fighting; normalize 2K/4K roughness maps + macro variation; replace hero soft goods with cloth-creased, UV-mapped CC0/library meshes. |
| **Architectural Joinery & Edge Highlights** | Every corner catches a subtle `2–4 mm` specular highlight; recessed ceiling shadow reveals (`25 mm`) actually recede into depth; real slim recessed downlight baffles (dark interior cone, invisible glare source); thin `10–15 mm` flush skirting or recessed shadow-line skirting. | Interior walls/floors/ceilings have `bev=0.0` (razor edges); `Gap_L/B` are black painted strips; `Living_Skirting` is a 100 mm thick ledge on one wall; zero ceiling downlight fixtures. | Add `ShaderNodeBevel` / 3 mm geometry bevels + real recessed ceiling plane + dark-baffle architectural downlight trims. |
| **Indoor–Outdoor Layering & Imperfection** | Floor-to-ceiling sliders frame **lush layered tropical palms/frangipani/monstera** outside (creating dappled gobo shadows), semi-sheer linen curtains softening mullions, curated books/ceramics/art with real paintings and slight natural asymmetry. | Camera faces away from the slider toward a bare corner; outside sits an empty flat green desert plane + icosphere mushroom trees; art frames are blank orange slabs / pure black voids. | Frame the slider or bring dappled tropical gobo light across the floor; dress with Poly Haven scanned plants/vases/books and real CC0 art canvases. |

### B. Top Product & HVAC Films (Dyson, Mitsubishi Electric, Apple-Tier Product CGI) vs. Enrich v4 / Keynote v2

Grounded in published engineering/production breakdowns — **Dyson** airflow/Coanda engineering films (`dyson.co.uk/discover/archive/2021/love-is-in-the-air`), **Mitsubishi Electric** SUSTIE airflow visualization (`mitsubishielectric.com/news/2022/0414.html`), and product-CGI studio production standards (**XO3D** `xo3d.co.uk/guides/cgi-glossary/`, **Birn's *Digital Lighting & Rendering***):

1. **Product hero lighting never clips white finishes:** On white/light-grey hardware (Apple white enclosures, Dyson matte shells, Daikin/AVITOR cabinets), studios shape large softboxes + dark negative-fill flags (`black cards`) so panel seams, louvres, and micro-bevels read through **subtle value gradients (`sRGB 185–235`)** — never clipped `255` slabs (`06_v4_capture.jpg` clips `20.68%` of the frame; `raw_hero.jpg` clips `9.86%`).
2. **Air is shown through physics and light interaction, never painted cartoons:** Dyson films visualize Coanda/Air Multiplier airflow using **physical smoke/vapor ribbons backlit in controlled dark/studio light**, subtle suspended particulate streaks catching a directional key beam, or physical interaction (moving fabric/hair/curtains). When engineering diagrams are used (as in Mitsubishi Electric's SUSTIE BIM/CFD visualisations), they are **clean, calibrated 3D-registered data layers** — never 2D blurred blue ovals (`cool_air`) or hard-edged orange rectangles (`heat_haze`).
3. **Frame rate & optical motion blur:** Product CGI studios deliver at **24 fps** (cinematic) or **30 fps** (digital marketing) with real **180° shutter motion blur**, reserving 60 fps strictly for real high-speed slow-motion or UI captures — never 30→60 CPU optical-flow interpolation with motion blur turned off.
4. **Master lookdev before shot production:** Top studios sign off materials and lighting on a **single calibrated Master Lookdev Scene** (grey ball, chrome ball, Macbeth/albedo chart, hero asset + key room) before building a single camera move, and separate Creative Direction / QA review from asset/shot assembly.

---

## 3. How Air and Water Flow Should Be Shown

### A. Cool Air & Exhaust Heat Visualisation (5 Approaches Weighed)

| # | Approach | Expected Look | Cost & Risk at 1080p in Cycles (L40S) | Verdict |
|---|---|---|---|---|
| **A1** | **Scene-lit micro-particles (dust/vapor motes)** advected along an analytical 3D Coanda / 4-way throw field (Geometry Nodes), with real Cycles motion blur (`shutter=0.5`), visible **only** inside a motivated window sunbeam or subtle downlight shaft (light-linked) | Ultra-subtle, cinematic, 100% real-camera look (like dust motes drifting cleanly in afternoon light from a vent). Zero "game FX" smell. | **Low cost** (+5–8% render time; pure geometry instances, no volume marching). **Risk:** Too subtle on a phone screen unless backlit against a darker wall/shadow backdrop (`luma < 0.25`). | **RECOMMENDED (Primary for lived-in indoor rooms)** |
| **A2** | **Whisper-thin 3D volumetric mist / smoke sim** (low-res Mantaflow/OpenVDB `96³` or Geometry Nodes procedural density volume emitted from the 4 cassette slots, `Principled Volume`, `Anisotropy = 0.72`, `Volume Bounces = 0`, desaturated cool-white density `0.008–0.02`) | Soft, physical Dyson-style backlit cold vapor curling cleanly off the 4 angled louvres and dissipating within `0.8–1.2 m`. Reads unmistakably on a phone. | **Medium cost** (+25–35% per frame at 96 spp with `volume_bounces=0` and `step_rate=2.0`). **Risk:** Turns blotchy below 64 spp or with `Anisotropy=0` (looks like grey smoke). Must be backlit and fade smoothly to zero by `1.2 m`. | **RECOMMENDED (Hero cassette explanatory beats only, paired with A1)** |
| **A3** | **3D-masked linear-space refractive shimmer** (dedicated 3D tapered buoyant plume volume/mesh behind regular AC fan rendering a smooth feathered **mask + velocity AOV** with zero hard edges, driving **sub-pixel bilinear optical displacement** of `1.5–2.5 px` via advected 3D Simplex noise in post — **no orange paint**) | Real desert/asphalt heat-mirage shimmer rising off the neighbour's split AC exhaust. Instantly reads as wasted hot air without looking painted on. | **Near-zero render cost** (+2% AOV pass). **Risk:** Needs high-frequency background detail (brick, plaster, window mullions) behind the plume so refraction is visible; if background is flat grey, shimmer won't read. | **RECOMMENDED (Outdoor exhaust heat villain shots ONLY)** |
| **A4** | **Physical environmental cues** (animated cassette motorised louvres gently oscillating + soft sheer curtain swaying in the room draft + subtle plant-leaf tremor + cool→warm room colour-temp shift in winter beat) | Effortlessly believable — viewers *feel* the air moving without seeing fake FX. | **Near-zero cost** (keyframed rig / simple procedural wave deformer). **Risk:** Alone, doesn't immediately communicate "4-way throw" in a 2.5 s cut. | **RECOMMENDED (Always-on companion layer to A1/A2)** |
| **A5** | **Thermal-camera grade pass or restrained 3D comp streamlines** (subtle white/cool hairline velocity arcs projected cleanly in 3D space with depth-occlusion from Z/Cryptomatte) | Clean architectural/Apple-diagram look, but inherently graphic/non-photoreal — breaks "real place filmed by a real crew" if used in lifestyle interiors. | **Low cost** (compositor/AOV). **Risk:** Easily slides back into "airline safety video / PowerPoint" if lines are thick or saturated. | **Reject for home interiors; reserve thermal pass strictly for tank/industrial beats** |

#### Air Recommendation
- **Indoor Cool Air (Keynote v2 bedroom/living & Enrich cassette shots):** Use **A4 (physical cues: oscillating louvres + gently moving sheer curtain) + A1 (backlit motion-blurred micro-particles in a motivated light beam)** for all lifestyle room shots. For the **one dedicated 3-second "16 °C 4-way throw" close/medium hero beat**, add **A2** — a **very faint, forward-scattered (`Anisotropy = 0.72`, `Volume Bounces = 0`, desaturated cool-white `#DCEEFF`, density `0.012`) procedural/VDB vapor wisp** exiting the 4 actual discharge slots (never the central return grille!) and fading cleanly to `0.0` within `1.0 m`, backlit by a narrow soft kicker against a darker wall/ceiling (`luma 0.15–0.28`).
- **Outdoor Hot Air (regular AC villain shot):** Use **A3** — a 3D buoyant plume AOV driving **sub-pixel bilinear refraction (`max 2.5 px`)** over detailed brickwork/mullions, with zero solid orange tint (at most a subtle `3–5%` warm atmospheric haze if sun-backlit).

#### Air Test Plan (Before Any Full Film Render)
- **Test shot:** One 3-second (`90 frames @ 30 fps`) 1080p shot of the Keynote v2 living room ceiling cassette (`35 mm, f/4, 96 spp, motion_blur_shutter=0.5`, estimated Modal cost **~$0.18**; first validate 3 stills at `$0` on local CPU: frames 1, 45, 90).
- **What to measure:**
  1. Render time overhead vs baseline frame (target: **≤ +35%**).
  2. Boiling gate on static background ceiling/wall (`< 0.30` grey levels; volume must not introduce OIDN blotches).
  3. Alpha/mask boundary check on A3 outdoor plume: pixel delta at plume bounding box edge **`< 0.5` grey levels** (zero visible rectangle!).
  4. **Phone-screen blind test** (view at 6.1" phone size without audio): can a viewer tell within 1.5 seconds where air leaves the cassette and which way it moves, *without* thinking "CGI smoke/cartoon"?
- **What "good" looks like:** Air is visible *only* by how light catches its motion (sparkling blurred motes / whisper-thin backlit vapor curling off the 4 slots / swaying sheer curtain), seamlessly occluded by foreground furniture, vanishing organically into room air.

---

### B. Hot & Chilled Water Flow Visualisation (5 Approaches Weighed)

| # | Approach | Expected Look | Cost & Risk at 1080p in Cycles (L40S) | Verdict |
|---|---|---|---|---|
| **W1** | **Linear-space `mep.py` AOV (`pu`, `pk`, `pd`) thermal/sheen flow pulses** composited on real insulated pipes in 16-bit EXR: slow travelling `cos⁴` / Gaussian wave (`0.35 m/s` along `pu * pd`) modulating subtle warm/cool rim-sheen & controlled linear emission (`+0.15–0.35` gain, masked cleanly to pipe pixels via `pk` + anti-aliased Cryptomatte) | Sleek, Apple-restrained, physically grounded: the real insulated blue/red pipes remain real 3D geometry (perfectly occluded by clamps, walls, tank, perspective) while a calm, unmistakable pulse glides in the exact engineered flow direction (`+1` supply / `-1` return). | **Zero extra Cycles render cost** (AOVs are already wired in `mep.py` & `style.py`!). **Risk:** Must use 16-bit EXR (`pu` needs float precision, not 8-bit) and anti-aliased edge handling (`pk` coverage) so pulses don't alias on thin pipes. | **RECOMMENDED (Primary workhorse for ALL concealed/yard pipe & x-ray beats)** |
| **W2** | **Hero cutaway pipe / borosilicate sight-glass section** with real refractive liquid (`IOR 1.333`, subtle warm amber/cool crystal absorption) + Geometry Nodes advected micro-bubbles & moving surface caustics/ripples | Jaw-dropping, tactile product-film hero shot for *"There is no gas inside your home, only water"* — looks like a real Dyson/Bosch laboratory demonstration. | **Low-Medium cost** (+15–20% on that 1 hero shot only; `transmission_bounces=8`, no heavy FLIP sim needed). **Risk:** Needs high samples (`128 spp`) and clean close-up lighting so the water reads as moving liquid, not frosted glass. | **RECOMMENDED (1 hero beat: "only water, no gas inside")** |
| **W3** | **Real local liquid stream + backlit rising steam at endpoints** (Geometry Nodes refractive water streams/droplets from the rain shower head & salon basin taps + low-density `Principled Volume` steam wisps `≤ 0.30 m` rising from warm porcelain + animated wet roughness drop `0.35 → 0.04` on basin/shower glass) | Directly solves `09_v4_wash.jpg` and Keynote v2 *"a hot shower upstairs"* — hot water actually flows, splashes, wets the stone/glass, and steams in warm backlight. | **Low-Medium cost** (+20–30% on shower/basin shots only; procedural GeoNodes streams + cached low-res steam VDB avoids fragile FLIP baking). **Risk:** Shower droplets need `motion_blur_shutter=0.5` to read as fast falling water rather than frozen beads. | **RECOMMENDED (All tap, basin, and shower shots)** |
| **W4** | **Restrained animated thermal wipe on the actual `hw_tank` mesh** (shader driven by animated height attribute `z_fill(t)` blending the real white tank exterior smoothly into a calibrated Ironbow/warm-gradient overlay during the "570 L/hr" beat — *no floating 3D HUD reticle or plinth*) | Clean, instant comprehension of the 500 L tank filling with 55 °C water without turning into a neon sci-fi prop. | **Zero extra render cost** (shader blend or compositor `fx` AOV). **Risk:** Keep saturation controlled (`≤ 0.65`) and preserve real 3D lighting/specular shading on the tank so it doesn't flatten into a 2D heatmap. | **RECOMMENDED (Tank "570 L/hr" beat only)** |
| **W5** | **Full Mantaflow FLIP fluid simulation inside transparent pipes** | Realistic sloshing, but completely wrong physics for pressurized closed-loop hydronic pipes (which are 100% full, zero air gap!). | **High cost & fragility** (hours of baking, GBs of cache, opaque/noisy inside pipes). | **REJECT** |

#### Water Recommendation
Use a **3-part physical system** where every visual matches real hydronic physics:
1. **Yard & ceiling x-ray pipes (`capture`, `pipes_out`, `xray_blue`, `xray_red`, AVITOR court):** **W1** — output `pu`, `pk`, `pd` in 16-bit half-float `OPEN_EXR_MULTILAYER`, and composite a slow, soft, physically-shaded travelling wave (`wave = pow(0.5 + 0.5 * cos(2*pi*(pu/0.9 - pd*t*0.55)), 6)`) in linear space before AgX. Zero floating 2D dots, guaranteed 100% occlusion and flow-direction accuracy (`pd`), `$0` render overhead.
2. **"Only water, no gas" hero beat (Keynote v2 Scene 18):** **W2** — one precision machined brass-flanged borosilicate sight-glass section on the supply pipe showing crystal-clear water (`IOR 1.333`) with gently motion-blurred micro-bubbles drifting steadily forward.
3. **Showers, basins & tank (Keynote v2 Scenes 1, 7, 9; Enrich `wash`):** **W3** (flowing refractive streams + wet glass/porcelain + soft backlit steam wisps `≤ 0.3 m`) + **W4** (smooth lighting-preserving thermal fill rise on the real `hw_tank` mesh).

#### Water Test Plan
- **Test shot 1 (W1 AOV pulse):** 3-second (`90 frames @ 30 fps`) yard `capture` shot rendered to 16-bit EXR (`96 spp`, ~`$0.16` on L40S; validate single-frame EXR AOV math locally at `$0` first). Measure: `pu` continuous across bends, `pd` sign matches printed jacket arrows (`+1` away from AVITOR, `-1` toward AVITOR), zero edge halo/aliasing on pipe silhouettes, peak pipe highlight `< 0.92` post-AgX.
- **Test shot 2 (W3 shower + steam):** 3-second (`90 frames @ 30 fps`) bathroom rain shower shot (`128 spp`, motion blur ON, ~`$0.22` on L40S). Measure: streams show continuous motion-blurred streaks (no frozen beads), steam density fades cleanly by `z_head - 0.3 m` with boiling `< 0.30`, glass reflects real interior wall (not open sky).

---

## 4. Exact Living Room Overhaul Plan (`film/keynote_v2/concepts.py living`)

Ordered strictly from **highest visual impact to finest polish**. Each step includes exact code/setting targets in `film/keynote_v2/home_v2.py`, `assets/standard/arch_kit/archkit.py`, and `film/keynote_v2/concepts.py`.

### Step 1 — Fix Broken Geometry & Overlaps (Impact: Eliminates Immediate "Broken CG" Tells)
- **Z-fighting floor (`home_v2.py:121`):** Raise `Living_Floor` to `(FFL0, FFL0 + 0.015)` (`z = 0.450..0.465`) and shift `Living_Rug` + all ground-floor furniture Z origins to `FFL0 + 0.015`. (Also raise `Lounge_Floor` at line 159 to `FFL1..FFL1+0.015`, and trim `Side_7` at line 105 to `y0 = T` so it never overlaps `GF_Right`.)
- **Lamp/Sofa collision (`home_v2.py:134, 137`):** Remove the multi-lamp pack dump `STD_designer_lighting_warm_indian_lived_in` at `(-2.6, 4.4)`. Place **one** sculptural floor lamp cleanly beside the sofa arm at `(-3.05, 4.95, FFL0 + 0.015)` and **one** pendant centred over the dining table at `(2.0, 3.6, 3.15)` — verified by bounding-box intersection check (`0` overlap).
- **True architectural transitions (`home_v2.py:123–129`):**
  - Replace painted black `Gap_L/Gap_B` boxes with a **real recessed ceiling**: shrink `Living_Ceiling` by `25 mm` on all 4 sides (`x: -3.375..3.375, y: T+0.025..6.275, z: 3.12..3.15`) under a dark-plaster plenum soffit at `z = 3.17`.
  - Fix `Living_Skirting` (`100 × 12 mm`, NOT `100 mm` thick!) along **all three walls** (`WallL`, `Back`, `WallR`) with `bev = 0.002`.
  - Pass `bev = 0.003` to every wall, floor slab, ceiling, and panel box — and fix `archkit._bevel()` (`archkit.py:125–128`) to set smooth shading + `WEIGHTED_NORMAL(keep_sharp=True)` (matching `std.bevel`).

### Step 2 — Unlock Real Daylight Through the 6.8 m Glass Slider + Motivated Exterior Plate (Impact: Massive — Fixes Flat "Dungeon" Lighting)
- **Architectural glass shader (`archkit.py:111`):** Replace `kit_glass` with:
  ```python
  # Principled BSDF (clear architectural glass) mixed with Transparent BSDF for Shadow + Diffuse rays
  # Fac = Math(MAXIMUM, LightPath.Is_Shadow_Ray, LightPath.Is_Diffuse_Ray)
  # Principled: Base=(0.96, 0.98, 0.97), Roughness=0.015, Transmission=1.0, IOR=1.52
  # Transparent: Color=(0.94, 0.96, 0.95)  # ~5% realistic light attenuation, zero black shadow
  ```
- **Window Portal (`home_v2.py` inside `furnish()`):** Place a Cycles sky portal flush inside `Living_Slider`:
  ```python
  # Area light at (0.0, T + 0.02, 1.85), rot=(-pi/2, 0, 0) pointing into +Y room,
  # size=6.7, size_y=2.75, L.cycles.is_portal = True
  ```
- **Real Blue-Hour Sky + Exterior Plate (`concepts.py:341–344`):**
  - Increase `evening_road_01_puresky` strength from `0.25` to **`1.2–1.8`** (calibrated with camera exposure) and rotate it so the warm-gold horizon / cool-blue zenith sends genuine `5500–6500 K` directional daylight across the living room floor and sofa!
  - Add a **soft botanical gobo / real tropical foliage layer** just outside the deck (`y = -2.5..-5.5`) so gentle cool sky light and subtle leaf breakup enter the room, plus a curved exterior cyclorama/card treeline behind the compound wall so any reflection/window glimpse reads as lush Juhu/Alibaug, never an infinite flat green plane.
- **Reframe the living room camera (`concepts.py:344`):** Pull slightly east-back or turn `15–20°` so a glimpse of the **floor-to-ceiling slider + semi-sheer linen curtain** enters the left or right third — visually motivating the cool daylight gradient across the travertine floor while keeping the ceiling cassette, sofa, and warm floor cleanly in frame.

### Step 3 — Fix PBR Materials: 2K–4K PNG Maps, Real Albedo, Real Roughness Variation, Real UVs (Impact: Eliminates "Android Game" Surfaces)
- **Generate metric UVs in `archkit.box()` / `wall()`:** Before `bm.to_mesh(me)`, assign clean face-aligned metric UVs (`1.0 UV = 1.0 metre`, oriented so vertical planks/veins run in the true architectural axis — never sideways on vertical fins or panels!). Switch `_tex_mat()` from `BOX` to `FLAT` UV mapping so Tangent-Space Normal Maps work cleanly without normal corruption.
- **Upgrade maps in `assets/library/`:** Replace 1K JPEGs with **2K–4K PNG** (16-bit/PNG for Normal & Roughness) from Poly Haven / ambientCG:
  - **Interior plaster (`kit_plaster_int`):** Clean fine limewash/gypsum plaster (NOT dirty `white_plaster_02`), normalized to **linear albedo `0.68–0.74`** (warm off-white `#E8E3DA` sRGB ≈ `0.73` linear), roughness normalized to **`0.72–0.88`** + low-frequency `Noise(Scale=0.8)` macro-variation (`±0.06`) so walls breathe under grazing light without repetitive blotches.
  - **Travertine floor (`kit_travertine`):** 4K honed travertine tiles with subtle grout lines, **linear albedo `0.45–0.56`**, roughness normalized from actual map percentiles `[p5, p95]` to **`0.18–0.44`** (so cool window light creates soft, uneven natural stone sheen across the floor).
  - **Feature timber wall (`kit_timber`):** Real fluted vertical Burma teak slats (3D geometry or 4K vertical walnut/teak veneer with non-repeating board offset, **linear albedo `0.18–0.25`**, roughness `0.32–0.52`, `Coat Weight = 0.12`, `Coat Roughness = 0.25`).
  - **Living room rug (`Living_Rug`):** Replace flat brown `kit._plain` box with a 2K woven wool/jute bouclé texture + subtle bevelled edge + `Sheen Weight = 0.55`, `Sheen Roughness = 0.6`, `Roughness = 0.88–0.96`.
  - **Architectural AO:** Multiply a subtle `ShaderNodeAmbientOcclusion(samples=8, distance=0.25)` mapped `[0.78..1.0]` into `Base Color` on walls/floors/skirting for crisp contact grounding in corners and under furniture legs.

### Step 4 — Replace Giant Floating Area Lights with Motivated Practicals & True Light Ratios (Impact: Cinematic Depth & Contrast)
- **Delete** `Living_Down0` and `Living_Down1` (`1.2×1.2 m` invisible ceiling slabs at `home_v2.py:141–142`).
- **Install 6 real recessed architectural dark-baffle downlights** in `Living_Ceiling` (each: 90 mm trim ring + 60 mm recessed matte-black baffle cone + emissive LED optic recessed 45 mm up + `SPOT` light using a real manufacturer **LM-63 narrow-flood 36° IES profile**, `2850 K`, `energy = 25–40 W`, `shadow_soft_size = 0.03`).
- **Real recessed ceiling cove (`Living_Cove`):** Tuck a narrow `0.06 m` wide grazing linear area light (`spread = 55°`, `2700 K`, `energy = 35 W`) *inside* a physical `80 mm` cove lip along the timber feature wall so it rakes softly down the wood flutes without washing out the wall.
- **Motivated floor/table lamp practicals:** Put a real `POINT` light (`2600 K`, `energy = 18 W`, `shadow_soft_size = 0.06`) inside a translucent linen lamp shade (`Transmission/Subsurface` warm glow) beside the sofa.
- **Target light ratios & exposure:** Set `sc.view_settings.exposure` using False Color / histogram calibration so:
  - Cool blue-hour sky bounce from the slider (`5800–6500 K`) provides soft directional fill (`luma 0.22–0.42` on the floor/sofa);
  - Warm practical pools (`2700–2900 K`) create a **`3:1 to 4:1` key-to-fill contrast** with rich shadow pockets under the sofa and dining chairs (`p2 < 10/255`, ceiling `luma 0.14–0.28`, **`< 0.5%` clipped**).

### Step 5 — Upgrade Hero Living Room Furniture & Dressing (Impact: Removes "Blocky Prop" Tells)
- Replace `STD_sofa_set__contemporary_l_sectional` and `STD_dining_set__calacatta_marble_oval` with **high-craft CC0 / Poly Haven / BlenderKit hero meshes** featuring real cushion creases, fabric UV weave, `Sheen Weight = 0.45`, and slim dark-wood/brass joinery.
- Replace blank orange `pack_wall_decor` rectangles with real framed minimalist Indian architectural/abstract art (CC0 high-res canvas image texture + glazed frame with architectural glass).
- Add real Poly Haven scanned dressing already in `assets/library/polyhaven/` (`book_encyclopedia_set_01.blend`, `ceramic_vase_01–03.blend`, `brass_vase_03.blend`, `potted_plant_01/02/04.blend`, `modern_coffee_table_01.blend`) plus a floor-to-ceiling sheer linen curtain (`Transmission + Translucent BSDF` wave-pleated mesh) framing the slider!

### Step 6 — Cycles 5.2 Sampling, Path Guiding (Hardware-Verified!), & Denoiser Settings
Verified against **Blender 5.2 LTS** (`bpy==5.2.2`) documentation and ASWF OpenPGL status:
- **Path Guiding (`sc.cycles.use_guiding = True`):** **CPU-only in Blender 5.2 LTS** (OpenPGL GPU ports for CUDA/OptiX are still WIP).
  - **Local CPU lookdev (`concepts.py`, `$0`):** **ENABLE** `cy.use_guiding = True` (`cy.guiding_training_samples = 128`, `cy.use_surface_guiding = True`) — dramatically cleans indirect skylight bounce in interiors for free!
  - **Modal L40S GPU (`OptiX`):** `use_guiding` is ignored on GPU — compensate with **`cy.use_light_tree = True` + Window Portals (`is_portal = True`) + Architectural Glass (`Is Shadow Ray` transparent) + higher samples funded by native 30/24 fps**.
- **Exact Cycles settings for both Lookdev & Final 1080p:**
  ```python
  cy.samples = 128                      # 96 min for exteriors; 128 for interiors (native 24/30 fps)
  cy.use_adaptive_sampling = True
  cy.adaptive_threshold = 0.015         # tighter than 0.02 to kill wall/ceiling denoiser wax
  cy.use_light_tree = True
  cy.use_denoising = True
  cy.denoiser = "OPENIMAGEDENOISE"
  cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
  cy.denoising_prefilter = "ACCURATE"
  cy.diffuse_bounces = 6                # up from 4: clean indirect bounce with 0.72 plaster
  cy.glossy_bounces = 4
  cy.transmission_bounces = 8
  cy.transparent_max_bounces = 8
  cy.volume_bounces = 0                 # fast, clean backlit mist/steam without noisy multi-scatter
  cy.max_bounces = 12
  cy.sample_clamp_direct = 0.0          # NEVER clamp direct speculars (keeps highlights crisp)
  cy.sample_clamp_indirect = 10.0       # kills stray interior fireflies without dulling bounce
  cy.caustics_reflective = False
  cy.caustics_refractive = False
  sc.render.use_motion_blur = True      # ON for all moving film shots (180 deg shutter)
  sc.render.motion_blur_shutter = 0.5
  ```

### Step 7 — Linear HDR Compositor & Optical Grade
- Output **16-bit half-float `OPEN_EXR_MULTILAYER`** (`AgX`, `AgX - Medium High Contrast` applied at display/encode stage, NOT baked before glare/AOVs).
- In Blender Compositor (scene-referred linear):
  - `Glare` node: `glare_type = 'FOG_GLOW'`, `quality = 'HIGH'`, `threshold = 1.25`, `size = 7`, `mix = -0.88` (blooms *only* real recessed optics and specular glints `> 1.25`, never walls or floors).
  - Subtle `Lens Distortion` (`dispersion = 0.002`, `use_fit = True`) for real optical edge softness on 24–35 mm glass.
  - Gentle `Ellipse Mask → Blur → Mix(MULTIPLY, 0.05)` vignette.
- Final encode: `ffmpeg` from graded 16-bit PNG/EXR pipe → `libx264 -crf 15 -preset slow -pix_fmt yuv420p` with fine grain `noise=alls=1.5:allf=t+u` (single encode generation!).

### Verification Test for the Living Room Overhaul
Render **one `1920×1080` `living_golden_v2.exr/png`** locally on CPU (`$0`, ~6–8 min with `use_guiding=True`, 128 spp) and verify **all 7 gates** before touching any other room:
1. **Zero Z-fighting / collisions:** Floor bottom-left crop `mean RGB` in `[75..160]` (no `0,0,0` black patches); `0` bounding-box overlaps.
2. **Cool + warm light separation:** Measured blue-hour zone near slider has `B/R ≥ 0.92` while practical pool on feature wall has `R/B ≥ 1.35` (proving genuine dual-temperature lighting, not monochrome mud).
3. **Histogram & exposure:** `p2 < 10/255`, `clipped (L ≥ 0.98) < 0.5%`, ceiling median luma `0.15–0.32` (not brown mud, not blown out), Hasler–Süsstrunk colourfulness `25–42`.
4. **Surface micro-detail:** 1:1 `400×400` crops of (a) travertine floor specular highlight, (b) plaster wall grazing edge, (c) sofa fabric & cushions, and (d) ceiling cassette + recessed downlight show visible natural roughness variation, bevel edge highlights, and zero tiling seams or denoiser wax.
5. **Side-by-side reference check:** Place `living_golden_v2.png` directly next to a real *AD India* Mumbai/Alibaug living room photograph at identical exposure — inspected by an **independent reviewer agent** (not the builder) and signed off by Dev.

---

## 5. How the Method Must Change (Studio Craft for an AI-Agent + 1080p + Small-GPU Setup)

Top studios (ILM, Dyson's CGI teams, XO3D, archviz houses) avoid "good, not great" through **6 structural gates**. Below is the lean adaptation built specifically for Claude Code + `$0` local CPU + Modal L40S GPUs:

| Studio Practice | Lean Adaptation for AVITOR's AI-Agent Pipeline | Visual ROI |
|---|---|---|
| **1. Reference Board + Golden Lookdev Room before any film shots** | Before building a film's shot list, commit `docs/films/<film>_references/` (3–5 real reference photos per environment: Mumbai bungalow living, dusk exterior, bath, product stage) and build **ONE Golden Lookdev Room** (`1920×1080 @ 128 spp`, local CPU `$0`) that matches the reference's light ratios, albedo, and material tactility. **No shot scripting or Modal spend until Dev greenlights the Golden Room.** | **Highest** — fixes 80% of the "Android game" look once, inherited by every shot. |
| **2. Independent Reviewer Agent (Builder ≠ Critic)** | Strict rule: the session/agent that writes a scene or asset **cannot** approve it. Every Golden Lookdev still, asset proof, and 30 s proof block must be reviewed by a fresh **Visual Critic** pass (subagent or clean context with zero builder rationale) given ONLY: (a) the reference photo, (b) full-res `1080p` render + 4 automated `1:1` 400 px crops (hero, floor/wall junction, material highlight, background/mirror), and (c) automated `frame_check.py` JSON. | **Highest** — would have caught all 6 Keynote v2 defects in 60 seconds. |
| **3. Automated Preflight Gate v2 (Code-Enforced, Zero Waivers)** | Merge layout, MEP, Z-fighting, enclosure, and frame-metric checks into **two hard-blocking CLI scripts** (`preflight_scene.py` before render, `frame_check.py` after lookdev/block): blocks on coplanar overlapping faces, unenclosed interior walls facing mirrors/cameras, `clipped >= 1.0%`, `p2 > 12`, `ceiling_luma < 0.10`, `albedo outside [0.03, 0.80]`, `roughness_std < 0.015` on textured architectural surfaces, `boil30 >= 0.30`, and `mep.check() != []`. | **High** — turns paper rules into impossible-to-skip code gates. |
| **4. Asset Quarantine & Hero Proof Protocol** | Classify all 245 assets in `assets/standard/MANIFEST.json` into 3 tiers: **Tier A (Film-Ready Hero)** (AVITOR v4, `hw_tank`, `cassette_4way`, `pipe_kit`, verified Poly Haven/CC0 furniture), **Tier B (Background Only — > 4 m from camera)**, **Tier C (Quarantined — Banned until rebuilt/replaced)** (`sofa_set`, `bed_set`, `tree_pack`, `fx_airflow`, `fx_waterflow`, `flow_ribbons`, `villa`, `asm_avitor_bank`). Rewrite `std.proof()` to render **1 variant per `1024×1024` frame + 1:1 close-up crop under a real interior/exterior HDRI** (never 3 tiny silhouettes on a flat grey void). | **High** — stops primitive assets from sneaking into hero rooms. |
| **5. Linear EXR + Native 30 (or 24) fps Pipeline** | Render Cycles to `OPEN_EXR_MULTILAYER` (16-bit half-float: Combined, `pu`, `pk`, `pd`, `fx`, `Mist`, `Cryptomatte`) at **native 30 fps (or 24 fps) with `motion_blur_shutter = 0.5`** and `96–128 spp`. Composite flow AOVs + linear Fog Glow + AgX + typography + grain in ONE pass straight to final H.264 (`crf 15`). Eliminate `minterpolate` and all intermediate JPEG/MP4 generations. | **High** — kills denoiser wax, 30 Hz sharpness pulsing, and sRGB floor bloom at `$0` extra GPU cost. |
| **6. Single-Source Rule Consolidation** | Collapse scattered/contradictory rules across 7 docs into **3 clean, non-overlapping files**: `CLAUDE.md` (hard constraints, product facts, budget), `docs/CRAFT_STANDARD.md` (single current visual/cinematography/material/audio spec — deleting all superseded clauses & merging the 3 Don'ts lists), and `docs/PIPELINE_GATES.md` (exact numeric settings, render tiers, and the code checks that enforce them). | **Medium-High** — eliminates agent confusion from meeting obsolete lines first. |

### Exact Files & Proposed Replacement Rule Text (For Dev's Approval Before Editing)

*(No repository rules or scripts have been edited yet. Below is the exact replacement text to apply once Dev signs off.)*

1. **`docs/QUALITY_STANDARD.md` + `docs/TECHNICALS.md` (consolidate contradictions):**
   - **Delete** `QUALITY_STANDARD.md:77` (`asset v3`), `:359` (`Show only measured bodies 3, 5, 8 TR`), `:232–236` (12 Nov AVITOR notes), and the 3 redundant Don'ts lists (merge into one compact table of active rules only).
   - **Delete** `TECHNICALS.md:54, 59` (`35–85 mm`, `f/2–2.8`), `:93` (`60 fps`), `:100` (`SF Pro`); delete `TASTE.md:73–74` (`SF Pro`, `no delta symbol anywhere` → clarify: *AVITOR machine v4 carries the colour delta top-right + wordmark; print/type wordmarks omit the delta unless using the Energy Saving seal*).
   - **Fix** `INSPECTION.md:51–52` duplicate tag `F20` → renumber AVITOR app to `F23`.

2. **Proposed Replacement Text — Render, Camera & Optical Spec (`docs/TECHNICALS.md` §4 & §8, single source of truth):**
   ```markdown
   ## Camera & Delivery (Single Source of Truth)
   - Delivery: 1920x1080, native 30 fps (or 24 fps for Keynote-class films). NEVER 30->60 optical-flow interpolation.
   - Motion blur: ON for all moving shots (`use_motion_blur = True`, `motion_blur_shutter = 0.5`).
   - Lenses: 24–50 mm (85 mm allowed for one isolated product hero); camera strictly level (pitch 0, frame via `shift_y`).
   - Depth of field: ON, physical, `f/5.6` wide/medium, `f/4.0` product/equipment, never wider than `f/4.0`; `dof.focus_object` locked to subject front face.
   - Intermediate format: 16-bit half-float `OPEN_EXR_MULTILAYER` (Beauty + `pu`/`pk`/`pd`/`fx` AOVs + Mist). Zero intermediate JPEG or double-MP4 passes.
   - Cycles final settings (Modal L40S OptiX): 96 spp exteriors / 128 spp interiors, `adaptive_threshold = 0.015`, `use_light_tree = True`, OIDN (`RGB_ALBEDO_NORMAL`, `PREFILTER_ACCURATE`), bounces `diffuse=6, glossy=4, transmission=8, transparent=8, volume=0, max=12`, `sample_clamp_indirect = 10.0`. (Local CPU lookdev adds `use_guiding = True`.)
   - Optical finish (linear EXR compositor BEFORE AgX): `Glare(FOG_GLOW, threshold=1.25, mix=-0.88, size=7)`, AgX Medium High Contrast, subtle vignette (`<= 5%`), final encode `libx264 -crf 15` with `noise=alls=1.5:allf=t+u`.
   - Type: Clash Grotesk + General Sans (or Figtree), minimum 24 px at 1080p, inside 5% safe area, zero boxes behind text.
   - Audio: True stereo 48 kHz (never mono duplicated to stereo), continuous J/L-cut stereo ambience + real/API Foley + minimal stereo score bed, mastered to `-16 LUFS`, true peak `<= -1.0 dBTP`.
   ```

3. **Proposed Replacement Text — Materials, Lighting & Preflight Gates (`docs/QUALITY_STANDARD.md` §5b/5c + `film/tools/light_check.py`):**
   ```markdown
   ## Materials & Architectural Light (Code-Enforced)
   - Albedo (linear, after any tint): strictly clamped to `[0.03, 0.80]` in `std.M()` and `archkit._tex_mat()`. Interior white/limewash walls must sit at `0.65–0.76` linear (never multiply a dark CC0 map by a dark tint).
   - Textures: hero architectural surfaces use 2K–4K PNG/EXR maps with valid metric UVs (`FLAT` projection for tangent-space normal maps). Roughness maps must be percentile-normalized to target ranges and layered with macro variation (`roughness_std >= 0.015`).
   - Architectural glass: ALWAYS route `Maximum(Is Shadow Ray, Is Diffuse Ray)` to `Transparent BSDF(0.95)` so direct sky/sunlight passes freely, paired with `is_portal = True` area lights on all exterior windows.
   - Interior lighting: physical recessed fixtures + real LM-63 IES profiles + window daylight; NEVER giant invisible floating ceiling area lights (`size > 0.4 m` inside rooms).
   - Mandatory automated gates (blocking before Modal):
     1. `preflight_scene.py`: 0 MEP errors, 0 coplanar Z-fighting faces, 0 asset/wall overlaps, 0 open missing walls visible in mirrors/camera, 0 Quarantined (Tier C) assets in hero shots, subject unobstructed.
     2. `frame_check.py` (on 1080p lookdev stills & rendered blocks): `p2 < 10/255`, `clipped (L >= 0.98) < 1.0%`, interior ceiling median `luma >= 0.12`, Hasler-Süsstrunk colourfulness `>= 25` (studio hero `>= 18`), `boil_native < 0.30` grey levels on moving calibration clips.
   - Independent review gate: Builder agent may NOT sign off its own lookdev or proof frames; a fresh Reviewer pass inspects full-res 1080p + 4x 1:1 crops against the shot's reference photo.
   ```

4. **Proposed Code Updates (when approved):**
   - `assets/standard/_lib/std.py`: clamp `LIB` linear albedos to `[0.03, 0.80]` (fixing `white_abs`, `white_gloss`), add optional `ao=0.18` crevice grounding, upgrade `proof()` to 1 variant per `1024×1024` frame + close-up tile under an architectural HDRI.
   - `assets/standard/arch_kit/archkit.py`: fix `kit_glass` Light Path shadow transparency, add metric UV generation to `box()`/`wall()`, fix `_bevel()` smooth + `WEIGHTED_NORMAL`, upgrade `_tex_mat()` to normalized 2K/4K PNG + macro roughness breakup, fix `brick_wall()` edge trimming.
   - `film/tools/light_check.py`: replace retired `median < 0.45 / shadow >= 15% / colour >= 30` with the exact Rule 5b gates above + add flat-area and clipping checks.

---

## 6. "Next Level" Roadmap

### First 3 Things To Do This Week (`$0` GPU spend — Local CPU Proof Only)
1. **Fix the 4 core engine bugs in `archkit.py` + `home_v2.py` (Day 1–2):**
   - Fix `kit_glass` (`Is Shadow Ray` + `Is Diffuse Ray` → `Transparent BSDF`), fix `Living_Floor` / `Side_7` Z-fighting, fix `Bed` orientation & missing `Bath_Front` wall, fix `_tex_mat()` albedo normalization + roughness normalization + metric UVs (with 4–5 clean 2K/4K PNG Poly Haven/ambientCG maps), and remove giant floating ceiling area lights in `home_v2.py`.
2. **Build & greenlight ONE Golden Lookdev Room (`living_golden_v2`, Day 2–3):**
   - Collect 3 real *AD India* Mumbai/Alibaug living room reference photos; swap `sofa_set` & `dining_set` in the living room for high-craft CC0/BlenderKit/Poly Haven meshes + sheer curtain + real recessed IES downlights + window portal + linear EXR Fog Glow compositor; render ONE `1920×1080 @ 128 spp` CPU frame (`use_guiding=True`) and run an independent Reviewer pass side-by-side against the reference photos. **Do not touch any other room until Dev says "this looks like a real Mumbai home."**
3. **Consolidate rules + upgrade `light_check.py` / `preflight_scene.py` (Day 3–4):**
   - Apply the rule consolidation in Section 5, update `light_check.py` and `std.M()` albedo clamping, and create `assets/standard/MANIFEST.json` quarantining Tier C primitive assets (`sofa_set`, `bed_set`, `tree_pack`, `fx_airflow`, `fx_waterflow`, `flow_ribbons`).

### Weeks 2–4: From Golden Room to Keynote v2 Production
- **Week 2 — Flow R&D Micro-Tests (~`$0.60` total Modal spend):**
  - Test 1 (`W1`): 90-frame (`3 s @ 30 fps`) EXR render of the AVITOR court with `pu/pk/pd` AOV linear thermal pulses on the real 4-pipe bundle (zero 2D dots).
  - Test 2 (`A1 + A2 + A4`): 90-frame living room cassette shot with motion-blurred backlit dust motes + whisper-thin `Anisotropy=0.72` discharge wisps + gently breathing sheer curtain.
  - Test 3 (`A3` + `W3`): 90-frame outdoor split-AC 3D-masked sub-pixel refractive heat shimmer (zero orange box) + 90-frame rain shower stream & backlit steam test.
  - Dev approves all three 3-second clips before locking the flow library (`film/lib/flow_fx.py`).
- **Week 3 — Full Keynote v2 Hero Set & Asset Upgrade (`$0` CPU lookdev):**
  - Apply the proven Golden Room recipe across `bedroom`, `bathroom`, `court` (reframed cleanly inside the gate without bars blocking the logo), `home_dusk/night` (real layered tropical treeline + 4K pure-sky HDRI + real compound context), `regular` (pipes connected to split AC + visible lit geyser), and `hero` stage (true curved sweep + non-clipping `sRGB 215–230` key lighting).
  - Independent Reviewer + Dev sign off all 8 `1920×1080` lookdev stills.
- **Week 4 — Keynote v2 Production Render & True Stereo Mix (~`$8–11` Modal at native 30 fps / 96–128 spp, or ~`$6.50–9` at 24 fps):**
  - Run a `$1.00` 1080p calibration clip to measure exact L40S cost + verify `boil < 0.30` with motion blur ON.
  - Render in 30 s EXR blocks with automated `frame_check.py` gating every block.
  - Assemble in linear EXR → single-pass AgX + Fog Glow + 4b typography + true stereo ElevenLabs SFX/Foley + minimal stereo score → `-16 LUFS` master → phone-screen review → deliver.

---

## 7. What I Am Unsure About (Honest Gaps & Open Assumptions)

1. **Internal `.blend` state of library assets:** Because `claude/review-pack` intentionally omits `.blend` and `.glb` files (keeping the repo at ~285 MB), my asset audit measured all 245 `build.py` scripts and inspected `proof.jpg` images rather than inspecting saved `.blend` node trees directly. If any asset `.blend` was hand-edited in Blender GUI after running `build.py`, that override would not appear in `build.py` (though `02_RECIPE.md` states builds are deterministic from `build.py`).
2. **Exact L40S render-time multiplier at `128 spp` + `diffuse_bounces=6` + 2K/4K PNGs + subtle volumes:** Enrich v4 measured `$1.00 / 1,000 frames` at 1080p 24–32 spp. Raising to `96–128 spp` with `adaptive_threshold=0.015` and clean architectural glass (which actually *reduces* Cycles noise dramatically compared to opaque refractive glass!) will likely land around **`$1.80–$2.60 / 1,000 frames`** — meaning ~`$8–12` for 3:11 at 24–30 fps — **but this is an estimate until a 60-frame `$0.20` calibration run measures it on Modal L40S.**
3. **External hero furniture sourcing constraints:** `02_RECIPE.md:31` says *"no BlenderKit / Sketchfab keys here"* while `DECISIONS.md:145` notes Dev already tested free BlenderKit, Sketchfab, and Hugging Face accounts on 10 Nov (keys kept with Dev). If cloud sessions cannot pull BlenderKit/Sketchfab directly, Dev (or a local Mac download step) will need to commit ~10–15 vetted CC0/free `.blend` hero pieces (1 luxury sofa, 1 king bed with real cloth folds, 1 dining chair, 3 realistic tropical trees/palms, 1 rug) into `assets/library/` once.
4. **Dev's calls on three creative/constraint decisions:**
   - Native **24 fps or 30 fps** with Cycles motion blur (strongly recommended) vs keeping 60 fps.
   - Allowing **physical living traces** (running shower water, steam, swaying sheer curtains, subtle out-of-focus silhouettes) within the "no CGI humans" rule.
   - Resolving the two Keynote v2 script conflicts (`"six models"` vs seven; `"comprehensive warranty"` vs banned word) before locking voice takes.
