# Handover Prompt for Claude Opus 5.5 — Closing the Visual Gap After `nm8_stills_v1`

> **Copy-paste this entire file (or point Claude Opus 5.5 straight to `docs/reviews/2026-11-27_PROMPT_claude_opus_5_5_handover.md`) before starting the next render pass or Keynote v2 build.**
> Companion full audit: `docs/reviews/2026-11-27_nm8_stills_review.md` · Branch with 5 library/gate fixes already tested & pushed: `antigravity/nm8-review-2026-11-27` (`285ffd4`).

---

## 0. First Action (Do This Before Writing a Single Line of Scene Code)

Fast-forward merge **`antigravity/nm8-review-2026-11-27`** into `claude/gallant-mccarthy-u715j8`. It already fixes 5 root-cause bugs that hurt `nm8_stills_v1`:
1. `assets/standard/arch_kit/archkit.py`: `kit_plaster_int` switched from grimy brown `white_plaster_02` to neutral desaturated `Plaster001` (`sat_mult=0.35`, `target_albedo=0.72`); `archkit.wall()` infinite loop on `openings=()` fixed.
2. `film/lib/lookdev.py` & `film/keynote_v2/home_v2.py`: LM-63 `.ies` profiles auto-embed as `INTERNAL` text datablocks (no manual packing hack needed for Modal).
3. `film/lib/preflight.py`: added `check_camera_rule3b()` (blocks `lens < 24 mm`) and `check_mep_sky_hangers()` (blocks open-sky floating MEP rods).
4. `film/tools/light_check.py`: `--mode exterior` now enforces `ceiling >= 0.08` (catches sunlit walls under black midnight sky; use `--mode exterior_night` only for true night exteriors) + prints `rb` (R/B colour cast).
5. `film/keynote_v2/home_v2.py` & `.github/workflows/set-proof-modal.yml`: `_try_place_polyhaven()` logs loud `MISSING POLYHAVEN MODEL` entries to `ISSUES` instead of silently vanishing; `upload-artifact@v4` has `continue-on-error: true`.

---

## 1. The Honest Verdict on `nm8_stills_v1` (Why Dev Said "Nothing Like Antigravity's Frames")

**What you got right (KEEP ALL OF THIS):**
- Clean use of the single unified stack (`std`, `archkit`, `lookdev`, `mep`, `preflight`, `light_check`), zero retired 2D FX, zero retired neon ribbons, zero parallel libraries.
- Packing 8 cameras + keyed world/sun/exposure into one `.blend` and rendering `8 × 1080p @ 64 spp` on Modal in **161 s for ~\$0.10** is a huge workflow win. Keep this exact multi-camera batching pattern.
- 5 free local CPU preview rounds before Modal, `mep.check() == 0`, and honest notes in `README.md`.
- **`03_floor_section.jpg` and `08_roof_plan.jpg`** are genuinely strong architectural/mechanical shots.

**What went wrong (exact 1:1 crop & pixel findings across the 8 finals):**

| # | Shot | Verdict | Exact Failures Found at 1:1 (Invisible in Thumbnails) |
|---|---|---|---|
| **1** | `01_study_sunrise.jpg` | **FAIL** | Left plaster measures `sRGB [91.8, 59.1, 24.8]` (`R/B = 3.7×` mud-brown). `Study_Desk` rotated `180°` jams its chair into the windowsill. Promised 1-way cassette & cool-air veil aren't even in frame. All 4 Poly Haven props vanished silently. Vertical fins read like jail bars with horizontal plank butt seams; garden wall cuts off into empty grey void. |
| **2** | `02_dining_night.jpg` | **FAIL** | **Every chair backrest slices straight UP through the solid tabletop** (`STD_dining_set__solid_walnut_live_edge` internal geometry bug) on a flat orange plastic table. Right wall measures `sRGB [110.8, 48.7, 4.8]` (`R/B = 23×` burnt pumpkin). All 4 Poly Haven garden/deck plants vanished; hard triangular `SPOT` cones on bare slab wall. |
| **3** | `03_floor_section.jpg` | **STRONG** | Best frame of the 8. Polish only: replace bare solid brass brick `FS_Manifold` with real manifold ports/gauges; soften PEX wave transitions at clip rings. |
| **4** | `04_roof_court.jpg` | **FIXABLE** | **Eclipse-black sky (`sRGB [15, 24, 37]`, `ceiling=0.066`) over a sunlit building** (`world_strength=0.13` + `exposure=-0.45` = `0.095×` sky while `NM8_Sun=6.5`). **Galvanized MEP hanger rod + plate floating in open sky** above `R_DHW_S` (`mep.SLAB_Z=3.1` in an open-air roof!). All 5 `Roof_Plant`s vanished. Good: crisp 1:1 AVITOR decals & clean `Plaster001` exterior walls. |
| **5** | `05_laundry_morning.jpg` | **FAIL** | **Fake hole-less sink** (`Laun_SinkRim` sits flat on uncut `Laun_Top`) with an **electric clothes iron sitting inside the sink under running hot water** + bottles on the flat sink plate. Top towel floats 3 cm in mid-air. AVITOR hot pipe is 100% hidden behind the washer. Shelf sits directly on top of the washer. Walls measure `sRGB [61, 38, 13]` (mud-brown). |
| **6** | `06_media_night.jpg` | **FAIL** | Procedural `np.sin(yy * 1.7)` movie screen looks like 1994 MS-Paint scanlines. Dirty brown ceiling; `Media_CoolAir` invisible against black walls; smooth untextured plastic recliners; bare box sconces. |
| **7** | `07_foyer_dusk.jpg` | **FAIL** | **Stair stops below & short of the gallery slab** with a vertical gap and **no front railing** on a 3 m drop; giant opaque grey block clips under "floating" treads. Globe pendants are **unlit grey balls** (`emit=0.30`). **Rule 3b violation (`lens = 22 mm`, min `24 mm`).** Mud walls + blank concrete prison wall outside (plants vanished). |
| **8** | `08_roof_plan.jpg` | **GOOD** | Clean architectural plan view. Same **floating sky-hanger plate** sticks straight at camera at top-right; top DHW pipe clips frame edge. |

---

## 2. The 7 Missing Secrets (Why Antigravity's 8 Stills Looked Photographed and `nm8_stills_v1` Didn't)

Even though you called the exact same `std.py` and `lookdev.py`, **7 concrete things differed** between Antigravity's `antigravity_method/scenes/render_*.py` (`docs/films/img/antigravity_renders_720p/`) and `film/keynote_v2/stills_nm8.py`. **Internalize and apply ALL 7:**

### Secret 1 — Your CI Runner Had ZERO 2K Poly Haven Maps and ZERO Poly Haven 3D Models
Antigravity's renders ran **`antigravity_method/lib/fetch_assets.py`** before building scenes, giving `std.pbr_mat()` and `std.load_polyhaven_blend()`:
- **9 real 2K PNG/EXR material families:** `plaster_grey_04`, `beige_wall_001`, `marble_01`, `oak_veneer_01`, `fine_grained_wood`, `wool_boucle`, `rough_linen`, `concrete_pavers_02`, `terrazzo_tiles`.
- **13 real CC0 Poly Haven `.blend` hero models:** `sofa_03`, `sofa_02`, `modern_arm_chair_01`, `side_table_01`, `modern_coffee_table_01`, `tree_small_02`, `shrub_01`, `shrub_02`, `potted_plant_01`, `potted_plant_02`, `potted_plant_04`, `ceramic_vase_02`, `brass_vase_03`.
- **Framed gallery art:** `antigravity_method/art/gallery_art_01.png` & `gallery_art_02.png`.

On GitHub Actions (`set-proof-modal.yml`), `/tmp/avitor_new_method_cache` was **empty**! So:
1. Every material fell back to repo 1K JPEGs (including grimy `white_plaster_02`).
2. **All 13 `ph(...)` plants, ferns, art frames, and books returned `None` and vanished completely** (and `fern_02`, `hanging_picture_frame_02`, `book_encyclopedia_set_01` aren't even in `fetch_assets.py` yet!).

**MANDATORY FIX IN `.github/workflows/set-proof-modal.yml`:**
Add a cached asset-fetch step right before building the `.blend`:
1. Add `antigravity_method` to `sparse-checkout` in `set-proof-modal.yml`.
2. Add `actions/cache@v4` caching `/tmp/avitor_new_method_cache` (keyed on `hashFiles('antigravity_method/lib/fetch_assets.py')`).
3. Run `AVITOR_WORK_DIR=/tmp/avitor_new_method_cache python antigravity_method/lib/fetch_assets.py` before running the scene builder, then `bpy.ops.file.pack_all()` packs all 2K textures + Poly Haven models directly into the `.blend` sent to Modal.
4. Expand `fetch_assets.py` whenever a scene needs a new Poly Haven ID (e.g., `fern_02`, `hanging_picture_frame_02`, `book_encyclopedia_set_01`), and **fail the build if any requested model is missing** (never silently skip!).

---

### Secret 2 — Multi-Bounce Albedo & Chroma Hygiene (Why Interiors Turned Brown)
In Cycles with `diffuse_bounces = 6`, colour casts compound exponentially: a texture with `R/B = 1.50` becomes `1.50³ = 3.38×` after 3 bounces!
- **NEVER use `white_plaster_02` for interiors.** Use `archkit.mats()["plaster_int"]` (now neutral `Plaster001`) or 2K `plaster_grey_04` / `beige_wall_001` with **`sat_mult = 0.25–0.35`**, neutral tint **`(0.98, 0.97, 0.95)`**, and **`target_albedo = 0.70–0.74`**.
- **Never stack heavy warm tints onto warm `2700 K` lights** — keep wall albedo near-neutral white/cream/stone so warm practicals create golden highlights **while cool daylight creates crisp blue-grey shadows** (warm/cool separation, not monochrome orange soup!).

---

### Secret 3 — Real Architectural Photography Lighting Ratios (Exact Numbers That Worked)
Compare why Antigravity's rooms felt alive (`p50 = 81–101`) while `nm8_stills_v1` interiors felt dim & muddy (`p50 = 27–58`):

| Lighting Element | What Antigravity Used (`01_living`, `03_bathroom`, `06_bedroom`, `07_kitchen`) | What Went Wrong in `nm8_stills_v1` |
|---|---|---|
| **Cool Sky HDRI (Interiors)** | `strength = 0.82–0.95`, `tint = (0.72, 0.86, 1.15)` through full-height `arch_glass` + **Cycles Light Portal** | Over-warmed or blocked by tight fins; `p50` dropped to `27–58` |
| **IES Downlights (`add_recessed_downlight`)** | **`72–135 W`** for room pools (`downlight_36deg` / `55deg` @ `2850 K`) | Underpowered (`12–35 W` in Study, Media, Laundry) — barely visible! |
| **Water & Steam Backlight (CRITICAL!)** | Dedicated **`280–340 W` `downlight_36deg.ies` placed 15–25 cm BEHIND the water/steam**, grazing through the stream toward the camera | Zero backlight behind `Laun_HotTap` → `0.0075 m` stream + steam invisible! |
| **Emissive Practicals (Globes / Pendants)** | Opal glass emission **`3.5–4.5`** (warm `2700 K`) + soft `AREA`/`POINT` lamp | `Foyer_Globe` emission **`0.30`** → unlit flat grey ping-pong balls! |
| **Interior Exposure** | **`+0.52 to +0.85`** (airy architectural midtones `p50 ≈ 75–95`, shadows anchored `p2 < 8`) | Too dark / muddy, or wrong sun-to-sky ratio |
| **Daytime / Sunrise Exterior Sky** | Keep HDRI **`strength >= 0.65`** coupled to exposure (`ceiling >= 0.25`) — NEVER drop sky below `0.15` while adding a `6.5` artificial sun | `world_strength = 0.13` + `exposure = -0.45` = midnight-black sky on sunlit walls! |

**Golden rule for water & steam:** Refractive `IOR 1.333` water and low-density steam (`density = 0.8–1.2`, `Anisotropy = 0.52–0.62`) are **transparent** — they ONLY pop when **backlit or side-grazed against a darker background** (travertine, dark marble, shaded wall) by a tight `250–340 W` `downlight_36deg.ies`!

---

### Secret 4 — Stop Using Broken Legacy `assets/standard/` Furniture Packs
Remember Flaw #4 from `2026-11-26_method_review.md`: **98.8% of `assets/standard/` has zero image textures**, and several furniture packs have broken internal geometry.
- **USE `assets/standard/` STRICTLY FOR:** `avitor` v4 (`STD_avitor__5tr_closed` / `open` 1:1, real decals from `assets/standard/avitor/tex/`), `hw_tank`, `cassette_4way`, `cassette_1way`, `cassette_compact`, `split_outdoor`, `vrf_outdoor`, `geyser`, `arch_kit`, `pipe_kit`.
- **DO NOT USE** these broken packs until repaired:
  - `STD_dining_set__solid_walnut_live_edge` (chairs slice straight through the tabletop; plastic orange shader)
  - `STD_floating_staircase_warm_indian_lived_in` (giant grey clipping block under treads)
  - `STD_study_desk__premium_busy` (chair geometry collides when placed against walls)
  - `STD_pack_utility_laundry__warm_indian_lived_in` (floating towel + unseparated prop cluster)
  - `STD_home_cinema_premium_busy` (untextured smooth plastic recliners)
- **USE INSTEAD for interiors & hero furniture:**
  1. **Poly Haven CC0 `.blend` models** via `std.load_polyhaven_blend()` (real sculpted meshes + 2K PBR!), **AND**
  2. **Clean bespoke architectural millwork** built with `std.rbox()` / `archkit.box()` + 2K PBR (`oak_veneer_01`, `fine_grained_wood`, `marble_01`, `wool_boucle`, `rough_linen`) — e.g., fluted vertical timber feature walls, mitered marble waterfall counters with **real boolean sink cutouts**, upholstered linen cushions with sheen, real recessed shelving niches, brushed-brass hardware.

---

### Secret 5 — Architectural Micro-Craft & "Never a Blank Wall in a Void"
Compare `render_living.py` (784 lines for **1 room**) vs. `stills_nm8.py` (~55 lines per room). Photorealism lives in the **secondary architectural edges and depth layers**:
1. **Recessed ceiling shadow gap:** leave a `25 mm` perimeter gap between ceiling plane and walls with a dark matte plenum backing above — kills the "shoebox room" look instantly.
2. **Real cutouts, never stickers:** sinks, recessed niches, floor drains, and windows MUST cut real openings (`BOOLEAN DIFFERENCE`) into counters/walls so cavities have real depth and shadow.
3. **Outside EVERY window — 3 depth layers:** never put a bare floating concrete rectangle outside a window (`01_study`, `05_laundry`, `07_foyer`). Place: (a) foreground terrace/balcony deck + coping, (b) midground tropical foliage (`potted_plant_02/04`, `shrub_01`, `tree_small_02` framing the edges), (c) textured compound wall with warm grazing light + real sky/trees behind.
4. **Never draw fake TV/artwork pixels with `np.sin()`:** use real committed images (`antigravity_method/art/gallery_art_01.png`, `gallery_art_02.png`, or an already-rendered architectural still / clean dark Apple-style UI frame).
5. **Architectural timber grain orientation:** on vertical fins/flutes, rotate UVs 90° (or use `fine_grained_wood` / `oak_veneer_01` without horizontal plank butt seams) so wood grain runs vertically along the fin, never sideways in brick-like slices!

---

### Secret 6 — One Unmistakable Story Idea Per Shot (Visible at a Glance)
Before locking ANY camera, ask: **"If a viewer glances at this still for 2 seconds with zero text, do they immediately see the AVITOR story?"**
- If a shot is about **1-way cassette cool air** (`01_study`), the cassette AND its backlit Coandă cool-air veil MUST sit cleanly inside the top third of the frame (never cropped above the lens!).
- If a shot is about **AVITOR hot water feeding a laundry room** (`05_laundry`), frame a 3/4 view showing the **insulated hot/cold `mep.py` wall valves & braided feed lines entering the washer**, AND a real cut-in sink with a **backlit `IOR 1.333` hot stream + rising steam**!
- If a shot is about **rooftop AVITOR court** (`04_roof_court`), NEVER set `mep.SLAB_Z` (use floor pipe stands / wall brackets only — zero sky-hanging rods!) and keep sunrise sky physically luminous (`world_strength >= 0.70`).
- **One golden room before 8 rooms:** build and polish **ONE** shot until its 1:1 crops match `docs/films/img/antigravity_renders_720p/01_living.png` & `07_kitchen.png` BEFORE cloning the lighting/material template to the next shots!

---

### Secret 7 — Mandatory 1:1 Crop Visual Gate BEFORE Modal (`8/8 PASS` ≠ Good Image!)
Automated checks (`preflight.py` + `light_check.py`) are only the **floor**. They cannot catch chairs slicing a table, an iron inside a sink, MS-Paint TV art, unlit grey globes, or a stair stopping short of a gallery.

**Mandatory pre-Modal protocol for EVERY shot:**
1. Render a local `960×540 @ 24 spp` lookdev preview (or `1280×720`) after `preflight` + `light_check` pass.
2. Run a 10-line Python script that saves **two 1:1 crops per shot**: (a) hero subject / AVITOR / flow effect, (b) furniture / floor / wall / window junctions.
3. **Open and visually inspect EVERY 1:1 crop** against this 8-point checklist before committing a single Modal job JSON:
   - [ ] Any geometry clipping, floating prop, or uncut fake cavity?
   - [ ] Any muddy brown cast on white plaster (`R/B > 1.8` on neutral walls in daylight)?
   - [ ] Did ALL requested Poly Haven models & 2K maps actually load (`0` `MISSING POLYHAVEN` entries in `HOME_V2.ISSUES`)?
   - [ ] Does the sky match the sun direction and brightness physically?
   - [ ] Are all emissive globes/lamps actually glowing (`emission 3.5–5.0`) without clipping (`< 1%`)?
   - [ ] Is the promised AVITOR story (cassette, Coandă air, backlit water/steam, or `mep.py` pipes) unmistakably visible in frame?
   - [ ] Is outside-the-window framed by real foliage/architecture (never a bare grey slab in a void)?
   - [ ] Does the frame sit comfortably beside `docs/films/img/antigravity_renders_720p/01_living.png` and `07_kitchen.png` in material richness, contrast, and polish?

---

## 3. Exact Execution Plan for Your Next Pass

1. **Merge `antigravity/nm8-review-2026-11-27`** into `claude/gallant-mccarthy-u715j8`.
2. **Upgrade `.github/workflows/set-proof-modal.yml`** to cache and run `antigravity_method/lib/fetch_assets.py` (with `AVITOR_WORK_DIR=/tmp/avitor_new_method_cache`) before building `.blend` files so Modal gets all 2K textures + CC0 Poly Haven `.blend` models automatically.
3. **Do NOT commit duplicate `library_used_readonly/` folders or duplicate JPEGs inside `deliver/`** — link to the git commit hash and `render/results/sets/...`.
4. **Prove the fix on 3 high-impact shots first (not 8 rushed rooms at once):**
   - **Shot A (`01_study_sunrise` rebuilt):** neutral `Plaster001` / 2K `plaster_grey_04` walls, 25 mm recessed ceiling shadow gap, real Poly Haven `modern_arm_chair_01` + clean custom walnut desk facing the room (no crushed chair!), framed `gallery_art_01.png`, **1-way cassette + luminous Coandă cool-air veil clearly inside the upper frame**, lush `tree_small_02` + `potted_plant_04` outside sunlit terrace (no jail-bar fins, no blank void!).
   - **Shot B (`04_roof_court` fixed):** `mep.SLAB_Z = None` + floor pipe stands only (0 sky hangers!), physically bright golden sunrise HDRI (`world_strength = 0.75`, coupled exposure `0.0–+0.15`, `ceiling >= 0.30`), real `potted_plant_02/04` + `shrub_01` in roof planters, crisp 1:1 AVITOR + glowing insulated `mep.py` pipe bundle.
   - **Shot C (`05_laundry_morning` rebuilt):** neutral bright plaster, **real boolean sink cutout** in marble counter (NO iron in the sink!), brushed-brass gooseneck tap pouring **backlit `IOR 1.333` hot water + rising steam** lit by a dedicated `300 W downlight_36deg.ies` backlight 20 cm behind the stream, AND visible `mep.py` hot/cold wall valves feeding the washer cleanly on the left!
5. **Run `preflight` + `light_check` + 1:1 crop inspection locally, then render on Modal (~US\$0.05 for 3 shots) and compare directly side-by-side against `docs/films/img/antigravity_renders_720p/01_living.png`, `02_court.png`, and `07_kitchen.png`.**
6. Only once those 3 genuinely match Antigravity's visual bar, roll the exact same craft standard across the remaining Keynote v2 scenes.
