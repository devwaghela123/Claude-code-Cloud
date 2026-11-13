# Film 05 (Enrich) status (update at every stop)

- 2026-11-10 21:25 UTC: brief saved; resume scheduled 00:27 UTC. Next: research Enrich + install/AC numbers →
  docs/research/2026-11-10_enrich.md; then shot script docs/films/05_enrich_script.md.
- 21:45 UTC: research (docs/research/2026-11-10_enrich.md) + shot script v1 (docs/films/05_enrich_script.md) done.
  Next: (1) AVITOR + tank model in Blender (bpy) from CAD renders + miniature measurements → film/mg/public/models05/;
  (2) salon assets (Sketchfab/BlenderKit/Poly Haven) → public/models05/; (3) code film/mg/src/f05/ (world, dir, stage, type);
  (4) VO via GitHub workflow (XI_KEY); (5) proofs locally; (6) full render (local free if fast enough, else Modal forbiddenelon ≤ $8).
- 22:00 UTC: assets downloaded to film/assets/f05/raw (gitignored; re-fetch list + licences in film/models05/CREDITS_f05.txt;
  picks from film/assets/f05/candidates.jpg: wash_basin, styling_chair, hair_dryer, pedicure_chair, manicure_table, facial_bed,
  ac_outdoor, monstera, pothos, pendant (Sketchfab CC-BY glb); iphone, reception_desk, towels (BlenderKit .blend → convert
  with bpy). Water heater + styling station + ceiling unit + salon shell: model ourselves in Blender.
  AVITOR + tank: film/models05/build_avitor.py (bpy 5.2.2 venv at /home/user/bpyenv, install was running), wordmark.png made.
  Next: run build_avitor.py → film/mg/public/models05/{avitor,tank}.glb, check a still; build salon shell (build_salon.py);
  convert .blend assets; optimise all glbs (gltf-transform, Draco off, textures ≤1k webp); then code film/mg/src/f05/.
- 22:40 UTC: AVITOR + tank modelled (film/models05/out/*.glb, check still docs/films/img/05_avitor_model_v1.png). Next: build_salon.py (shell + stations + cassettes + water heater + shopfront), convert BK .blend → glb, compress all glbs (gltf-transform), then code f05.
- 2026-11-10 23:00 UTC: salon modelled (film/models05/build_salon.py → out/salon.glb, layout still docs/films/img/05_salon_layout_v1.png),
  13 bought-in models converted/compressed into film/models05/out/ (workflow copies out/*.glb → public/models05/).
  Voice job pushed (render/film05/f05_vo.json → .github/workflows/film05.yml, forbiddenelon env). Code started:
  film/mg/src/f05/world05.ts (loads models, anchors, pipes, effects, studio, plates). Next: dir05.ts, Stage05.tsx, Film05.tsx,
  f05_timeline.py (from words.json), f05_mix.py, register Film05 (60 fps) in Root.tsx; proof stills locally; full render.
- 2026-11-11 00:55 UTC: Film05 composition complete (src/f05: world05, dir05, Stage05, Film05; f05_timeline.py → 3:43,
  13,390 frames at 60 fps; f05_mix.py). Proof stills checked and fixed once (exposure/bloom, duplicate logo, mirrors,
  numbers framing, phone = on-screen iPhone-style device; the bought iPhone model carried a backdrop plane). Local render
  is ~5 s/frame (too slow: ~19 h), so the render goes to Modal (forbiddenelon). Cost test pushed: render/film05/f05_test.json
  (600 frames). Next: read test time → estimate; if full ≤ ~$7, push render/film05/f05_full.json {"stage":"render",
  "name":"f05_v1","comp":"Film05","frames":13390}; result lands in render/results/film05/f05_v1/f05_v1.mp4 (mixed).
- 01:50 UTC: Modal cost test (600 frames, old build) = $0.63 (forbiddenelon, billing check). Full film at that rate ≈ $14, so
  per-frame cost cut 57% (local benchmark, 30 frames: 207 s → 89 s): no GTAO; shadow map redrawn only when the lit world
  changes; reflection lighting only in studio shots; 3D layer rendered at 1024×576 and scaled to 720p (type stays 720p);
  container memory 24 GB. Projection ≈ $5.2. Full render pushed: render/film05/f05_v1.json → render/results/film05/f05_v1/.
- 2026-11-11 02:18 UTC: **v1 done.** render/results/film05/f05_v1/f05_v1.mp4 (3:43, 1280×720, 60 fps, Lily mixed).
  Modal (forbiddenelon, billing check): full render $2.63 + cost test $0.63 = **$3.26** of the $8 ceiling; billed $0.00;
  forbiddenelon credits used $19.86 of $30 → $10.14 left this month. devwaghela44 untouched.
  Known small things (not re-rendered, per Dev's "don't loop"): the per-1,000 sq ft plates show ceiling units floating
  over the plates; the 3–20 TR labels fade late in the lineup; the app phone overlaps the studio unit.

## v2 (11 Nov, Dev: "redo it like the examples", 720p60, split PC RTX 4060 + Modal forbiddenelon, all remaining credit)
- Approach: the whole film is one Blender Cycles scene (film/models05v2/f05v2_build.py) built the same way on the PC
  (portable Blender 5.2.2) and on the GitHub runner for Modal (bpy 5.2.2): R7-level salon (marble, walnut slats, green
  tile, round backlit mirrors, coves, flush one-way cassettes, 3D lit Enrich logo inside + on the fascia), studio sweep with
  softboxes, white-model "per 1,000 sq ft" plates, lineup. Eye-level cameras, 23 shots on the voice timeline05.
- Assets: film/models05v2/lib (22 free models, slimmed; credits CREDITS_f05v2.txt). Type layer: film/mg/src/f05/Film05T.tsx
  (transparent; pins from Blender, pins05v2.json). Render: PC jobs render/pc/*.json; Modal: render/f05v2/modal_*.json →
  .github/workflows/f05v2-modal.yml. Segments land in render/results/f05v2/.
- PC runner: `C:\Users\Jash\Downloads\avitor rendering\actions-runner\run.cmd` (Dev starts it); push step made robust.
- 11 Nov (Dev: "stop the PC, use its frames, finish on the third account"): PC stopped after 783 frames
  (render/results/f05v2/pc_collect.mp4, frames 1-783). The remaining frames (784-6000, 10001-13390) were rendered on
  Modal account 3 "projetx" by the epic-gates session (job render/f05v2/modal_rest.json: 20 spp, 10 L40S, spend guard;
  segments modal_rest_*.mp4, at most 1,500 frames each). forbiddenelon segments (64 spp) cover 6001-10000.
- **Delivered 11 Nov 12:37 UTC: `film/out/drafts/film05_v2_enrich_720p60.mp4`** (3:43, 720p60). Spoken "comprehensive"
  bleeped (audio only); the on-screen text at 3:12 and the end card still say "comprehensive" (open: redo the type layer).
- The gallant session duplicated the projetx render without knowing (~$8.7 wasted, nothing kept); see DECISIONS 11 Nov.

## v3 long film (13 Nov)
- **Delivered: `film/out/drafts/f05v3_enrich_long_720p60.mp4`** (3:23, 1280x720, 60 fps, Lily, -16.7 LUFS). Script + inspection:
  docs/films/05_enrich_v3_long.md. Render projetx $4.42 (8,773 frames, 18 spp, 10 L40S); billed $0.00; projetx ~$2.23 left this month.
- Line-up: all seven models; 10-20 TR bodies are the 8 TR scaled (real sizes not on file), marked "shown for illustration".
