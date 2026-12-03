# What makes a printed catalogue feel human, not AI (3 Dec 2026)

Used for the AVITOR pamphlet, 3 to 12 TR (`print/catalogue/make_pamphlet.js`).

## 1. Hierarchy: three sizes, no more
- **Big:** the model and one hero number (TR, then kW).
- **Medium:** two or three proof points (cooling kW, hot water at 50 °C, sound).
- **Small:** the spec table and footnotes.
- Spec tables follow the Daikin pattern: parameter | unit | value. Units sit in their own column, numbers are right-aligned, rules are fine and horizontal only, and decimals are consistent.
- Test conditions are footnoted.
- Real-world context, with the working shown in a footnote (L/h at 50 °C, showers an hour).

## 2. AI tells to avoid
- Styling: gradients, glows, glassmorphism, 3D blobs, "dark plus glow" luxury.
- Layout: everything the same size or centred, identical cards, rules everywhere, mixed icon styles.
- Words: Title Case everywhere, buzzwords, round invented stats.
- Instead:
  - one solid ground and one accent per meaning (blue = cooling, red = hot water);
  - left-aligned text, an asymmetric grid, a type scale like 8 / 10 / 14 / 24 / 48 pt;
  - one type family in two or three weights;
  - concrete numbers with units.

## 3. Roll-fold production
- Panels that roll in are 1 to 2 mm narrower per step.
- Readers flatten a roll fold, so design the inside as one spread: every row is aligned across the five models.
- 3 mm bleed, at least 5 mm safe area, 300 dpi, CMYK.
- 170 to 200 gsm silk or matt, scored; matt lamination on a dark ground; no UV varnish across folds.
- Fold a blank mock-up first.

## 4. Photography
- One photo spec for every product:
  - front three-quarter view, same lens;
  - softbox at 45° plus a fill card;
  - same white balance, backdrop and shadow;
  - one locked edit.
- Show the range at true relative scale on one baseline (the pamphlet's drawings do this at 1:44).

## Sources
- Daikin Altherma 3 High Capacity Monobloc brochure (my.daikin.eu)
- CSE Science Editor v44n4 (table design)
- data.europa.eu data-visualisation guide: table design and scannability
- Laith0003 "Anti-AI-slop ban list" (GitHub wiki)
- Venngage, "AI slop in design"
- Tradeprint: panel widths for folded leaflets
- Smartpress: brochure folding ideas
- Leica brand guide: print production
- Shopify: photography style guide
- Photoroom: consistent product images across categories
