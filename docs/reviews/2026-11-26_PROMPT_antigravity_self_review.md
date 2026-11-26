# Prompt for Antigravity: a ruthless review of how we make AVITOR films, then fix the look

## Dev's brief
You are working in a repo where we do our whole Blender rendering pipeline, all of it done by Claude Code: the assets,
the scenes, the renders, the edit, the voice and sound (via APIs). It's time to reflect. Find every flaw we have — not
syntax bugs, but bugs in our **method** that could be better, problems with our **methodology**, and problems with how
things **actually look**. They currently look good, not great. Our budget stays at **1080p**. I want it better,
especially where we show **cool air flowing and hot water flowing**: those parts are made prematurely and naively,
and I don't want that. The **lighting and textures look off — like a 2017 Android game — especially in interiors**.

## The real goal
Not a longer list of problems. **Find the root causes of "good, not great", prove the fixes on test renders, and
change the pipeline so every future film gets them by default.** The test of success is simple: a still from our
interior, put next to a photo of a real premium Mumbai interior, should not give itself away; and a viewer should
*understand* cool air and hot water moving without anything looking like a game effect.

## Where everything is
- Repo: https://github.com/devwaghela123/Claude-code-Cloud — branch `claude/gallant-mccarthy-u715j8` (work on your own
  branch off it; never push to `main`). Dev's local copy: `/Users/devwaghela/JIVO DESK/Claude-code-Cloud`.
- Start with `docs/films/keynote_v2_pack/00_README.md` (goal, recipe, status), then the rules: `CLAUDE.md`,
  `docs/QUALITY_STANDARD.md`, `docs/TECHNICALS.md`, `docs/INSPECTION.md`, `docs/DECISIONS.md`, and the last rules
  review `docs/reviews/2026-11-25_regulations_vs_enrich_v4.md`.
- What exists to judge:
  - the latest film, Enrich v4: `film/out/drafts/f05v4_enrich_1080p60.mp4` (2:32) + the 10 inserts in
    `render/results/f05v3/f05v4b_edit/`; stills in `docs/films/keynote_v2_pack/screenshots/enrich_v4/`; code
    `film/f05v4/`;
  - the Keynote v2 concept frames: `docs/films/img/keynote_v2/` (exteriors, AVITOR court, living, bedroom,
    bathroom), code `film/keynote_v2/` (`concepts.py`, `home_v2.py`), architecture kit `assets/standard/arch_kit/`;
  - the old keynote for contrast: `film/out/AVITOR_keynote_FINAL_1080p60.mp4`;
  - the asset library: `assets/standard/` (244 assets; each has `build.py`, `SPEC.md`, `proof.jpg`), shared helpers
    `assets/standard/_lib/std.py`, CC0 maps in `assets/library/`.
- The flow effects we have today (the "naive" ones):
  - `film/f05v4/edit_film.py`: `heat_haze()` (a 2D sine wobble plus a warm tint painted on the frame), `flow()`
    (soft dots sliding along a 2D path), tracked tags;
  - `assets/standard/fx_airflow` (NURBS ribbons with arrowheads), `flow_ribbons`, `fx_waterflow` (UV pulse shaders),
    `fx_thermal` (false-colour FLIR shader); `film/lib/mep.py` already writes per-pixel AOVs for pipes
    (`pu` distance along the network, `pk` hot/cold, `pd` supply/return) that nobody uses well yet.

## Hard constraints (do not break; flag if you think one is wrong)
- 1080p delivery. Modal GPU spend: ask Dev above US$2.50 per job (`CLAUDE.md`); local CPU tests are free.
- The AVITOR is only the v4 asset, the one body `avitor_5tr_closed`, 1:1, never restyled or resized (rule 7b).
- Pipes only through `film/lib/mep.py`; its check must pass.
- Keynote v2 keeps the original keynote script word for word.
- Never reuse frames from earlier renders in a new film; never commit credentials.
- Product facts (warranty wording, R134a, "up to 40%") exactly as in `CLAUDE.md`.

## What to do, in order
1. **Audit (evidence, not opinion).** For each flaw: what, where (file / frame / time), why it happens (root cause),
   how you know (a measurement or a crop), cost to fix. Cover four layers:
   - **Look:** materials and textures (map resolution vs. on-screen size, box projection and repetition, roughness /
     specular variation, bevels and edge highlights, fabric sheen, wear), lighting (motivated sources, daylight in
     interiors, light ratios, exposure, colour temperature, contact shadows, bounce), camera and optics (DoF, lens
     character, motion blur), grade and finish, sound.
   - **Flow visualisation:** air and water — what reads as a game effect and why.
   - **Method:** how scenes are built (references or not, lookdev before shots or not, who checks), how assets are made
     and approved, test protocol, the rules themselves (sprawl, contradictions, rules that aren't enforced in code).
   - **Pipeline:** samples, denoising, 30 → 60 fps interpolation, Modal job flow, edit, voice and sound.
   Our own suspicions to confirm or reject (not proven): 1K CC0 maps box-projected at arbitrary scales (mottled
   ceilings, smeared walls); colour maps multiplied by a tint (kills the photo's variation); many library assets are
   primitive (blocky sofas, cartoon trees) and lack bevels or UVs; interiors lit by invisible area lights with no real
   window daylight; 24–48 spp + denoiser wax; no lookdev scene or reference photo per room; the same agent that builds
   a scene also judges it; proofs at 640 px / low samples hide problems.
2. **Benchmark against the real thing.** Pick 3–5 reference photos of premium Mumbai interiors and 2–3 frames from top
   HVAC / product films (Daikin, Mitsubishi Electric, Dyson, Apple-level product work). Use them only for comparison,
   not in the film. Say concretely what they do that we don't (texture detail at that distance, light falloff,
   bounce colour, edge highlights, imperfection, depth).
3. **Find the best way to show air and water flow.** Weigh at least four approaches per element, then **test**, don't
   guess. Candidates to consider (you may find better ones):
   - **air:** scene-lit micro-particles (dust motes) moving along a precomputed flow field, motion-blurred, visible
     only where a light beam crosses them (the way air looks in sunlight); a low-resolution smoke / volume simulation
     from the cassette; refractive shimmer driven by motion vectors in the compositor; a thermal-camera grade pass on
     a temperature attribute; restrained comp graphics (one tracked line, not ribbons);
   - **water:** cut-away pipe sections with a real liquid shader and moving bubbles; the existing `pu` / `pk` / `pd`
     AOVs graded into slow, physical-looking pulses; a small real liquid simulation for the tap / shower with a steam
     volume; a thermal pass on the tank and pipes.
   For each: one 3–4 s 1080p test on the same shot, render time and cost per frame (local CPU or ≤ $2.50 on Modal),
   and a side-by-side. Recommend one system for air and one for water, with the reasons.
4. **Fix the interior look on one golden room.** Use the Keynote v2 living room (`concepts.py living`) as the test
   scene. Change one thing at a time and show before / after for each: texture resolution, mapping and scale; material
   variation and imperfection; bevels; real daylight through the windows (portals, an exterior plate) plus motivated
   practicals; exposure and light ratios; samples, path guiding (check if your Cycles version and device support it)
   and denoiser settings; grade. Keep within 1080p and a cost per frame you state.
5. **Change the pipeline.** Implement the winners as defaults in code (`std.py` materials, the kit, light rigs, a
   lookdev scene + checks), not just in one scene. Update the rules: replace lines, don't stack new ones on old ones.
   Bring `film/tools/light_check.py` and `std.M()` in line with `QUALITY_STANDARD.md`.
6. **Report.**
   - the top 15 flaws ranked by impact, each with root cause, evidence and the fix;
   - the test boards;
   - what changed in the repo (files, defaults, rules);
   - cost per frame before and after;
   - what you could not fix and why.

## How to work
- Measure, crop and compare; never say "improve lighting" without the exact change and a frame that proves it.
- Don't upscale to 4K, don't swap in AI-generated video, don't add assets for the sake of it, don't restyle the AVITOR.
- If an approach fails twice, switch or report it. Stop when another pass wouldn't change what Dev would notice.
- Commit and push to your branch as you go; record decisions in `docs/DECISIONS.md` (one dated line each) and the
  report in `docs/reviews/<date>_look_and_method_review.md`.
- Never send Dev push notifications; deliver files in the chat.
