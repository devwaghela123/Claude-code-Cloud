# AVITOR films: sources and licences

- Video 1 (3D film, 30 fps): Blender 5.2 (Cycles on Modal L40S GPUs), Python/PIL, ffmpeg.
- Video 2 (keynote, 60 fps): Remotion 4 + three.js. One procedural 3D world (cutaway home, AVITOR unit, tank, flows,
  particles, city typologies, SF Pro numerals extruded with opentype.js), selective bloom, visuals timed to word timestamps
  (faster-whisper). No photos or deck images; only the official AVITOR logo SVGs. Rendered on Modal CPU containers
  (`tools/modal_remotion.py`). Source in `mg/`.
- Voice-over (both videos): Orpheus TTS 3B (Canopy Labs, open weights, Apache-2.0 code / Llama-based weights), voice "zoe",
  run on Modal; picked by a bake-off against Chatterbox and other Orpheus voices on UTMOS naturalness, Whisper accuracy
  and pitch movement. Scripts: `edit/vo_lines.py` (Video 1), `edit/mg_lines.py` (Video 2).
- Music (both videos): "Heat Waves" (instrumental), Glass Animals, supplied by Jivo; licence to be cleared by Jivo
  (sync + master) before any public use. Video 1 is offset so the drop lands on the reveal; Video 2 is an edit cut to
  the story (`mg/tools_mix.py`).
- Poly Haven (CC0): skies qwantani_late_afternoon_puresky, kloofendal_43d_clear_puresky, qwantani_dusk_2_puresky, sunset_jhbcentral; textures
  concrete_floor_02, concrete_floor_worn_001, grey_plaster_02, painted_plaster_wall, damaged_plaster, marble_01,
  laminate_floor_02; models pachira_aquatica_01, potted_plant_01/02, mid_century_lounge_chair, modern_arm_chair_01,
  side_table_01, ceramic_vase_02, wooden_bowl_01, food_pomegranate_01, wooden_cutting_board, modern_ceiling_lamp_01,
  standing_picture_frame_01.
- BlenderKit: Palm Tree Medium Dense (CC0); Modern Sofa – White, Weymouth Kitchen Faucet, Modern Persian Rug (royalty-free).
- Brand: official AVITOR SVG logos and SF Pro Display supplied by Jivo; deck textures and segment photos from the final deck.
