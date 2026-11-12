# Extension prompt: continue the AVITOR work in another session (12 Nov, night)

Paste the block below into the session that already got the context-transfer prompt.

---

Continuing from where we left off. Same branch `claude/gallant-mccarthy-u715j8`. Pull first. The newest state is
written down, so read these before anything else:
- `docs/CONTEXT_TRANSFER_2026-11-12.md`
- `docs/QUALITY_STANDARD.md` (new **rule 5b, light and colour realism**: motivated base light plus shaped, hidden film
  lights such as fill, rim, hero kicker and light linking; never a flat, even brightness; measured checks before any
  proof)
- `docs/films/05_enrich_v3_ASSETS.md` (what's built, what's missing, what to source free)
- `assets/standard/set_salon/SPEC.md` (the "Fixes" section and its open items)

## Where we are
- **The asset library has 98 assets.** Tiers 1–4 are complete (AVITOR system, regular-way kit, building fabric,
  every setting pack). Tier 5 has 4 so far: `set_salon`, `asm_avitor_yard`, `fx_waterflow`, `dress_salon`. The Gemini
  asset agent hit its limit, so **you take over the asset work too.**
- **`set_salon` was broken** (an empty, white room). I fixed it:
  - the furniture renders;
  - exposure is sane;
  - the AVITOR sits outdoors in a service yard (it's air-source);
  - pipes start on its real ports, with real bends: two blue to every cassette, two red to the tank;
  - the cameras are unblocked;
  - the x-ray is at eye level.

  Dev said it "looks fine". Don't redo what works.

## Do next, in this order (show me each step; wait for my "go" where marked)
1. **Finish `set_salon`'s open items:**
   - **The tank must be visible** in the yard beside the AVITOR, connected by its two red pipes. Use the newest tank
     design (`assets/standard/hw_tank`). If it reads as a plain water heater, fix that asset first: proportions next
     to the AVITOR, the red band, an insulated jacket, a manifold of four pipes, a pad.
   - **Sizing:** 1,650 sq ft needs about 14.4 TR (`docs/CALCULATIONS.md`). Show two 8 TR AVITORs side by side (or
     build the 16 TR) instead of one 5 TR. Add cassettes to match (about 1 indoor unit per 2 TR).
   - **Relight it under rule 5b** with the Tier 5 rig approach. Show a light/shadow pass and pass the measured checks.
   - **Fill it.** Source free first: Poly Haven CC0 (plants, vases, books, frames, lamps, PBR finishes), then
     BlenderKit free and Sketchfab CC0/CC-BY (towels, robes, products, rugs). Unbranded labels, slimmed with
     `film/models05v2/slim_asset.py`, credited in `film/CREDITS.md`. No people, no animals. The salon must not read
     empty, and the mirrors should reflect a full room.
   - Then **show me one proof (all 5 cameras) and wait for my "go".**
2. **Enrich v3 pre-production** (no renders):
   - a real floor plan;
   - a shot script with a pro reference per shot (2–4 s per idea);
   - a colour script and lighting plan per shot (rule 5b);
   - voice and sound direction;
   - inspection against `QUALITY_STANDARD.md` and its don'ts. Keep the v1/v2 script's thinking.

   **Wait for my greenlight.**
3. Proof shots at final quality, then the full render. Only after I approve the proofs.

## How we work (unchanged)
- **Answers:** short, bold labels, at most one question; real numbers only, labelled estimates otherwise.
- **Process:**
  - "stop" means stop everything at once;
  - research mode means no building;
  - own mistakes plainly;
  - don't loop on minor fixes;
  - no push notifications.
- **Money:** $0 by default, local CPU. Modal only on `projetx` (never devwaghela44), and only when it's genuinely
  faster (from this cloud session Modal goes through GitHub Actions with ~5–8 min overhead). Check credit with
  `.github/workflows/modal-billing.yml`. Before any render, check every `claude/*` branch for duplicate work.
- **Product facts:** "3-year warranty on the outdoor unit" (never "comprehensive"); seven models, 3–20 TR.
- **Memory:**
  - commit and push to the branch after each step;
  - decisions → `docs/DECISIONS.md`, one line each;
  - status → `00_LATEST_CONTEXT.md` and the asset sheet.
