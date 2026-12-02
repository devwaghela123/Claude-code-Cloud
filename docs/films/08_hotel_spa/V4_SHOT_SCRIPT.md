# AVITOR for Hotels v4: shot script (2 Dec 2026)

**Format:** 4:41.5 (281.5 s), 1080p, native 60 fps, Lily, −16 LUFS.

**How it was made:** v4 adds to v3 instead of remaking it (Dev, 13:21 IST). Eight new shots were rendered on Modal; the rest are v3 clips, recut.

**Code:**
- `film/hotel/v3/film_v3.py`: the picture. v4 adds the banquet, gym, spa suite (plain, hot scan, cold scan), the winter room floor scan and the size line-up.
- `film/hotel/v3/cut_v4.py`: the cut, with panels, titles, ambience and music cues.
- `film/hotel/v3/vo_lines_v4.json`: the voice lines.
- `film/hotel/v3/extras_v4.py`: music and ambience.

## Voice
- Lily on multilingual v2, at stability 0.42, similarity 0.75 and style 0.28 (v3 was 0.5 / 0.75 / 0.15).
- The lines are written to be spoken: short beats, a rule of three, questions, and ellipses and dashes for breath.
- Every "Avitor" is still measured against the keynote.

## Sound
- An ambience bed runs under every scene: lobby, room, shower, city roof, laundry, banquet hall and pool. Each is level-matched.
- Music plays only in parts:
  - M_build: from the three-things build-up to the logo;
  - M_spa: the spa and the pool;
  - M_end: the last 50 s.
- There are no sound effects for machines, boilers or heaters.

## Blocks (start s · voice · picture · panel or title)

| s | Voice | Picture | Panel / title |
|---|---|---|---|
| 0.0 | V01 "Every great hotel… runs on comfort." | H01 lobby walk-in | none |
| 11.0 | V02 the needs | H03 room · **H30 banquet** · **H31 gym** · H04 shower · H16b hot tub | none |
| 26.9 | V03 "pulls the heat out… throws it into the air" | H05 x-ray · H05b riser · H05c roof haze | titles |
| 38.4 | V04 "a boiler burns fuel… you pay twice" | H06 boiler | "You pay twice." |
| 48.4 | V05, V06 "three things… Are you getting it?" | card | the three words build, then "Are you getting it?" |
| 63.6 | V07 "one machine… Avitor" | H07 studio reveal → **logo card** | logo |
| 72.6 | V08 "standard HVAC throws heat outside, Avitor heats your water" | H19 today's roof · H05c haze · H10 AVITOR roof | the difference |
| 87.2 | V09 chilled water to every room | H08 x-ray · H18 roof | none |
| 101.8 | V10 only water above the bed | H11 | none |
| 111.8 | V11 20 TR → about 2,000 L an hour, about 35 showers | H18 roof · H04 shower | **conversion 1** |
| 122.1 | V12 heat banked overnight | H12 night · H13 morning | **conversion 2**: about 93 kWh of heat, about 10 L of diesel a boiler no longer burns\* |
| 132.7 | V13 16 / 30 / 55 / 7 °C | H20 · H24 | **temperature panel** |
| 146.0 | V14 kitchen and laundry | H14 · H15 · H15b | titles |
| 158.6 | V15 "In the gym? It stays cool…" | **H31 gym** | "Gym: cool and fresh, all day" |
| 164.6 | V16 banquet hall | **H30 banquet** (white satin) | "Banquet hall: a full house, cool all night" |
| 173.2 | V17 "And then… there's the spa." | H16 pool hall | "The spa" |
| 177.2 | V18 the spa features | **H34 hot floor scan** · **H32 treatment room** · **H37 cold floor scan** | warm floors · treatment rooms · warm towels · "Summer: the same floor runs cool" |
| 188.5 | V19 no separate pool heat pump | H16 · H16b | "Standard system: + a separate heat pump for the pool" → "AVITOR: no extra heat pump" |
| 200.6 | V20 winter, floors too | H17 · **H35 room floor scan** | "Winter: rooms up to 30 °C" · "Warm floors too" |
| 210.2 | V21 up to 40% less power | H18 | **animated bars** + footnote |
| 218.7 | V22 the same space | H19 · H20 | **checklist** |
| 231.6 | V23 safe mode | H21 · H10 | **phone alert** |
| 243.3 | V24 standard parts | H26 · H07 | title |
| 248.5 | V25 seven models | **H36 line-up**: 3 · 5 · 8 · 10 · 12 · 16 · 20 TR | sizes |
| 257.5 | V26 recap | montage | none |
| 266.9 | V27, V28 the warranty | H25 lobby | "3-year warranty on the outdoor unit\*" |
| 273.5 | V29 end line | end card | none |

Shots in **bold** are new for v4.

## Inspection (one line per finding)

**Facts**
- 16, 30, 55 and 7 °C, "up to 40% less power\*", seven models from 3 to 20 TR, and "3-year warranty on the outdoor unit\*" are all on the register.
- "Comprehensive" and "VRF" appear nowhere.
- **Estimates, flagged for Jivo:**
  - 20 TR means about 70 kW of cooling plus about 23 kW of compressor work, so about 93 kW of heat. At a 40 K rise (15 to 55 °C), that is about 2,000 L an hour.
  - At 55 L a shower, that is about 35 showers an hour.
  - About 93 kWh of heat equals about 10 L of diesel at about 10 kWh/L and about 90% boiler efficiency.
- **Open for Jivo:**
  - Floor cooling: its water temperature is not on the register, and 7 °C under a floor would condense.
  - Pool heating at hotel scale.
  - Legionella: hot water is banked at 55 °C.
- **Removed:** the "sealed circuit" (H09, H23), as Dev asked. H33, the spa shower, was dropped.

**What the picture implies**
- The line-up shows one body, scaled 0.80 to 1.60. This breaks rule 7b ("one 1:1 body") because Dev asked for the clip. It is labelled as sizes only, not real dimensions.

**Fair comparison**
- Today's roof and the AVITOR roof are shot from the same camera, in the same light.
- The pool heat-pump point is made in titles over the same pool.

**Taste and light (QUALITY_STANDARD 5b)**
- Spa and banquet are white marble and satin, oak and charcoal, with no tan.
- Light: daylight through glass with portals, 5,500 to 7,500 K; warm practicals at 2,900 to 3,600 K; IES downlights.
- The spa is furnished: treatment bed with face cradle, towel shelves, oil trolley, heated towel rail, loungers, tea and plants.
- The floor x-ray is a scan band that sweeps a solid floor, red for heating and blue for cooling, not a glowing block.

**Regulations**
- "Busiest hour" was cut, because the gym is empty; it now reads "all day long".

**Make-ability**
- New shots: v4n ($2.67, superseded), v4s ($3.33) and v4b ($0.63), all on the forbidden account's free credit.
- Total: **$6.63 list of the $10 budget.**

## Delivered
- **Master:** `deliver/hotel_v4_master/` (three parts and a README; 255 MB, sha256 `80de5771…03ab`).
- **Web copy:** `film/out/AVITOR_for_Hotels_v4_1080p60_web.mp4`.
- **Review:** 100 frames from the cut, in `docs/films/08_hotel_spa/v4_review/`.
