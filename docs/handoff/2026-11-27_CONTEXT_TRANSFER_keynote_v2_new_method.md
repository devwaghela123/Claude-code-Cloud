# Context transfer: Keynote v2 and the new render method (24–27 Nov 2026)

For the next agent. This covers everything from Dev's question about the two videos (Enrich v4 and the old keynote)
up to Antigravity's new-method renders. Read it once, then work. Don't make Dev re-explain anything written here.

## 0. People, places, state right now
- **Dev** (Dev Waghela, Jivo Smart Climtech) decides everything. He is always in the chat. Never send notifications.
- **Claude Code (cloud session)** built Keynote v2 concepts, the review pack, and the Antigravity briefs, and rendered
  Antigravity's scenes.
- **Antigravity** is an outside agent. It first reviewed our method and then built the new method. It is now running
  the **integration pass** (brief: `docs/reviews/2026-11-26_PROMPT_antigravity_integration.md`) on branch
  `antigravity/new-method-standard`. **Not pushed yet** (checked 27 Nov, 03:30). Don't start the same work in parallel.
- Repo: https://github.com/devwaghela123/Claude-code-Cloud
  - Working branch: `claude/gallant-mccarthy-u715j8` (everything below is on it).
  - Antigravity's branches: `antigravity/method-review-2026-11-26` (review + package, last commit `ed4bb6f`, fully
    merged into ours) and `antigravity/new-method-standard` (coming).
  - Slim snapshot `claude/review-pack` (no history; outdated now).
  - Dev's local copy: `/Users/devwaghela/JIVO DESK/Claude-code-Cloud`. Cloud copy: `/home/user/Claude-code-Cloud`.
- Light clone (tested: 14 s, about 260 MB, everything except heavy media):
  ```
  git clone --filter=blob:none --no-checkout --depth 1 --single-branch --branch claude/gallant-mccarthy-u715j8 https://github.com/devwaghela123/Claude-code-Cloud.git avitor
  cd avitor && git sparse-checkout set --no-cone '/*' '!/render/' '!/print/' '!/deliver/' '!/materials/' '!/context/' '!*.mp4' '!*.mov' '!*.glb' '!*.blend' '!*.zip' '!*.pdf' '!*.wav' '!*.mp3' && git checkout claude/gallant-mccarthy-u715j8
  ```
  One heavy file on demand: `git sparse-checkout add '/assets/standard/avitor/avitor.blend'`.
- Machine setup (a cloud container loses it on restart): `python3.13 -m venv bpyenv && bpyenv/bin/pip install
  bpy==5.2.2 numpy`. Run Blender scripts from `/tmp`.

## 1. The two videos
| | Enrich v4 (latest film) | Old keynote (to be replaced) |
|---|---|---|
| File | `film/out/drafts/f05v4_enrich_1080p60.mp4` (2:32) + 10 inserts in `render/results/f05v3/f05v4b_edit/`. The 4:18 master is **not** in the repo; it can be rebuilt from these without rendering. | `film/out/AVITOR_keynote_FINAL_1080p60.mp4` (3:11, 11,444 frames) |
| Made by | another Claude session, 13–14 Nov | earlier, in Remotion / three.js |
| How | Blender Cycles, 1080p, 32 spp (inserts 24), rendered at 30 fps and interpolated to 60 (ffmpeg `minterpolate`), Lily VO (ElevenLabs), −16 LUFS, synthesised ambience | one orbiting camera, a dollhouse in a purple void, neon FX |
| Cost | $4.83 for 4,763 frames on Modal L40S (cap $8) + inserts at a measured $1.00 / 1,000 frames | — |
| Verdict | good, not great: brown "2017 Android game" interiors, waxy and boiling (30→60), 2D flow effects | **the script and voice are great (Dev); the picture is not** |
| Stills | `docs/films/keynote_v2_pack/screenshots/enrich_v4/` (contact sheet + 30 stills) | `docs/films/img/keynote_v2/old_sheet_*.jpg`, `old_metrics_per_scene.txt` |

Regulations analysed against Enrich v4: `docs/reviews/2026-11-25_regulations_vs_enrich_v4.md` (contradictions,
broken and unenforced rules). Its fixes are in the rules (26 Nov), except `light_check.py` and the `std.M()` albedo
clamp, which are in the integration brief.

## 2. Keynote v2: what Dev wants (all decided unless marked open)
- **A full replacement** of the old keynote: same explanations, **original script word for word**
  (`docs/films/keynote_v2_pack/original_keynote_script.md`; source `film/mg/src/timeline.json`). Everything else is new.
- Plan: `docs/films/06_keynote_v2_REDESIGN.md`. It has 19 scenes. There are two worlds: **the Home** (an HNI Mumbai
  bungalow, blue hour to night) and **the Stage** (dark, the AVITOR lit like a car launch). No void, no orbit, no neon.
- **Buildings come from the modular kit** `assets/standard/arch_kit` (real bricks from a 3 × 4 module, windows, sills,
  doors, coping, rails, fins), never box massing ("clay house" was rejected).
- **Look:** HNI Mumbai contemporary (Juhu / Alibaug). Not stereotypical, no poverty.
- **AVITOR:** always the one original body `avitor_5tr_closed`, 1:1, whatever the tonnage. No line-up of scaled
  bodies; sizes are named in type only (rule 7b, `CLAUDE.md`). It must not look huge.
- **The AVITOR has its own court:** 3.4 × 4.2 m, 2.4 m walls, timber louvre screen and gate (fan 1.2 m clear), paving,
  drain and wall light. The tank and the four-pipe bundle sit inside. This applies to **every home shot**.
- **Pipes neat**, only through `film/lib/mep.py`; `mep.check()` must return nothing.
- **Interiors are in the film** (living room, bedroom, bathroom; Antigravity added a kitchen).
- **Length:** the old film is 3:11; plan for up to **3:20**.
- **Frame rate:** Dev's target is 45–60 fps. **Open** (see §6).
- **Fonts and information system:** **open** ("still wanna think about"). Three options are shown on one frame:
  `docs/films/img/keynote_v2/type_options.jpg` (A lower third without a box, B one centred line, C facts pinned to
  objects).
- **Two script lines conflict with product rules.** "Six models, 3 to 20 TR" (there are seven) and "three-year
  comprehensive warranty" (a banned word). Both are kept word for word until Dev decides. **Open.**

Our concept frames (Claude, kit-built, before the new method): `docs/films/img/keynote_v2/` (`pair_*.jpg` old | new,
`after_*.jpg`). Code: `film/keynote_v2/concepts.py`, `home_v2.py`. **They have known bugs that Antigravity found:**
- a black Z-fighting living-room floor (`Living_Floor` and `Plinth_Core` both at z = 0.45);
- a black corner stripe and screen bars over the AVITOR in the court;
- a floating nightstand (the bed was rotated off its wall);
- sky in the bathroom mirror (no front wall);
- a lamp merged into the sofa.

Treat these frames as direction only. Don't use them as reference quality.

## 3. The review pack and Antigravity's review
- Pack: `00_START_HERE/` (full, 103 files: goal, recipe, status, regulations, plans, raw code, screenshots). There is
  also a copy in `docs/films/keynote_v2_pack/`. Zip: `deliver/AVITOR_keynote_v2_pack.zip`.
- Review brief: `docs/reviews/2026-11-26_PROMPT_antigravity_self_review.md`. Antigravity was told to review and advise
  only, with no rendering. It rendered anyway after Dev asked it to show its method.
- Antigravity's review: `docs/reviews/2026-11-26_method_review.md`. It has the top 15 flaws, benchmarks, air and water
  approaches, the living-room fix, a method rewrite and a roadmap. Boards are in `docs/reviews/img_2026-11-26/`.
- **The diagnosis.** We checked it against the repo and it holds: the "2017 Android game" look comes from method bugs,
  not from 1080p or the GPU.
  1. **Albedo collapse.** Dark 1K CC0 maps were multiplied by a dark tint. "White" plaster came out at 0.14–0.21
     linear, where real plaster is about 0.70. Bounce light died.
  2. **Glass blocked all daylight.** It used Principled transmission with caustics off and no shadow-ray bypass, so
     no sun or sky entered the rooms.
  3. **UV-less boxes with tangent normal maps, and crushed roughness.** 98.8% of the 245 assets have no image texture
     and 97.6% have no UVs. The proofs showed 3 variants in a 720 px tile, which hid this.
  4. **Giant invisible area lights** instead of motivated practicals, and the AVITOR panel clipped (17–20% in
     Enrich v4).
  5. **2D flow effects painted over finished frames** (`heat_haze`, `flow`, `cool_air` in `film/f05v4/edit_film.py`),
     plus neon FX assets (`fx_airflow`, `fx_waterflow`, `flow_ribbons`). The `mep.py` AOVs (`pu`/`pk`/`pd`) went
     unused.
  6. **Low samples and frame tricks.** 24–32 spp with no motion blur, 30→60 `minterpolate` (boiling 0.35–0.86 against
     the < 0.30 rule), and three lossy 8-bit generations.
  7. **The builder judged its own frames,** and the numeric gates were not enforced in code.

## 4. The new method (what made it look right)
Source: `antigravity_method/01_METHODOLOGY.md`. Code: `antigravity_method/lib/new_method.py`. Proposed rules NM-1…NM-8
are in `antigravity_method/02_REGULATIONS_AND_MAPPING.md`. These are **proposed, not yet our rules**: the integration
pass turns them into rules.
- **Materials.**
  - Calibrated linear albedo: plaster 0.68–0.74, exterior stucco 0.55–0.70, never below 0.015. Never multiply a map
    by a dark tint.
  - 2K PNG maps with metric cube UVs (1 UV unit = 1 m) and per-tile offsets.
  - Low-frequency macro noise: albedo ±5%, roughness ±0.05.
  - Roughness remapped to real ranges. Honed stone 0.14–0.34 with coat 0.18. Wet stone 0.04–0.14 with coat 0.88.
    Plaster 0.58–0.86. Teak 0.26–0.48. Fabric 0.78–0.96 with sheen 0.55–0.72.
  - Bevels of 2–8 mm with weighted normals on every edge.
- **Glass and daylight.**
  - Glass is Principled mixed with Transparent BSDF on `max(Is Shadow Ray, Is Diffuse Ray)`. It reflects and still
    lets daylight through.
  - An inward area-light portal (`cycles.is_portal`) on every window.
  - Every room is enclosed on four walls, and the wall behind the camera is dressed, so mirrors reflect a room and not
    the sky.
- **Light.**
  - Cool outside, warm inside: dusk sky at 6000–6800 K, practicals at 2650–2950 K.
  - Practicals are lamps, sconces, coves, halo mirrors and recessed downlights with real LM-63 `.ies` profiles
    (`antigravity_method/ies/`).
  - IES strength is normalised to 0.0025 for a 1000 cd file. Without it, a 1000× bug turns lamps into floodlights.
  - No floating fill sheets over 0.3 m.
- **Air.** Four thin Coandă `Principled Volume` sleeves sit on the real cassette slots (anisotropy 0.72, volume
  bounces 0, invisible to diffuse and shadow rays), with backlit motes.
- **Water in pipes.** A directional pulse runs inside the pipe shader, driven by `mep.py`'s `pu` (distance along the
  run) and `pd` (supply / return). Clamps and valves occlude it, and it casts a little bounce light.
- **Hot water at the outlet.** Refractive IOR 1.333 streams, a wet floor (roughness ≤ 0.14, coat ≥ 0.8), and a steam
  volume of 0.3 m or less, lit from behind.
- **Finish.** A linear-HDR compositor runs before AgX: Glare `FOG_GLOW` (threshold 1.15–1.35, mix −0.84 to −0.88),
  slight lens distortion and dispersion, and a 12–14% vignette. Look: AgX Medium High Contrast. Exposure is set so
  the product never clips.
- **Lookdev loop.**
  1. Asset hygiene: strip `*stash*` and `_LOD*` objects, and ground every prop.
  2. A 480×270 / 12 spp check render with `audit_frame()`: p2 / p50 / p98, clipped % (< 1%, 0% on the AVITOR),
     crushed % (< 2%), colourfulness, and `mep.check()`.
  3. A 1280×720 lookdev still.
  4. Only then the GPU.

  This loop caught the IES bug, a hidden sphere inside a Poly Haven book `.blend`, and aliased pipe edges.
- **Sampling.** Final renders at 48–64 spp, adaptive threshold 0.015, light tree, portals, OIDN, `persistent_data`.
  No AO node on GPU. Path guiding is CPU only, so it is for lookdev only.

Dev's verdict: **"lighting is fucking great"**, then **"results are amazing"**.

## 5. Screenshots: every image and where it is (all pushed)
| What | Path |
|---|---|
| **All 8 new-method stills, labelled** (scene, script beat, audit numbers) | `docs/films/img/antigravity_renders_720p/00_labelled_board.jpg` |
| Same, unlabelled contact sheet | `docs/films/img/antigravity_renders_720p/00_contact_sheet.jpg` |
| The 8 stills, full 1280×720 (rendered here from its branch, CPU) | `docs/films/img/antigravity_renders_720p/01_living.png` … `08_cutaway.png` |
| Antigravity's own 3 finals (its machine) | `antigravity_method/renders/standalone/{living,court,bathroom}_final.png` |
| Before / after boards (ours vs new method) | `antigravity_method/renders/comparisons/compare_0{1,2,3}_*.jpg` (copies in `docs/reviews/img_2026-11-26/`) |
| Zip of the 8 stills | `deliver/antigravity_renders_720p.zip` |
| Our Keynote v2 concept frames (with the bugs above) | `docs/films/img/keynote_v2/` |
| Enrich v4 stills | `docs/films/keynote_v2_pack/screenshots/enrich_v4/` |
| Old keynote contact sheets | `docs/films/img/keynote_v2/old_sheet_*.jpg` |

What each new-method still shows, and its script beat:
1. **Living room** with cassette cool air. Comfort beats.
2. **AVITOR court** with the 500 L tank and pipe flow. `mep` 0 problems.
3. **Bathroom** with a hot rain shower and steam.
4. **Studio reveal** ("This is one machine, and we call it AVITOR", 0:38–0:47).
5. **Bungalow with a heated pool** ("Picture it at home", 1:56–2:14).
6. **Bedroom** with slot air (1:58).
7. **Kitchen** with a hot tap and steam (2:05).
8. **Cutaway** ("No gas inside your home, only water", 2:49–2:53). `mep` 0 problems.

Scene scripts are in `antigravity_method/scenes/render_*.py`. To re-render one (CPU, $0):
`blender -b --python antigravity_method/scenes/render_<name>.py -- --mode draft|final`. Each script's header gives
its size and samples. The scripts also run on bpy 5.2.2.

Audit numbers (1280×720, 48–56 spp):

| Still | Clip | Crush | Colourfulness |
|---|---|---|---|
| Living room | 0.26% | — | 57.4 |
| Court | 0.0% | — | 27.4 |
| Bathroom | 0.25% | — | 39.5 |
| Studio reveal | — | 29.2% (dark stage) | 6.8 |
| Bungalow | 0.65% | — | 43.9 |
| Bedroom | **1.52%** (over the 1% rule) | 10.4% | — |
| Kitchen | 0.77% | — | — |
| Cutaway | — | 27.0% (dark stage) | — |

## 6. Cost and frame rate (Antigravity's estimate, corrected)
Antigravity's tables are in `antigravity_method/03_GPU_CLOUD_BLUEPRINT.md`. **Its Modal numbers are about 1.5–2×
too high.** It anchored on a 720p / 16 spp rate. Our measured Modal L40S rates at 1080p are:
- $1.00–1.01 per 1,000 frames at 24–32 spp (Enrich v4);
- $2.01 per 1,000 frames at 64 spp (calibration, 13 Nov).

For a 3:20 film at 1080p, new method at 48–64 spp (about $1.5–2.0 per 1,000 frames, before heavier scenes):

| Delivery | Frames | Modal (measured basis) | Antigravity's Modal | Antigravity's 4090 / 5090 rental |
|---|---|---|---|---|
| 30 fps → 60 (RIFE) | 6,000 | **≈ $9–12** | $14.50–17.50 | $2.40–3.20 |
| native 60 fps | 12,000 | **≈ $18–24** | $28.50–34 | $4.80–6.40 |

- **45 fps:** don't. It doesn't divide into 60 Hz screens and judders. Choose native 60, or 30 → 60 with a learned
  interpolator (RIFE) tested against `minterpolate` on the slatted-timber and pipe shots. The old keynote master was
  1080p60.
- **Modal's monthly free allowance** covers part of any Modal render. A new vendor (Vast.ai / RunPod / TensorDock) is
  prepaid real money, with per-hour billing that keeps running if a job hangs. Its rental prices and benchmark scores
  have **no sources**; treat them as a proposal. Changing vendor is **Dev's decision** ("no auto billing"). The
  `CLAUDE.md` rule stands: above $2.50 per job, ask Dev first.
- **Settle it with numbers:** run a ~$0.30 calibration render of 60 frames, living room and court, through the merged
  library on Modal. Get Dev's OK if the estimate is over $2.50. This gives the real cost per frame of the new method.
- **"Render on Dev's MacBook Pro M1 Pro":** Antigravity runs in a cloud VM and cannot reach Dev's Mac. It wrote
  `antigravity_method/runners/render_on_mac.sh` (Metal GPU, 1080p).
  - The script needs **Blender.app** (or `BLENDER_BIN`). Dev's Mac has a bpy venv (`/Users/devwaghela/bpyenv`), so
    it may not have the app.
  - Its "3–4 min for 5 shots" claim is untested.
  - The 8 stills were rendered here instead (CPU, 720p).

## 7. Our analysis of Antigravity's work (fix before it becomes rules)
Full text: `docs/reviews/2026-11-26_analysis_of_antigravity.md`.
1. **It contradicts itself on frame rate.** The review says 24/30; NM-8 says native 60. Dev decides.
2. **Its crush gate (< 2%) fails its own dark-stage shots** (27–29%). It needs a stage exception that checks the
   subject region.
3. **GPU prices and scores are unsourced** and come from new vendors (see §6).
4. **Its scenes patch the library for Blender 4.2.** The repo targets bpy 5.2.2. No 4.2 shim in production
   (`new_method.py` ~line 765).
5. **AVITOR decals were cut out of `proof.jpg`.** Production must load `assets/standard/avitor/tex/`.
6. **Two parallel libraries** (`new_method.py` beside `_lib/std.py` + `arch_kit`). Merge them into one.
7. **The bungalow shot has the AVITOR beside the house,** not in its court.
8. **Magic numbers need a reason and a test:** IES 0.0025, glare mix −0.88, flow wave constants.
9. **Its scenes are 800-line one-offs.** Rooms must come from the kit + library.

Dots connected now, from looking at the stills (not yet in the brief):
- **Chilled-water pipes are bare and glossy in the court still.** A real CHW line is insulated against condensation.
  Use the `pipe_kit/style.py` jackets, with the flow pulse on the jacket or in a cut-away section.
- **The flow pulse is emissive.** Kept subtle it reads as physical. Pushed further it becomes the "neon tube" that
  `TECHNICALS.md` §6 bans. Cap the emission strength in code, with a test frame.
- **Court still:** the frosted window left of the tank renders as a flat white light box. Give it a lower exterior
  exposure or detail behind it.
- **Plan §3 scene 7 said "the real 300 L tank"**, but every build uses `hw_tank` L500_PLANT. The plan now says 500 L
  (fixed 27 Nov). The 570 L/hr line is the heating rate, not the tank size.
- **The plan's cost section (§6)** assumes 3:11 at 30→60 and 24–32 spp. Update it to §6 above when the frame rate is
  decided.

## 8. In flight and next steps
1. **Wait for Antigravity's integration** on `antigravity/new-method-standard`. When it lands, review it as an
   independent reviewer (never the builder), against this checklist:
   - one library, with old functions replaced and not kept beside the new ones;
   - `heat_haze` / `flow` / `cool_air` and the neon FX retired;
   - preflight and frame audit blocking renders, with the stage exception;
   - `light_check.py` replaced; the `std.M()` clamp in place;
   - the regulations rewritten, not stacked;
   - `docs/method/` (README, NEW_WAYS, RETIRED_PATTERNS, DONT, proofs) present;
   - the §7 points closed;
   - the proofs re-rendered on bpy 5.2.2.

   Report to Dev before merging anything into our rules.
2. **Golden room:** a living room at 1920×1080 against 2–3 real Mumbai reference photos, signed off by Dev, before any
   other room.
3. **Calibration render** (§6), then Dev chooses the frame rate and vendor.
4. **Keynote v2 production:** shot scripts in `docs/films/` → `docs/INSPECTION.md` → Dev's greenlight → proofs →
   full render → edit (original VO, word for word).

## 9. Open decisions for Dev (one list)
1. Frame rate: native 60, or 30 → 60 RIFE (not 45).
2. GPU vendor: Modal (current, free allowance) or a new rental cloud (prepaid, needs guards).
3. The two script lines: "six models" and "comprehensive" (keep word for word, or re-voice).
4. Fonts and information system: A, B, C or a mix.
5. People in the home or none.
6. BlenderKit / Sketchfab for soft goods (keys stay with Dev). Paid music.
7. Render budget, once the calibration render gives the real rate.

## 10. Standing rules (never break)
- **Product facts** are exactly as in `CLAUDE.md`:
  - "3-year warranty on the outdoor unit*" with "*Terms and conditions apply."; never "comprehensive";
  - R134a, sealed in the outdoor unit, only water inside;
  - "up to 40% less power";
  - seven models, 3–20 TR.
- **AVITOR v4 only, 1:1, never restyled. Pipes only via `mep.py`.**
- **Every film is rendered fresh.** No AI-generated video or images, no 4K upscale.
- **Modal:** ask above $2.50 per job; ask before renders over ~15 min; no auto billing; never the devwaghela44 account.
- **Secrets:** never commit credentials. The Modal token lives only in `~/.modal.toml`; the ElevenLabs key comes from
  `XI_KEY`. Keys pasted in chat are never written to files.
- **Workflow:**
  - No PRs unless asked. Push only to the working branch, never to `main`.
  - No push notifications; files go in the reply.
  - Log every decision in `docs/DECISIONS.md` (one dated line) and keep `00_LATEST_CONTEXT.md` current.
