# arch_kit · v1 (25 Nov 2026)

Building parts made once as real geometry and repeated, so no building in a film is a box (Dev, 25 Nov: "make the
window, the window frames, a set of bricks and repeat them, rather than box buildings"). Code: `archkit.py`
(functions), `build.py` (every module on one row → `arch_kit.blend` + `proof.jpg`). Used by
`film/keynote_v2/home_v2.py`.

Checked first: no 3D building assets were usable. Poly Haven's free models are European/industrial (roller shutters, an
apartment façade), and there are no BlenderKit or Sketchfab keys in this environment. CC0 surface maps come from Poly
Haven and ambientCG (`assets/library/`).

| Module | Real size / build | Notes |
|---|---|---|
| `brick_module` | 3 bricks × 4 courses, 230 × 110 × 75 mm bricks (IS 1077 traditional), 10 mm joints → 0.72 × 0.34 m | stretcher bond; 4 courses (not 3) so the half bond repeats without cut bricks; per-brick tone from a face attribute; bevelled |
| `brick_wall` | the module arrayed (x, z), mortar bed 8 mm behind the brick face | snaps to whole modules |
| `wall` | any length / height, 230 mm thick, real openings (boolean) | the opening sides are the reveals; bevelled edges |
| `window` | 60 mm aluminium frame, 50 mm mullions (≤ 1.2 m panes), 8 mm glass, 70 mm set back | travertine sill 30 mm, 40 mm proud, drip slot |
| `slider` | full-height sliding doors, 45 mm stiles, two tracks, head + floor track | pull handles |
| `pivot_door` | 1.2 m timber pivot leaf, vertical grooves, steel frame, 1.3 m steel pull | |
| `coping` / `plinth` | travertine coping 40 mm with 30 mm overhangs; stone plinth 600 mm slabs, 4 mm joints | rule 5c junctions |
| `balustrade` | 12 mm glass in a base channel, 42 mm steel top rail, 1.05 m | |
| `fins` | 40 × 120 mm timber fins at 150 mm centres on steel rails | |
| `downpipe` | 100 mm rainwater pipe, 60 mm off the wall, brackets every 1.5 m, shoe | |
| `slab_edge` | cantilever slab, fascia, soffit with recessed warm downlights (spot lights) | |

Materials: CC0 plaster (Plaster001, PaintedPlaster017), travertine (Travertine009), concrete (concrete_wall_006),
timber (wood_planks); albedo inside 0.03–0.80 (rule 5c).
Known gaps: no roof types other than flat; no stair; window profiles are boxes with bevels (no extruded section).
