# Diwali gift insert: brief and what we've learned

**Job:** a printed piece in the Diwali gift box to clients and connections. It launches AVITOR,
and it should feel like it comes from family, not a company.
Do not name Zenith Universal (parent) or JIVO (holding); the product is AVITOR.

## Must
- Reads as a **product launch**, but warm: the first glance should feel like a connection.
- AVITOR is more than "hot water + cold air": it's a whole-home system (every room cooled from one
  outdoor unit, hot water at the taps, up to 40% less power, works in every season). Never let it
  look like a geyser fitted inside an AC.
- Show the machine **closed** (no cutaways, no tubes). People with emotions, not engineers.
- Diwali present, but light. A pure Diwali greeting is a different card.

## Liked
- Concept 02 (pull card): "had literal life in it". Illustrated home, people, real Diwali moments,
  a human line.

## Not wanted (don't repeat)
- Gimmicks: double doors, lanterns, mechanisms for their own sake.
- The fan-grille "rangoli" circle (cringe).
- Corporate "here is my product" tone; spec lists; anything that reads like a manual
  (concept 03's line-drawn building and five-row feature list).
- Cutaway or open machine.
- Re-skinning a previous concept's content.
- Illustrated scenes / storybook or "manga" booklets (concept 04): reads as a made-up object, not a message.

## What the research says (Oct 2026)
- Find the human insight first, then link it to one benefit; strong insights push work from functional to emotional.
- Physical mail is rare now, so it gets opened; what people keep is the handwritten note (they keep it in a "treasure box").
- Treating a thank-you card as a design project turns a warm gesture cold. The relationship is the point.
- Real people beat designed imagery; avoid decorative festive clichés and branded religious imagery.

## The situation, read plainly
- The people who get this box already know us. It arrives with 30 other Diwali boxes and is read in ten seconds.
- The news is ours: a family business made something new. In India you tell people you're close to good news
  yourself, in person or in a letter, before the world hears it.
- Emotions to spark: being let in first (trust), shared pride, and curiosity to see it. Not "buy this".
- Retail brochures (concept 06): problem/solution panels, stat rows, "contact us" back. Feels like a handout
  at a Croma counter: no premium, no message.

## Direction that's working
- One idea, said with a voice. Product shown closed, given room. Premium comes from restraint and the making
  (paper, binding), fun comes from the writing.
- New stories for the machine (concept 07 "Nothing wasted"): the piece must speak in the machine's own monologue
  (film VO in film/edit/vo_lines.py, keynote lines in film/mg/src/Keynote.tsx).

## Round 9: tri-folds (the pull card is too costly)
Ask: same warmth, more creative, much cheaper. Answer: one A4 sheet, letter fold, digital print both sides,
300 gsm uncoated board. No die, no foil, no lamination, no sleeve, no hand assembly. Board:
`avitor_trifold.html` (+ `avitor_trifold_art.js`), built by `node make_trifold.js` →
`out/avitor_trifold_overview.jpg`, `out/avitor_trifold_<09|10|11>_draft.jpg`, and print-at-home A4 mock-ups
`out/avitor_trifold_<id>_A4_mockup.pdf` (print duplex at 100%, fold on the tick marks).
- **09 "One machine. One sheet."**: concept 08's story on one sheet. The cover is 15 mm short, so an ivory edge with
  three dots peeks out (the flap's job). Heats / Chills / Saves power → "Are you getting it?" → That's one machine.
- **10 "Who changed the AC?"**: the four locked numbers are four people: Riya 16°, Dadi 30°, Mummy 55°, Papa 40%.
  Cover is Papa's note: "Nobody touch the AC." Payoff: "This Diwali, everyone's right." Optional real sticky note.
- **11 "Before anyone else."**: variable-data print: each card carries the reader's name and its number (No. 027 / 300).
  Kumkum-red cover, a short letter from the family, a private preview invitation signed by Jayesh and Smeet.
  Needs the guest list as a spreadsheet (name + honorific).

## Round 10: experiments, out of the rectangle (12 / 13 / 14)
Ask: four panels, a surprise inside, a Diwali hint, not a rectangle, and no stars or triangles. Board: `avitor_x.html`
(+ `avitor_x_art.js`: each piece is a tree of hinged panels, laid out flat for die lines or folded in CSS 3D),
built by `node make_x.js all x` → `out/avitor_x_overview.jpg`, `out/avitor_x<id>_draft.jpg`, `out/avitor_x<id>_mockup.pdf`
(cut on red, fold on blue dashes).
- **12 "Untie on Diwali night."**: a gift tag tied on the outside of the box: four arched panels folded like a fan,
  a cord through all four holes. Untied, side B is four lit windows (bedroom 16°, Dadi's room 30°, bathroom 55°,
  and outside the machine); folded as a zig-zag it stands on the shelf.
- **13 "Shagun."**: a shagun lifafa from one sheet with four rounded flaps, a real ₹1 coin inside ("₹1 inside" seal).
  "Every lifafa carries one rupee more than it needs." → "This one is for luck. The rest, AVITOR saves for you. Every month."
- **14 "Lift slowly."**: a cut-and-fold pop-up, printed on one side only: lift the cover and the AVITOR unit stands up.
  "Every Diwali, something new comes home." / "This year, it's ours."

## Round 11: the gatefold (15 / 16 / 17)
Dev's format: one sheet, four tall panels, three vertical folds. The left and right panels fold in to meet in the middle,
then it closes like a book (a folding phone with more folds). Copy kept to a teaser ("Introducing…"), Apple / Succession
restraint instead of a typical Indian look; Diwali only the way Apple or the Roys would do it.
Same renderer: `node make_x.js all gate` → `out/avitor_gate_overview.jpg`, `out/avitor_gate<id>_draft.jpg`,
`out/avitor_gate<id>_mockup.pdf` (A3). Art in `avitor_gate_art.js`; SF Pro Display in `fonts/sf/` (Jivo's brand pack).
- **15 "Introducing"**: black keynote. Light grows with each fold: an edge of light on the cover, a line of light where the
  doors meet ("Cools your home. | Heats your water."), then the whole inside lit: 16°, AVITOR, the machine, 55°.
- **16 "An introduction"**: if the Roys sent it. Cream cotton, engraved type, gilt edges. "The Dharamshi family | is pleased
  to introduce" across the doors; inside, AVITOR set like a wedding card, a catalogue plate, particulars, private viewings.
- **17 "Hello"**: white Apple, in the machine's own voice. "Hello." (the full stop is a small warm glow); "I'm new around
  here. | Let me show you what I do."; inside 16° / 55° / the machine / 40%, "I'm AVITOR."
- **Dev chose 16.** Fixes: no family names (doors now "It is our pleasure | to introduce"), and **no spec numbers** on
  a premium piece: "16° and 55° on this is a bumper sticker on a Maybach". The left door says what it does in sentences;
  the plate caption is just "Plate I. AVITOR". Figures live on the website behind the QR. Applies to every premium piece.
- Printer file: `node make_x.js 16 gate press` → `out/avitor_gate16_PRINT.pdf` (outside, inside, finishing guide,
  spec sheet). The cream is the cotton stock, so no background ink; gilt edges are finishing, not print. QR →
  `assets/qr_team.svg` (team contacts page).

## Round 12: the sales brochure (18 rose gold / 19 gold)
Dev: stop experimenting; a sales brochure for the new product in the same gatefold, built from the 12 October deck
(not a shrunk copy of it). Deepest navy that still reads blue (#0c1d42, never black), a luxury rose-gold or gold
strip, and **no picture of the outdoor unit: information only**. `node make_x.js all sales` (art in `avitor_sales_art.js`).
- Cover: wordmark, "Cooling, heating and hot water. One machine.", foil strip on the opening edge.
- Doors: "Every home pays twice" | "AVITOR keeps the heat", meeting at a second foil strip.
- Inside: what it does (six things, all at once) · how it runs (switches by itself; only water inside) · compared with a
  standard VRF + who it's for · specifications (six models; 18 and 20 TR figures "on request" until engineering sends them).
- Back: 3-year warranty, safe mode, QR, address, footnote. Numbers only in sentences and one quiet table.
- Round 12b (Dev's idea): the inside middle is now the home in four photographs (2 × 2, 105 mm squares: kitchen hot tap +
  cool air, living room cool air, warm floors + warm air, hot shower/jacuzzi + cool air), the AVITOR delta in a navy disc
  with a metal ring where they meet; it peeks through the gap when the doors are closed. Facts moved to the two doors.
  Images: realistic, no people, steam for hot, faint pale-blue lines for cold (prompts in `sales_image_prompts.md`).
- Round 12c: the doors' insides are now the features as tiles, set like the deck's feature slide (24×7, 40% less power,
  16 / 30 / 7 / 55 °C, cooling + heating simultaneously, 3-year warranty, twin pumps, anti-corrosive coil, alerts, safe
  mode, only water inside), using the deck's own textures (`assets/sales/tex/`, from materials/03_deck_images; they are
  only 320–660 px, so ask for the originals before press). The six-model table moved to the back cover. Bottom-left photo
  replaced with Dev's heated-floor image (pipes visible under the stone). Big numbers are fine here, on the sales piece.
- Round 12d (draft 2 = brochure 20): Apple-style tiles removed. Doors' insides are text pointers in SF Pro semibold
  (bolder, but the card's own body face) under the serif headings: far left = what it delivers (16 / 30 / 7 / 55 °C,
  570 L/hr from 5 TR, up to 40% less power, only water inside, 3-year warranty); far right = made for (homes, hotels,
  resorts and spas, hospitals, offices, plants, defence) + "tonnage and figures on the back". Idea door: "AVITOR chills and
  heats air and water, at the same time, and produces 570 liters of hot water every hour." / "From a 5 TR machine."
- Round 12e: nothing negative. "The problem / Every home pays twice" became "The insight / Every home needs two things.
  Cool air in the rooms, and hot water at the taps." SF Pro looked off against the serif headings: everything that isn't
  a heading went to Jost, then (Jost bold "very cheap") to **EB Garamond** medium (OFL, `fonts/eb-garamond/`); weight comes
  from the face, never a bold cut. Then Fahkwang (Dev's suggestion): "even worse". **Current: Figtree** (OFL,
  `fonts/figtree/`), the closest open face to SF Pro, medium for pointers, never bold (SF Pro had looked heavy only because
  weight 600 fell back to its bold cut). Second comparison: `out/avitor_sales20_type_options_2.png`.
  Round 12i (current): Dev wants **thin SF Pro** (the iOS 7–15 look), but clearly visible. Set light: Figtree Light (300)
  stands in, because the brand pack only has SF Pro Display Light/Thin in italic; swap in the upright SF file when Dev sends it.
  Pointers 4% larger in full ivory, nothing under 12 px below regular.
  Idea door: "AVITOR chills, heats and saves power, all at the same time, producing 570 liters of hot water every hour."
  (commas, never "and … and"). Type options compared in `out/avitor_sales20_type_options.png`. Printer file: `node make_x.js 20 sales press` →
  `out/avitor_sales20_PRINT.pdf` (outside and inside with 3 mm navy bleed, crop and crease marks, foil mask, finishing
  guide, spec sheet).
- Round 12j: Dev went back to the Apple-tile version (18, rose gold; 19 gold) with draft 2's words: the doors now read
  "The insight / Every home needs two things" and "AVITOR chills, heats and saves power, all at the same time, producing
  570 liters of hot water every hour." on every version. Printer files for 18/19/20 (`node make_x.js <id> sales press`).
  Gradient numbers print via SVG (Chrome boxes `background-clip:text` in PDFs).
