# Handoff: start here

> **Newest (27 Nov): `docs/handoff/2026-11-27_CONTEXT_TRANSFER_keynote_v2_new_method.md`** (Keynote v2 + the new render method).

> **Newest context (10–12 Nov: working style, Film 05, mistakes, money): read `00_LATEST_CONTEXT.md` first.**

> **Antigravity / any new agent on Film 03:** start with `docs/ANTIGRAVITY.md`.

You are picking up long-running work for **Dev Waghela** on **AVITOR® Smart Hydronic System** (Jivo Smart Climtech
Solutions Pvt. Ltd.). Read this file, then `CLAUDE.md` and `docs/TASTE.md`, then whichever guide below fits the task. Don't make Dev
re-explain anything that's written here.

Branch: `claude/epic-gates-sf5b58` in `devwaghela123/Claude-code-Cloud`. Commit and push there. No PRs unless asked.

## The guides
| File | What's in it |
|---|---|
| `docs/MACHINE.md` | The machine from one line to the BOM: how it works, parts, prices, modes, valves, controller, numbers, open engineering flags |
| `docs/RENDERS.md` | How we make everything: Blender/bpy scenes, Modal GPU renders, the keynote (Remotion), the machine film, voice, edit, print pieces |
| `docs/DECISIONS.md` | Dated log of every decision and rule |
| `docs/films/05_enrich_BRIEF.md` | **Film 05 (Enrich salons)**: brief, status, script; models in `film/models05/` (Blender builds), code `film/mg/src/f05/` |
| `docs/NICHE_FILMS.md` | **Next: the niche films** (plan for discussion: niches ranked, install comparison, honest limits, spine) |
| `docs/TASTE.md` | **Dev's taste**: what good looks like for films, keynote, voice, words, type, and how he wants work done |
| `print/brochure/BRIEF.md` | Diwali gift-insert brief and Dev's likes/dislikes from 8 rounds of concepts |
| `film/CREDITS.md` | Every source, asset and licence used in the films |
| `film/machine/INFO.md` | Machine film shot list and plain-words captions |
| `materials/CONTENTS.txt` | The company material pack (decks, renders, patent, 3D model, brand) |
| `print/cards/contact_page/README.md` | Contact website: deploy, crawler blocking, rebuild |

## Who Dev is and how to work with him
- Board-level (not an employee). Technical, likes engine/mechanical analogies; keep the jargon but explain it.
- Answers: short, bold labels, one step at a time, **at most one question per reply**, raise a flag once.
  Fill gaps and close open ends without asking. Don't dump long walls of text; don't over-simplify either.
- He reacts fast and bluntly to designs; treat it as direction. Learn from every rejection (see BRIEF.md).
- "liters" not "litres"; "warm air"; no delta symbol in logos, except where Dev asks for it (the sales brochure centre uses the AVITOR delta on its own).

## Locked facts (use exactly)
16 °C cool air · 30 °C warm air · 7 °C chilled water · 55 °C hot water · up to 40% less power (vs a separate AC + geyser)
· 570 liters/hr hot water from a 5 TR unit · patent applied · seven models 3–20 TR (3, 5, 8, 10, 12, 16, 20) · 3-year warranty
on the outdoor unit · refrigerant **R134a** (Dev, 14 Nov), sealed in the outdoor unit · only water inside the home (no gas). The machine's own lines: `film/edit/vo_lines.py`,
`film/mg/src/Keynote.tsx` ("Cools your home. Heats your water." · "AVITOR stops you paying twice." · "Weather changes. AVITOR doesn't.").
Don't name the parent (Zenith Universal) or holding company (JIVO) on marketing pieces; the product is AVITOR.

## What's in this repo
- `materials/` — decks (final 12 Oct pitch + PDF), CAD renders, deck images, **patent spec + drawings**, the AI 3D model (.glb)
  + clean textures, machine-film stills, slide drafts, brand logos (SVG), **BOMs** (`09_bom_and_loads/`: 3 Apr and 30 Apr 5 TR sheets,
  4BHK electrical load).
- `context/` — the original hand-over archives (older deck, spec docs, brand fonts, previous chat transcript + context notes).
- `film/` — all film/keynote source and the finished videos in `film/out/`.
- `print/` — business cards, contact site, stickers, brochure concepts.
- `docs/` — the guides above + teaching diagrams (`docs/img/`).

## What is NOT in the repo (and how to get it back)
- **Built Blender scenes** (.blend, 250–440 MB each; over GitHub's limit) → rebuild with `film/scenes/*.py` (see RENDERS.md).
- **Downloaded 3D assets** (~730 MB, Poly Haven + BlenderKit) → re-fetch with `film/tools/fetch_assets.py`; IDs in RENDERS.md.
- **Raw render frames** → re-render on Modal.
- **Keynote 200 MB master** → re-run the grade/splice (`film/mg/tools_grade.sh`, `tools_splice.py`).
- **Voice WAVs and "Heat Waves" music** → regenerate voice (ElevenLabs/Orpheus); the music licence is not cleared, so it isn't stored.
- **Credentials** (Modal, ElevenLabs, BlenderKit, Sketchfab, GitHub): never stored. Ask Dev. Modal token → `~/.modal.toml` only.
  Before every commit, scan the diff for keys/tokens.

## Current task: niche films (planning, discussion first)
- **Latest (26 Nov): Keynote v2 redesign** (full replacement of the old keynote, same words): `docs/films/keynote_v2_pack/`, plan `docs/films/06_keynote_v2_REDESIGN.md`, code `film/keynote_v2/`, architecture kit `assets/standard/arch_kit/`.
- **Latest (5 Nov): Film 01 v12** = Film 02 engine, residential + commercial, 4:05: `docs/films/01_v12_keynote.md`, code `film/mg/src/f01/`, comp `Film01`, mix `film/mg/f01_mix.py`. Film 03 (hotels/restaurants) is with Antigravity (`docs/ANTIGRAVITY.md`).
- Plan in `docs/NICHE_FILMS.md`. ~100 s each, 6–9 films, rendering on another device. Nothing rendered yet.
- **Film 01: Residential and commercial**, production script **v6.1 final** `docs/films/01_production_script.md`
  (one Mumbai 4BHK, plumbing story, two headline cards). Set: `film/scenes/film01_prod.py` (built to the consultant
  layouts in `docs/reference/hvac_layouts/`), pipework engine + check `film/lib/mep.py`, compositor
  `film/tools/prod_comp.py`, Modal runner `film/tools/modal_film01.py` via `.github/workflows/modal-render.yml`
  (push a job to `render/modal/`). First test: `render/modal/film01_test_001.json` ($0.50 cap) → results in
  `render/results/modal/<name>/`. Open: B1 (40% vs VRF + geysers), hot-water return claim (F18), real sticker photos.
- **Film 01 final (v7):** script `docs/films/01_final_script.md`, cut `film/tools/film01_cut.py`, voice
  `film/tools/film01_vo.py` (repo secret `XI_KEY`), sound `film/tools/prod_sound.py`. Renders: `render/modal/film01_final_*.json`
  → `render/results/modal/<name>/`. Frames live in the Modal volume `avitor-film01-frames`; a job with `"groups": []`
  re-cuts and re-voices with no GPU.
- **Rule:** shot script → inspection (`docs/INSPECTION.md`) → greenlight → render.
- **Modal:** unreachable from cloud sessions (gRPC); runs from GitHub Actions with the repo secrets MODAL_TOKEN_ID /
  MODAL_TOKEN_SECRET. Teaser v1 and drafts 1–2 are reference only.
- Decisions: `docs/DECISIONS.md`. Research: `docs/research/`. Rule: everything goes to GitHub first (`CLAUDE.md`).

## Sales brochure 18 (Apple tiles, rose gold), Dev's pick, with draft 2's words
- Printer file `print/brochure/out/avitor_sales18_PRINT.pdf`, A3 mock-up `avitor_sales18_mockup.pdf`, board
  `avitor_sales18_draft.jpg` (rebuild: `node make_x.js 18 sales press`). 19 = same in gold.

## Earlier: sales brochure draft 2 = 20 (rose gold), printer file made
- Board `print/brochure/out/avitor_sales20_draft.jpg`, A3 mock-up `avitor_sales20_mockup.pdf`, printer file
  `avitor_sales20_PRINT.pdf` (rebuild: `node make_x.js 20 sales press`). Fonts: Fraunces headings; everything else light, the thin SF Pro look (Figtree Light stands in until Dev sends upright SF Pro Display Light/Thin; the pack only has those in italic).
- Dev's rules here: nothing negative in the copy; no Apple-style tiles; pointers as text.
- Open: 18/20 TR figures; quantity and quote (lamination + one foil pass).

## Earlier: sales brochure 18 (rose gold) / 19 (gold), same gatefold, deep navy
- Overview `print/brochure/out/avitor_sales_overview.jpg`; boards and A3 mock-ups per colourway (BRIEF.md round 12).
- Inside middle = four 1:1 photographs Dev generated in ChatGPT from `print/brochure/sales_image_prompts.md`
  (`assets/sales/*.jpg`, 1254 px = 300 dpi at 105 mm), the AVITOR delta where they meet; facts on the two doors.
- The sales brochure no longer shows per-model figures (tonnages only), so 10 / 16 / 20 TR figures are not needed for it.
- Next once Dev picks a metal: printer file with a foil mask (`v=press` path in avitor_x.html, add the mask page).

## Diwali gatefold 16 "An introduction" (chosen), going to print
- Board `print/brochure/out/avitor_gate16_draft.jpg`; A3 mock-up `out/avitor_gate16_mockup.pdf`;
  printer file `out/avitor_gate16_PRINT.pdf` (rebuild: `node make_x.js 16 gate press`). BRIEF.md round 11 has the rules.
- Rules Dev set: no family names, no spec numbers on premium pieces.
- **Open before press:** high-res closed-machine render (≥ 1,300 px tall; current is upscaled from 471 px); quantity;
  box inside size; OK on the plain-black wordmark; QR to card.jivoscs.com once that domain is live; printer quote
  (cotton 400–450 gsm, gilt edges).
- 15 and 17 are kept as references (they still carry spec numbers, which Dev rejected).

## Previous: Diwali experiments 12 / 13 / 14 (four panels, not a rectangle, a surprise inside)
- Overview: `print/brochure/out/avitor_x_overview.jpg`; boards and A4 cut-and-fold mock-ups per piece (BRIEF.md, round 10).
- Waiting on Dev: pick one. Then a printer die line with bleed, a quote, and a real paper prototype.

## Previous: Diwali tri-fold drafts 09 / 10 / 11 (cheaper than the pull card)
- Overview: `print/brochure/out/avitor_trifold_overview.jpg`; boards and A4 mock-ups per draft (see BRIEF.md, round 9).
- Waiting on Dev: pick a draft. Then: printer file with bleed for that one, a printer quote at the real quantity,
  and (for 11) the guest list.

## Previous task: Diwali gift-box pull card (concept 08, the chosen direction; parked as too costly)
- Review board: `print/brochure/avitor_pull_reveal.html` → `print/brochure/out/avitor_pull_reveal_draft.jpg`.
  Shared artwork: `print/brochure/avitor_pull_panels.js`.
- Printer file: `print/brochure/avitor_pull_print.html` + `make_pull_print.js` → `print/brochure/out/avitor_pull_card_PRINT.pdf`
  (7 pages: sleeve artwork · sleeve dieline · gold-foil mask · card front · card back · card dieline · spec sheet).
  Rebuild: `node make_pull_print.js`, then merge `out/_*.pdf` in that order with pymupdf.
- Design: near-black soft-touch sleeve; top "We are introducing a machine which"; centre "This Diwali, we made something."
  (gold foil); "Shubh Deepavali" at the foot. Card pulls up by a flap with ↑ (Archivo 800): Heats. / Chills. / Saves power.
  → That's one machine. → AVITOR wordmark → closed machine. Sleeve back = specs grid. Card back = "May your home stay cool,
  your water warm, and your Diwali bright."
- **Open:** high-res render of the closed machine (current cutout is upscaled from a 471 px render); quantity; confirm the gift
  box fits 120 × 228 mm; whether "logo without symbol" means dropping the red/blue bar and "SMART HYDRONIC SYSTEM".
- Other concepts (01–07) are kept in `print/brochure/` as references; BRIEF.md says what was wrong with each.

## Other open items
- Production build: 3 Apr vs 30 Apr BOM? ANIO 30D at ₹80,000 on 3 Apr (likely ₹8,000); electricals unpriced on 3 Apr.
- 4-way valve: in the patent and tagged in the machine film, missing from both BOMs. Ask engineering.
- **Model range is now seven: 3, 5, 8, 10, 12, 16, 20 TR** (Dev, 2 Nov). The sales brochure (18/19/20) is updated. Still saying "six": film VO v13 + models card (`film/edit/vo_lines.py`, `edit.py`, `patch_models.py`), keynote line m14t (`film/edit/mg_lines.py`), older brochure drafts, and the Google Business text ("Five models 3–16 TR").
- ElevenLabs free plan is non-commercial: upgrade before the keynote goes public.
- Cards for Seema Jadhav / project@ not made. Dev's local copy of the contact site needs a `git pull`.
- An old GitHub token was pasted in chat once: make sure it was revoked.
