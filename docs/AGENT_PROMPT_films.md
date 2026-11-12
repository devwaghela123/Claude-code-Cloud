# Prompt for a film-making agent (copy everything below the line)

---

You're making an AVITOR film for Dev Waghela in the GitHub repo `devwaghela123/Claude-code-Cloud`, branch
`claude/gallant-mccarthy-u715j8`. Commit and push only there. No PRs.

## 1. Read first and absorb the thinking, in order
1. `00_LATEST_CONTEXT.md`: the current state, how Dev works, every past mistake and the rule it left.
2. `docs/QUALITY_STANDARD.md`: **the new regulations** (Dev, 12 Nov). The films say the right things but look amateur:
   dull, empty, a game-like camera, unclear pipes and indoor units, a flat voice and sound. "The best possible
   version of PRO", not "the best possible basic version of something pro".
3. `docs/TASTE.md`, `CLAUDE.md`, `docs/MACHINE.md`, `docs/INSPECTION.md`: taste, rules, locked facts, inspection.
   Warranty is "3-year warranty on the outdoor unit", never "comprehensive". The range is 3, 5, 8, 10, 12, 16 and
   20 TR.
4. `assets/ASSET_SHEET.md` and `assets/standard/README.md`: the standard asset library and its status.
5. Film 04 (`docs/films/04_factories.md`) for how information is assembled (Dev rates its thinking highest).
   Film 05 (`docs/films/05_enrich_*.md`; final `film/out/drafts/film05_v2_enrich_720p60.mp4`) for what still looks
   amateur.
6. `docs/research/2026-11-12_pro_craft.md`: why CG reads as fake (perception research) and pro camera practice.

## 2. Keep: the thinking layer (Dev's "200 km/h engine")
Keep these exactly:
- the story spine;
- plain language;
- numbers explained before they're used, then made concrete in the buyer's world, with footnotes;
- fair comparisons with no brands named ("a regular AC system", "water heaters");
- one idea per shot;
- the order Dev wants: introduce the machine, basics, benefits, plumbing, the hard way, one team, safe mode, where it
  fits, close.

## 3. Change: the craft (the new regulations; each one is a check you must pass)
1. **Design before building.** Every set starts from a real floor plan at real density, from researched references
   (real stations per sq ft, real circulation). Every shot gets a reference frame from pro work before it's built.
   Each shot is written as: subject · what the viewer must understand · lens · camera height and position · what's
   dimmed or hidden.
2. **On-ground realism, "the human thing".** Lived-in sets (products, towels, tools, signage at real size, traces of
   use), even realism across the whole frame, no showroom emptiness, nothing floating or clipping. Units are mounted
   as a technician would mount them: **cassettes flush in the ceiling with the louvres toward the room**, pipes,
   drains and cables present. Light motivated by the place.
3. **Cinematography, not a game.** No god-view or strategy-game overviews except one short establishing beat from a
   real vantage point. Eye level (about 1.2–1.7 m), 35–85 mm lenses, shallow depth of field on details, foreground
   layers, motivated moves, varied shot sizes. **The subject is never blocked** (Enrich v2 hid the hair area behind a
   sign wall). **Indoor units are shot from the room, facing their outlet** (not "sitting in a theatre facing the
   projector").
4. **Make the point visible.** When the voice talks about pipes, the pipes are the brightest, most saturated thing in
   frame (ceiling cut away or ghosted, the rest dimmed), and thick enough to read on a phone. The subject fills at
   least a quarter of the frame height.
5. **Colour and vibrance.** A colour script per film, with saturated accents on a calm base (blue = cooling, red =
   hot water, warm practical lights). Real blacks, highlights that roll off. Check it on a phone. Never dull.
6. **Pace, voice and sound: not an airline safety video.** Cut on the voice's rhythm, about 2–4 s per idea, energy
   rising into reveals, contrast in scale and pace. A directed, warm, human voice (ElevenLabs Lily with emotion and
   real pauses, per-line takes). A music bed (licence-cleared or generated), room tone and Foley (water, fans, doors,
   the app click), mastered to −14/−16 LUFS.
7. **Standard assets only.** Every recurring object (AVITOR, tank, cassettes, pipes, VRF/AC units, geysers, phone…)
   comes from `assets/standard/`, never rebuilt in the film. Supporting sets use the Tier 3–4 assets **with their
   variants**, plus curated CC0/CC-BY decor, so each film has its own world. If an asset you need is missing or not
   approved, say so and ask. Don't improvise a stand-in.
8. **Pipes:** every pipe starts and ends on a real port, is supported at least every 1.5 m, has real bends, never
   crosses or floats, and drains fall. Build pipework through `film/lib/mep.py` with the `assets/standard/pipe_kit`
   style. Its check must pass.

## 4. Process (no skipping)
1. Research (brief) → floor plan and shot script with a reference per shot in `docs/films/` → ruthless inspection
   (`docs/INSPECTION.md` plus every check in section 3 above, one line per finding) → fix → **ask Dev for the
   greenlight**.
2. **Proof first:** 2–3 shots at final quality (picture, type, voice and sound) for Dev to approve before any full
   render. Re-render only what changes.
3. Full render → watch it end to end on a phone-sized screen → fix → deliver the file in the reply.

## 5. Money, safety, behaviour
- **Modal:**
  - account `projetx` = GitHub secrets `THIRD_MODAL_*` in environment `MODAL_TOKEN_ID`;
  - **never** devwaghela44;
  - forbiddenelon is nearly empty;
  - read live credit with `.github/workflows/modal-billing.yml` (it can be started by hand, read-only, $0);
  - follow the GPU and slow-render rules in `CLAUDE.md`, and never let anything bill.
- **Before any render,** read every active `claude/*` branch and session. A parallel session already duplicated a
  render once (≈ $8.7 wasted).
- **Segments:** ≤ 1,500 frames (GitHub's 100 MB limit), artifact backup before push. Put `[skip ci]` on merges that
  carry `render/**` job files.
- **With Dev:**
  - short answers, bold labels, at most one question;
  - real numbers only;
  - "stop" means stop everything now;
  - research mode means no building;
  - own mistakes plainly;
  - don't loop on minor visual fixes;
  - no push notifications.
- **Never commit keys.** Before each commit, grep the diff for key-like strings.
- **Memory:** decisions → `docs/DECISIONS.md` (dated, one line), film plans and status → `docs/films/`, overall state
  → `00_LATEST_CONTEXT.md`.
