# TECHNICALS: how we build, check and render (the engineering bar)

Mandatory for every set, shot and film. Read with `docs/QUALITY_STANDARD.md` (what good looks like) and
`docs/CALCULATIONS.md` (sizing). This file is how we get there without repeating mistakes. Written 13 Nov 2026
after the Enrich v3 concept D proof (chairs and stations wrong, neon "air", sunk AC units, missing file on the runner).

## 0. The rule above all rules
**Nothing goes to Modal that hasn't passed preflight on this machine.** Preflight is code, not eyeballing:
`layout_check` + `semantic_check` + `shot_check` + dependency check + a previs contact sheet looked at shot by shot
against the shot spec. A failed check is fixed, never waived "for a proof".

## 1. Pipeline and gates
| Stage | Output | Gate (must pass to move on) |
|---|---|---|
| 1 Brief and script | `docs/films/<film>_*.md`: one row per shot (subject · what the viewer must understand · lens · height · move · dimmed) | Inspection (`docs/INSPECTION.md`) |
| 2 Set build | the set builder, deterministic | `layout_check` + `semantic_check`: 0 issues |
| 3 Shot build | shot table in the film builder (data, not code) | `shot_check`: subject visible, unobstructed, framed per spec |
| 4 Previs | contact sheet, every shot at start / mid / end, 384 px, 8 spp, local CPU, $0 | Looked at against the spec; every defect fixed |
| 5 Lookdev | 1 still per shot, 1280 px, final samples | `film/tools/light_check.py` (rule 5b) |
| 6 Proof block | the first 30 s block on Modal | Dev's go |
| 7 Blocks | 30 s blocks, one at a time | frame count + light check + a look at every shot |
| 8 Edit and mix | the cut | LUFS −14/−16, type ≥ 16 px, phone-size watch |

## 2. Scene assembly (code)
- **One loader:** `std.load_variant()` / `std.place()` / `std.world_of()` (or the set's `load_component_collection`,
  which follows the same rules). Never `matrix_world` on library objects. Pivot = the root's `matrix_basis`.
- **Know the origin before placing.** Read SPEC.md: floor centre, wall plane (stations, splits, geysers: origin at the
  bracket/back plane) or ceiling plane (cassettes). A wall-mounted asset placed "on the floor" sinks or floats.
- **Data, not code:** positions, cameras, exposures and visibility live in tables at the top of the builder. Logic
  below them never hard-codes a coordinate.
- **Per-shot state is keyed, never patched globally:** visibility, light energy and exposure are keyframed at both ends
  of every shot (so they are constant inside it). No "hide this object for the whole film" to fix one shot.
- **Material overrides only by asset and slot** (`asset_id/material_name`), logged in the builder header. Never a
  global loop over every material by a name fragment.
- **Dependencies:** every builder declares `REQUIRES = [...]` (all repo paths it reads). It checks them at start and
  fails with the list; the Modal workflow adds them to its sparse checkout. A missing file is a local failure, never a
  runner failure.
- **Determinism:** same inputs, same scene. No random without a fixed seed. Builders print one summary line and exit
  non-zero on any failed check.

## 3. Semantic layout rules (`semantic_check`, enforced)
- **Pairs:** every styling chair has a station within 1.4 m in front of it; every station has a chair in front.
  Backwash: basin side towards its wall, ≥ 0.10 m clearance. Pedicure: basin in front.
- **Finished backs:** an asset whose back is not finished (wall-mounted stations, splits, geysers, shelves) must have a
  wall within 0.15 m behind it. Freestanding islands use double-sided variants only.
- **Mounting:** no asset below the floor (z_min ≥ −0.02 m) unless it is a ceiling unit in its void. Wall-mounted
  equipment hangs on its own bracket against a wall; never on a table or a guessed height.
- **Clearances (real salon practice):** 0.9–1.2 m between a chair and the next row; ≥ 0.9 m walkways; cassettes
  ≥ 0.5 m from walls, flush, louvres to the room.
- **Density:** stations per sq ft from the floor plan (Enrich v2 research: ~8–9 stations, 3 basins, 2 pedicure,
  1 manicure for ~1,650 sq ft).

## 4. Camera (`shot_check`, enforced)
- Lens 35–85 mm; eye level 1.2–1.7 m indoors; moves eased, ≤ 0.6 m/s indoors; no camera inside geometry
  (≥ 0.3 m clearance).
- **Subject:** each shot names its subject objects. At start, mid and end: the subject is unobstructed (ray from the
  lens hits the subject first) and its height in frame sits in the spec range (hero 0.35–0.60, establishing
  0.15–0.35; a push may run from establishing to hero, 0.25–0.60). Foreground parallax objects ≤ 25% of the frame.
- **Depth of field:** f/2–2.8 only with a named focus target; never more than 1.0 s with nothing sharp; rack focus
  ≤ 1.0 s.
- **Backs and sides:** never frame the unfinished back of anything.

## 5. Light and colour
- Rig presets from Tier 5 (`rig_light_interior_day/evening`, `rig_light_studio`) or the set rig, motivated sources +
  named film lights (fill, rim, kicker) with light linking.
- Exposure per shot, keyed; checks per rule 5b on a lookdev still of every shot before Modal.
- **Emissive surfaces are practicals at their real size** (LED halos, downlight lenses, signage). A large panel that
  reads as a white slab is a bug: give it a dark face + a small emissive edge.
- Mirrors metallic 1, roughness ≤ 0.03; glass with IOR 1.45–1.52; water IOR 1.33.

## 6. Effects: show the physics, never decorate
- **Air:** not drawn at proof quality. Two volumetric attempts at 16 spp failed (invisible, then dark blotches), so air
  is shown by what it does (louvres open, the room's calm) and by the voice. A volumetric curtain may come back only
  at final samples, approved on a lookdev still first. **Never line, tube or streamline geometry** (`fx_airflow` v1
  is banned in films until its v2 is approved).
- **Water:** real geometry, IOR 1.33, from the real tap position (`world_of` the spout), landing in the real bowl.
- **Steam:** low-density volume, ≤ 0.3 m tall, only over hot water.
- **Heat haze:** post-only refraction ≤ 3 px, and only where a machine really throws heat.
- FX appear only when the voice or type refers to them (motion is a claim, `docs/TASTE.md`).

## 7. Pipes
`docs/QUALITY_STANDARD.md` rule 8 plus: routes in parallel pairs, real bend radii, no crossings in plan; supports every
≤ 1.4 m as a hanger rod + clamp ring (plenum), wall bracket (along a wall) or post + clamp ring (ground). Yard pipes
enter the building low through sleeves, not across the air. **Open piping** (ceiling cut away, pipes lit by a
light-linked kicker, room at 50%) is the standard way to show where water goes indoors.

## 8. Render settings
| Tier | Resolution | Samples | Use |
|---|---|---|---|
| Previs | 384 × 216 | 8, no motion blur | local, every shot |
| Lookdev | 1280 × 720 | 32 | local or Modal, 1 still per shot |
| Proof | 1280 × 720 | 16–32 adaptive 0.05 + OIDN | Modal, 30 fps |
| Final | 1920 × 1080 | 64 adaptive 0.02 + OIDN | Modal, 60 fps |
- Cycles GPU (OptiX), persistent data, motion blur 0.5 shutter, AgX + the film's look and black point.
- **Blocks of 30 s**, one segment each, artifact backup before push. Spend guard on every job; read billing after.
- Measured: $0.00042 a frame (720p, 16 spp, 6 × L40S, 13 Nov). Estimate = frames × that × 1.3 for volumes.

## 9. Edit and sound
- Cut on the voice and the beat map; speed ramps only on reveals (≤ 1 per 10 s); whips only on motion.
- Type: SF Pro, ≥ 16 px at 720p, inside 5% safe area, ≤ 2 lines, on calm picture.
- Voice: new takes per film, names spelled phonetically for the model ("Ah-vee-tor"); check by ear before the edit.
- Mix: VO −16 LUFS per line, music ducked under VO, master −14/−16 LUFS, true peak ≤ −1 dBTP.

## 10. Asset acceptance (before an asset enters a film)
A Tier 5/6 asset is film-ready only after its proof is checked at film distance and in close-up by the lead. Known:
| Asset | Status | Note |
|---|---|---|
| `fx_airflow` v1 | **banned in films** | neon tube streamlines |
| `dress_plants` fiddle-leaf | **avoid in close-ups** | flat card leaves; use Poly Haven plants |
| `styling_station` minimalist | wall only | origin at the back plane, blank back |
| `styling_station` industrial | island | double-sided |
| `split_outdoor` | wall-mounted | origin at the bracket centre; z ≥ 0.45 m |
| `asm_avitor_bank` | **banned in films** | carries an old, non-standard AVITOR (fan right); roots lack the `STD_<id>__` prefix |
| `asm_regular_vrf`, VRF modules | lift 5 cm | feet sit 5 cm below the origin |
| metaphor vignettes | shoot tight | catalogue objects on a void read cheap: macro crops (50–85 mm) + the film's grade |

## 11. Review checklist before any Modal job (copy into the job's commit message)
1. Builder `REQUIRES` complete; preflight passed locally. 2. layout / semantic / shot checks: 0 issues.
3. Previs sheet looked at, shot by shot, against the spec. 4. Lookdev light check passed. 5. Branches checked, no
duplicate work. 6. Spend guard set; estimate from the measured rate.
