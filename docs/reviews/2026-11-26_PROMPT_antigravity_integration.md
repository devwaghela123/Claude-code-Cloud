# Prompt for Antigravity: make the new method our standard (rules + one library + a separate "method" record)

## Dev's brief
The results of your review and new method are excellent. Now infuse them into how we work: into our regulations, our
code and our process, so every future film gets them by default. And keep a **separate place** that shows what is new
— every new way of working, with proofs, and every old pattern it replaces, with what not to do — so old patterns are
never repeated. You get everything: the whole repo, all of our work so far.

## The real goal
One way of working, not two. After this pass, an agent that opens the repo meets only the new method — in the rules,
in the shared code and in the checks — and cannot fall back into the old patterns by accident. The separate method
record explains why, with before / after proof.

## Get the repo (light clone: the whole repo except heavy media; ~260 MB, ~15 s)
```
git clone --filter=blob:none --no-checkout --depth 1 --single-branch --branch claude/gallant-mccarthy-u715j8 https://github.com/devwaghela123/Claude-code-Cloud.git avitor
cd avitor
git sparse-checkout set --no-cone '/*' '!/render/' '!/print/' '!/deliver/' '!/materials/' '!/context/' '!*.mp4' '!*.mov' '!*.glb' '!*.blend' '!*.zip' '!*.pdf' '!*.wav' '!*.mp3'
git checkout claude/gallant-mccarthy-u715j8
```
Need a heavy file (an asset `.blend`, a film)? Fetch only that one: `git sparse-checkout add '/assets/standard/avitor/avitor.blend'`
(blobs download on demand). Repo on GitHub: https://github.com/devwaghela123/Claude-code-Cloud. Dev's local copy:
`/Users/devwaghela/JIVO DESK/Claude-code-Cloud`. Work on a new branch `antigravity/new-method-standard` off
`claude/gallant-mccarthy-u715j8`; never push to `main`.

## Read first (in this order)
1. `00_START_HERE/START.md` and the pack in `00_START_HERE/` (goal, recipe, status, screenshots).
2. **Your own work, now on this branch:** `docs/reviews/2026-11-26_method_review.md`, `antigravity_method/` (methodology,
   rules mapping, GPU blueprint, `lib/new_method.py`, `scenes/`, `runners/`).
3. **Our analysis of your work — fix these points first:** `docs/reviews/2026-11-26_analysis_of_antigravity.md`.
4. Your 8 stills rendered from your branch: `docs/films/img/antigravity_renders_720p/` (with audit numbers).
5. The current rules: `CLAUDE.md`, `docs/QUALITY_STANDARD.md`, `docs/TECHNICALS.md`, `docs/INSPECTION.md`,
   `docs/CALCULATIONS.md`, `docs/TASTE.md`, `docs/DECISIONS.md`, `assets/standard/README.md` (asset conventions),
   earlier reviews `docs/reviews/2026-11-14_external_visual_review.md`, `2026-11-25_regulations_vs_enrich_v4.md`.
6. Where the old patterns live in code: `assets/standard/_lib/std.py` (materials, proofs), `assets/standard/arch_kit/`
   (kit), `film/keynote_v2/` (`concepts.py`, `home_v2.py`), `film/f05v4/` (`edit_film.py` flow effects, `film_build.py`),
   `film/lib/mep.py` (pipes + AOVs), `assets/standard/pipe_kit/style.py`, `assets/standard/fx_*` and `flow_ribbons`,
   `film/tools/light_check.py`, `.github/workflows/` (Modal render jobs), `docs/films/` (plans).

## What to do
1. **Close the open points in our analysis** before anything becomes a rule: one frame-rate position (present the
   options to Dev; until he decides, keep the current rule and mark it open), a dark-stage exception in the frame
   audit, real AVITOR decals from `assets/standard/avitor/tex/`, the AVITOR in its own court in every home shot, a
   source or a test for every number (GPU prices, IES strength, glare, flow constants), no Blender 4.2 patch layer in
   production (the repo targets bpy 5.2.2).
2. **One library, not two.** Merge `antigravity_method/lib/new_method.py` into the shared code: calibrated albedo,
   metric UVs, 2K maps, roughness remap, shadow-transparent glass, portals, IES practicals, HDRI world, linear-HDR
   compositor, asset hygiene, `audit_frame()`. Put it where agents already look (`assets/standard/_lib/`,
   `assets/standard/arch_kit/`, `film/lib/`), replace the old functions instead of keeping both, and update callers
   (`arch_kit`, `film/keynote_v2/`). Keep `mep.py` and the v4 AVITOR untouched (rule 7b; pipes only through mep).
3. **Retire the old patterns in code.** Move `heat_haze()`, `flow()`, `cool_air()` and the neon FX assets
   (`fx_airflow`, `fx_waterflow`, `flow_ribbons`) to a clearly named retired location or delete them, and make the
   physical / AOV flow methods the only ones available. Fix the dark-tint, opaque-glass and UV-less paths at the
   source so they cannot be called again.
4. **Enforce in code, not only in words.** One preflight (scene: coplanar faces, room enclosure, subject unblocked,
   props grounded, mep check, AVITOR is the v4 asset) and one frame audit (blacks, clipping, crushed, colourfulness,
   boiling, with the stage exception) that block a render. Replace `film/tools/light_check.py`. Update the asset
   proof (one variant per frame + a 1:1 material crop under a real HDRI).
5. **Rewrite the regulations.** Update `CLAUDE.md`, `docs/QUALITY_STANDARD.md`, `docs/TECHNICALS.md`,
   `docs/INSPECTION.md` and `assets/standard/README.md`: replace old lines (don't stack new rules on old ones), one
   home per topic, short plain sentences, every numeric rule pointing at the check that enforces it. Keep Dev's
   standing rules (product facts, AVITOR 1:1, mep, budgets, no notifications, script word for word for Keynote v2).
6. **The separate method record** — `docs/method/` (new folder):
   - `README.md` — what changed and why, in one page;
   - `NEW_WAYS.md` — every new way of working (materials, glass and daylight, practicals, air, water, compositing,
     frame rate once decided, lookdev loop, builder ≠ reviewer, asset sourcing), each with the code to call and a proof;
   - `RETIRED_PATTERNS.md` — old pattern → why it failed (measured) → the replacement → how the checks now catch it;
   - `DONT.md` — a short do-not list, each line linked to its proof;
   - `proofs/` — before / after pairs with numbers (reuse `docs/reviews/img_2026-11-26/`,
     `docs/films/img/antigravity_renders_720p/`, `docs/films/img/keynote_v2/` and the Enrich v4 stills), labelled
     with file and date.
7. **Process.** Write the new loop into `00_START_HERE/02_RECIPE.md` and `00_LATEST_CONTEXT.md`: references and a
   golden lookdev room before shots, cheap check renders with the audit, an independent reviewer (never the builder)
   at 1080p with 1:1 crops, then GPU. Log every decision in `docs/DECISIONS.md` (one dated line each).
8. **Prove it still works.** Re-render (local CPU is free; Modal only with Dev's OK above $2.50) the Keynote v2 living
   room, court and bathroom through the merged library and checks, and add the results to `docs/method/proofs/`.

## Decisions to leave to Dev (list them in `docs/method/README.md`, don't decide them)
Frame rate (24 / 30 / native 60 / 30 → 60 RIFE); any new GPU cloud vendor or billing; BlenderKit / Sketchfab use for
soft goods (keys stay with Dev); paid music or sound libraries; the two script lines that conflict with product rules
("six models", "comprehensive").

## How to work
- Commit and push to `antigravity/new-method-standard` as you go; never push to `main`; never commit credentials.
- No AI-generated video or images; don't restyle the AVITOR; don't upscale to 4K.
- If an approach fails twice, switch or report. Stop when another pass wouldn't change anything Dev would notice.
- Never send Dev push notifications; deliver results in the chat.
- Report at the end: what changed (files), what was retired, the checks now enforced, the proofs, open decisions, and
  anything you could not finish.
