# 2026-11-27 · Independent Review of Claude's 8 New-Method Stills (`nm8_stills_v1`)

**Scope reviewed:** `deliver/2026-11-27_AVITOR_8_new_stills/` (all 8 full-res `1920×1080` finals + 1:1 zoomed inspection crops + 5 lookdev rounds + `04_checks/`), [`film/keynote_v2/stills_nm8.py`](../../film/keynote_v2/stills_nm8.py), [`.github/workflows/set-proof-modal.yml`](../../.github/workflows/set-proof-modal.yml), and the underlying shared library (`archkit.py`, `lookdev.py`, `preflight.py`, `light_check.py`).

**Honest overall verdict:** **Solid pipeline proof, NOT shippable hero stills yet (2 strong, 2 decent-with-fixes, 4 broken).**
Claude genuinely adopted the unified library, rendered all 8 frames at `1920×1080 @ 64 spp` on Modal in 161 s for ~\$0.10, and got `0` MEP errors — **a real operational win**. Visually, however, the set slipped back toward the old "brown bunker + colliding props" look because of **two real bugs in our own shared library** (`kit_plaster_int` still using grimy `white_plaster_02`, and `archkit.wall()` looping infinitely on empty openings), **one silent CI failure** (all 13 Poly Haven plants/art/books vanished on GitHub Actions because `$AVITOR_WORK_DIR` wasn't present), **broken legacy standard assets** (`dining_set`, `floating_staircase`, `study_desk`, `pack_utility_laundry`), and **skipping the 1:1 crop Builder ≠ Reviewer pass** before Modal spend.

---

## 1. What Claude Did Right (Keep Doing This)

1. **Followed the ONE canonical stack cleanly:** imported only `std`, `archkit`, `lookdev`, `mep`, `preflight`, `light_check`, `home_v2` — zero parallel material helpers, zero retired 2D FX (`heat_haze`, `flow`, `cool_air`), zero retired neon ribbon assets, zero Blender 4.2 patches.
2. **Smart single-`.blend` multi-camera Modal batching:** 8 scenes packed into one `.blend` with marker-bound cameras, keyed world/sun/exposure per frame, rendered at `1920×1080 @ 64 spp` across 2× L40S in **161 s for ~\$0.10** — huge iteration-speed breakthrough for lookdev proofs.
3. **5 free local CPU lookdev rounds (`02_process/`) before Modal:** real discipline on cost (`$0` previews first, `$0.10` final).
4. **Honest `README.md` reviewer notes & clean MEP:** flagged the brown plaster, dark roof sky, weak steam, and the `archkit.wall()` bug openly; `mep.check()` passed cleanly across 9 runs / 18 ports / 7 supports (`0 problems`).
5. **Two genuinely strong compositions (`03_floor_section.jpg` and `08_roof_plan.jpg`):**
   - `03_floor_section.jpg` clearly communicates slab → studded insulation → `mep.py` PEX loop with directional hot-flow pulse + clips + brass ball valve → screed → marble on a crisp dark stage.
   - `08_roof_plan.jpg` is a clear, readable top-down mechanical plan of the AVITOR court (clean pipe geometry, sharp morning shadows, strong colour contrast).

---

## 2. Shot-by-Shot 1:1 Audit (Exact Code & Pixel Findings)

| # | Shot | Verdict | Exact Defects Found at 1:1 (Invisible in Thumbnails) |
|---|---|---|---|
| **1** | [`01_study_sunrise.jpg`](../../deliver/2026-11-27_AVITOR_8_new_stills/01_stills_1080p/01_study_sunrise.jpg) | **FAIL** | **Mud-brown walls:** left plaster measures `sRGB [91.8, 59.1, 24.8]` (`R/B = 3.70`) from `white_plaster_02` multi-bounce chroma amplification. **Desk rotated 180° into wall:** chair backrest is jammed/clipped between desk and windowsill (`D - 0.45`, `rot=180°`). **Promised cassette + cool-air veil aren't even in frame.** **All 4 Poly Haven props vanished silently** (`Study_OutPlant`, `Study_Plant`, `Study_Art`, `Study_Books`). Timber fins read like jail bars with sideways horizontal plank joints; garden wall terminates in an empty grey void. |
| **2** | [`02_dining_night.jpg`](../../deliver/2026-11-27_AVITOR_8_new_stills/01_stills_1080p/02_dining_night.jpg) | **FAIL** | **Severe geometry collision (`STD_dining_set__solid_walnut_live_edge`):** every chair backrest spindle slices straight UP through the solid tabletop; two flat white squares sit inside a smooth untextured plastic-orange table. **Burnt pumpkin walls:** right plaster measures `sRGB [110.8, 48.7, 4.8]` (`R/B = 23.1`) from `white_plaster_02` + `2700 K` lights. **All 4 Poly Haven garden/deck plants vanished silently.** Outside uplights (`SPOT`) cast hard artificial triangular cones on a bare slab wall. |
| **3** | [`03_floor_section.jpg`](../../deliver/2026-11-27_AVITOR_8_new_stills/01_stills_1080p/03_floor_section.jpg) | **STRONG (minor polish)** | Best shot of the 8. Clean material hierarchy, sharp stage lighting, zero collisions. Polish needed: `FS_Manifold` is a bare solid brass brick (needs real manifold ports/flowmeters/gauges); PEX wave bands read slightly abrupt at clip rings. |
| **4** | [`04_roof_court.jpg`](../../deliver/2026-11-27_AVITOR_8_new_stills/01_stills_1080p/04_roof_court.jpg) | **FIXABLE (2 glaring bugs)** | **Midnight-black sky on a sunlit building:** `world_strength=0.13` + `exposure=-0.45` (`0.095×` sky) collapsed upper-right sky to `sRGB [15.4, 24.1, 37.3]` (`ceiling=0.066`) while `NM8_Sun` blasted walls at `6.5` — physically impossible eclipse look. **Floating sky-hanger rod:** copying `mep.SLAB_Z = 3.1` into an open-air roof court caused `mep.py` to hang a galvanized rod + mounting plate into **empty sky** above `R_DHW_S` (casting a floating rod shadow onto the wall!). All 5 `Roof_Plant0..4` vanished silently. Good: clean 1:1 AVITOR decals, crisp `Plaster001` exterior plaster, clear court gate. |
| **5** | [`05_laundry_morning.jpg`](../../deliver/2026-11-27_AVITOR_8_new_stills/01_stills_1080p/05_laundry_morning.jpg) | **FAIL** | **Fake hole-less sink:** `Laun_SinkRim` (`z=0.90..0.905`) sits flat on top of solid `Laun_Top` (`z=0.86..0.90`), so there is no basin opening at all. **Clothes iron inside the sink under running hot water** + bottles standing on the flat sink plate (`Laun_Pack`). **Top towel floats ~3 cm in mid-air.** **Washer AVITOR hot line is 100% hidden behind the machine** (story completely invisible). `Laun_Shelf0` sits directly on top of the washer bezel. Walls measure `sRGB [61.3, 38.0, 13.2]` (`R/B = 4.6`, mud-bunker brown). |
| **6** | [`06_media_night.jpg`](../../deliver/2026-11-27_AVITOR_8_new_stills/01_stills_1080p/06_media_night.jpg) | **FAIL** | **1994 MS-Paint movie screen:** procedural `np.sin(yy * 1.7)` sunset looks like a white scanline staircase on flat grey — instant amateur tell. Dirty brown `white_plaster_02` ceiling; `Media_CoolAir` invisible against black walls; smooth untextured plastic recliner backs; bare brass-box sconces with glowing bulbs clipping wall edges. |
| **7** | [`07_foyer_dusk.jpg`](../../deliver/2026-11-27_AVITOR_8_new_stills/01_stills_1080p/07_foyer_dusk.jpg) | **FAIL** | **Staircase does not reach the gallery:** top tread terminates below & short of `Foyer_Gallery` with a vertical gap and **no front safety railing** on the 3 m mezzanine drop; giant opaque grey triangle/box sits under the "floating" stair treads. **Globe pendants are unlit grey balls** (`emit_mat(..., 0.30)`). **Rule 3b camera violation:** `lens = 22.0 mm` (minimum is `24 mm`). Mud-brown plaster walls (`sRGB [76.9, 43.3, 18.2]`); blank concrete prison wall outside (`Foyer_OutPlant` & `Foyer_Plant` vanished). |
| **8** | [`08_roof_plan.jpg`](../../deliver/2026-11-27_AVITOR_8_new_stills/01_stills_1080p/08_roof_plan.jpg) | **GOOD (1 bug)** | Strong architectural plan view & pipe readability. Same single **floating sky-hanger plate** sticks straight toward the camera at top-right (`x=X1, y=3.1..3.25`), and top DHW pipe clips over top of frame. |

---

## 3. Root Causes — Separating Library Bugs vs. Scene/Asset Mistakes

### A. Bugs in OUR Shared Library (Fixed Right Now in This Pass)
1. **`archkit.mats()["plaster_int"]` caused the brown-bunker interiors:** `white_plaster_02_diff_1k.jpg` has linear RGB `[0.268, 0.242, 0.194]` (`R/B = 1.38`, `std = 12.2` grimy stucco). Multiplied by warm tint `(0.98, 0.95, 0.90)` (`R/B = 1.50`), 3 diffuse bounces inside a 4-wall room cube the cast to **`1.50³ = 3.38×`** — literally matching our measured `3.70×` brown wall cast in Shot 1! **Fixed:** switched `kit_plaster_int` to clean neutral `Plaster001` (`ACG`, `mean [215, 211, 208]`, `sat_mult=0.35`, neutral tint `(0.99, 0.98, 0.96)`, `target_albedo=0.72`, `normal_strength=0.16`).
2. **`archkit.wall()` hung forever when `openings == ()`:** `while o.modifiers[0].type in ("BEVEL", "WEIGHTED_NORMAL")` rotated the two modifiers endlessly when zero `BOOLEAN` modifiers existed. **Fixed:** guarded with `if openings:`.
3. **IES profiles weren't auto-embedded for Modal:** `lookdev.add_recessed_downlight()` used `EXTERNAL` file paths, forcing every script to manually convert them to `INTERNAL` text datablocks before `pack_all()`. **Fixed:** `lookdev.embed_ies_profile()` now embeds IES profiles as `INTERNAL` text datablocks automatically (including `home_v2.py` sconces).
4. **Silent Poly Haven disappearance on CI:** `home_v2._try_place_polyhaven()` silently returned `None` when models weren't cached — causing **all 13 plants/art/books across Shots 1, 2, 4, 5, 7 to vanish with zero log warning**. **Fixed:** now checks repo `assets/library/polyhaven/models/` first, then cache, and logs a loud `MISSING POLYHAVEN MODEL` entry to `ISSUES`.
5. **Enforced gate gaps that let 3 clear bugs pass:**
   - Added `preflight.check_camera_rule3b()` (catches `lens < 24 mm` like Shot 7's `22 mm`).
   - Added `preflight.check_mep_sky_hangers()` (raycasts up from every upward MEP hanger rod; catches Shot 4 & Shot 8's floating open-sky hanger rod!).
   - Upgraded `light_check.py` (`--mode exterior` now enforces `ceiling >= 0.08` so sunlit-building/black-sky shots like Shot 4 `04_roof_court.jpg` (`ceiling=0.066`) **FAIL**; added `--mode exterior_night` for true night exteriors, and added `rb` cast readout).
   - Added `continue-on-error: true` to `actions/upload-artifact@v4` in `.github/workflows/set-proof-modal.yml` so full GitHub artifact quota stops marking successful Modal renders as failed runs.

### B. Mistakes Made in Scene Building & Process (What NOT to Do Next Time)
1. **Never place a sink rim on top of an uncut counter slab** — cut a real boolean opening in `Laun_Top` + real recessed basin walls so water actually falls into a sink, and never drop `pack_utility_laundry` blindly on top of the sink coordinates.
2. **Never set `mep.SLAB_Z` inside an open-air roof/yard court** — use floor pipe stands (`supports="floor"` / `SLAB_Z = None`) so `mep.py` never hangs rods from empty sky.
3. **Never crush HDRI `world_strength` (`0.13`) + negative exposure (`-0.45`) while adding a bright `6.5` artificial sun** — use the HDRI's own physical sky/sun ratio (or keep sky brightness `>= 0.55` at sunrise/daytime so sky and sunlit walls stay physically coupled).
4. **Never draw fake "movie frames" with `np.sin()` scanlines** — use a real CC0 photograph / rendered architectural still / clean abstract dark UI on screens.
5. **Never rely on uncached local Poly Haven paths in CI builders** — commit small CC0 hero props to `assets/library/polyhaven/models/` (or download inside the workflow build step) and treat missing props as a build failure, never a silent no-op.
6. **Quarantine/fix broken standard assets before reusing them:**
   - `STD_dining_set__solid_walnut_live_edge` (chairs intersect tabletop; flat plastic orange material),
   - `STD_floating_staircase_warm_indian_lived_in` (opaque grey box clipping under floating treads; mismatched gallery height),
   - `STD_study_desk__premium_busy` (chair clipped when rotated against wall),
   - `STD_pack_utility_laundry__warm_indian_lived_in` (floating towel + unseparated cluster collides with sink).
7. **Never skip 1:1 zoomed crop review before Modal:** every single collision above (chairs through table, iron in sink, floating sky rod, unlit grey globes, stair gap) was immediately obvious in a 1-second 1:1 crop — thumbnails hide geometry bugs.
8. **Never commit `library_used_readonly/` copies or duplicate JPEGs inside `deliver/`** — link to the exact git commit hash and canonical repo paths (`render/results/sets/...`) to avoid repo bloat and stale code copies.
