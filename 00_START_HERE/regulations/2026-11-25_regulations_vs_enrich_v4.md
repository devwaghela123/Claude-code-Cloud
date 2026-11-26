# 2026-11-25 · The regulations, checked against the film they were written for (Enrich v4)

Rules read: `docs/QUALITY_STANDARD.md` (rules 1–8, 3b, 4b, 5b, 5c, 5d, 7b, three "don'ts" lists), `CLAUDE.md`,
`docs/TECHNICALS.md`, `docs/reviews/2026-11-14_external_visual_review.md`. Film read: `film/f05v4/` (build + edit),
`docs/DECISIONS.md` 13–14 Nov. Made by another session (`session_01BGvAgk…`); the plan and most rules came from this one.

## 1. The rules contradict each other (fix first)
| # | Line A | Line B |
|---|---|---|
| C1 | "AVITOR design corrections" (12 Nov): "a simple circle: no wire guard, no fan visible from outside" | 7b (13 Nov): v4 has "black domed wire fan guard with spokes, the fan visible" |
| C2 | `assets/standard/README.md`: AVITOR brand = "wordmark, no delta" | 7b: "colour delta logo top right" |
| C3 | Rule 3: "35/50/85 mm lenses, shallow depth of field on details" | 3b: 24–50 mm (85 for one hero), never wider than f/4 |
| C4 | Don'ts v2: no shot under colourfulness ~30 | 5b (recalibrated): colourfulness ≥ 25 |
| C5 | TECHNICALS: final = 64 spp, native 60 fps, 30 s blocks | What Dev approved on budget and v4 did: 30 fps + interpolation to 60, 24–32 spp, one job per pass |

## 2. Rules the v4 film broke
| Rule | What v4 did | Weight |
|---|---|---|
| 7b + CLAUDE.md: "only 3, 5, 8 TR shown; never fake sizes by scaling" | 4:18 line-up shows 10/12/16/20 TR as the 8 TR body scaled ×1.06–1.32 (`film_build.py` SIZES), footnoted "indicative" | **High**: a fact rule, broken knowingly |
| 3b: 64 spp final, boiling < 0.3 | 32 spp (main), 24 spp (inserts); boiling not logged | Medium |
| "30 s blocks, block N+1 after N passes" | one 4,763-frame job, then one insert job | Low (cost was fine) |
| 1: a reference frame for every shot | no reference board for v4 shots in the repo | Medium |
| 6: music bed + Foley | synthesised room tone, hum, water and a quiet pad (no recorded ambience could be downloaded) | Medium |

## 3. Rules written but never enforced in code
- `film/tools/light_check.py` still gates on the old median < 0.45 and ≥ 15% shadow pixels, which 5b retired because they push rooms into caves. Colourfulness gate still 30, not 25.
- `std.M()` does not clamp albedo to 0.03–0.80 (5c says it does). Skirting / shadow gaps exist in the v4 salon only, not in the shared room builder.
- 5c's "no flat area > 5% of frame" and 3b's boiling measure have no tool.
- 4b type rules (24 px minimum, safe margins) live in `edit_film.py` constants only, not as a check.

## 4. Still open (Dev's decisions, blocking rule text)
- 60 fps vs 30 fps (reviewer and cost both point to 30; the rule text still says 60).
- Pipe jackets: saturated blue/red vs muted cladding.
- Whether a "busy" salon needs people.

## 5. Structure
358 lines, 16 rule sections, three separate don'ts lists, rules dated 12–14 Nov layered on top of each other without
removing the old line. An agent reads them in order and meets the older (wrong) line first (C1, C3). Hard numbers sit in
three files (QUALITY_STANDARD, TECHNICALS, CLAUDE.md) that disagree.

## 6. Recommended fixes, in order
1. Delete the 12 Nov "no wire guard / no fan visible" line and the README "no delta" line (7b wins).
2. Decide the 10–20 TR line-up: remove the scaled bodies, or Dev changes the rule. Then re-edit the line-up shot.
3. Make TECHNICALS the single source for render numbers (fps, spp, blocks) and update it to the approved method.
4. Bring `light_check.py` and `std.M()` in line with 5b / 5c; add the boiling and flat-area checks.
5. Merge the three don'ts lists into one table (rule → don't → check → tool), newest rule replaces the old line.
6. Close the three open decisions so the rule text stops saying "Dev's call".
