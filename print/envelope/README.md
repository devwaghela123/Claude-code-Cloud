# Jivo + AVITOR envelopes (documents and cheques)

Rebuild with `python envelope.py`. It writes everything to `out/`.

| File | What |
|---|---|
| `out/avitor_envelope_DL.pdf` | DL 220 × 110 mm, for cheques and A4 folded in three. Pages: 1 front · 2 back (flap side) · 3 inside security tint · 4 UV plate front · 5 UV plate back |
| `out/avitor_envelope_C4.pdf` | C4 229 × 324 mm, for A4 flat. Same five pages |
| `out/avitor_envelope_DL_flat.pdf` | DL wallet envelope as a flat die layout: magenta = cut (CutContour), dashed = fold |
| `out/avitor_envelope_mockup.jpg` · `out/avitor_envelope_DL_daylight_vs_UV.jpg` | previews (the UV look is a simulation) |

**For the printer:**
- Every page has 3 mm bleed and crop marks. It's CMYK and vector, apart from the Jivo logo, which is a 1428 px PNG.
- **Jivo logo:** `jivo_logo.png` was cut out from the image Dev sent (570 px wide). It holds up at the printed size, but ask Jivo for the vector (AI / SVG / PDF) and swap it in for the sharpest edges.
- **Inside security tint (page 3):** print it on the inner face only. It stops cheques and documents being read through the paper against the light.
- **Microtext:** along the front, just above the red | blue bar, "WEATHER CHANGES. AVITOR DOESN'T." is set at 1.3 pt. It reads as a fine rule, and under a loupe it reads as the line. It needs offset print quality; digital print may fill it in.
- **The easter egg (pages 4–5):** the deliberately cheeky part.
  - It prints in **invisible UV-fluorescent ink**, on its own plate with spot colour `UV_INVISIBLE`. It's shown in black on those pages so the plate can be made, but must not be printed black.
  - Invisible in daylight; glows blue-white under a UV torch (the same idea as the model mark Apple hides on its boxes).
  - **Front** (bottom left): "PSST. FLIP ME OVER. BRING A UV LIGHT."
  - **Back:** a deadpan "rating plate" for the envelope: model, contents "IMPORTANT", refrigerant "NONE. OURS STAYS SEALED IN THE MACHINE.", warranty "3 YEARS ON THE OUTDOOR UNIT*. NOT ON THIS ENVELOPE." with "*Terms and conditions apply."
  - **Option:** thermochromic ink instead of UV, so a warm thumb reveals the plate. It's on-brand (heat becomes useful) but costs more per piece.

Company details come from the same source as the visiting cards (`print/cards/card.py`).
