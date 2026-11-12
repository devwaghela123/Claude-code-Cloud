# 2026-11-12 · Asset standard: assessment (discussion, nothing built)

Dev (12 Nov): the films are only about 25% better. They're still dull and amateur, with empty space, unclear indoor
units and pipes, and a "3D strategy game" camera. Every AVITOR looks different. Build one accurate AVITOR, plus the
regular-way kit (VRF / AC units and so on), as a quality standard reused in every film. Use the attached GLB for the
dimensions and shape. It is open, so we need an enclosed version, and the open one too if possible.

## Findings
- **The attached GLB is `materials/05_3d_model/chiller_original_ai_model.glb`** (byte-identical). It is an AI
  image-to-3D model:
  - one mesh, **808,651 triangles**, one material with 1k textures;
  - lighting baked into the texture, lumpy surfaces;
  - **no real-world scale** (normalized to 1 unit high).
- **Proportions are close, not exact.**
  - Its minimum-volume box is 0.375 : 0.738 : 1 (D : W : H).
  - The deck's 5 TR size, 990 × 460 × 1270 mm, gives 0.362 : 0.780 : 1. Width is about 5% off, depth about 4%.
  - Layout matches the CAD and the miniature measurements:
    - fan about 0.40 H in diameter, centred at about 0.72 H;
    - seam at about 0.44 H;
    - lower bay with the red and blue shell-and-tube vessels and two pumps.
- **The AI guessed the sides its photo didn't show.** The coil side is a flat panel. The CAD renders show a full
  finned-coil grille on the upper back. So the GLB is a reference, not the master.
- **"Open" is half-open:** the lower bay is open on the fan face and one side; the upper half is closed.
- **Every AVITOR in the films is a separate build** (8):
  - `film/lib/avitor.py` (Video 1)
  - `film/scenes/lookdev_unit.py`
  - `film/mg/src/world/models.ts` (keynote)
  - `f01/gear01.ts`
  - `f02/gear.ts`
  - `f04/plant.ts`
  - `film/models05/build_avitor.py`
  - `film/models05v2/f05v2_build.py`
  - and the machine film, which uses the GLB itself.
- **Sizes on record (deck slide 10 / tech sheet):**

  | Model | Size L × D × H (mm) |
  |---|---|
  | 3 TR | 990 × 460 × 965 |
  | 5 TR | 990 × 460 × 1270 |
  | 8 TR | 1250 × 460 × **1600 (deck) vs 1270 (tech sheet)**, a conflict |
  | 10, 12, 16, 20 TR | unknown ("on request") |

- **The CAD renders** (`materials/02_product_renders/`) come from a real CAD model. That file would be the 100% source.
- **Dullness and the game look are not only assets:**
  - grade: AgX, a low-saturation palette, dim interiors;
  - camera: wide, high overviews;
  - composition: small subjects, empty floor;
  - the x-ray pipes are thin lines.

  These need a look standard (light, grade, lens and framing rules) next to the asset standard.

## Proposal: Standard Kit v1 (one folder, every film loads from it, frozen after Dev approves)
- **AVITOR**
  - 5 TR master, closed and open (removable panels: lower front, side), from one model.
  - Sources: deck size (scale), CAD renders (shapes, coil side, panels), GLB (front and side proportions, internal
    layout).
  - Detail: bevels, seams, screws, fan guard rings, coil fins, four ports (2 blue, 2 red), wordmark, production
    stickers (stickers v2).
  - Triangle budget: hero about 150–250k, plus mid and far LODs. The 809k GLB stays as a reference only.
  - 3 TR and 8 TR from the same parts. Sizes for 10–20 TR are needed from engineering.
- **Hot-water tank** (red band, gauge, ports), standard sizes.
- **Indoor units:** ceiling cassette (4-way and 1-way) that reads clearly in frame.
- **Regular-way kit, unbranded:** VRF outdoor unit, split-AC outdoor and indoor, storage geyser, copper gas lines
  with black insulation.
- **Pipes:** insulated blue and red with cladding, clamps and valves, through `film/lib/mep.py`.
- **Phone:** iPhone-style, generic.
- **Per asset:** spec sheet (dimensions, source, triangles, materials), a studio turntable proof and a QA checklist.
  Exported to .blend (Cycles) and .glb (Remotion / three.js) from the same file.

## Open
- The CAD file (STEP / SolidWorks / any) of the unit, and the cabinet sizes for 10–20 TR (engineering).
- 8 TR height: 1600 or 1270?

Image: `docs/research/img/2026-11-12_avitor_scan_vs_cad.jpg`.
