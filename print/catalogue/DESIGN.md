# AVITOR technical catalogue and Kunwar locations page: design rules (locked 2 Dec 2026)

Dev: "this looks total AI slop". Research on what AI-generated design looks like and how to avoid it:
- [developersdigest: 16 patterns](https://www.developersdigest.tech/blog/ai-design-slop-and-how-to-spot-it)
- [vibecodekit](https://vibecodekit.dev/ai-slop-design)
- [superdesign](https://superdesign.dev/blog/how-to-make-ai-ui-look-less-generic)
- [agent-design](https://agent-design.com/blog/stop-ai-ui-looking-templated)
- [stylekit](https://www.stylekit.top/en/avoid-ai-slop)

The reference instead is a real engineering catalogue (Daikin and Mitsubishi Electric professional catalogues): every
page is about the product and the number, with dimension drawings next to the data.

## Direction
**Print-native technical document, Swiss grid.** Paper-white pages, navy ink, the drawing as the hero. Navy appears
solid only on the cover, which keeps the family tie to the Diwali sales brochure (navy and rose-gold foil). The
locations page reads as part of the same document, not as an app.

## Banned (the draft had all of these)
- Dark mode on every page.
- Radial or linear gradient backgrounds.
- Gradient text.
- Glowing or tinted stat cards in a 2 × 2 grid.
- Rounded cards with 1 px borders.
- Pill buttons.
- Letter-spaced capital "kickers" above every heading.
- Inter-like default sans.
- Centred hero.
- Drop shadows.
- Emoji or icon-topped feature boxes.

## System
- **Type:** Archivo only.
  - Display: width 115, weight 600.
  - Text: width 100, weight 400.
  - Figures: tabular (`tnum`).
  - Sizes: 6.5 / 8 / 11 / 40 pt. No other sizes.
- **Colour:**
  - Ink: navy #0c1d42.
  - Text grey: #4a5672.
  - Hairlines: #c9cdd6.
  - Paper: #f6f4ef.
  - Accent: AVITOR red #e1251b, used only for the cooling / heating index marks and the tonnage.
  - Rose gold: cover foil only.
- **Grid:** 105 × 210 mm page, 9 mm outer margins, a 6-column grid with 3 mm gutters, and a 4 mm baseline. Text is
  left-aligned and figures are right-aligned.
- **Rules:** 0.2 mm hairlines; 0.6 mm navy rules only to open a section.
- **Drawing:** line art in a 0.2 mm navy stroke on paper, with real dimension lines and a small title block
  (scale, units). It's the largest element on the page.
- **Page furniture:** a running head (AVITOR, document name) and a folio ("03 / 08") on every inside page.
- **Web:** the same paper, ink and type. The map is drawn India (official outline), light, with navy pins. Buttons are
  square-cornered (2 px), navy fill or a plain underlined link.
