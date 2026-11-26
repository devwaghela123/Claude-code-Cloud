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
- AVITOR: `assets/standard/avitor` v4 only, `STD_avitor__5tr_closed` for every shot, 1:1. Tank: `hw_tank` L500_PLANT.
- Its own court (`home_v2.court`): 3.4 × 4.2 m, 2.4 m walls + coping, timber louvre screen and gate (fan 1.2 m clear),
  paving, drain channel, wall light.
- Pipes only through `film/lib/mep.py` + `assets/standard/pipe_kit/style.py` (blue CHW / red HW jackets, labels):
  every run port to port, orthogonal, long-radius bends (70 mm on the short machine–tank loop), supports ≤ 1.6 m
  (galvanised posts / wall clamps / hangers), one wall entry frame; `mep.check()` must return nothing before a render.

## 6. Light, camera, materials (the regulations, applied)
- Cycles, AgX (Medium High Contrast), light tree, diffuse ≥ 4 / total ≥ 8 bounces, adaptive sampling + denoise.
- Motivated light (HDRI sky, practicals: canopy downlights, room lights, wall light) + hidden film lights that could
  be real (key, fill, rim, bounce); never a flat fill.
- Level camera (yaw only), lens shift for framing, 24–50 mm, physical depth of field f/4–5.6 focused on the subject.
- CC0 PBR on every surface, albedo 0.03–0.80, no flat colour areas; skirting, ceiling shadow gaps, coping, plinths.

## 7. Concept frames and boards
`film/keynote_v2/concepts.py <frame> <out.png> [spp] [width]` — frames: `home_dusk`, `home_night`, `court`, `living`,
`bedroom`, `bathroom`, `hero`, `regular`. Local CPU, $0, ~1–2 min each at 1280 × 720 / 48 spp.
`film/keynote_v2/pairs.py` → before | after boards (old frame at the same moment; the original words in the new type
style, rule 4b; light grain, rule 5d). `type_options.py` → three information systems on one frame.

## 8. From concept to film (next)
Shot script per `docs/films/06_keynote_v2_REDESIGN.md` §3 (19 scenes, same words) → inspection (`INSPECTION.md`) →
proof frames at final quality → Dev's greenlight → calibration render (~$1) → 30 s blocks on Modal via GitHub
Actions (`TECHNICALS.md`; 30 fps rendered + interpolated to 60, as Enrich v4) → edit (type, sound, −16 LUFS) → watch on
a phone → fix → deliver. Estimate: about 5,700 frames, $6–8 at 32 spp or $11–14 at 64 spp (needs Dev's OK, > $2.50).

## How Enrich v4 was made (the proven pipeline this extends)
`film/f05v4/salon_build.py` (floor plan → set), `film_build.py` (21 shots, mep pipe network, line-up, per-shot
visibility, preflight), `edit_film.py` (30 → 60 fps interpolation per shot, information without boxes, tracked tags,
glare + grain, Lily voice, −16 LUFS). Rendered on Modal L40S: 4,763 frames 1080p 32 spp for $4.83, + 10 inserts ($1).
