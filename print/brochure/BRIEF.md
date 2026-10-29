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
built by `node make_x.js` → `out/avitor_x_overview.jpg`, `out/avitor_x<id>_draft.jpg`, `out/avitor_x<id>_A4_mockup.pdf`
(cut on red, fold on blue dashes).
- **12 "Untie on Diwali night."**: a gift tag tied on the outside of the box: four arched panels folded like a fan,
  a cord through all four holes. Untied, side B is four lit windows (bedroom 16°, Dadi's room 30°, bathroom 55°,
  and outside the machine); folded as a zig-zag it stands on the shelf.
- **13 "Shagun."**: a shagun lifafa from one sheet with four rounded flaps, a real ₹1 coin inside ("₹1 inside" seal).
  "Every lifafa carries one rupee more than it needs." → "This one is for luck. The rest, AVITOR saves for you. Every month."
- **14 "Lift slowly."**: a cut-and-fold pop-up, printed on one side only: lift the cover and the AVITOR unit stands up.
  "Every Diwali, something new comes home." / "This year, it's ours."
