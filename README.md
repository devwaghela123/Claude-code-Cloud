# AVITOR — review branch (`claude/review-pack`)

A slim copy of the repo for an outside review of our method (about 285 MB instead of ~8 GB). Every file sits at the
same path as on the main working branch `claude/gallant-mccarthy-u715j8`; nothing here is edited separately.

**Read `00_START_HERE/` first** (brief, goal, recipe, status, screenshots).
**The brief:** `docs/reviews/2026-11-26_PROMPT_antigravity_self_review.md`
**Start reading:** `docs/films/keynote_v2_pack/00_README.md`, then `CLAUDE.md` and `docs/QUALITY_STANDARD.md`.

| Path | What |
|---|---|
| `CLAUDE.md`, `00_LATEST_CONTEXT.md`, `HANDOFF.md` | hard rules, newest context, handoff |
| `docs/` (QUALITY_STANDARD, TECHNICALS, INSPECTION, CALCULATIONS, TASTE, DECISIONS) | the regulations and the decision log |
| `docs/reviews/` | earlier reviews of the rules, and the brief |
| `docs/films/` | Keynote v2 plan and pack (goal, recipe, status, screenshots incl. Enrich v4), Enrich v4 plan, image boards |
| `docs/research/info_styles/` | the 11 information-style mock-ups |
| `film/keynote_v2/` | Keynote v2 concept-frame code (home, AVITOR court, interiors) |
| `film/f05v4/` | Enrich v4 code (set, shots, edit incl. the current air / water effects) |
| `film/lib/mep.py`, `film/tools/light_check.py` | pipe library + checks; the light check |
| `assets/standard/` | every asset's `build.py`, `SPEC.md`, `proof.jpg` (no .blend / .glb), shared helpers `_lib/`, the architecture kit, pipe style |
| `assets/library/` | the CC0 texture maps and HDRIs we use |
| `film/out/drafts/f05v4_enrich_1080p60.mp4` | Enrich v4 (2:32 cut) |
| `film/out/AVITOR_keynote_FINAL_1080p60.mp4` | the old keynote |

Clone just this branch:
```
git clone --depth 1 --single-branch --branch claude/review-pack https://github.com/devwaghela123/Claude-code-Cloud.git avitor-review
```
