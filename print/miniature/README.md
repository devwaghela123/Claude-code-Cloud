# AVITOR desk miniature (v5), machine + hot-water tank + pipes on an engraved plinth

**How the machine was made accurate:** the camera of each original CAD render (`materials/02_product_renders`,
front-closed and coil-side) was solved from the cabinet's corners (fit error 1.2 px and 1.5 px; `tools/fitcam*.py`),
which gives the cabinet's true proportions and where every feature sits:
body W : D : H = 0.70 : 0.31 : 1; panel seam at 0.46 H; fan dia 0.40 H, centre 0.72 H, 0.05 H left of centre; coil grid on
the back from 0.47 H to the lid; hose fittings on the left at 0.37 H and 0.22 H, mid-depth. The model was then built to
those numbers and checked by rendering it from the solved cameras over the CAD renders (`tools/overlay.py`,
`preview/overlay_check.png`: the red outline is the miniature).

Two red pipes run from the hot fittings into the tank; two blue pipes step out and drop into the plinth (on to the building).
Plinth engraved "Weather changes. AVITOR doesn't." (front), "AVITOR® · SMART HYDRONIC SYSTEM" (top edge), "PATENT APPLIED" (back).
The **glow** version is the "heart": a ₹20 LED tealight hides in the plinth and the translucent tank glows warm.

Size: 150 × 72 × 100 mm. Machine 57 × 25 × 83 mm, tank Ø37.5 × 73 mm, pipes Ø2.5 mm. Source: `avitor_miniature.py` (CadQuery).

![compare](preview/compare_front.jpg)

## Files (`files/`)
| File | What |
|---|---|
| `AVITOR_mini_machine_with_pipes.stl` | the machine with its four pipes attached (print upright, tree supports under the pipes) |
| `AVITOR_mini_machine.stl`, `AVITOR_mini_pipes.stl` | the machine and the pipes separately (glue the pipes into the fittings) |
| `AVITOR_mini_tank.stl` | the tank (domed top, base ring, raised band) |
| `AVITOR_mini_plinth.stl` | the plinth, with locating pockets for the machine's feet, the tank, and sockets for the blue pipes |
| `AVITOR_mini_tank_glow.stl` + `AVITOR_mini_plinth_glow.stl` | the glow version: hollow tank (1.6 mm walls), plinth with a tealight pocket underneath |
| `AVITOR_mini_ONE_PIECE.stl` | **everything fused into one solid** (plinth + machine + pipes + tank): one print, one quote |
| `AVITOR_mini_ONE_PIECE_glow.stl` | the same, glow version (hollow tank over the tealight pocket) |
| `AVITOR_mini_assembled.stl` | the parts placed together but not fused (older) |
| `AVITOR_miniature.step` | CAD assembly (editable in Fusion/SolidWorks/FreeCAD), coloured |
| `AVITOR_miniature.glb`, `AVITOR_miniature_glow.glb` | coloured 3D models, real size (metres), for viewers/AR/web |

All STLs are checked watertight.

## Printing (FDM, 0.4 mm nozzle)
- **One piece** (`ONE_PIECE`): print flat on the plinth, tree supports only under the pipes; paint the red band, the
  pipes and the engraving afterwards (a colour change would also colour the machine at that height).
- **Layer** 0.12–0.16 mm, 3 walls, 15% gyroid infill, no supports needed. Print each part upright as it stands.
- **Machine + tank**: matte white or ivory PLA. **Plinth**: matte black or charcoal PLA.
- **The red band** is a whole layer range: change to red filament at **53.1 mm** and back to white at **57.5 mm** (tank height).
- **Engraving + wordmark**: fill the plinth text with a gold/champagne paint pen or Rub 'n Buff and wipe the face;
  touch the raised wordmark with a fine paint pen; paint the pipes red and blue (or print `pipes` in two colours). The real unit carries no logo, so the machine has none.
- **Glow**: print `AVITOR_mini_tank_glow.stl` in translucent/natural PETG (or translucent orange), use
  `AVITOR_mini_plinth_glow.stl`, and drop a 38 mm warm-white LED tealight (non-flicker) into the pocket from below.
- Parts press into the plinth pockets (0.25 mm clearance); a drop of glue makes it permanent.
- **Material**: about 150–180 g PLA in all, roughly ₹300–400 of filament; ~10–14 h of printing. A resin print of
  the machine and tank gives the finest fan grille; keep the plinth FDM.

![hero](preview/prev_0.jpg)
![front](preview/prev_2.jpg)
![back](preview/prev_1.jpg)
![glow](preview/glow_0.jpg)
