# AVITOR stickers — 5 drafts for a 3 ft × 3 ft surface

Every sticker is at least 5 × 5 in. Files in `out/`:

| Draft | Idea | Stickers |
|---|---|---|
| 1 Midnight | Navy stickers, glowing red/blue flow arrows — matches the keynote film | 13 |
| 2 Gallery | White, Apple-clean: hairline gradient arrows, rounded pills and circles | 13 |
| 3 Arrowforms | The stickers *are* arrows: die-cut arrow shapes, a cool/hot loop, hexagons | 11 |
| 4 Journey Tiles | Nine 11 in tiles; laid 1 in apart they form one continuous cool→hot flow line through AVITOR | 9 |
| 5 Spec Plate | Industrial: pipe-marker bands with chevrons, machine data plate, hazard-striped keep-clear | 10 |

## Print specs (each PDF)
- Page 1: placement guide, 36 × 36 in panel at 100 % (dashed grid = 6 in).
- One page per sticker at 100 %: artwork to **0.125 in bleed**, die line as spot colour **`CutContour`** (overprint), crop marks, slug line.
- Colours are CMYK; fonts embedded; everything vector.

## Typography
- **Archivo** (semi-expanded ExtraBold / SemiBold) for headlines, numbers and tracked uppercase labels — its wide, engineered
  forms echo the AVITOR wordmark and read like equipment signage.
- **Inter** for anything under ~14 pt (fine print, notes) — built to stay crisp small.
- Both are SIL Open Font License fonts (free for commercial print); the TTFs ship in `fonts/`.
- Recommended: printable white vinyl (outdoor, UV-laminated, matte or gloss), kiss-cut / die-cut on `CutContour`.

## Rebuild
```
python make.py out        # needs reportlab + pymupdf; fonts read from ./fonts
```
