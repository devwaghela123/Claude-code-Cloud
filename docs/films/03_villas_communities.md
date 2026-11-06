# Film 03: Villas and gated communities. Concepts (Dev, 5 Nov)

Brief: same characteristics as Film 02 (keynote structure, buyer benefits, plain equivalences, plumbing clarity, the
"hard way" comparison, safe mode, app, warranty, recap, end card, ≤ 4 min), but **new visuals**: no more dollhouse
cutaway boxes and piece-by-piece rooms. Concept frames first (5 per concept), then Dev picks.

**Framing (honest limit, NICHE_FILMS §2):** AVITOR doesn't cool a township from one plant (20 TR is the biggest unit).
The film says: **one AVITOR per villa, one for the clubhouse.**

## What every concept must cover (the checklist)
| Beat | Line / visual |
|---|---|
| Intro | "This is AVITOR." The machine first, in the villa's side yard |
| Basics | Cools and heats water at the same time; 16 °C cool air, 55 °C hot water, 30 °C warm air in winter |
| The villa | 5-bedroom villa: bedrooms, living, kitchen, 4 bathrooms, pool, warm floors |
| Both at once | Cool bedrooms + hot showers + warm pool + warm floors, all together |
| Plumbing | Two blue (chilled out and back), two red (hot); only water inside, no gas; side-yard machine + tank |
| Hot water | 570 L/hr from a 5 TR, ≈ 10 hot showers an hour, free while it cools |
| Power | Up to 40% less power; ≈ 60 km in an EV for every full hour it saves* |
| The hard way | VRF + a geyser in every bathroom: you pay twice; 5 machines, bills, separate warranties |
| Peace of mind | Safe mode (one room pauses, the rest run), auto alert, one tap, one team |
| Community | One AVITOR per villa, one for the clubhouse (pool, gym, showers); no gas lines anywhere |
| Range | Seven models, 3–20 TR, sized to each building; patent applied |
| Recap + close | The at-a-glance card; "Weather changes. AVITOR doesn't."; end card |

*EV maths: one 5 TR at full load saves up to ≈ 10 kWh an hour (40% of ≈ 25.7 kW, Film 02 maths); a typical Indian EV
uses ≈ 0.15 kWh/km → ≈ 65 km, said as "≈ 60 km". Footnoted. Per hour, not per month, so it stays checkable.

## The four concepts (5 frames each, in the zip)
**A. The Glass House — one villa, one day.** Architectural photography of one real villa. No cutaways: the house is
glass-fronted, so we look in. Time of day tells the story: dawn (the machine, hot showers), noon (cool bedrooms + warm
pool), dusk x-ray (the ground and walls go see-through to show the pipes), winter night (warm air). Warm, human, premium.

**B. From Above — the community as a living map.** Aerial dusk/night flyovers with a tilt-shift miniature feel; data
drawn on the world (a ring on every villa's AVITOR, a savings panel, one villa turning amber for safe mode with an app
card), and the clubhouse. Best for developers and townships: scale, one-per-villa, peace of mind.

**C. Blueprint — the drawing comes alive.** Navy drafting paper and white linework: the plan, lines rising into the real
villa, pipes as engineering callouts, the "hard way" machines as drawings vs AVITOR solid, the master plan with a dot
per AVITOR. Clearest for plumbing and the comparison; feels engineered, not decorative.

**D. Product Hero — one machine, everything it feeds.** Apple product-film language: AVITOR alone on a graphite stage,
then real vignettes on plinths around it (a shower, a bed under a ceiling unit, a pool corner, an opened warm floor)
joined by red and blue pipes; the tank and 570; five machines vs one; the app and warranty. Fastest to read.

**Recommendation:** A as the spine (it sells the home), with B's aerial for the community beats and C's x-ray drawing
for the plumbing beat. One coherent look: real villa, real time of day, data and drawing only where they explain.

## Decision (Dev, 6 Nov): Concept C, Blueprint, for villas **and townships**
New wording throughout (same facts), and new comparisons a villa or township owner feels. Script: 32 lines, ~3:45 with
the recap. Voice job `render/film03/f03_vo.json`.

| # | Beat | Picture (blueprint: navy drafting sheet, white linework that turns solid where it matters) |
|---|---|---|
| 1 | Meet AVITOR | The machine drawn in lines, then solid; spec callouts 16° / 55° / 30° with leader lines |
| 2 | The villa on paper | Top-down plan; rooms labelled as the voice lists them (5 bed, living, kitchen, 4 baths, pool) |
| 3 | It rises | Camera tilts up; the drawing gains its walls; AVITOR + tank lit in the side yard |
| 4 | Two kinds of pipe | X-ray drawing: blue out-and-back to every ceiling unit, red to baths, kitchen, floors, pool; "only water" |
| 5 | 570 L/hr | Machine + tank drawn, the tank fills; ≈ 10 showers or ≈ 6 bathtubs an hour, at no extra cost while cooling |
| 6 | The usual way | Same villa with a VRF on the roof, 4 geysers, a pool heater: numbered balloons 1–6; heat out to the sky; copper gas lines in every ceiling; 6 warranties, 3 people to call |
| 7 | The morning switch | Detail bubble: a geyser switch and a 15-minute wait vs AVITOR's tank already hot |
| 8 | Power | Hatched bars, up to 40% less; ≈ 60 km EV per full hour saved; 8 kW of geysers off the walls (4BHK load sheet) |
| 9 | Peace of mind | One room hatched grey (paused), the rest flowing; app card; one team; 3-year warranty |
| 10 | Township | Master plan: villas, row houses, towers, clubhouse; a dot per home; 600 machines vs 100 for 100 villas |
| 11 | Range | Seven models in line, then solid, 3–20 TR |
| 12 | Recap | The whole story as a drawing's title block: a spec table |
| 13 | Close | "Weather changes. AVITOR doesn't." (brand line, kept) and the end card |

Maths and sources: 570 L/hr from 5 TR (locked); ≈ 10 showers (keynote); bathtubs: 570 L at 55 °C mixed with 25 °C mains
to 40 °C ≈ 1,140 L ÷ ≈ 180 L per bath ≈ 6; EV: ≈ 10 kWh saved per full-load hour ÷ ≈ 0.15 kWh/km ≈ 65 km, said "about
sixty"; 8 kW of geysers: `materials/09_bom_and_loads/4BHK_electrical_load.xlsx` (4 geysers, 8 kW); 600 vs 100: illustration,
one VRF + 4 geysers + a pool heater per villa (footnoted). Township = one AVITOR per home (flats in the shaft) + the
clubhouse; never one plant for the township. "Costs nothing extra" = only while cooling and hot water run together.

## Build notes (6 Nov)
- Dev on the concept frames: villa interior read hollow, the land was a grey void, townships looked like stacked
  containers. Fixed: lived-in interior (stair, living with TV wall and curtains, pooja niche, kitchen, ground-floor
  bedroom 4, three bedrooms upstairs with wardrobes and lamps), real land (lawn, beds, compound wall and gate, car porch,
  street, neighbours), community villas rebuilt (L-plans, set-back first floors, balconies, tile roofs or roof terraces with
  pergolas, walls, gates, porches), row houses with tile roofs, towers with an AVITOR per flat in the shaft.
- Villa is a **4 BHK** (the common gated-villa type; research `docs/research/2026-11-06_india_villas_townships.md`); t04/t05 re-voiced.
- **Pool beat (Dev):** the usual way, every pool or jacuzzi needs its own grey heat pump outside (drawn ≈ 2/3 of AVITOR,
  vents, its own pipes), heating only; AVITOR connects straight to the pool, warm in winter and **cooled at the peak of
  summer**. Flag: pool cooling is Dev's statement, not in the deck/patent; confirm with engineering before public use.
- Render `render/film03/f03_001.json`: 4:02, 720p30.
