> **Newest (5 Dec): AVITOR v5 5 TR model (.glb) from Dev's factory video, in progress on the Mac runner:** `assets/standard/avitor_v5/build.py`, job `render/mac/005_avitor_v5.json`, results `render/results/mac/avitor_v5/`. Rules in CLAUDE.md.

> **Standing rule (Dev, 5 Dec, ON until Dev switches it off):** no comparisons with VRF or any other segment, no knocking them; only say how good AVITOR is. See CLAUDE.md.

> **Newest (3 Dec, 02:40 IST): AVITOR for Spas delivered: `film/out/AVITOR_for_Spas_1080p60_web.mp4`** (3:27.7, 1080p native 60; master in `deliver/spa_master/`). For upper-mid to top-tier Indian spas: two AVITOR 12 TR on the terrace, tanks at 1.1×, conversions only from the 3–12 TR reference, range shown 3–20 TR. Shot script, inspection, tests and spend (US$10.99 of free credit): `docs/films/09_spa/SHOT_SCRIPT.md`. Code: `film/hotel/spa/` (`film_spa.py`, `cut_spa.py`).
> **Newest (2 Dec, 14:30 IST): AVITOR for Hotels v4 delivered: `film/out/AVITOR_for_Hotels_v4_1080p60_web.mp4`** (4:41.5, 1080p native 60; master in `deliver/hotel_v4_master/`). Built on v3: re-voiced Lily, build-up and logo, conversions, temperature panel, gym, banquet, furnished spa with floor scans, pool heat-pump point, size line-up. Shot script, inspection, spend ($6.63 list): `docs/films/08_hotel_spa/V4_SHOT_SCRIPT.md`. Code: `film/hotel/v3/` (`film_v3.py`, `cut_v4.py`, `vo_lines_v4.json`, `extras_v4.py`).
> **Newest (1 Dec): AVITOR for Hotels film v1 delivered overnight: `film/out/AVITOR_for_Hotels_v1_1080p60_web.mp4`** (3:30.6, 1080p native 60). Spec, maths, shot list and open items: `docs/films/08_hotel_spa/FILM_v1.md`. Pipeline: `film/hotel/hotel_film.py` → Modal via `.github/workflows/hotel-film-modal.yml` (push `render/hotel_jobs/<name>.json`) → `hotel_collect.py` → `hotel_cut.py`. Business docs: TG/TMS v3 in `deliver/2026-11-30_TG_TMS_v3/`.
> **Newest (30 Nov): AVITOR for Hotels in pre-production: `docs/films/08_hotel_spa/SCRIPT.md`** (Enrich/keynote-style explainer, 3:20, Indian upper-midscale to luxury full-service hotels, no humans). Dev sees only the final script; drafts live in `_internal/`. Keynote v4 script parked: `docs/films/07_keynote_v4_SHOT_SCRIPT.md` (re-timed to the original 3:10.7). Reviews of Keynote v2 / v3: `docs/reviews/2026-11-30_*`.

> **Newest (28 Nov, overnight): Keynote v2 delivered: `film/out/AVITOR_keynote_v2_1080p60.mp4`** (3:18.7, 1920x1080, native 60 fps, -16.4 LUFS; master in `deliver/keynote_v2_master/`).
> The original keynote's 19 beats word for word (Lily re-voiced; only fixes: seven models 3-20 TR, "3-year warranty on the outdoor unit*", AVITOR said right).
> Pictures: Antigravity's new-method rooms + round-3 stills + new dark stage (`film/keynote_v2/kv2_stage.py`) + regular-way builder (`kv2_regular.py`) + 5 native-60 moves; plates moved at 60 fps and 4b type in `kv2_edit.py`; sound `kv2_audio.py`.
> Spend: projetx $3.06 real (cap $10, enforced by `film/tools/spend_cap.py`), forbiddenelon $0.33 free. Log: `docs/films/keynote_v2_build/PROGRESS.md`, shots: `SHOTS.md`.

> **Newest (27 Nov, branch `antigravity/nm8-review-2026-11-27`): Independent 1:1 review of `nm8_stills_v1` + 5 library/gate fixes (`docs/reviews/2026-11-27_nm8_stills_review.md`).**
> Fixed `archkit.mats()["plaster_int"]` (neutral `Plaster001` cures interior brown mud-cast), `archkit.wall()` empty-openings hang, auto-INTERNAL IES embedding in `lookdev.py`, `preflight.py` (Rule 3b lens + open-sky MEP hanger gates), `light_check.py` (exterior sky-collapse check + `rb` readout), loud missing-Poly-Haven logging in `home_v2.py`, and `continue-on-error` on CI artifact upload.
>
> **26–27 Nov: New Method is the ONE repo standard.**
> Start with **`docs/method/README.md`** (`NEW_WAYS.md`, `RETIRED_PATTERNS.md`, `DONT.md`, `proofs/INDEX.md`) and the context transfer **`docs/handoff/2026-11-27_CONTEXT_TRANSFER_keynote_v2_new_method.md`**.
> One unified code stack replaces all legacy material/lighting/flow paths: `assets/standard/_lib/std.py` (calibrated PBR `0.03–0.80`, metric UVs, `arch_glass()`, per-variant HDRI + 1:1 crop proofs), `assets/standard/arch_kit/archkit.py`, `film/lib/lookdev.py` (Cycles AgX, linear HDR compositor, canonical IES practicals, physical Coandă air & `mep.py`/refractive water), `film/lib/preflight.py`, and `film/tools/light_check.py` (with `--mode stage` dark-stage exception & `--boiling`).
> Legacy 2D flow hacks (`heat_haze`, `flow`, `cool_air`) moved to `film/retired/legacy_2d_fx.py`; neon FX assets (`fx_airflow`, `fx_waterflow`, `flow_ribbons`) moved to `assets/standard/_retired/`.
> **New workflow loop:** reference photos → golden lookdev room → cheap `480×270` check + `preflight.py` + `light_check.py` → independent reviewer (**Builder ≠ Reviewer**) at 1080p with 1:1 crops → GPU.
> **Open decisions for Dev** (listed in `docs/method/README.md`): delivery frame rate (`24/30/60/RIFE`), GPU cloud vendor/billing (Modal stays sole approved cloud), BlenderKit/Sketchfab soft goods, paid audio, and the 2 verbatim keynote script conflict lines (`"six models"`, `"comprehensive"`).

> **26 Nov earlier: Keynote v2 redesign.** See `00_START_HERE/00_README.md` and `docs/films/06_keynote_v2_REDESIGN.md`. Standing rules: AVITOR is always the one original body 1:1 (`avitor_5tr_closed`, real decals in `assets/standard/avitor/tex/`); buildings come from `arch_kit` (never boxes); Keynote v2 keeps the original script verbatim; AVITOR sits in its own dedicated court.

# LATEST CONTEXT (read this first)

> **13 Nov:** engineering rules in **`docs/TECHNICALS.md`** (preflight: layout + semantic + shot checks + previs before
> any Modal job). Enrich v3 concept D v2 is built and preflighted (not rendered): `film/f05v3/concept_d_build.py`,
> review in `docs/films/05_enrich_v3_concept_D.md`. Style test A (`film/out/drafts/f05v3_style_test_A.mp4`) is the
> current quality reference. — updated 12 Nov 2026

> **Night of 12 Nov: newest hand-off is `docs/AGENT_PROMPT_continue.md`** (98 assets; set_salon fixed with open items; regulation 5b on light; next: finish set_salon → Enrich v3 pre-production).

> **12 Nov, newest direction:** films are still amateur (dull, empty, game camera, unclear pipes and indoor units, flat
> voice and sound). The bar and the rules are in **`docs/QUALITY_STANDARD.md`**. Recurring objects now come only from
> **`assets/standard/`** (one AVITOR, tank, indoor units, regular-way kit, pipes, phone), built once and frozen.
> Kit v1 status (11 of 13 modelled, open fixes) is in `assets/standard/README.md`. Dev's AVITOR corrections: fan in the
> left half, simple circular grille with no fan visible, pipes with realistic bends. Research: `docs/research/2026-11-12_pro_craft.md`.

This is the newest picture of the AVITOR film work: what we did 10–12 Nov, how Dev and Claude work now, what we dropped,
what we adopted, and every mistake and its fix. It sits on top of `HANDOFF.md`, `CLAUDE.md`, `docs/TASTE.md` and
`docs/DECISIONS.md`. Where they disagree, this file and `CLAUDE.md` win. Facts are in `docs/MACHINE.md`.

---

## 1. Where things stand (12 Nov)

| Item | State |
|---|---|
| **Film 05 v2 "A day at Enrich"** (for Enrich's CEO) | **Delivered** 11 Nov: `film/out/drafts/film05_v2_enrich_720p60.mp4` (3:43, 720p60, Blender Cycles + type layer, Lily voice) |
| Open on Film 05 v2 | On-screen "3-year **comprehensive** warranty" at 3:12 and on the end card; the spoken word is already bleeped. Needs a type-layer redo (Remotion only, no 3D re-render) |
| Film 05 v2 → 1080p60 | Dev: "if we like it, we move to our beast 1080p60." Not started |
| Film 05 v1 | First draft, rejected for its look: `render/results/film05/f05_v1/f05_v1.mp4` |
| Pitch v2, AI promo | Fixed 12 Nov for the warranty wording and the 3–20 TR range (`deliver/pitch/AVITOR_Pitch_v2.pptx`) |
| Renders running | **None.** Dev stopped everything on 11 Nov 13:13 UTC |
| Dev's PC runner (RTX 4060) | Stopped by Dev. Its 783 frames were used |
| Next job | Dev decides. Nothing is queued |

**Two sessions worked on Film 05 at the same time** (branch `claude/epic-gates-sf5b58` and branch
`claude/gallant-mccarthy-u715j8`). The epic-gates session finished and delivered the film. On 12 Nov the gallant branch
merged epic-gates in, so gallant now holds everything. epic-gates does not yet have this file.
**Before any job: read every active `claude/*` branch and agree with Dev which one is the main line.**

---

## 2. Money: Modal accounts (Modal's own billing, read 12 Nov 09:15 UTC)

| Account | GitHub secrets | November use | Billed (real money) | Left this month | Rule |
|---|---|---|---|---|---|
| **devwaghela44** | repo secrets `MODAL_TOKEN_ID/SECRET` | $43.68 | **$12.77** (overage, 4–6 Nov) | $0 | **Never use** (Dev: "don't use anything that charges money"). Dev should set a spend limit in the dashboard |
| **forbiddenelon** | `FORBIDDEN_MODAL_*` in GitHub environment `MODAL_TOKEN_ID` | ≈ $27.0 of the $30 credit | $0 | ≈ $3 | Small jobs only |
| **projetx** (account 3, added 11 Nov) | `THIRD_MODAL_*` in environment `MODAL_TOKEN_ID` | $22.21 metered, $22.09 credit used | $0 | ≈ $7.8 | Main account until 1 Dec |

- Credits reset on the 1st (UTC). The $30 allowance is inferred from devwaghela44 capping at exactly $30.
- projetx spend: about $13.5 was the epic-gates film render (two attempts). About $8.7 was the gallant session's
  **duplicate** render, which was wasted (§6, mistake 14).
- Film 05 v1 cost $3.26 (forbiddenelon). v2 cost about $20.6: forbiddenelon $7.13 plus projetx about $13.5. The
  duplicate is extra.
- How to read billing: run `.github/workflows/modal-billing.yml` (it can be started by hand). It is read-only, costs $0
  and never prints secrets.
- Modal cannot be reached from the cloud session (gRPC is blocked). Every Modal job runs from GitHub Actions.

---

## 3. How we work now (Dev's style; follow it exactly)

### Modes
- **Research mode** = no building, no experiments, no renders. Research, examples, a proposal, then return to Dev.
  Dev stopped Claude once for building a test during research mode.
- **Build mode** = full autonomy. Close the open ends Dev left without asking. Ask only before something irreversible
  or costly.
- **"Stop" means stop everything now**: cancel runs, kill watchers, then report what stopped, what was lost and what
  it cost.

### Dev's standing instruction block (he pastes it on big tasks; treat it as always on)
> Find the real goal behind this. Notice the default answer most people would give, ask what a top expert would do
> instead, and use that only if it's genuinely better, not just different. On non-trivial work, weigh a few approaches
> and test what you can rather than guess. Use your judgment: fill gaps sensibly and do whatever the goal requires even
> if I didn't say it, but add nothing it doesn't need. My explicit instructions win over this; if one seems wrong, follow
> it anyway and flag it. Ask only before irreversible actions or when a wrong guess would be costly. Never invent facts,
> sources or APIs; say when you're unsure. Scale effort to stakes. Stop once another pass wouldn't change anything I'd
> notice; if an approach fails twice, switch or report back. Give me the result, not your process, plus one line on key
> assumptions and the biggest remaining weakness when relevant.

Plus, from the Film 05 brief: "connect the dots I missed and complete any open ends, without needing my permission."

### Answers
- Less verbose, but miss nothing. Use bold labels, tables for status and cost, and at most one question.
- **Actual numbers, not estimates** ("I don't want estimates, I want actual shit"). Measure, or read the billing,
  before quoting. When only an estimate exists, label it as one.
- Quick status questions ("how much time?", "how much cost?", "why so slow?") get a table: part, where it runs, time,
  cost.
- Own mistakes plainly, with what each one cost ("why the fuck are you doing so many renders?" → list each redo with
  its cost).
- No push notifications and no "done" alerts. Files go in the reply.

### Showing, not telling
- For a look or quality question, bring **web examples** Dev can point at. The realism board, numbered R1–R23
  (`docs/research/realism_board/`, artifact https://claude.ai/artifact/8BggXwzeUMVTY6NVbG7tbT), let Dev say "this looks
  fucking perfect" and direct by number. Reuse the pattern.
- Prove a look with stills before any full render. Show composite proof frames, 3D plus type.

### Fixing
- **Don't loop on minor visual bugs** ("don't try 10 times or 5 times to fix the same minor visual bug"). Fix only what
  merges, hides something or is clearly visible. Log the rest as known small flaws.
- Re-render only what changed. Never re-render a whole film to fix one part.

### Working while Dev sleeps
- Hard budget ceiling (Film 05 v1: $8, used $3.26). Less is good, more is not.
- Before the 5-hour usage limit hits, schedule a self-resume (`send_later`) and keep a dated status log in
  `docs/films/<film>_STATUS.md` at every stop, so the work restarts on its own.

### Memory
- GitHub first (`CLAUDE.md`): decisions → `docs/DECISIONS.md`, research → `docs/research/<date>_<topic>.md`, film plans
  and status → `docs/films/`, newest overall context → **this file**.

---

## 4. The thinking layer (Dev's "200 km/h engine"): keep it

Dev: the engine isn't the camera or the lighting. It is "the language, the thought process, how well the machine is
explained, how well the comparisons are done." Film 04 (factories) is the bar for how the information is assembled
("mind-blowing"). What carries over to every film:
- One spine Dev can follow (Film 05: one Enrich salon's day, 10 AM → 10 PM, with a brass clock). Their day first, then
  the old way, then AVITOR fitted to their building, then numbers in their units, safe mode, the app, the sizes, the
  close.
- Numbers explained before they are used, then made concrete in the buyer's world (570 L/hr → about 70 hair washes an
  hour). Every derived number is footnoted on screen and in `docs/research/`.
- No competitor named ("pinch no one"): say "a regular AC system" and "water heaters", never "VRF" or a brand.
- Apple pitch logic (apple.com, keynotes): one idea per shot, a calm camera, real visuals behind every line. Not
  "3D graphics only": information presented through 3D plus text.
- Installation savings shown, not taught: per 1,000 sq ft, about 18% of the film ("not 1/3, not minute").
- The per-1,000 sq ft section stays. The epic-gates session cut it once and Dev reversed the cut ("Keep it").

---

## 5. What we moved on from, and what we use now

| Before (to 10 Nov) | Now | Why |
|---|---|---|
| "Programmer art": every object typed in code from boxes and cylinders | **Sourced or modelled assets**: BlenderKit free, Sketchfab CC-BY, Poly Haven CC0, our own Blender models | Dev: "made from basic squares and circles… a design student's rookie project" |
| Textures and HDRI on the same toy geometry (Film04X test) | Proved insufficient; real models are needed | Dev: still looked cheap |
| Remotion + three.js WebGL world for the whole film (Films 01–04, Film 05 v1) | **Blender Cycles path-traced plates** (one master scene) **+ a transparent Remotion type layer** on top | Film 05 v1 looked dull, crammed, flickery, "like an old strategy game" |
| One high "dollhouse" camera | **Eye-level cameras, one subject per shot**, hard cuts | Everything was small and unreadable |
| Cooling air as hundreds of white dots | Soft air curtains | Read as "white noise" |
| Enrich logo as an imported SVG (garbled) | Logo PNG on a lit plate (`film/models05v2/enrich_white.png`), crisp on the reception wall and fascia | Dev: "even the Enrich logo is shit" |
| Per-1,000 sq ft as white model plates | **Two real 1,000 sq ft salon bays**, the old way vs AVITOR | Dev: "feels very non-realistic" |
| AVITOR from the AI scan or primitives | **Our own Blender model built from the CAD renders and photos**, deck size 990×460×1270 mm, with the tank | Dev: "don't outsource it, make it on your own, realistic, don't forget the tank" |
| Modal only | Split across Dev's PC (RTX 4060 self-hosted runner) and Modal; then the PC was stopped and projetx finished | Speed and cost |
| devwaghela44 → forbiddenelon | forbiddenelon → **projetx** | Credits ran out, and no billing is allowed |
| Guessing balances | **Reading billing through the GitHub workflow** | Actual numbers |
| "3-year comprehensive warranty" | **"3-year warranty on the outdoor unit"**, never "comprehensive" (Dev, 12 Nov) | We do not give a comprehensive warranty |
| VO and cards saying "five" or "six" models | **Seven models: 3, 5, 8, 10, 12, 16, 20 TR** | Range fact |
| 30 fps | **60 fps** for Film 05 (720p first, 1080p60 later) | Dev |

---

## 6. Mistakes and corrections (10–12 Nov)

| # | Mistake | Cost | Fix / rule now |
|---|---|---|---|
| 1 | Built a furniture test during research mode | Dev's time | Research mode = no building (§3) |
| 2 | Said Modal balances couldn't be read and asked Dev to check | Dev's time | The GitHub secrets were already there → read-only billing workflow, actual figures |
| 3 | Mixed up which secret is which account | Wrong billing labels | `FORBIDDEN_*` = forbiddenelon, repo `MODAL_TOKEN_*` = devwaghela44, `THIRD_*` = projetx |
| 4 | Film 04 was partly rendered on the paid account | $12.77 overage on devwaghela44 | Workflows never use devwaghela44 secrets until December |
| 5 | Film 05 v1 delivered without a critical frame-by-frame review (dull, crammed, flicker, air dots, small logo) | v1 became a draft | Review every shot against web references before delivering |
| 6 | SVG logo import garbled the Enrich logo | Proof round | Logos go on as PNG planes |
| 7 | Forgot to commit the logo image; the first PC and Modal builds failed | ~5 min | Check `git status` for new assets before queueing renders |
| 8 | Frame renderer rebuilt the scene every frame (no persistent data) | PC ~30–35% slower, one restart | `use_persistent_data = True` |
| 9 | Blender 5 stores keyframes in "layered actions", so the hard-cut settings were silently ignored and the lighting and ceiling drifted inside shots | 801 frames re-rendered, $1.25 | `fcurves_of()` helper in `f05v2_build.py`; CONSTANT keys on everything but the camera |
| 10 | Per-1,000 sq ft plates looked fake | Rebuild | Two real salon bays |
| 11 | Windows PC jobs: no ffmpeg glob, sparse checkout missing folders, push failed on a shallow-clone rebase | Several retries | Numbered frame patterns; full sparse list; robust push step in `pc-render.yml` |
| 12 | Remotion transparent render failed | One retry | `--image-format=png` with ProRes 4444 |
| 13 | Status times confused Dev ("60 minutes or 8 hours?") | Trust | Status as a table per part |
| 14 | **Duplicate render:** the gallant session didn't check the epic-gates branch, which had already finished the film on projetx, and rendered 784–6000 and 10001–13390 again at 64 spp | ≈ **$8.7 wasted**, nothing kept | **Read all active branches and sessions before any render** |
| 15 | A 5,217-frame segment came out at 100.86 MB, GitHub refused it, and the frames died with the runner | Part of #14 | Segments ≤ 1,500 frames, a run-artifact backup before the push, skip incomplete segments (in `f05v2-modal.yml`) |
| 16 | A shared workflow queue across branches cancelled and blocked jobs | Delay | Keep the shared queue (`group: f05v2-modal`): it stops two sessions from spending in parallel. Coordinate instead |
| 17 | "Comprehensive" warranty used across films and print | Wrong claim in circulation | Rule in `CLAUDE.md`. Still to fix: Film 05 on-screen text, Films 01/02/04, stickers v2, cost sheet, brochure art |

Also: on 10 Nov the first message of the chat was a pasted "conference handover" context unrelated to this repo. It was
flagged once, and Dev moved straight to AVITOR. Flag a mismatched context once, then follow Dev.

---

## 7. Technical know-how gained

**Blender (bpy 5.2.2; portable Blender 5.2.2 on the PC)**
- Cycles with OptiX, 64 spp adaptive (threshold 0.02) plus the denoiser, AgX "Medium High Contrast", motion blur.
- The epic-gates session finished the projetx part at 20 spp. Watch for a visible noise step if 1080p is made.
- One master scene, sets in collections, per-shot `hide_render` keyframes on objects (collections can't be animated),
  one camera with a TRACK_TO target, and hard cuts.
- Blender 5 layered actions: fcurves live in `action.layers[].strips[].channelbags[].fcurves`.
- `use_persistent_data` is a big speed-up on multi-frame runs.
- Assets are slimmed to ≤ 150k triangles and 1k JPEG textures, then packed (`film/models05v2/slim_asset.py`).
  22 assets live in `film/models05v2/lib/`; credits are in `CREDITS_f05v2.txt`.
- Pins for the type layer come from Blender's `world_to_camera_view` → `pins05v2.json` → `Film05T.tsx`.

**Speed and cost**
- RTX 4060: about 3–5 s per 720p frame. One L40S is about 3× faster.
- Modal L40S: about $1.2–1.8 per 1,000 frames at 64 spp, 720p.
- Remotion WebGL cost is mostly IBL, shadow-map redraws and AO. Cutting those took 57% off Film 05 v1.

**Pipelines**
- PC: self-hosted runner `C:\Users\Jash\Downloads\avitor rendering\actions-runner\run.cmd` (Dev starts it). Jobs go in
  `render/pc/*.json`, run by `.github/workflows/pc-render.yml`, which only triggers on the gallant branch.
- Modal: jobs go in `render/f05v2/modal_*.json` (`"account": "third"` uses projetx), run by
  `.github/workflows/f05v2-modal.yml`. Frames live only on the runner, so a failed push loses them unless the artifact
  backup ran.
- Cancelling the GitHub job should end its Modal app (projetx billing shows nothing running on after the cancel). Not
  separately verified.
- A merge that brings in `render/**/modal_*.json` triggers renders. Put `[skip ci]` in a merge commit's message, and
  delete job files once they're done.
- GitHub refuses files over 100 MB.
- Final assembly: `film/models05v2/assemble.py`: frame-checked segments, then the type layer, then the `f05_mix.py`
  sound.

**Assets and AI 3D**
- Keys tested 10 Nov, all free accounts: BlenderKit OK, Sketchfab OK, Hugging Face OK (read-only token).
- Free AI 3D on Hugging Face: TRELLIS.2 (MIT) and Hunyuan3D 2.1. Good for props, never for the AVITOR, because they
  guess the hidden sides.
- Uploading Jivo's confidential CAD render to a public demo is blocked until Dev says yes.

---

## 8. Film 05 facts and choices (for re-cuts and the 1080p version)

- **Enrich** (from their own site): 107 salons in 7 cities, open 10 AM–10 PM. Their identity is cleared for use (logo,
  tagline, pink on small headings), because the film is for their CEO.
- **Locked AVITOR facts:** 16 °C cool air, 30 °C warm air in winter, 7 °C chilled water, 55 °C hot water, 570 L/hr from
  5 TR, up to 40% less power (vs a separate AC + water heaters, footnoted), seven models 3–20 TR, 3-year warranty on
  the outdoor unit, gas stays in the machine.
- **Our estimates** (footnoted; `docs/research/2026-11-10_enrich.md`): 8 TR per 1,000 sq ft, about 40 hair washes a
  day per 1,000 sq ft, about ₹10 a unit → up to ₹9,800 a month (₹1.2 lakh a year) per 1,000 sq ft.
- **Installation claims** cover only what is removed (water heaters, indoor gas pipes). AVITOR's price is unknown.
- The phone is an iPhone-style device.
- Files:
  - brief, script and status: `docs/films/05_enrich_*.md`
  - build: `film/models05v2/f05v2_build.py`
  - renderer: `film/models05v2/render_frames.py`
  - type layer: `film/mg/src/f05/Film05T.tsx`
  - timeline: `film/mg/f05_timeline.py`
  - sound: `film/mg/f05_mix.py`
  - voice: `render/results/film05/vo/`
  - segments: `render/results/f05v2/`
  - research: `docs/research/2026-11-10_enrich.md`, `2026-11-10_graphics_level.md`, `2026-11-11_realism_review.md`

---

## 9. Open items (for Dev)

1. Film 05 v2: remove "comprehensive" from the on-screen text (3:12 and the end card). This is a type-layer redo plus
   a re-composite, with no 3D render.
2. Film 05 at 1080p60: only if Dev approves v2. It needs a full re-render, so check credit first (projetx ≈ $7.8 left
   this month).
3. "Comprehensive" still appears in Films 01/02/04, stickers v2, the cost sheet and brochure art.
4. Does Jivo engineering have the AVITOR CAD file (STEP/SolidWorks)? It decides the hero model's accuracy.
5. Yes or no on uploading the confidential AVITOR render to a public AI-3D demo.
6. **Rotate the keys pasted in chat:** BlenderKit, Sketchfab, Hugging Face and the projetx Modal token. Keys are never
   written to the repo.
7. Set a Modal spend limit on devwaghela44 (dashboard only).
8. Pick one main branch: merge gallant into epic-gates, or carry on in gallant.
9. ElevenLabs free plan is non-commercial: upgrade before anything goes public.
