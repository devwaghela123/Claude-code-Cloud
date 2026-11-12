# Context transfer: everything new since Enrich v2 was delivered (11 Nov 12:37 UTC → 12 Nov evening)

For a Claude session that already knows AVITOR, the films and Dev, but not the last day. Read this, then the files it
points to. Branch: `claude/gallant-mccarthy-u715j8` (the main line now; it holds everything from `epic-gates` too).

## 1. Status in one look
- **Film 05 v2 (Enrich)**
  - delivered: `film/out/drafts/film05_v2_enrich_720p60.mp4` (3:43, 720p60);
  - spoken "comprehensive" bleeped;
  - the on-screen text at 3:12 and the end card still say "comprehensive";
  - Dev's verdict: still amateur. **Only about 25% better than before.**
- **Renders:** nothing running. Dev's PC runner is stopped.
- **Asset library:** started 12 Nov. **29 of 244 planned assets done** (re-counted 12 Nov evening):
  - all of Tier 1 and Tier 2, with the review fixes applied;
  - `false_ceiling` (the Tier 3 sample);
  - the salon pack #32–#40: styling station, styling chair, backwash unit, pedicure chair, manicure table, reception
    desk, retail shelf, hood dryer, treatment bed.

  More is being built by another agent on Dev's Mac.

## 2. New rules (must follow)
- **Warranty:** "3-year warranty on the outdoor unit." **Never "comprehensive"** (`CLAUDE.md`).
- **Range:** seven models, 3, 5, 8, 10, 12, 16 and 20 TR.
- **Sizing and hot-water maths:** `docs/CALCULATIONS.md` (8.75 TR per 1,000 sq ft under 15 ft ceilings; 120–140%
  diversity; block load).
- **`docs/QUALITY_STANDARD.md`** is the new bar. Dev, in his words: "the best possible version of PRO", not "the best
  possible basic version of something pro". The message (what we say) is right; the craft (how it's shown, voiced and
  sounded) is amateur. The 8 rules:
  1. **Design before building:** real floor plans at real density; a pro reference frame for every shot.
  2. **On-ground realism:** lived-in, even realism across the frame, units mounted as installed.
  3. **Cinematography, not a game:** eye level, 35–85 mm, no god-view, **the subject is never blocked**, indoor units
     shot from the room, facing their outlet.
  4. **Make the point visible:** pipes being talked about are thick, saturated, the brightest thing in frame.
  5. **Colour script and vibrance.**
  6. **Pace, voice and sound:** 2–4 s per idea, a directed voice, music and Foley. Not an "airline safety video".
  7. **Standard assets only** (from `assets/standard/`).
  8. **Process:** script → inspection → proof at final quality → greenlight.
- **Don'ts measured on Film 05 v2** (end of `QUALITY_STANDARD.md`). Examples:
  - 5 chairs + 3 basins in 1,500 sq ft;
  - an Enrich sign wall hiding the styling floor;
  - "every chair taken" over empty chairs;
  - an 11 s average shot (one lasted 41 s);
  - colourfulness 25 (target ≥ 30), lifted blacks;
  - 7–9 px footnotes (minimum 16 px at 720p).
- **AVITOR look (Dev):**
  - the fan opening sits in the left half of the front;
  - the grille is a simple circle, with no wire guard and no fan visible from outside;
  - pipes have realistic bends.

  Dev then approved the AVITOR v2 build with height +14% and the fan shifted per his note. Use
  `assets/standard/avitor` as-is.

## 3. The asset library (new)
- **Where:** `assets/standard/<id>/`. Each has `build.py`, `<id>.glb`, `<id>.blend`, `SPEC.md` (real dimensions with
  sources) and `proof.jpg`. Shared builder: `assets/standard/_lib/std.py`. Conventions and QA:
  `assets/standard/README.md`.
- **The plan:** `assets/ASSET_SHEET.md`

  | Tier | What | Count | Status |
  |---|---|---|---|
  | 1 | AVITOR system | 9 | ✅ |
  | 2 | Regular-way kit, unbranded | 10 | ✅ |
  | 3 | Building fabric | 12 | in progress |
  | 4 | Setting packs (salon / spa / gym / hotel / factory / home / hospital / exterior) | 63 | ⬜ |
  | 5 | Production accelerators: ready sets, assemblies, light/fx/camera presets, dressing (`assets/TIER5_BRIEF.md`) | 50 | ⬜ |
  | 6 | General library: building essentials, normal furniture, fill packs so insides never look empty, premium, information design (`assets/TIER6_BRIEF.md`) | 100 | ⬜ |

- **Rules:**
  - one sample per new tier, then wait for Dev's "go";
  - at least 3 variants per Tier 3–6 asset, so films don't look alike;
  - nothing tiny;
  - no people or animals;
  - $0 (local CPU).
- **Prompts for agents:** `docs/AGENT_PROMPT_assets.md`, `docs/AGENT_PROMPT_films.md`.

## 4. Money (Modal, read 12 Nov 09:15 UTC)

| Account | Left | Note |
|---|---|---|
| `projetx` (secrets `THIRD_MODAL_*`, environment `MODAL_TOKEN_ID`) | about $7.80 | the one to use |
| `forbiddenelon` | about $3 | |
| `devwaghela44` | — | **never use** (it billed $12.77) |

- Credits reset 1 Dec.
- Read billing with `.github/workflows/modal-billing.yml` (it can be started by hand, $0).
- Lesson: a parallel session duplicated a render (≈ $8.7 wasted). Check every `claude/*` branch before any render.

## 5. Can we remake the Enrich film now? Start pre-production now, render later.
- **Ready now:** everything that tells AVITOR's story:
  - AVITOR + tank;
  - cassettes 4-way / compact / 1-way, ducted unit;
  - pipe kit with real bends;
  - the full regular-way kit (VRF, split AC, wall split, geysers, sockets, copper lines);
  - controller and phone.
- **Now also ready:** the false ceiling and most salon furniture (#32–#40).
- **Still missing:**
  - the fill packs that stop the salon looking empty (Tier 6 #49 salon station pack, #46 reception front, #48 retail
    shelf contents, #38 bathroom);
  - the ready salon set (Tier 5 `set_salon`);
  - shower / vanity (#41–42) for the wash area.

  Rendering before the fill packs exist would repeat Film 05 v2's empty-salon problem.
- **Recommended:**
  1. **Now:**
     - Enrich v3 pre-production in `docs/films/05_enrich_v3_*.md`;
     - a real floor plan for a 1,500–2,000 sq ft full-service salon (real station counts);
     - a shot script with a pro reference per shot (2–4 s per idea);
     - colour script;
     - voice and sound direction;
     - inspection against `QUALITY_STANDARD.md` and its don'ts.

     None of this needs the new assets. Keep the v1/v2 script's thinking.
  2. **Re-order the asset agent** to the film's needs: salon fill packs → `set_salon` (real floor plan, cameras,
     variants).
  3. **Proof shots** of the machine side as soon as the script is approved (AVITOR in its yard, cassettes from the
     room, the ceiling x-ray). The salon proofs follow when the set lands. **Render the full film only after the
     salon set passes review.**

## 6. Read, in order
1. `00_LATEST_CONTEXT.md`
2. `docs/QUALITY_STANDARD.md`
3. `docs/CALCULATIONS.md`
4. `assets/ASSET_SHEET.md`
5. `assets/standard/README.md`
6. `docs/AGENT_PROMPT_films.md`
7. `docs/films/05_enrich_*.md`
8. `docs/research/2026-11-12_pro_craft.md`
