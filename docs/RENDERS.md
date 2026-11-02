# How we make the AVITOR films, 3D renders and print pieces

Rules first (also in `CLAUDE.md`): use Modal GPUs if a render costs ≤ US$2.50, ask above that with a CPU alternative;
ask before any render over ~15 minutes; if the Modal token has expired, **stop and ask** (no silent slow local fallback);
report spend after each job; never commit credentials.

## Tools and environments
- **Blender via Python `bpy`** (no GUI). Scenes for Video 1 use `bpy==5.2.2` (Cycles). The machine film uses `bpy==4.2.0`.
  Locally: `python3 -m venv bpyenv && bpyenv/bin/pip install bpy==5.2.2` (needs Python 3.13; ~2 GB). Run scripts as
  `bpyenv/bin/python film/scenes/rooftop.py -- day out.blend`.
- **Modal** (cloud GPUs/CPUs): `pip install modal`, then `modal token set --token-id … --token-secret … --profile=<name>` and
  `modal profile activate <name>`. The token lives only in `~/.modal.toml`; Dev supplies it each new environment.
  Keep a spend limit on the Modal workspace.
- **Remotion 4 + three.js** (Node 22) for the keynote: `cd film/mg && npm ci`.
- **ffmpeg**, **Playwright + Chromium** (stills, print PDFs), **PIL/numpy/opencv**, **pymupdf** (PDF merge/preview),
  **faster-whisper** (word timestamps), **rembg/GrabCut** (cutouts).
- Asset keys: `BLENDERKIT_API_KEY` (free account, don't abuse), Sketchfab token, `XI_KEY` for ElevenLabs. Ask Dev; never commit.

## Video 1: the 3D film (photoreal, 30 fps, 1280×720)
1. **Assets:** `ASSETS=<dir> python film/tools/fetch_assets.py ph_model|ph_tex|ph_hdri <id> <res>` (Poly Haven, CC0) or
   `bk <assetBaseId>` (BlenderKit). What we used (all listed in `film/CREDITS.md`):
   - models: ArmChair_01, CoffeeTable_01, Sofa_01, Television_01, calathea_orbifolia_01, ceramic_vase_02, decorative_book_set_01,
     fern_02, food_pomegranate_01, mid_century_lounge_chair, modern_arm_chair_01, modern_ceiling_lamp_01, pachira_aquatica_01,
     planter_box_01, potted_plant_01/02/04, shrub_02, side_table_01, sofa_02, standing_picture_frame_01, throw_pillows_01,
     wooden_bowl_01, wooden_cutting_board, wooden_stool_01
   - textures: brown_planks_05, concrete_floor_02, concrete_floor_worn_001, damaged_plaster, grey_plaster_02, laminate_floor_02,
     marble_01, metal_plate, painted_plaster_wall, terrazzo_tiles, wood_floor_deck
   - HDRIs: kloofendal_43d_clear_puresky_4k, qwantani_dusk_2_puresky_4k, qwantani_late_afternoon_puresky_4k, sunset_jhbcentral_8k
   - BlenderKit: Black shower system, Modern Persian Rug, Modern Sofa – White, Pack of 3 Folded Towels, Palm Tree Medium Dense,
     Shower Corner / Shower Cabinet, Weymouth Kitchen Faucet
2. **Build the scenes** (each script writes a packed .blend; every shot is a camera bound to a timeline marker):
   - `film/scenes/rooftop.py -- <day|dusk> <out.blend>` (env `ASSETS`, `AVITOR_LOGO_SVG`, optional `SUN_ROT`) — unit, tank, stand, pipes, Mumbai roof
   - `film/scenes/interior.py -- <out.blend>` (env `ASSETS`, `PHONE_SCREEN`) — living room + kitchen, ceiling cassettes, 7:42 PM
   - `film/scenes/problem.py -- <out.blend>` — "the hard way": wall AC blowing heat, geyser coil
   - `film/scenes/clipA_terrace.py`, `clipB_bath.py` (proof clips), `lookdev_unit.py` (studio look-dev)
   - The AVITOR unit, tank, stand and pipes are procedural: `film/lib/avitor.py`; helpers `film/lib/kit.py`; camera moves `film/lib/shots.py`.
   The built .blend files are 250–440 MB (over GitHub's 100 MB limit), so they are **not in the repo**: rebuild them from these scripts.
3. **Render on Modal GPUs:** `modal volume put avitor-scenes roof_day30.blend /roof_day30.blend`, then
   `modal run film/tools/modal_render.py --blend roof_day30.blend --frames 1-1080 --outdir frames30/roof_day --chunk 60`
   (L40S, max 8 containers, hard timeout, 2 s scale-down). Local preview: `film/tools/preview.py`.
4. **Edit:** `film/edit/edit.py <frames_root> <gfx_dir> <font_dir> <out.mp4>` — plates + Apple-style motion graphics + type
   (`film/tools/type_overlay.py`) + film look. Audio: `film/edit/mix.py` (VO on the timeline, music ducked).
5. **Voice:** lines in `film/edit/vo_lines.py`. Video 1 voice = Orpheus TTS 3B "zoe" on Modal (`film/tools/tts/`: `tts_app.py`,
   `select.py`, `post.py`). ElevenLabs re-voicing: `film/edit/el_lines.py`, `el_keynote.py`.
   **Fix needed:** VO v13 says "Five models, 3 to 16 tons" → six models, 3–20 TR.
6. Music: "Heat Waves" instrumental supplied by Jivo — **licence not cleared**; not in the repo.

## Video 2: the keynote (stylised 3D, 60 fps, 1080p)
- Source `film/mg/` (Remotion + react-three-fiber). One procedural world: cutaway home, unit, tank, flows, particles, city typologies,
  extruded SF Pro numerals. Lines: `film/edit/mg_lines.py`; on-screen text in `film/mg/src/Keynote.tsx`.
- Timing: `film/mg/tools_words.py` (faster-whisper word timestamps) → `tools_timeline.py` writes `src/timeline.json`.
- Render: `cd film/mg && npx remotion bundle src/index.ts --out-dir build`, then
  `modal run film/tools/modal_remotion.py --comp Keynote --frames 9612 --out ../mg/out/keynote.mp4 --chunk 600`
  (CPU fan-out, ~20 min, ~US$2 per full video; the GPU path still needs a one-time test).
- Re-cuts: render only changed ranges and splice frame-exactly (`tools_splice.py`); topic timers are a separate alpha layer
  (`src/Timer.tsx`). Sound design generated (`tools_sound.py`), no licensed music. Voice: ElevenLabs "Lily", eleven_v4
  (free plan is non-commercial: upgrade before public use). "Geyser" is voiced from the spelling "geezer".

## The 30-second machine film (cutaway of the real unit)
Source model: `materials/05_3d_model/chiller_original_ai_model.glb` (AI 3D model Dev supplied) + cleaned textures.
Pipeline in `film/machine/` (see `INFO.md` for the shot list and captions):
`axes.py` → `align.py` (straighten the scan → `chiller_aligned.blend`) → `masks.py`, `panel_mask.py`, `clean_tex.py` (white powder
coat, no rust; same UVs) → `build_scene.py <work_dir>` (lab, internals, flows, camera → `machine_scene.blend` + `anchors.json`)
→ `modal_blender.py --work <dir> --out film.mp4 --frames 1-900 --chunk 90` (L4 GPUs, Blender 4.2 OptiX) → `finish.sh` (tag overlay +
`sound.py`, -16 LUFS). Stills: `materials/06_machine_film_stills/`. Note: the film tags a "4-way valve"; the BOMs don't list one
(the patent does) — see `docs/MACHINE.md` §4.

## Outputs in the repo
`film/out/`: AVITOR_film_720p30.mp4 (Video 1), AVITOR_keynote_FINAL_1080p60.mp4 (Video 2), AVITOR_machine_720p30.mp4,
previews, proof clips. The post-processed keynote master (200 MB) is over GitHub's limit and isn't committed.
Raw frames for print stills: re-render at print size (≈3× the 1280 px frames) when a brochure goes to print.

## Print pieces
- Business cards: `print/cards/card.py` (ReportLab, CMYK) → PDF; `editable/spec.py` + `build_pptx.js` → editable PPTX.
  QR per person → `https://contacts-page-rho.vercel.app/<firstname>`. Contact site: `print/cards/contact_page/build.py` → `site/`,
  copy into the `devwaghela123/contacts-page` repo (main) — Vercel auto-deploys. Crawler blocking documented in its README.
  Full rebuild: `python card.py && python editable/spec.py && node editable/build_pptx.js && python contact_page/build.py`.
- Stickers: `print/stickers/` (CMYK inks, CutContour die lines; Archivo + Inter fonts in `print/stickers/fonts/`).
- Brochures / gift inserts: `print/brochure/` (HTML drawn at a fixed px-per-mm, screenshotted with Playwright for review;
  printer PDFs via `avitor_pull_print.html` + `make_pull_print.js`). Brief and Dev's likes/dislikes: `print/brochure/BRIEF.md`.
- Brand: logos in `materials/08_brand/` (use no delta symbol; wordmark only). Fonts: SF Pro Display (Jivo's, in
  `context/Archive.zip` → `05_brand/font`), Archivo + Inter (OFL), Fraunces (OFL) for serif.

## Devices (2 Nov 2026)
- **Dev's laptop** (Ryzen 5 5500U, 6 cores, integrated Radeon, 16 GB RAM, 512 GB SSD, Windows): good for driving Modal,
  ElevenLabs, AI-video sites, editing and Remotion previews. Not for Blender/Cycles (no supported GPU; CPU frames take
  minutes, a 100 s film would take days) or full Remotion renders of a whole film (hours, thermal throttling).
- **1080p on the laptop:** keynote-style (Remotion) film yes, slowly: roughly 1–3 s a frame, so a 100 s film at 30 fps
  is ~1–2.5 hours (double at 60 fps); measure with a 10 s test first. Blender photoreal: no (CPU only, days).
- **Heavy renders:** Modal (≤ US$2.50 per job without asking) or the friend's RTX 4060 PC for Blender (OptiX).

## Rendering on Dev's laptop (2 Nov 2026)
- This cloud session can't reach the laptop (AnyDesk is for Dev only; Remote Control folders attach only from Mac/Linux).
- Way to render there: run **Claude Code on the laptop itself** (Claude desktop app, or `claude` in a terminal in the
  cloned repo). That local session runs the render scripts; this one plans and writes them. GitHub is the hand-off.
- Laptop setup: Git, Node 22, Python 3, ffmpeg; clone `devwaghela123/Claude-code-Cloud`, branch `claude/epic-gates-sf5b58`.
- AnyDesk for Dev's own remote use: "Full access" profile + unattended access with a strong password and 2FA,
  restricted to his own AnyDesk ID.
