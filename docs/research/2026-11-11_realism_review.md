# Film 05 v1 review + what's possible (11 Nov 2026)

Dev: v1 is a first draft, not production: dull, crammed, Enrich logo unclear, assets weak, flicker, white noise on cooling lines.
Board (private artifact): https://claude.ai/artifact/8BggXwzeUMVTY6NVbG7tbT · files: `docs/research/realism_board/`.

## Faults, measured (F1–F7 on the board)
- **Flicker** (frame-to-frame 2nd-derivative analysis of f05_v1.mp4): (1) edge crawl on thin geometry: the EffectComposer
  chain has no anti-aliasing and the 3D layer is 1024×576; (2) the fan strobes at 60 fps; (3) the "air" = hundreds of white
  sprites blinking = the white noise Dev saw. Studio "gas" shot shimmers continuously (median 2.5).
- **Dull**: no global illumination (light never bounces), one colour per surface, mirrors/glass reflect nothing.
- **Crammed**: one high dollhouse camera for most of the film; ceiling units float as white boxes; pins + pipes + titles stacked.
- **Brand**: Enrich sign only small and oblique; never a hero shot. **Numbers scene**: plates read as debris.

## What's possible (R1–R23 on the board)
- Real-time WebGL with **baked lighting** looks real (Sketchfab top interiors R1–R6, e.g. "White Modern Living Room",
  dylanheyes, CC-BY, 80k triangles). Same engine class as ours: light is baked into textures in Blender, played back cheaply.
- Offline path tracing (Blender Cycles; BlenderKit scenes R7–R14, e.g. "Beauty Center", Felipe de Melo, paid) is the top end.
- Single assets at the right level: R15 salon station (Hollywood mirror), R16 backwash, R17 heat pump, R18 water heater (free).
- Free AI 3D (Hugging Face, by likes/downloads, 11 Nov 2026): microsoft/TRELLIS.2-4B (MIT, Dec 2025), tencent/Hunyuan3D-2.1
  (Tencent community licence, PBR; not EU/UK/KR), tencent/HY-World-2.0 (worlds, May 2026), speridlabs/idol (Apache-2.0,
  image → Gaussian splat, Oct 2026). Props only; not for AVITOR. A live TRELLIS.2 test on our CAD render was blocked
  (uploads a confidential render to a public demo): needs Dev's OK.
- Free sources ranked: Poly Haven (CC0), Sketchfab CC-BY downloadable, BlenderKit free tier (scenes mostly paid),
  ambientCG (CC0 materials), Fab Megascans (manual, per-asset licence), HF generators.

## Routes (for discussion, nothing built)
1. **Bake GI lightmaps in Blender, play back in our three.js engine** (the R1–R6 method): realism jump at today's cost.
2. **Cycles plates + Remotion type** (the Video 1 method, R7–R14 look): Modal L40S measured $0.00075 per 720p frame
   (Nov 4); 13,390 frames at 60 fps ≈ $10, at 30 fps ≈ $5 (estimate; spp/denoise dependent).
Either way: eye-level cameras, set dressing, AA, no sprite "air", an Enrich storefront hero shot.
