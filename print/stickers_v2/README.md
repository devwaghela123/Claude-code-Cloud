# AVITOR sticker system v2 (10 Nov 2026)

8 families × 27 stickers (brand, marketing, functional), print-ready at 100 %, plus 20 brand fonts.

**Files (`out/`)**
- `AVITOR_stickers_v2_master.pdf`: cover → legibility rule and size table → placement on the outdoor unit → each family
  (overview + every sticker at 100 % with 3 mm bleed, crop marks, `CutContour` die line) → fonts for the brand.
- `AVITOR_stickers_v2_CorelDRAW.zip`: one folder per family: the family PDF + one EPS and one SVG per sticker.
  CorelDRAW opens all three (File › Open the PDF, or Import the EPS/SVG). Text is already converted to curves, so no font is substituted.
- `legibility.csv`: every text line, its cap height, the distance it is read from, and pass/fail.
- `preview/`: one JPG per family + the legibility, placement and fonts pages.

**The size rule (the fix for "too small in print")**
Cap height ≥ reading distance ÷ 150, never below 3.0 mm (≈ 12 pt). Normal 6/6 vision resolves ≈ distance ÷ 688, so this is
≈ 4.6×: readable for weak or uncorrected eyesight. `build.py` stops if any line fails. The October drafts went down to
1.7–2.1 mm caps (6.8–8.5 pt); the smallest text here is 3.2 mm (footnotes, read at hand distance).

**Families:** F1 Blue Hour · F2 Porcelain · F3 Machined Plate · F4 Thermal · F5 Signal · F6 Terracotta (bilingual) ·
F7 Instrument · F8 Editorial Brutalism (the one experiment).

**Fixed across families (on purpose):** safety labels use ANSI/ISO layout and hazard colours (DANGER red, WARNING orange,
CAUTION yellow, NOTICE blue; yellow triangle symbols) with Hindi signal words and messages. Pipe markers use IS 2379 colours
(chilled water: sea green + black + canary yellow, 4 : 1; domestic hot water: sea green + light grey), the IS 2379 arrow,
and go on the insulation after it is finished (installation pack: "identification / flow direction", "identification tagging
after insulation"). Families change type, frame, shape and motif, not the safety code.

**Content rules:** wordmark only (no delta symbol). 3-year comprehensive warranty* is its own sticker (W01) [**1 Dec: "comprehensive" is banned; reword W01 to "3-year warranty on the outdoor unit*" + "*Terms and conditions apply." before printing**], outdoor unit only,
with a star. Numbers: 16 / 30 / 7 / 55 °C, up to 40 % less power* vs a separate AC + geyser, patent applied, office numbers
+91 98201 12340 / +91 91526 13999, jivoscs.com.

**Left blank on purpose (no verified data):** rating-plate values (model, capacities, supply V/ph/Hz, refrigerant and charge,
manufacturer) are fill-in fields; refrigerant is R410A on the tech sheet but R407C in the 30 Apr BOM. Sticker positions are a
proposal to confirm on the production unit.

**About .CDR:** a native .cdr could not be produced here: the only open-source writer (sK1 UniConvertor) needs building and
running third-party code, which this session blocked, and its "CDR" export actually writes Corel's older CMX format. The
PDF/EPS/SVG open directly in CorelDRAW; the printer can save them as .cdr in one step.

**Rebuild:** `python build.py` (needs reportlab, uharfbuzz, fonttools, pymupdf, poppler `pdftops`). Fonts are in `fonts/` (all SIL OFL).

## On the machine (`mockup/`)
`mockup/out/AVITOR_stickers_on_machine_8_families.pdf` (+ one JPG per family): the stickers on the original closed CAD
renders, real size, projected through the camera solved from each render and lit by the render's shading.
Only what a production unit carries: wordmark plate, 3-year warranty ★, fan warning, connection labels (new C01–C04:
IS 2379 strip + IN/OUT), hot-water caution; keep clear, electrical danger, service numbers, rating plate, refrigerant caution.
Marketing stickers (promise, numbers, 40 %, only water, patent seal) belong on packaging, showroom and brochures, and pipe
markers on the site pipework; on the machine they made it look like a toy (Dev, 10 Nov). Rebuild: `python mockup/mockup.py mockup/out`.
`glb/build_machine.py` is the first 3D attempt (rejected as unrealistic); `glb/tex/` holds the sticker textures used by the mock-ups.
