# AVITOR stickers v3: logo on the outdoor unit (1 Dec 2026)

Mock-ups on the real machine (`assets/standard/avitor`, `5tr_closed` body at 1:1) at true sticker size.
Each mock-up uses one or two brand marks at most. The machine's functional labels stay on:
CHW / HW supply and return (inlet / outlet), the danger label and the rating plate.

## Rules (Dev, 1 Dec)
- **On the front, marks go only at the top right**, never on the lower panel ("belly").
- **No ® or ™ marks** on any sticker.
- Sizes: **6x6 in** (152.4 × 152.4 mm) and **4x6 in** (152.4 mm long × 101.6 mm tall) for the A symbol and the seal.
  The **AVITOR wordmark is bigger: 10 × 4 in** (254 × 101.6 mm; the letters run 9.6 in long), and the **lockup is 8 × 8 in**.
  At 6 in the wordmark read too small at the top right (Dev, 1 Dec).
- Don't over-brand the machine: at most one front mark, plus one mark on the back or side.

## The three options
| Option | Front (top right) | Back / side | Shots |
|---|---|---|---|
| **A**: AVITOR only | AVITOR 10x4 in or lockup 8x8 in | none | 01, 02, 10, 11 |
| **B**: AVITOR front + A back | AVITOR 10x4 in | A 6x6 or 4x6 on the back lower panel, top right as seen from behind (clear of the rating plate) | 03, 04, 12 |
| **C**: A symbol only | A 6x6 or 4x6 | none | 05, 06, 15, 16 |
| Energy-saving seal (add-on) | — | seal 6 in or 4 in on the right side panel, upper middle | 07, 08, 13, 17 |
| Inlet / outlet labels | — | left side (already on the machine) | 09, 14 |

## Placement (sticker centre, measured from the unit's centre line and from the floor)
- Front top right: A symbol 300 mm right of centre, 1270 mm up. AVITOR 10x4: 283 mm right, 1330 mm up. Lockup 8x8: 290 mm right,
  1270 mm up. All of them clear the fan and the vent slots.
- Back: 290 mm from centre toward the right as seen from behind, 540 mm up (4x6: 570 mm). This sits on the lower panel, under the coil guard.
- Right side: centred front to back, 1050 mm up (4-inch seal 1080 mm).

## Files
- `art/`: sticker art, PNG, 300 dpi at final size, transparent background, ® removed.
- `print/`: print-ready PDFs at 100 %, each with 3 mm bleed and a magenta `CutContour` line (3 mm corner radius).
  `proof_sheet_A3_100pc.pdf` shows every sticker at true size. Print it with no scaling and check with a ruler.
- `mockups/01–17.jpg`: renders at 1500 × 1000. `board_options.jpg` (01–09) and `board_closeups.jpg` (10–17).
- Scripts:
  - `mockup.py`: renders the shots locally on CPU (Blender bpy, Cycles AgX), about 15 min, $0.
    Use `SHOTS=01,10 RES=0.5` for a quick test.
  - `make_print.py`: builds the PDFs.
  - `make_board.py`: builds the boards.

## Material (recommendation)
- Outdoor-grade clear cast vinyl (5–7 year), printed with white underprint, UV-resistant gloss or satin laminate.
- Cut to the rectangle. On the light-grey panel the clear edge almost disappears, so it reads like a die-cut logo
  (as in the renders).
- Apply to a clean, dry panel, above 10 °C, and keep it off the fan guard, the coil guard and the vent slots.

## Open items
- `print/stickers_v2` W01 says "3-year **comprehensive** warranty". That wording is banned (Dev, 12 Nov). It has to read
  "3-year warranty on the outdoor unit*" with "*Terms and conditions apply." before that sticker is printed.
