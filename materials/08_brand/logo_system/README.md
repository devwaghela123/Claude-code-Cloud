# Logo system: JIVO + AVITOR master vectors (21 Nov 2026)

Clean, drawn master artwork for both logos, plus every variant in PDF / EPS (CMYK), AI, SVG and PNG.
Dev asked for CorelDRAW files "all systematic, not just converted": real vectors, not traced images.

| file | what |
|---|---|
| `build_jivo.py` | JIVO from `jivo_source.png` (the only source: a photo of the old card) -> `jivo_master.json` |
| `build_avitor.py` | AVITOR from `../logos_black/AVITOR-lockup-black.svg` (an old rough trace) -> `avitor_master.json` |
| `vecclean.py`, `jgeom.py` | trace -> drawn: exact lines, snapping, polygon and curve fitting, fairing, boolean ops |
| `export.py` | all variants and formats, the logo sheets -> `out/` |
| `Save_all_as_CDR.bas` | CorelDRAW macro: every PDF in a folder -> .cdr (untested; no CorelDRAW here) |
| `README_package.txt` | the README that ships in the zip (formats, colours, how each logo was rebuilt) |
| `fonts/` | Montserrat ExtraBold (OFL) for the JIVO tagline |

Rebuild: `python build_jivo.py && python build_avitor.py && python export.py out` (needs potracer, opencv-python-headless,
skia-pathops, cairosvg, fonttools, reportlab). Native .cdr cannot be written outside CorelDRAW (closed format).
Open items: Jivo colours are sampled from a photo (confirm against a print proof); a real Jivo vector original,
if one turns up, should replace `jivo_source.png`.
