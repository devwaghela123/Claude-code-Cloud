# Prompt for Antigravity: a ruthless review of how we make AVITOR films, and how to take it to the next level

## Dev's brief
You are working in a repo where we do our whole Blender rendering pipeline, all of it done by Claude Code: the assets,
the scenes, the renders, the edit, the voice and sound (via APIs). It's time to reflect. Find every flaw we have — not
syntax bugs, but bugs in our **method** that could be better, problems with our **methodology**, and problems with how
things **actually look**. They currently look good, not great. Our budget stays at **1080p**. I want it better,
especially where we show **cool air flowing and hot water flowing**: those parts are made prematurely and naively,
and I don't want that. The **lighting and textures look off — like a 2017 Android game — especially in interiors**.

## The real goal
You are the **reviewer and advisor, not the maker.** Do not render, generate or edit any video or images, and do not
rebuild our scenes. Your job: **find the flaws in our methods and tell us exactly how to take this to the next level.**
Find the root causes of "good, not great" (in the process that produces the frames, not just in the frames), and give
us a concrete, ranked plan we can execute ourselves. Judge from what already exists: the code, the rules, the assets,
the finished films and stills (extracting and cropping frames from existing videos to look closely is fine).

## Where everything is
- **First, right after cloning: open `00_START_HERE/` and read it before anything else.** It holds the goal, the
  recipe (our whole process), the status and open items, the original keynote script, the latest regulations, both
  plans, the key code, and the screenshots (before / after boards, font options, the old keynote, Enrich v4).
- Repo: https://github.com/devwaghela123/Claude-code-Cloud. Clone **only** the review branch `claude/review-pack`
  (about 300 MB; the full repo is ~8 GB): `git clone --depth 1 --single-branch --branch claude/review-pack
  https://github.com/devwaghela123/Claude-code-Cloud.git avitor-review`. It holds every file this review needs at the same
  paths as the main working branch `claude/gallant-mccarthy-u715j8`. Dev's local copy: `/Users/devwaghela/JIVO DESK/Claude-code-Cloud`.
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

## Our hard constraints (your recommendations must respect them; flag any you think is wrong)
- 1080p delivery. Modal GPU spend: ask Dev above US$2.50 per job (`CLAUDE.md`); local CPU tests are free.
- The AVITOR is only the v4 asset, the one body `avitor_5tr_closed`, 1:1, never restyled or resized (rule 7b).
- Pipes only through `film/lib/mep.py`; its check must pass.
- Keynote v2 keeps the original keynote script word for word.
- Never reuse frames from earlier renders in a new film; never commit credentials.
- Product facts (warranty wording, R134a, "up to 40%") exactly as in `CLAUDE.md`.

## What to do, in order
1. **Audit (evidence, not opinion).** For each flaw: what, where (file / frame / time), why it happens (the root cause
   in our method or code), how you know (a measurement, a crop of an existing frame, a line of code), and the cost to
   fix. Cover four layers:
   - **Look:** materials and textures (map resolution vs. on-screen size, box projection and repetition, roughness /
     specular variation, bevels and edge highlights, fabric sheen, wear), lighting (motivated sources, daylight in
     interiors, light ratios, exposure, colour temperature, contact shadows, bounce), camera and optics (DoF, lens
     character, motion blur), grade and finish, sound.
   - **Flow visualisation:** air and water — what reads as a game effect, and why.
   - **Method:** how scenes are built (references or not, lookdev before shots or not, who checks), how assets are made
     and approved, how we test, the rules themselves (sprawl, contradictions, rules not enforced in code).
   - **Pipeline:** samples, denoising, 30 → 60 fps interpolation, the Modal job flow, edit, voice and sound.
   Our own suspicions to confirm or reject (not proven): 1K CC0 maps box-projected at arbitrary scales (mottled
   ceilings, smeared walls); colour maps multiplied by a tint (kills the photo's variation); many library assets are
   primitive (blocky sofas, cartoon trees) and lack bevels or UVs; interiors lit by invisible area lights with no real
   window daylight; 24–48 spp + denoiser wax; no lookdev scene or reference photo per room; the same agent that builds
   a scene also judges it; proofs at 640 px / low samples hide problems.
2. **Benchmark against the real thing.** Compare our stills with how premium Mumbai interiors look in real photos and
   with top HVAC / product films (Daikin, Mitsubishi Electric, Dyson, Apple-level product work). Say concretely what
   they do that we don't (texture detail at that distance, light falloff, bounce colour, edge highlights,
   imperfection, depth, pacing). Cite your sources; don't invent what a studio does.
3. **How should air and water flow be shown?** Weigh at least four approaches for each and recommend one, with the
   reasons, the expected look, the cost and risk at 1080p in Blender Cycles, and **how we should test it** (the test
   shot, what to measure, what "good" looks like). Candidates to weigh (you may find better ones):
   - **air:** scene-lit micro-particles (dust motes) moving along a precomputed flow field, motion-blurred, visible
     only where a light beam crosses them; a low-resolution smoke / volume simulation from the cassette; refractive
     shimmer driven by motion vectors in the compositor; a thermal-camera grade pass on a temperature attribute;
     restrained comp graphics;
   - **water:** cut-away pipe sections with a real liquid shader and moving bubbles; the existing `pu` / `pk` / `pd`
     AOVs graded into slow, physical-looking pulses; a small liquid simulation for the tap / shower with steam; a
     thermal pass on the tank and pipes.
4. **How should the interior look be fixed?** For our living room (`film/keynote_v2/concepts.py living`, stills in
   `docs/films/img/keynote_v2/`), list the changes in order of impact: texture resolution, mapping and scale; material
   variation and imperfection; bevels; real daylight through the windows (portals, an exterior plate) plus motivated
   practicals; exposure and light ratios; samples, path guiding (check what our Cycles version and device support) and
   denoiser settings; grade. Give the exact settings or code-level change for each, and the test that would prove it.
5. **How should the method change?** What a top studio's pipeline has that ours doesn't (references and lookdev before
   shots, an independent reviewer, golden test scenes, versioned asset approval, colour management, review at final
   quality), and which of these give the most for our setup (AI agents building everything in code, 1080p, a small
   GPU budget). Point to the files and rules that should change, and propose the replacement rule text.
6. **Report** (`docs/reviews/<date>_method_review.md`, pushed to your branch):
   - the top 15 flaws ranked by impact, each with root cause, evidence and the recommended fix;
   - the recommendations for air, water and the interior look, each with its test plan;
   - the method changes and the exact rule / file changes;
   - a "next level" roadmap: first 3 things to do this week, then the rest;
   - what you are unsure about.

## How to work
- You review and advise; you do not render, generate or edit videos or images, and you do not change our scenes or
  assets. Reading code, running read-only checks and extracting frames from existing videos to study them is fine.
- Measure, crop and compare; never say "improve lighting" without the exact change, where it goes, and how we'd test it.
- Don't recommend upscaling to 4K, AI-generated video, or restyling the AVITOR.
- Commit only your report (and decision lines in `docs/DECISIONS.md` if any) to your own branch off
  `claude/review-pack`; never push to `main`.
- Never send Dev push notifications; deliver the report in the chat.
