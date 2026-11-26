# 2026-11-26 · Our analysis of Antigravity's review and new method

Inputs: `docs/reviews/2026-11-26_method_review.md` (15 flaws), `antigravity_method/` (methodology, rules mapping,
GPU blueprint, `lib/new_method.py`, 8 scenes), the 8 stills rendered here from its branch
(`docs/films/img/antigravity_renders_720p/`, 1280 × 720, CPU, audits below). Dev: "results are amazing".

## What it got right (checked against the repo, not taken on trust)
| Finding | Checked | Verdict |
|---|---|---|
| Albedo collapse: dark 1K map × dark tint | `white_plaster_02` mean sRGB 141.7/135.3/122.4 → linear ~0.24 → × tint = **0.14–0.21** (real plaster ~0.70) | **True.** The single biggest cause of the "brown bunker" interiors. |
| Window glass blocks daylight | `kit_glass` = Principled transmission 1.0; `concepts.py` sets `caustics_refractive = False` | **True.** No sun or sky enters our rooms. |
| UV-less boxes + tangent normal maps; flat roughness | `archkit.box()` makes no UVs; roughness maps have tiny spread | **True.** |
| 98.8% of assets have no image textures; proofs too small to judge | proofs put 3 variants in a 720 px tile | **True.** Explains why "approved" assets look like plastic. |
| Geometry bugs in my concept frames (black Z-fighting floor, black corner stripe, floating nightstand, sky in the bathroom mirror, screen bars over the AVITOR, lamp merged into sofa) | coplanar `Living_Floor` / `Plinth_Core` at 0.45; bed rotated off its wall; no bathroom front wall | **True — my mistakes.** I called the frames "a little dim" and missed them: the builder judged its own work. |
| 2D flow effects are naive (`heat_haze`, `flow`, `cool_air`), FX assets are neon dioramas, mep AOVs unused | code read | **True.** |
| 30 → 60 fps `minterpolate`, motion blur off, 24–32 spp wax, three lossy 8-bit generations | code + measured boiling 0.44–0.86 (rule < 0.30) | **True.** |
| BlenderKit / Sketchfab tested on 10 Nov | `DECISIONS.md` line 145 | **True** (keys stay with Dev). |

## Where its work is wrong, risky or unfinished (fix before it becomes rules)
1. **It contradicts itself on frame rate.** The review says "drop 60 fps, deliver native 24 or 30 fps with motion blur";
   `02_REGULATIONS_AND_MAPPING.md` NM-8 says "deliver 60 fps native or 30 → 60 via RIFE". One answer is needed (Dev's
   call); until then neither goes into the rules.
2. **Its own gate fails its own frames.** NM-7 requires crushed blacks < 2%; the studio reveal and cutaway measure
   27–29% crushed (dark stage). The gate needs a stage exception (subject-region checks instead of whole-frame).
3. **Unverified numbers presented as verified.** `03_GPU_CLOUD_BLUEPRINT.md` lists "verified Nov 2026" GPU rental rates
   and benchmark scores without sources. Vast.ai / RunPod are new vendors with prepaid / per-hour billing (Dev: no auto
   billing; Modal is the only approved cloud). Treat as a proposal, not a rule.
4. **Blender version drift.** Its scenes ran on Blender 4.2.4 and patch `std` for 4.2; the repo targets bpy 5.2.2. The
   scenes did run here on 5.2.2 (all 8 rendered), but the patch layer must not leak into production code.
5. **AVITOR decals extracted from `proof.jpg`** (low-res) because the slim branch lacked `assets/standard/avitor/tex/`.
   Production must load the real decal PNGs from the asset (rule 7b).
6. **Two parallel material systems.** `antigravity_method/lib/new_method.py` duplicates `_lib/std.py` + `arch_kit`.
   Left as is, agents will mix old and new. The new method has to be merged into the shared library, and the old
   functions replaced, not kept beside them.
7. **The bungalow shot keeps the AVITOR beside the house**, not in its own court (Dev, 26 Nov).
8. **Magic numbers to document**: IES strength 0.0025 (depends on the file's candela), glare mix −0.88, flow wave
   constants. Each needs a one-line reason and a test.
9. **Its scenes are hand-built one-offs** (each `render_*.py` builds its room inline). To scale, rooms must come from
   the kit + library with the new materials, not 800-line scene scripts.

## Rendered here (1280 × 720, 48–56 spp, CPU) — its own audit lines
living p2 2.4, clip 0.26%, C 57.4 · court clip 0.0%, C 27.4, mep 0 problems · bathroom clip 0.25%, C 39.5 ·
studio reveal crush 29.2%, C 6.8 · bungalow clip 0.65%, C 43.9 · bedroom clip 1.52% (over the 1% rule), crush 10.4% ·
kitchen clip 0.77% · cutaway crush 27.0%, mep 0 problems.

## Bottom line
The diagnosis is right and the look is a real step up. Before it becomes the standard: one frame-rate answer, a gate
that handles dark stages, the new method merged into the shared library (no second system), real decals, the AVITOR in
its court, and every number sourced or tested.
