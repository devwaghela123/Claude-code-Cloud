# AVITOR films: sources and licences

- Video 1 (3D film, 30 fps): Blender 5.2 (Cycles on Modal L40S GPUs), Python/PIL, ffmpeg.
- Video 2 (keynote, 60 fps): Remotion 4 + three.js. One procedural 3D world (cutaway home, AVITOR unit, tank, flows,
  particles, city typologies, SF Pro numerals extruded with opentype.js), selective bloom, visuals timed to word timestamps
  (faster-whisper). No photos or deck images; only the official AVITOR logo SVGs. Rendered on Modal CPU containers
  (`tools/modal_remotion.py`). Source in `mg/`.
  v3 re-cut: only the changed sections were re-rendered (locally) and spliced frame-exactly into v2 (`mg/tools_timeline.py`,
  `mg/tools_splice.py`, which traces every frame back to the render it came from); v4 re-cut the home scene the same way.
  Topic countdowns are a separate alpha layer (`mg/src/Timer.tsx`). "Geyser" is voiced from the spelling "geezer" (gee-zer).
- Voice-over: Video 1 — Orpheus TTS 3B, voice "zoe" (open weights, run on Modal). Video 2 (keynote) — ElevenLabs
  "Lily" (British), model eleven_v4, natural speed (Jivo's account; free plan is non-commercial — upgrade before public use).
  Scripts: `edit/vo_lines.py` (Video 1), `edit/mg_lines.py` (Video 2; how-it-works and safe-mode lines removed).
- Music: Video 1 — "Heat Waves" (instrumental), Glass Animals, supplied by Jivo (licence to be cleared). Video 2 — no music;
  sound design generated in `mg/tools_sound.py` (filtered noise whooshes, sine swells), nothing licensed.
- Video 2 look: blue-hour palette (deep navy, warm horizon band, warm interiors) — procedural textures in `mg/src/world/tex.ts`.
- Poly Haven (CC0): skies qwantani_late_afternoon_puresky, kloofendal_43d_clear_puresky, qwantani_dusk_2_puresky, sunset_jhbcentral; textures
  concrete_floor_02, concrete_floor_worn_001, grey_plaster_02, painted_plaster_wall, damaged_plaster, marble_01,
  laminate_floor_02; models pachira_aquatica_01, potted_plant_01/02, mid_century_lounge_chair, modern_arm_chair_01,
  side_table_01, ceramic_vase_02, wooden_bowl_01, food_pomegranate_01, wooden_cutting_board, modern_ceiling_lamp_01,
  standing_picture_frame_01.
- BlenderKit: Palm Tree Medium Dense (CC0); Modern Sofa – White, Weymouth Kitchen Faucet, Modern Persian Rug (royalty-free).
- Brand: official AVITOR SVG logos and SF Pro Display supplied by Jivo; deck textures and segment photos from the final deck.

## set_salon v2 fill (12 Nov 2026): Poly Haven, CC0 (no attribution required; listed for the record)
potted_plant_01, potted_plant_02, potted_plant_04, ceramic_vase_01, ceramic_vase_02, ceramic_vase_03, brass_vase_03,
book_encyclopedia_set_01, hanging_picture_frame_01, hanging_picture_frame_02, standing_picture_frame_01,
modern_coffee_table_01, wicker_basket_01, wall_clock, modern_ceiling_lamp_01 (polyhaven.com/models), HDRI
kloofendal_48d_partly_cloudy_puresky (polyhaven.com/hdris). Slimmed to 1k textures: assets/library/polyhaven/.
