# Working rules for this repo (AVITOR / Jivo Smart Climtech)

**Start with `00_LATEST_CONTEXT.md`** (newest context; keep it updated at the end of every major job).

## Rendering and compute
- **GPU rule:** if a render on Modal GPUs is estimated to cost **US$2.50 or less**, use GPUs (no need to ask).
  Above $2.50, ask first with the estimate and the cheaper CPU option.
- **Ask before slow renders:** if a render will take longer than ~15 minutes on the available hardware,
  ask first: wait, spend Modal credits, or use the friend's RTX 4060 PC.
- **Modal token expired → stop and ask** for a fresh token; do not silently fall back to slow local rendering.
- Modal credits are a monthly free allowance (billed above it). Keep a spend limit set; report spend after each job.
- Keynote (Remotion, headless Chrome WebGL): GPU path on Modal still needs a one-time test; CPU fan-out
  (`film/tools/modal_remotion.py`) is the proven fallback (~20 min, ~$2 per full video).
- **Hard spend cap (Dev, 28 Nov): Keynote v2 may spend at most US$10 of REAL money on projetx (its free credit is
  used up), plus only the free credit left on forbiddenelon (~$3, use it first). Never devwaghela44.** Enforced in code:
  `film/tools/spend_cap.py` (live Modal billing + ledger `render/spend/ledger_keynote_v2.json`) caps every
  set-proof job's guard budget and refuses jobs once the cap is reached. A job cut short by the cap is acceptable.
- **Test runs (Dev, 2 Dec):** every test render, including the 30 s test, is 720p at 30 fps. Only the final film is 1080p60.
- Never commit or publish credentials (Modal token lives only in `~/.modal.toml`; ElevenLabs key via `XI_KEY` env).

## Scripts and inspection (before any render)
- Every film gets a **shot script** (camera, picture, on-screen info, voice-over, fact tags per shot) in `docs/films/`,
  then the **ruthless inspection** in `docs/INSPECTION.md`: facts, what the picture implies, fair comparison, cascades,
  readability, taste, make-ability. Fix, log, then ask Dev for the greenlight. Repeat the visual passes on the first
  proof frames. Fast: one line per finding.

## Pipes and connections (Dev, 4 Nov)
- Pipes must be exact: every pipe starts and ends on a real port, is supported at least every 1.5 m, never crosses or
  floats, drains fall. Build pipework only through `film/lib/mep.py`; its check must pass before anything renders.

## Interiors (Dev, 2 Dec)
- No tan or beige walls ("backrooms"). Use white stone or satin, oak and charcoal; always furnish the room, never one block
  in the middle. Light follows QUALITY_STANDARD 5b: daylight through glass with portals against warm practicals.
- An x-ray of a heated or cooled floor is a scan band sweeping a solid floor (red for heating, blue for cooling), never a glowing block.

## Product facts (Dev, 12 Nov)
- Warranty: **"3-year warranty on the outdoor unit."** We do NOT give a comprehensive warranty: never write or say "comprehensive".
  On screen it always carries an asterisk: "3-year warranty on the outdoor unit*" with "*Terms and conditions apply." (Dev, 13 Nov)
- Words (Dev, 13 Nov): never "close", "closing", "shut" or other negative words about a client's business, and no shutter-down
  pictures. Openings start with a hook, not "every morning the doors open".
- **No comparisons (Dev, 5 Dec; stays ON until Dev switches it off):** never compare AVITOR directly with VRF, split,
  "a standard system" or any other segment or product, and never knock or pinch them, until production is on. Say only how good
  AVITOR is. No "them vs us" tables or columns. (Past files stay as they are; this applies to new and current work.)
- Savings (Dev, 13 Nov; 5 Dec): say "up to 40% less power" with its † footnote, but no comparison table (see No comparisons); no per-1,000 sq ft plates and no rupee maths.
- Configurations and after-sales may be shown: yard / terrace / shaft, several units side by side, one large tank or several
  smaller (Jivo's sizing software), safe mode, the app, our team always ready. Repairs: "built from standard, proven parts, so
  any trained technician can work on it" (never "anyone can fix it").
- AVITOR on screen (Dev, 25 Nov): always the one original body (`avitor_5tr_closed`), 1:1 shape and size, whatever the
  tonnage; no 3 / 8 TR variants, no resizing. Sizes are named in type only. Every unit stays fully inside the frame.
- Tanks (Dev, 2 Dec): a hot-water tank stands about 1.1x the AVITOR's height (AVITOR 100 → tank 110), never towering over it;
  more storage = several such tanks side by side.
- Spec sheet (Dev, 2 Dec): conversions come only from `docs/reference/AVITOR_TECH_SPEC_3-12TR.md` (3–12 TR, internal). Never
  quote figures above 12 TR; films still show the full 3–20 TR range in the model showcase.
- Range: seven models, **3, 5, 8, 10, 12, 16 and 20 TR** ("3 to 20 TR").
- Power supply (every model): **380/400 V · 3-phase · 50 Hz**, one line in each model table and the footnote (Dev, 4 Dec).
- Cool air (Dev, 4 Dec): **down to 16 °C**; say it wherever the temperatures are listed.
- Hot air (Dev, 4 Dec): **up to 30 °C**, placed BESIDE the 50 °C hot water (Dev, 5 Dec), not below it.
- Savings highlight (Dev, 5 Dec): on the card the "40% less power, up to†" figure is the biggest of the figures, on its own full-width row.
- Safety line (Dev, 5 Dec): "For safety, no gas inside the premises. Only water comes indoors." (poster, The whole house).
- Hot water (Dev, 3 Dec): **up to 50 °C**, never 55 °C, in print and on screen. Print covers 3 to 12 TR only; no LPG conversions.
- Partners (Dev, 3 Dec): Kunwar Info India is our distributor for the North East, not a brand we promote: name, logo, Udham Singh,
  phone, email, web and the locations QR only; no street address on print highlights. The locations site (Dev, 4 Dec, later)
  shows every Kunwar location with its full address, Call and a Google Maps link built from coordinates checked against
  Google; no "project" wording or notes. Places named without an address get no guessed pin (listed as "Also in").
- General print (Dev, 4 Dec): the 16-page booklet is Jivo-only: no Kunwar name, logo, people, numbers or locations QR; it carries
  www.jivoscs.com and its QR (https://www.jivoscs.com). The poster fold (Dev, 4 Dec, later) keeps Kunwar on the back, titled exactly
  "North East dealer" (never "distributor"), and keeps www.jivoscs.com and its QR.
- Figures (Dev, 4 Dec): worked-out figures are rounded DOWN to the nearest 10 (510 L/h, not 517; 1,830, not 1,833).
  Jivo's own spec ratings stay as the sheet gives them. The booklet stays 16 pages (Dev, 4 Dec): add information inside, not pages.
- Private specs (Dev, 4 Dec): print never shows the internal build: refrigerant name, compressor type, heat exchangers, expansion
  valve, component brands (switchgear, cables), enclosure rating, outdoor-air operating range or pressure drop. Ratings tables stay.
  Larger models: "Larger models, above 12 TR, are on the way, with outdoor units that move more air" (never promise more fans).
  Every AVITOR photo in print carries "Terms and conditions apply." below it.
- Card format (Dev, 4 Dec, final): the POSTER FOLD stays (the half fold felt compacted; `make_halffold.js` kept only for reference).
  Its A2 poster now holds the new photos uncropped (`assets/chatgpt_v2/`, real-photo look): cooling pair · heating and hot water pair ·
  the whole house (cutaway + four lines) · the indoor units (Dev, 5 Dec: eight single-unit tiles cut from the two studio grids,
  4 × 2, each named with where it mounts; `assets/chatgpt_v2/jpg/units/u1-8.jpg`).
- Electrical box (Dev, 4 Dec): the AVITOR in print has NO grey electrical box on its side; `render_tan.py` deletes the `ebox_*` parts.
- Kunwar card = the poster fold (Dev, 4 Dec). Back: "Our branches" with two full addresses only (Navi Mumbai A-03 Nirmal CHS;
  Jaunpur, Prayagraj–Jaunpur Road), "Also our branches" as city/state names, the India map with pins (official outline from
  `site/assets/india.json`), the Vercel locations QR and link, plus Jivo with the jivoscs.com QR. Its spread says "refrigerant
  R134a, R407C or R290, sealed inside the outdoor unit" (Dev's exception to the private-specs rule; other print stays without).
  Kunwar contact (Dev, 4 Dec): Namita Singh (Director) +91 93203 07773; Branch Head: Sanjay Mali +91 86553 90141; Business Head +91 89767 41171 (Udham Singh and +91 93203 07773 removed).
  Its cover machine (Dev, 4 Dec: shade 4 "warm khaki", lit panel #9E8861, picked from 10 shades around the video's #746A5A):
  a true render, matte decals: `EV=-0.7 PAINT=0.0870,0.0655,0.0107 bpy print/catalogue/render_tan.py -- hero_alpha 2600 48 <png>` then `prep_cutout.py`
  → `assets/avitor_hero_tan_hi.png`. Never a recolour or a pasted plate.
  Decals render matte (vinyl) so the logo reads black, red and blue. Under it: "Terms and
  conditions apply. Picture for illustration only; the actual machine may look different."
- Jivo card (Dev, 4 Dec): the Kunwar card 1:1 with every Kunwar trace removed (dealer block, branches, Vercel QR): back shows
  Jivo, Head office Mumbai with the call numbers, the India map with one Mumbai pin, and one QR to https://www.jivoscs.com.
  Build: `VARIANT=jivo node print/catalogue/make_posterfold.js` → `out/AVITOR_PosterFold_3-12TR_Jivo*.pdf`.
- Headline (Dev, 4 Dec, final): NEVER say AVITOR captures, reuses or turns room heat into hot water (no "heat you paid for",
  "from the same heat", "the heat it takes out"). Say it plainly: "One machine. It chills your rooms and makes your hot water."
  Body: it sends chilled water to the indoor units and hot water to the taps and showers, both at the same time.
- AVITOR cut-out in print (Dev, 5 Dec, replaces the white cut-out, which still had the electrical box): the poster fold and the
  16-page booklet both use `assets/avitor_hero_tan_hi.png` (no box) with "Terms and conditions apply. Picture for illustration only; ...".
- Booklet = the card's content (Dev, 5 Dec): same headline, body, safety line, 16 °C / 7 °C / 50 °C with 30 °C beside it, big 40%,
  and the poster's four facing pages (cooling pair, heating pair, whole house, eight indoor units) opposite 3, 5, 8 and 10 TR.
- Refrigerant (Dev, 14 Nov): **R134a**. It stays sealed in the outdoor unit; only water goes inside. This overrides the
  R410A / R407C in the older tech sheet and BOMs.
- Building, checking and rendering: **`docs/TECHNICALS.md`** (preflight before any Modal job).
- Sizing, piping and hot-water maths: **`docs/CALCULATIONS.md`** (8.75 TR per 1,000 sq ft, 120–140% diversity, block load).

## Regulations (Dev, 13 Nov · unified New-Method standard, 26 Nov)
Read **`docs/QUALITY_STANDARD.md`**, **`docs/TECHNICALS.md`**, and **`docs/method/README.md`** before any film work.
- **One canonical code stack (never build a parallel library):**
  - Materials, metric UVs, daylight-passing `arch_glass()`, Poly Haven loader, per-variant HDRI + 1:1 crop proofs → `assets/standard/_lib/std.py`.
  - Real-geometry buildings → `assets/standard/arch_kit/archkit.py` (never box massing).
  - Cycles AgX, linear HDR compositor, window portals, IES practicals (`assets/standard/_lib/ies/`), physical Coandă air & `mep.py` directional pipe / `IOR 1.333` water flow → `film/lib/lookdev.py`.
  - Enforced pre-render gate → `film/lib/preflight.py` (coplanar faces, room enclosure, subject unblocked, grounding, Rule 7b, `mep.check() == 0`).
  - Enforced post-render frame audit → `film/tools/light_check.py` (with `--mode stage` dark-stage exception and `--boiling`).
- **Retired patterns (banned in code, see `docs/method/RETIRED_PATTERNS.md`):** dark 1K tinting, UV-less boxes, opaque window glass, giant invisible ceiling area slabs, 2D post flow (`heat_haze`, `flow`, `cool_air` in `film/retired/`), neon FX assets (`assets/standard/_retired/`), and ffmpeg `minterpolate`.
- **Visual & craft bar:** hook in first 10 s; camera discipline 3b (24–50 mm, level + `shift_y`, physical DoF f/4–5.6); info without boxes (4b); motivated HDRI + IES practicals + warm/cool contrast (5b); calibrated PBR albedo `0.03–0.80` linear (5c); linear HDR Glare + light grain (5d); Builder ≠ Reviewer at 1080p before GPU.
- **One AVITOR per site**, sized by `docs/CALCULATIONS.md`, placed in its own dedicated paved court with walls & louvred gate in every home shot (Dev, 26 Nov); four pipes in one clean bundle via `film/lib/mep.py`.
- **AVITOR source of truth:** only `assets/standard/avitor` v4 (`avitor.blend`, `avitor_5tr_closed.glb`, `avitor_5tr_open.glb`) with real decals from `assets/standard/avitor/tex/`. Never rebuild, resize, or restyle the machine in a film script, and never use old builds (rule 7b).
- **AVITOR v5, 5 TR (Dev, 5 Dec): a second body, from Dev's factory video:** `assets/standard/avitor_v5/` (`build.py` → `avitor_v5_5tr.glb`).
  Rev 1 rejected (too bright, wrong proportions, toy-like, logo low effort). Rev 2 rules: front 48 in wide, 22 in deep, cabinet
  52 in tall (Dev's 56 in includes the pallet; the front sits between square and rectangle, like the video). Realistic, NOT a
  1:1 copy: guard-mounted fans standing proud (no fan wiring), threaded UPVC water adaptors on brass nipples, hex bolts, fine
  coil fins, warm khaki from the video (#8C7D63). Logo: big printed lockup on the right side panel + the triangle mark
  top-left on the front, lined up with the left fan; never a plate, never just centred. Proofs in real daylight (sky HDRI + sun)
  on a concrete pad, never a flat white studio. Built and rendered on Dev's Mac runner (`render/mac/*.json`).
  v4 stays the film/print machine until Dev says otherwise.
- **Keynote v2:** keeps the original keynote script word for word (Dev, 26 Nov); open decisions listed in `docs/method/README.md`.
- **Every film is rendered fresh (Dev, 13 Nov):** never reuse clips or frames from earlier renders in a new film. Test frames are for measuring only.

## Memory: GitHub first
- Everything that matters goes into the repo, then gets pushed: decisions, rules Dev sets, research findings, plans,
  scripts, and every finished file. Concise, no fluff, no raw jargon dumps.
- Where it goes: rules → this file, `docs/QUALITY_STANDARD.md`, `docs/TECHNICALS.md`, `docs/TASTE.md`; method & proofs → `docs/method/`; decisions → `docs/DECISIONS.md` (dated, one line each);
  research → `docs/research/<date>_<topic>.md` with sources; film plans → `docs/films/`; status → `00_LATEST_CONTEXT.md` & `HANDOFF.md`.

## Notifications
- Never send push notifications or "needs your review / done" alerts. Dev is always in the chat. Files go in the reply
  only, never as proactive notifications.
