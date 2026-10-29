# Handoff: continuing this work in a new session

Read this first, then `CLAUDE.md`. Work on branch `claude/epic-gates-sf5b58` (repo `devwaghela123/Claude-code-Cloud`). No PRs unless asked.

## Who and what
- Dev Waghela (board-level, not an employee). Product: **AVITOR® Smart Hydronic System** by Jivo Smart Climtech
  Solutions Pvt. Ltd. Don't name the parent (Zenith Universal) or holding (JIVO) on marketing pieces; the product is AVITOR.
- **Locked facts:** 16 °C cool air · 30 °C warm air · 7 °C chilled water · 55 °C hot water · up to 40% less power
  (vs a separate AC + geyser) · 570 liters/hr hot water from a 5 TR unit · patent applied · six models 3–20 TR
  (3, 5, 8, 12, 18, 20) · 3-year warranty on the outdoor unit · only water inside the home (no gas).
  Wording: "liters", "warm air". No delta symbol in logos.
- **How Dev likes answers:** short, bold labels, one step at a time, at most one question per reply, raise a flag once.
  Fill gaps and close open ends without asking. Plain language, explain jargon.

## Where things are
- `print/cards/` business cards (PDF + editable PPTX) and `print/cards/contact_page/` (the contact site generator).
  Live site: contacts-page-rho.vercel.app, deployed from repo `devwaghela123/contacts-page` (main).
- `film/` the AVITOR film and keynote. The machine's own lines: `film/edit/vo_lines.py`, `film/mg/src/Keynote.tsx`.
  (VO line v13 still says "Five models, 3 to 16 tons": outdated, should be six models, 3–20 TR.)
- `print/brochure/` Diwali gift insert concepts. **Read `print/brochure/BRIEF.md`** for what Dev liked and rejected.

## Current task: Diwali gift-box pull card (concept 08, chosen direction)
- Board: `print/brochure/avitor_pull_reveal.html` → `out/avitor_pull_reveal_draft.jpg`.
  Shared artwork: `print/brochure/avitor_pull_panels.js`.
- Printer file: `print/brochure/avitor_pull_print.html` + `make_pull_print.js` → `out/avitor_pull_card_PRINT.pdf`
  (7 pages: sleeve artwork, sleeve dieline, gold-foil mask, card front, card back, card dieline, spec sheet).
  Rebuild: `node make_pull_print.js`, then merge the `out/_*.pdf` pages (pymupdf) in that order.
- Design: near-black soft-touch sleeve; top line "We are introducing a machine which"; centre "This Diwali, we made
  something." (gold foil); "Shubh Deepavali" at the foot. Card pulls up by a flap with ↑ (Archivo): Heats. / Chills. /
  Saves power. → That's one machine. → AVITOR wordmark → closed machine. Sleeve back = specs grid. Card back = wish.
- **Open:** high-res closed-machine render (current cutout is upscaled from 471 px); quantity; confirm gift-box size;
  whether "logo without symbol" means dropping the red/blue bar + "SMART HYDRONIC SYSTEM".

## Other open items
- Which BOM build goes to production (3 Apr vs 30 Apr sheet); ANIO 30D priced ₹80,000 on 3 Apr list (likely ₹8,000);
  electricals unpriced; no 4-way valve in either BOM (film tag likely wrong).
- Google Business text still says "Five models 3–16 TR". Cards for Seema Jadhav / project@ not made.

## Credentials
None are in this repo and none should be. Modal, ElevenLabs etc. must be given again in the new session
(Modal token goes only in `~/.modal.toml`). Before every commit, grep the diff for keys/tokens.
