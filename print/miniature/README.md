# AVITOR desk miniature (1:16), machine + hot-water tank on an engraved plinth

A small, quiet gift piece: AVITOR and its tank exactly as in the films, standing on a charcoal plinth engraved
"Weather changes. AVITOR doesn't." (front), "AVITOR® · SMART HYDRONIC SYSTEM" (top edge), "PATENT APPLIED" (back).
No pipes. The **glow** version is the "heart": a ₹20 LED tealight hides in the plinth and the translucent tank glows
warm, like it is full of hot water.

Size: 150 × 72 × 98 mm. Machine 65 × 31 × 82 mm, tank Ø38 × 73 mm. Source: `avitor_miniature.py` (CadQuery; edit and re-run).

## Files (`files/`)
| File | What |
|---|---|
| `AVITOR_mini_machine.stl` | the machine (fan + grille, seam, wordmark, coil grid at the back, four port caps) |
| `AVITOR_mini_tank.stl` | the tank (domed top, base ring, raised band) |
| `AVITOR_mini_plinth.stl` | the plinth, with locating pockets for the machine's feet and the tank |
| `AVITOR_mini_tank_glow.stl` + `AVITOR_mini_plinth_glow.stl` | the glow version: hollow tank (1.6 mm walls), plinth with a tealight pocket underneath |
| `AVITOR_mini_assembled.stl` | everything as one piece (one-colour print, or resin) |
| `AVITOR_miniature.step` | CAD assembly (editable in Fusion/SolidWorks/FreeCAD), coloured |
| `AVITOR_miniature.glb`, `AVITOR_miniature_glow.glb` | coloured 3D models, real size (metres), for viewers/AR/web |

All STLs are checked watertight.

## Printing (FDM, 0.4 mm nozzle)
- **Layer** 0.12–0.16 mm, 3 walls, 15% gyroid infill, no supports needed. Print each part upright as it stands.
- **Machine + tank**: matte white or ivory PLA. **Plinth**: matte black or charcoal PLA.
- **The red band** is a whole layer range: change to red filament at **53.1 mm** and back to white at **57.5 mm** (tank height).
- **Engraving + wordmark**: fill the plinth text with a gold/champagne paint pen or Rub 'n Buff and wipe the face;
  touch the raised wordmark and the four port caps (two blue, two red) with a fine paint pen.
- **Glow**: print `AVITOR_mini_tank_glow.stl` in translucent/natural PETG (or translucent orange), use
  `AVITOR_mini_plinth_glow.stl`, and drop a 38 mm warm-white LED tealight (non-flicker) into the pocket from below.
- Parts press into the plinth pockets (0.25 mm clearance); a drop of glue makes it permanent.
- **Material**: about 160–190 g PLA in all, roughly ₹300–400 of filament; ~10–14 h of printing. A resin print of
  the machine and tank gives the finest fan grille; keep the plinth FDM.

![front](preview/front_0.jpg)
![hero](preview/prev_0.jpg)
![glow](preview/glow_0.jpg)
