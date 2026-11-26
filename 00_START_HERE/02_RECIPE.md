# The recipe, top to bottom (raw)

Everything below is reproducible from the repo. Paths are repo-relative. Code copies are in `recipe_code/`.

## 0. Machine setup (a cloud container loses these on restart)
```
cd /home/user && python3.13 -m venv bpyenv && bpyenv/bin/pip install bpy==5.2.2 numpy
pip install potracer opencv-python-headless skia-pathops cairosvg      # logo tracing / checks / boards
fonts (run time only, not committed): Fontshare clash-grotesk + general-sans → a flat folder of .otf
```
On Dev's Mac the same scripts run with `/Users/devwaghela/bpyenv/bin/python` from `/Users/devwaghela/JIVO DESK/Claude-code-Cloud`.
Run Blender scripts from `/tmp` (a script named after a Python module crashes bpy).

## 1. Read the rules
`regulations/CLAUDE.md` (hard rules + product facts) → `QUALITY_STANDARD.md` (the bar: 1–8, 3b, 4b, 5b, 5c, 5d, 7b,
the measured don'ts) → `TECHNICALS.md` (build/check/render, preflight) → `INSPECTION.md` (facts register, inspection)
→ `CALCULATIONS.md` (sizing) → `TASTE.md` → `DECISIONS.md` (dated log). Latest review of the rules:
`2026-11-25_regulations_vs_enrich_v4.md`.

## 2. Analyse what exists, frame by frame
- Every frame measured (`recipe_code/frame_metrics.py`): median luma, 2nd-percentile black, clipped %, Hasler–Süsstrunk
  colourfulness, flat-area %, frame-to-frame motion; hard cuts = mean change > 18 grey levels.
- 1 fps contact sheets (`screenshots/keynote_old/`), the timed script from `film/mg/src/timeline.json`.
- Old keynote result: 1 hard cut in 3:11, ~60% void, old AVITOR, scaled line-up, pipes as dots
  (`screenshots/keynote_old/old_metrics_per_scene.txt`).

## 3. Check the asset library before building (244 assets, `assets/standard`)
- Read each candidate's `proof.jpg` and `SPEC.md`; render the ready sets with their own cameras.
- Found: product kit is good (v4 AVITOR, tank, split unit, geyser, VRF, cassettes, furniture, bath); `villa` and the
  sets are box massing; `villa`, `set_villa`, `set_studio` carry an old AVITOR (rule 7b) → not used as they are.
- External: Poly Haven models API (CC0) has no fitting buildings; no BlenderKit / Sketchfab keys here. CC0 surface maps:
  Poly Haven + ambientCG (`assets/library/`).

## 4. Build the building from parts (Dev, 25 Nov), never boxes
`assets/standard/arch_kit/archkit.py` (+ `build.py`, `SPEC.md`, `proof.jpg`):
- a real brick module: 3 bricks × 4 courses (230 × 110 × 75 mm, 10 mm joints; 4 courses so the half bond repeats),
  per-brick tone, bevelled; walls = the module arrayed + a mortar bed;
- walls with real openings (boolean; the sides are the reveals); aluminium windows (60 mm frame, mullions, glass,
  travertine sill with drip); sliding doors; timber pivot door; travertine coping and plinth; glass balustrade;
  timber fins; downpipe with brackets; slab canopy with recessed downlights.
`film/keynote_v2/home_v2.py` assembles the hero home only from the kit + library furniture.

## 5. The machine and its pipes
- AVITOR: `assets/standard/avitor` v4 only, `STD_avitor__5tr_closed` (or `open` for cutaways), 1:1 scale, real decals from `assets/standard/avitor/tex/`. Tank: `hw_tank` L500_PLANT.
- Its own dedicated court (`home_v2.court`): 3.4 × 4.2 m, 2.4 m walls + coping, timber louvre screen and wide-open gate (100% clear sightline to AVITOR, verified by `preflight.check_subject_unblocked()`), paving, drain channel, calibrated IES wall sconce.
- Pipes only through `film/lib/mep.py` + `film/lib/lookdev.py:pipe_flow_material()` (satin blue CHW / red HW jackets with sub-pixel directional flow waves + `pu/pk/pd` AOVs): every run port to port, orthogonal, long-radius bends, supports ≤ 1.5 m, one wall entry frame; `mep.check()` must return `0 problems`.

## 6. Light, camera, materials & physical flow (the ONE canonical stack — `docs/method/NEW_WAYS.md`)
- **Materials & glass (`assets/standard/_lib/std.py`, `assets/standard/arch_kit/archkit.py`):** 2K-first CC0 PBR via `std.pbr_mat(..., target_albedo=...)` (auto-calibrated linear albedo `0.03–0.80`), real metric UVs on every box, daylight-passing `std.arch_glass()` + Cycles Light Portals (`lookdev.add_window_portal()`).
- **Lighting & Cycles (`film/lib/lookdev.py`):** auto METAL / OptiX / CPU, AgX Medium High Contrast, Light Tree, `diffuse >= 6`, OIDN `RGB_ALBEDO_NORMAL` Accurate; physical recessed IES downlights (`assets/standard/_lib/ies/`, calibrated `0.0025`) — never giant invisible ceiling area slabs; Linear HDR compositor (`FOG_GLOW` `mix=-0.88` + lens distortion + dispersion + vignette) before AgX.
- **Physical air & water (`film/lib/lookdev.py`):** Coandă cool-air veil (`add_coanda_airflow()`), directional `mep.py` pipe shader (`pipe_flow_material()`), refractive `IOR 1.333` tap/shower/pool water + backlit steam (`add_water_stream_and_steam()`). Retired 2D hacks (`heat_haze`, `flow`, `cool_air`) and neon FX assets (`fx_airflow`, `fx_waterflow`, `flow_ribbons`) are moved out and blocked in code.
- **Camera (`lookdev.aim_camera`):** level verticals (`level=True`, frame via `shift_y`), `24–50 mm`, physical DoF `f/4–5.6`.

## 7. Lookdev loop, enforced gates & Builder ≠ Reviewer
1. **Reference photo + golden lookdev room** first (lock plaster/stone/wood shaders, HDRI, IES, AgX exposure in one room).
2. **Cheap check stills (`480×270 @ 10 spp`, local CPU, \$0):** `film/keynote_v2/concepts.py <frame> <out.png> [spp] [width]` runs **`film/lib/preflight.py`** (blocks on coplanar Z-fighting, unclosed interiors, blocked subjects, Rule 7b, `mep.check()`) and **`film/tools/light_check.py`** (blocks on clipping ≥ 1%, lifted blacks, flat colourfulness, crushed ceilings, with `--mode stage` for dark cycloramas).
3. **Independent review (Builder ≠ Reviewer):** a separate reviewer checks `1920×1080` lookdev stills + 1:1 crops against references and `docs/method/DONT.md` before GPU spend.
4. **Proofs & method record:** `docs/method/` (`README.md`, `NEW_WAYS.md`, `RETIRED_PATTERNS.md`, `DONT.md`, `proofs/INDEX.md`).

## 8. From lookdev to film (next)
Shot script per `docs/films/06_keynote_v2_REDESIGN.md` (same words verbatim; Dev to decide the 2 flagged conflict lines & final frame rate in `docs/method/README.md`) → inspection (`docs/INSPECTION.md`) → 1080p independent review → Dev's greenlight → calibration render (~US\$1) → 30 s blocks on Modal via GitHub Actions (ask Dev above US\$2.50) → edit (type without boxes, rule 4b; sound −16 LUFS; light film grain) → watch on phone → fix → deliver.

## How Enrich v4 was made (historical baseline; retired FX no longer used)
`film/f05v4/salon_build.py`, `film_build.py`, `edit_film.py` (4,763 frames 1080p 32 spp on Modal L40S for \$4.83). Its 2D post flow hacks (`heat_haze`, `flow`, `cool_air`) are now retired in `film/retired/legacy_2d_fx.py`.
