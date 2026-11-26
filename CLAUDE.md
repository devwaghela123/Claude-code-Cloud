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
- Never commit or publish credentials (Modal token lives only in `~/.modal.toml`; ElevenLabs key via `XI_KEY` env).

## Scripts and inspection (before any render)
- Every film gets a **shot script** (camera, picture, on-screen info, voice-over, fact tags per shot) in `docs/films/`,
  then the **ruthless inspection** in `docs/INSPECTION.md`: facts, what the picture implies, fair comparison, cascades,
  readability, taste, make-ability. Fix, log, then ask Dev for the greenlight. Repeat the visual passes on the first
  proof frames. Fast: one line per finding.

## Pipes and connections (Dev, 4 Nov)
- Pipes must be exact: every pipe starts and ends on a real port, is supported at least every 1.5 m, never crosses or
  floats, drains fall. Build pipework only through `film/lib/mep.py`; its check must pass before anything renders.

## Product facts (Dev, 12 Nov)
- Warranty: **"3-year warranty on the outdoor unit."** We do NOT give a comprehensive warranty: never write or say "comprehensive".
  On screen it always carries an asterisk: "3-year warranty on the outdoor unit*" with "*Terms and conditions apply." (Dev, 13 Nov)
- Words (Dev, 13 Nov): never "close", "closing", "shut" or other negative words about a client's business, and no shutter-down
  pictures. Openings start with a hook, not "every morning the doors open".
- Savings (Dev, 13 Nov): say "up to 40% less power" and show the comparison; no per-1,000 sq ft plates and no rupee maths.
- Configurations and after-sales may be shown: yard / terrace / shaft, several units side by side, one large tank or several
  smaller (Jivo's sizing software), safe mode, the app, our team always ready. Repairs: "built from standard, proven parts, so
  any trained technician can work on it" (never "anyone can fix it").
- AVITOR on screen (Dev, 25 Nov): always the one original body (`avitor_5tr_closed`), 1:1 shape and size, whatever the
  tonnage; no 3 / 8 TR variants, no resizing. Sizes are named in type only. Every unit stays fully inside the frame.
- Range: seven models, **3, 5, 8, 10, 12, 16 and 20 TR** ("3 to 20 TR").
- Refrigerant (Dev, 14 Nov): **R134a**. It stays sealed in the outdoor unit; only water goes inside. This overrides the
  R410A / R407C in the older tech sheet and BOMs.
- Building, checking and rendering: **`docs/TECHNICALS.md`** (preflight before any Modal job).
- Sizing, piping and hot-water maths: **`docs/CALCULATIONS.md`** (8.75 TR per 1,000 sq ft, 120–140% diversity, block load).

## Regulations (Dev, 13 Nov): read `docs/QUALITY_STANDARD.md` before any film work
- Hook in the first 10 s.
- Camera discipline (3b): no macro crops or zooms, subject whole, 24–50 mm, physical depth of field
  (f/5.6 wide, f/4 product, focus on the subject), camera level + lens shift, no shimmer.
- Information without boxes (4b).
- Light (5b): motivated light + shaped film lights, real shadow.
- No solid colours (5c): albedo 0.03–0.80, walls saturation ≤ 0.35, skirting / shadow gaps. Light (5b): IES,
  gobos, ≥ 4 diffuse bounces, no caves. Optical finish (5d): glare + light grain.
- One AVITOR per site, sized by `docs/CALCULATIONS.md`; four pipes in one clean bundle.
- **AVITOR source of truth:** only `assets/standard/avitor` v4 (`avitor.blend`, `avitor_5tr_closed.glb`,
  `avitor_5tr_open.glb`). Never rebuild or restyle the machine in a film script, and never use old builds (rule 7b).
- Current plan: `docs/films/05_enrich_v4_PLAN.md`.

- **Every film is rendered fresh (Dev, 13 Nov):** never reuse clips or frames from earlier renders in a new film. Test frames are for measuring only.

## Memory: GitHub first
- Everything that matters goes into the repo, then gets pushed: decisions, rules Dev sets, research findings, plans,
  scripts, and every finished file. Concise, no fluff, no raw jargon dumps.
- Where it goes: rules → this file or `docs/TASTE.md`; decisions → `docs/DECISIONS.md` (dated, one line each);
  research → `docs/research/<date>_<topic>.md` with sources; film plans → `docs/films/`; status → `HANDOFF.md`.

## Notifications
- Never send push notifications or "needs your review / done" alerts. Dev is always in the chat. Files go in the reply
  only, never as proactive notifications.
