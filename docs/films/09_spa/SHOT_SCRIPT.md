# AVITOR for Spas: shot script (2 Dec 2026)

**For:** owners, operators and consultants of upper-mid to top-tier Indian spas (research: `docs/research/2026-12-02_indian_high_end_spas.md`).

**The point:** a great spa needs heat and cold at the same moment, all day. One heat-recovery system covers both: the heat it pulls out of the rooms and the cold plunge becomes the spa's hot water.

**Format:** 3:28 (207.7 s), 1080p at native 60 fps. Tests run at 720p and 30 fps. Lily's voice, mixed to −16 LUFS.

**Code:**
- `film/hotel/spa/film_spa.py`: the picture. Every set is new apart from one treatment suite, the studio and the line-up.
- `film/hotel/spa/cut_spa.py`: the cut, with titles, panels, music and ambience.
- `film/hotel/v3/vo_lines_spa.json`: the voice lines, music cues and ambience cues.

**Sources for numbers:** conversions come only from `docs/reference/AVITOR_TECH_SPEC_3-12TR.md`. Nothing above 12 TR is quoted, except the seven-model range.

## Sets
| Set | What is in it | Light |
|---|---|---|
| Welcome lounge | White marble with a dark inlay, a fluted oak wall, a marble desk, a brass urli with floating marigolds, petals and candles, a carved jali screen, a sofa group with tea, the foot-ritual chair with a brass bowl, garden glass | Morning sun through the glass, 3,400 K downlights; a dusk version for the warranty shot |
| Thermal suite | An 8.5 × 4.6 m vitality pool, a Ø1.9 m cold plunge in dark stone, four heated stone loungers, a sauna and a steam room (each keeps its own heater), oak slats, a garden court | Blue hour outside, warm practicals inside |
| Ayurveda room | A teak droni, the Shirodhara stand with a thread of oil, oil warming in a brass pot inside a hot-water bath, a brass lamp, herb shelves, a jali in the east wall | Morning sun through the jali, patterned on the floor |
| Changing room | Four rain showers on dark stone (two running, with steam), a marble vanity with brass taps, an oak bench with towels, lockers, a skylight | Daylight from the skylight |
| Linen room | Towel shelves, two washer-extractors on the hot main, a towel-warming cabinet, an east window | Daylight against 3,200 K |
| Terrace plant court | Two AVITORs (one 1:1 body each) with a tank each, pipes through `mep.py` into the riser wall, a deck under a pergola, louvres, the city. The "today" version has two standard outdoor units, each with a heat plume, and a plunge chiller | Dusk and day |
| Back room (today) | A fired boiler with its flame, a yellow gas line, a hot pipe | Service light |
| Treatment suite | Reused from hotel v4 ("some reuse is fine") | Daylight |
| Studio and line-up | Reused from hotel v4 | Studio |

## Blocks
Columns: start (s), voice line, picture, panel or title.

| s | Voice | Picture | Panel / title |
|---|---|---|---|
| 0.0 | S01 "Forty… thirty-eight… twelve… twenty-four" | K01 foot bowl · K02 oil thread · K03 plunge · K04 treatment room | 40 °C the welcome · 38 °C the oil · 12 °C the plunge · 24 °C the room |
| 10.2 | S02 "A great spa runs on temperatures…" | K05 pool and plunge side by side | "Hot and cold, side by side, all day" |
| 17.4 | S03 today: heat thrown outside | K18 room → K06 today's terrace (heat plumes) | titles |
| 26.8 | S04 boiler burns gas; the plunge's own chiller | K07 boiler → K06b chiller | titles |
| 35.0 | S05 "Three machines. Three bills." | card | Air conditioning · Boiler · Plunge chiller |
| 42.0 | S06 "…one machine… Avitor." | K09 studio reveal → logo | logo |
| 51.0 | S07 heat out of rooms and plunge → hot water | K09b studio, water moving | titles |
| 59.3 | S08 two 12 TR on the terrace; only water comes down | K11 crane onto the plant court | "Two AVITOR 12 TR, on the terrace" |
| 70.2 | S09 the welcome | K12b foot ritual · K12 lounge | titles |
| 76.6 | S10 showers: about 1,800 L an hour, about 30 showers | K13a changing room · K13b shower | **conversion 1** |
| 89.8 | S11 plunge 12, pool 35 | K14 thermal suite | **two temperature tiles** |
| 98.7 | S12 the plunge's heat → hot water: 2,000 L, 25 to 12 °C | K15 floor x-ray (blue loop out, red loop back) | **conversion 2**: ≈ 30 kWh → ≈ 1,000 L |
| 113.1 | S13 loungers and warm floors | K16 loungers | title |
| 119.3 | S14 Ayurveda: the oil in its hot-water bath | K17a room · K17b oil bath · K02 the thread | title |
| 126.5 | S15 every room holds its temperature | K18 treatment suite | title |
| 130.8 | S16 six towels, washed warm | K19 linen room | title |
| 137.1 | S17 the pair: about 3,600 L an hour, half a gas cylinder | K20 dolly along the court | **conversion 3** |
| 149.7 | S18 winter, rooms up to 30 °C, floors | K21 Ayurveda floor scan (red) | titles |
| 158.5 | S19 up to 40% less power | K22 terrace wide | **bars** + footnote |
| 165.1 | S20 why two: safe mode, the alert | K23 push from the pair to unit A's amber lamp | **phone alert** |
| 179.9 | S21 seven models, 3 to 20 TR | K24 line-up | sizes |
| 186.5 | S22 recap | montage | none |
| 193.7 | S23, S24 one more thing: the warranty | K26 lounge at dusk | "3-year warranty on the outdoor unit\*" |
| 200.7 | S25 end line | end card | none |

## Fact tags
| Claim (voice / screen) | Source |
|---|---|
| 40 °C foot bath, 38 °C Shirodhara oil, 12 °C plunge, 35 °C vitality pool, 24 °C room | Research: oil at about 38 °C (Ananda); plunge 7–15 °C; vitality pool 33–36 °C. **40 °C foot bath and 24 °C room: example setpoints, an assumption.** |
| One 12 TR → about 1,800 L/hr of 50 °C water, about 30 ten-minute showers | Spec sheet: 53.2 kW heating; tech reference conversions |
| 2,000 L plunge from 25 to 12 °C → about 30 kWh → about 1,000 L of hot water | Tech reference, spa conversions |
| Two 12 TR → about 3,600 L/hr (3,670), the heat of about 9 kg of LPG an hour, about half a 19 kg cylinder | Tech reference, spa conversions |
| About six towels per guest | Research (ISPA Pulse) |
| Rooms up to 30 °C in winter · up to 40% less power\* · seven models, 3 to 20 TR · 3-year warranty on the outdoor unit\* · safe mode and phone alert | Register (CLAUDE.md, F2, F4, F5, F11) |
| Only water comes down; the refrigerant (gas) stays sealed in the machine | F6, F20 |

## Inspection (one line per finding)

**Facts**
- FIX: "12 TR" appears only as two units for this spa. Its output figures come from the 3–12 TR sheet, and 16 and 20 TR appear only in the line-up.
- FIX: the old "570 L/hr per 5 TR" figure is not used anywhere. It is superseded by the sheet.
- NOTE: conversions are estimates, footnoted on screen: 25 °C mains, the rated 50 °C, 60 L of 50 °C water per shower, LPG at 12.8 kWh/kg in a 90% burner.
- NOTE: the sheet rates heating and cooling separately. Simultaneous ratings are open for Jivo, since heat out ≈ cooling + compressor matches the sheet.
- NOTE: storage at 50–55 °C sits below the 60 °C HSE Legionella guidance. A disinfection plan (a periodic boost) is open for Jivo. The film makes no hygiene claim.
- NOTE: "40 °C for the welcome" and "24 °C for the room" are example setpoints, not measured standards.
- Words: "comprehensive", "VRF", "close/shut" and rupee maths appear nowhere. "Standard HVAC system" is used throughout.

**What the picture implies**
- FIX: the sauna and steam room stay untouched by any pipe or title. AVITOR doesn't run them (70–100 °C), and the picture doesn't imply it.
- FIX: the x-ray shows the blue loop leaving the plunge for the riser and the red loop returning to the pool and the lounger floors. It is titled as such, not as "hot water to the taps".
- FIX: there is no steam over the 12 °C plunge. A faint haze over the 35 °C pool is plausible in a cooler hall.
- NOTE: the two 12 TR units are drawn with the one 1:1 body (rule 7b) and named in type only.
- NOTE: each tank stands 1.1× the AVITOR's height (Dev, 2 Dec). Real spa storage would be larger (several tanks), which the "today" comparison doesn't need.
- NOTE: the line-up scales one body from 0.80 to 1.60. Dev approved this in v4, but it breaks rule 7b. It is labelled as sizes only.

**Fair comparison**
- The "today" terrace and the AVITOR terrace are the same court, camera and light. The competitor is generic ("standard HVAC system"), with no brands.
- The boiler is gas-fired (yellow gas line). The 40% line keeps its baseline footnote: a separate AC and water heater doing the same work.

**Readability**
- One idea per block. Titles are held at least 1.5 s + 0.3 s per word. Conversion panels build in two or three steps on the words. Footnotes are 24 px at 1080p (16 px at 720p).

**Taste**
- Interiors use white marble and lime, oak and teak, and charcoal stone, never tan. Rooms are furnished, with Indian spa specifics: the urli, the jali, the droni, the Shirodhara, the brass lamp and the foot ritual. No people.
- Light follows 5b: daylight through glass with portals against warm practicals (candles, lamps, 3,000–3,400 K).

**Proof frames (spa_s1, 720p stills, $0.75; local 480p re-tests)**
- FIX: three plant-court shots never rendered, because the runner's shot regex skips two capitals ("KP1"). Renamed K11, K20, K22.
- FIX: most interiors were brown and dark. Cause: 1,700–3,300 K practicals and oak/teak bounce dominate where little daylight
  reaches. Fixes: a camera white point per light set (4,300–5,600 K), downlights 3,500–4,000 K, brighter daylight.
- FIX: the thermal suite had a dusk sun at 3°, and the court wall and trees shaded the floor. Now a 16° day sun rakes
  through the glass to the loungers; the court wall moved to 9 m and dropped to 2.4 m, the trees stand behind it.
- FIX: the cold plunge read as a black hole. A pale tile liner under its cool light now reads clear and cold.
- FIX: the Ayurveda room lacked daylight. Added a north garden window; the beige mat is now indigo-grey.
- FIX: K02, the oil thread, was unreadable. Re-framed from the west so the thread falls against the sunlit jali,
  framed by the stand; the oil now has small swells sliding down it.
- FIX: K17b (oil bath) was black. A brass pendant now lights the pot and the steam.
- FIX: K13b showed the glass and a mirror reflection, with no water. Re-framed through the open side of bay 2; 30 finer
  streams with a moving surface, backlit, with denser steam.
- FIX: the back room was orange, because the boiler flame light (up to 220 W, 1,700 K) lit the whole room. It is now a
  12 W glow; the fittings are 5,000 K.
- FIX: the safe-mode lamp burnt out to white. Its emission is lowered so it reads amber.
- FIX: cost. Empty per-stream steam volumes were removed and volume stepping coarsened (soft steam looks the same).

**30 s test (spa_t30, 720p30, 16 spp: $0.85 list, about $1.00 real)**
- FIX: the lounge ceiling read tan, because the warm cove grazes it. The cove is now dimmer and more neutral (1.8, 3,600 K-ish); white point 4,700 K.
- FIX: the round mirror glows reflected as white rings on the shower glass. Removed.
- FIX: the backlit shower steam read as ghosts. Density 0.08 → 0.045, backlight 80 → 45 W.
- FIX: K13b showed no water. Now 48 aerated (silvery) streams with moving swells, shot closer (35 mm, 1.9 m).
- FIX: K05 clipped (1.8 %): a bare sauna light panel showed through the glass (now hidden) and the sun glared off polished marble by the
  pools. Pool surrounds are honed marble now (slip-safe, as real spas use), K05 −0.55 EV (low sun ahead of the lens).
- FIX: K16 too grey (colourfulness 11): the shared teal fabric's sheen turned white at a grazing angle; loungers get a matte teal mat
  and a fluted oak wall with a soft 2,700 K grazing light (a 160 W light lifted the blacks and tinted the floor; 45 W). Now 43.8, pass.
- FIX: the shower room too grey (K13a 18.5, K13b 7.2): a backlit honey-onyx niche and a 2,700 K downlight in every bay (5b warm practicals
  against the cool skylight), white point 5,400 K, K13b +0.5 EV; two plants under the skylight and a soft wash on the oak lockers
  (110 W turned the ceiling tan; 38 W). K13a 34.7, K13b 22.8 (deliberately calm), pass.
- FIX: K12 had too few shadows (11.5 % against 12 %): −0.15 EV.
- FIX: the thermal floor read orange in K05, K14 and K15: the sauna's 2,400 K light spilled through its glass. Now 28 W, 2,500 K, a 40°
  beam that stays inside the sauna; thermal white point 4,800 K. K14 and K15 −0.15 EV (blacks a touch lifted).
- FIX: K05 still clipped after −0.55 EV: the polished pool coping caught the low sun. Coping honed too; 0.69 %, pass.
- Measured: the spa frames render at about 0.6 s at 720p16 once warm. Most of the test's GPU time was per-chunk start and build (about 110 s), so the final uses 360-frame chunks.

**Make-ability**
- 28 shots, 189.8 s, 11,388 frames at 1080p60, 16 spp, 360-frame chunks. Estimate about 5.4 GPU-h, about US$10.50 list (US$12.30 real)
  on the two accounts' December free credit (2 Dec, 19:45 UTC: projetx US$3.83 left, forbiddenelon US$14.40 left): projetx takes the studio,
  line-up and K22 (about US$2.00), forbiddenelon the rest (about US$10.60).
  About 25 min wall time (Dev's budget: up to 2 h of render time). K24 line-up keeps Dev's rule-7b override (hotel v4, 2 Dec).

**Final render and cut (spa_f1 + spa_f1b, 2–3 Dec)**
- 28 shots, 11,388 frames at 1080p60, 16 spp, 480-frame chunks (Dev OK'd 16 spp with a 2 h budget). forbiddenelon 4.78 GPU-h,
  projetx 0.35 GPU-h; 37 min wall. Real spend from Modal billing: forbiddenelon US$10.23, projetx US$0.76, total US$10.99,
  all within the December free credit (left: forbiddenelon US$4.17, projetx US$3.07). Slowest chunk 1,301 s (limit 1,800 s).
- Cut: 3:27.7, −16.0 LUFS, true peak −1.4 dBTP. 100-frame review: all panel figures match the 3–12 TR reference; asterisks on
  "up to 40%" and the warranty; the range shows 3–20 TR.
- FIX (review): two captions ran over the AVITOR logo (K09b at 54.6 s, the safe-mode line at 174 s). The first is split into
  two short lines; the second sits top-left.
- Delivered: `deliver/spa_master/` (master in two parts) and `film/out/AVITOR_for_Spas_1080p60_web.mp4`.

