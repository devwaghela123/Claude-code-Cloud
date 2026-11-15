# Jivo + AVITOR envelopes (documents and cheques)

Rebuild with `python envelope.py`. It writes everything to `out/`.

| File | What |
|---|---|
| `out/avitor_envelope_DL.pdf` | DL 220 × 110 mm, for cheques and A4 folded in three. Pages: 1 front · 2 back (flap side) · 3 inside (security tint + the easter-egg line) |
| `out/avitor_envelope_C4.pdf` | C4 229 × 324 mm, for A4 flat. Same three pages |
| `out/avitor_envelope_DL_flat.pdf` | DL wallet envelope as a flat die layout: magenta = cut (CutContour), dashed = fold |
| `out/avitor_envelope_mockup.jpg` · `out/avitor_envelope_mockup_seal.jpg` · `out/avitor_envelope_easter_egg_inside.jpg` | previews |

**For the printer:**
- Every page has 3 mm bleed and crop marks. It's CMYK and vector, apart from the Jivo logo, which is a 1428 px PNG.
- **Jivo logo:** `jivo_logo.png` was cut out from the image Dev sent (570 px wide). It holds up at the printed size, but ask Jivo for the vector (AI / SVG / PDF) and swap it in for the sharpest edges.
- **Inside security tint (page 3):** print it on the inner face only. It stops cheques and documents being read through the paper against the light.
- **Microtext:** along the front, just above the red | blue bar, "WEATHER CHANGES. AVITOR DOESN'T." is set at 1.3 pt. It reads as a fine rule, and under a loupe it reads as the line. It needs offset print quality; digital print may fill it in.
- **Two versions of each size:** `avitor_envelope_DL.pdf` / `_C4.pdf` (AVITOR + Jivo), and `avitor_envelope_DL_seal.pdf` /
  `_C4_seal.pdf`, which add the green Energy Saving seal beside the AVITOR wordmark, as on the visiting cards.
- **The easter egg (inside, under the flap):**
  - Opening an envelope lets a little warm air out, and AVITOR's whole idea is that heat isn't waste: it becomes hot
    water. So the first thing you see when you open it, printed inside just under the flap, is:
    **"You just let a little heat out. / We'd have turned it into hot water."**
  - It's invisible until someone opens the envelope, and it gets a smirk without being a joke.
  - On ready-made envelopes this needs inside printing (page 3), which most envelope printers offer. Otherwise print
    the flat sheet on both sides before it's folded.

Company details come from the same source as the visiting cards (`print/cards/card.py`).
