# Keynote v2: full redesign of `AVITOR_keynote_FINAL_1080p60` (plan, 25 Nov 2026)

Dev: same explanations, same words; everything else replaced (the world, the building, the camera, light, type,
graphics). Not a polish of the old film. Concept frames: `docs/films/img/keynote_v2/` (before | after pairs).

## 1. What the old film is (measured, every frame: 11,444 frames, 3:11, 1080p60)
| Measure | Old keynote | What it means |
|---|---|---|
| Hard cuts | **1** in 3:11 | one floating camera orbiting a model: rule 3 ("not a game camera") |
| World | a dollhouse cut-away on a floating green square in a purple void | no place, no scale, no light source: reads as an app demo |
| Void share | about 60% of runtime is the same navy-purple gradient | one colour for every idea (rule 5) |
| Colourfulness | median 45 (fine) | colour comes from neon FX (glowing orbs, rings, sparks), not from light and materials (5b/5c) |
| Black level | 2nd-percentile luma median 11/255 (fine) | |
| Flat areas | median 10% of frame; "one more thing" 68% (black) | rule 5c |
| AVITOR | an old build (open fan, no guard, no delta), with neon orbit rings | rule 7b fails |
| Line-up | 6 bodies scaled to fake 3–20 TR | CLAUDE.md / 7b fail ("never fake sizes by scaling") |
| Pipes | glowing dots and lines; no real pipe is ever shown | rule 4 |
| Type | centred headline over the void + a topic-timer ring in every frame; footnotes ~8 px at 720p | 4b |
| Facts now wrong | "Six models, 3 to 20 TR" (now **seven**); "three-year **comprehensive** warranty" (banned word); "Avitor" heard as "Avatar" twice | must change |

What it does well and keeps: the script and its order, one idea per beat, the count-up (570), the 16/30/55 trio,
the Apple-style "three things" structure, the end card.

## 2. The redesign idea
**One real home of an HNI Mumbai family (a contemporary Juhu / Alibaug bungalow: exposed concrete, travertine, teak,
glass, deep canopies; no stereotype), one evening, filmed like a product film.** The film follows a family home from blue hour to
night: every line of the voice gets a real picture in that home (its yard, its rooms, its pipes, its machine). The
abstract beats ("three things", "one machine", the models) move to a dark product stage, the only place that is not
the home. Two worlds only: **the Home** (warm, lived-in, motivated light) and **the Stage** (black, the AVITOR lit
like a car launch). No void, no orbit, no neon.

- **Picture:** Blender Cycles (not Remotion / three.js), regulations 3b, 4b, 5b, 5c, 5d, 7b; 24–50 mm, level camera,
  f/4–5.6, 25–45 shots (2–6 s each) instead of one camera move.
- **Information:** the 4b system from Enrich v4: lower thirds without boxes, one big number beside its subject,
  tags tracked to real objects, a real split image for comparisons. No timer ring.
- **Type:** General Sans + Clash Grotesk (as Enrich v4); 24 px minimum at 1080p; footnotes readable on a phone.
- **Sound:** the same voice lines (Lily); the two fact lines re-voiced; a recorded or generated score; real Foley
  (water, the fan, the app click); −16 LUFS.

## 3. Scene by scene (same words; new picture)
| # | Time | Words (kept) | Old picture | New picture | Assets |
|---|---|---|---|---|---|
| 1 | 0:00 | "Every home needs two things, cool air and hot water." | dollhouse orbit in a void | blue hour, the home seen from its lawn, warm rooms behind glass; then a cool bedroom, a steaming shower | villa (re-materialled), sofa_set, dining_set, designer_lighting, tree_pack, set_home_bedroom, set_home_bathroom |
| 2 | 0:07 | "Today that takes two separate machines. Your AC cools your room while its outdoor unit heats up the air outside." | dollhouse, sparks out of a wall box | the neighbour's wall: split outdoor units on brackets, hot air shimmer (heat haze, never drawn lines) | asm_regular_split_facade / split_outdoor, fx_thermal |
| 3 | 0:16 | "Then your geyser burns power to make that heat all over again. You pay twice." | interior zoom, glow | a geyser on a bathroom wall, its element glowing through a cut-away; "You pay twice." over a dim | geyser, asm_regular_geyser_wall, set_home_bathroom |
| 4 | 0:23 | "So today we are introducing three things…" ×2 | three neon orbs | the Stage: three objects on plinths (a cassette, a hot-water tap, a meter), each lit as it is named | cassette_4way, product_plinths, energy_meter_display |
| 5 | 0:38 | "…This is one machine, and we call it AVITOR." | old AVITOR with orbit rings | the three lights go out; one key light finds the v4 AVITOR (delta, wordmark, fan guard); wordmark lower third | avitor v4, rig_light_studio |
| 6 | 0:47 | "AVITOR cools your rooms too, but instead of heating the air outside, it simultaneously heats your water…" | dollhouse with dots | the home's side yard: AVITOR + tank, four pipes in one bundle into the wall; cut-away wall: blue pipes to the ceiling cassettes, red to the tank and the showers | avitor, hw_tank, pipe_kit (via mep.py), asm_ceiling_xray, cassette_4way |
| 7 | 1:04 | "A five-ton AVITOR warms about 570 litres of water every hour… ten hot showers…" | tank fill + sparkle columns | the real 500 L tank (`hw_tank` L500_PLANT), a thermal-camera pass (fx_thermal) rising; then the home's own showers running, one after another (quick cuts) | hw_tank, fx_thermal, shower_set, rain_shower_enclosure |
| 8 | 1:16 | "…up to 40% less power than a separate AC and geyser." | abstract bars | the home's meter, two readings side by side (split image), footnote | energy_meter_display, db_meter |
| 9 | 1:22 | "Cool air down to 16… warm air up to 30… hot water up to 55… Day and night. It switches by itself." | neon ring gauges | three rooms, one number each beside its subject (cassette louvres 16°, living room 30°, tap 55°); time-lapse blue hour → night | cassette_4way, floor_heating, sink_station |
| 10 | 1:35 | "And when winter comes, it warms your rooms too…" | stars over the dollhouse | the same living room, winter: mist on the glass outside, warm air from the cassette, a family blanket | set_home_living (relit) |
| 11 | 1:43 | "A standard VRF can cool your air. That's it. AVITOR also…" | two grey boxes + orbs | split image: a VRF outdoor unit (left) vs the AVITOR (right); AVITOR's five outputs appear as tags on real things | vrf_outdoor, avitor, floor_heating, pool_module |
| 12 | 1:56 | "Picture it at home, a chilled bedroom, a living room with warm floors… a warm pool outside…" | dollhouse with tags | a slow crane over the real home at night: each room lights as it is named, the pool last | the home set + pool_module |
| 13 | 2:14 | "Homes, hotels, hospitals, offices, industry, defence…" | white toy blocks | five real places, one 2 s shot each, each with its AVITOR yard | set_hotel_lobby, set_hospital_ward, set_office_floor, set_factory_bay, apartment_block |
| 14 | 2:22 | "**Seven** models, from three to twenty tons." (re-voiced) | 6 scaled bodies | the Stage: the one original AVITOR, 1:1; the seven sizes named in type only (Dev, 25 Nov: never resize by tonnage) | avitor v4 (5 TR body) |
| 15 | 2:26 | "Flats, bungalows, villas, row houses, penthouses…" | toy houses on a strip | five real home types along one street at dusk, tracking | apartment_block, villa ×3, balcony_set, penthouse_terrace |
| 16 | 2:37 | "So, three things… One machine." | orbs + old AVITOR | the Stage again: the three objects, then the AVITOR | as 4–5 |
| 17 | 2:47 | "Oh, and one more thing." | black, tiny text | the home's yard at night, one light on the machine | |
| 18 | 2:49 | "There is no gas inside your home, only water. And every AVITOR comes with a three-year warranty on the outdoor unit." (re-voiced, no "comprehensive") | chrome 3 | cut-away: only water pipes enter the home (blue/red), the refrigerant stays in the machine; "3-year warranty on the outdoor unit*" | asm_ceiling_xray, warranty_badge |
| 19 | 3:00 | "Weather changes. AVITOR doesn't." | rain over the dollhouse | the home in monsoon rain at night, warm inside; end card | the home set, rain (particles + wet shader) |

## 4. Concept frames (rendered for this plan, local CPU, $0)
`docs/films/img/keynote_v2/pair_*.jpg`: the old frame (left) and the new direction (right), same moment and words.
Built by `film/keynote_v2/concepts.py` + `home_v2.py`: the home is assembled from the new **architecture kit**
(`assets/standard/arch_kit`: real bricks repeated from a 3 × 4 module, window units with frames, mullions and sills,
sliding and pivot doors, coping, plinth, glass balustrade, timber fins, downpipe, slab canopy with downlights), furnished
with library furniture, the one original AVITOR + a 500 L tank, pipework through `film/lib/mep.py` (check passes:
ports, supports ≤ 1.6 m, no clashes). Cycles 64 spp, AgX, level cameras, f/4–5.6.
They are direction frames, not final shots: dressing, the people question and the home's architecture still need
the full pre-production pass.

## 5. What the asset library can and can't do yet (checked, not assumed)
- **Ready to use:** the v4 AVITOR (3/5/8 TR), hw_tank, split_outdoor, geyser, vrf_outdoor, cassettes, furniture
  (sofa_set, dining_set, designer_lighting), tree cluster, the light rigs.
- **Not hero quality:** `villa` is a massing model (boxes). Replaced: buildings are now assembled from `arch_kit`
  (Dev, 25 Nov). The other building assets (apartment_block, sets for hotel / hospital / office / factory) need the
  same treatment before scene 13 and 15.
- **Breaks rule 7b:** `villa`, `set_villa` and `set_studio` contain their own AVITOR (not the v4 asset); the
  palm-tree pair reads cheap. Fix in the assets before any film uses them.

## 6. Cost and time (estimates; nothing spent)
- 3:11 at 30 fps rendered + interpolated to 60 (as Enrich v4): about 5,700 frames. Measured on Enrich v4:
  $1.00 / 1,000 frames at 1080p 24–32 spp → **about $6–8 at 32 spp, $11–14 at 64 spp** on Modal (above the $2.50
  rule: needs Dev's OK).
- Work: hero home build + 5 place sets dressed + stage: the largest part; then shot builds, previs, a ~$1
  calibration render, proof block, full render, edit.

## 7. Decisions for Dev
1. Accept the two fact corrections in the words (seven models; no "comprehensive") and a re-voice of "AVITOR" where
   it was heard as "Avatar".
2. 30 fps (recommended for 3D) or native 60.
3. People in the home (a family, seen from behind / in silhouette) or no people.
4. The hero home: a bungalow (as the concept) or a sea-facing Worli / Bandra apartment.

## 8. Decisions on 26 Nov (Dev)
- **Script:** the new film uses the original keynote's voice-over **word for word** (`film/mg/src/timeline.json`,
  `film/edit/mg_lines.py`). Flag (Dev's call): two of those lines conflict with later product rules in `CLAUDE.md`:
  "Six models, from three to 20 tonnes" (the range is now seven models) and "three-year **comprehensive** warranty"
  (banned word). Kept as is until Dev decides.
- **The AVITOR gets its own court** (not left in a side yard): a 3.4 × 4.2 m court beside the house, 2.4 m walls with
  travertine coping, a timber louvre screen and a louvred gate on the garden side (the fan blows through it, 1.2 m
  clear), paved floor with a drain channel, a warm wall light. The machine, the tank and the four-pipe bundle live
  inside; pipework still through `mep.py` (check passes).
- **Interiors** are part of the film: the living room (ceiling cassettes, warm floor), the bedroom (cassette, bed),
  the master bathroom (stone vanity, brass, rain shower) — concept frames in `img/keynote_v2/`.
- **Fonts and information:** still open. `img/keynote_v2/type_options.jpg` shows three systems on one frame:
  A lower third without a box (Clash Grotesk + General Sans), B one centred line (Inter Display), C facts pinned to the
  real objects (General Sans).
