# Film 02 v3: premium spas, salons and gyms, keynote style (Dev, 5 Nov)

Replaces the v2 stills cut (rejected: "you were supposed to render things, not show images"). Built as a new Remotion
composition (`film/mg/src/f02/`, comp `Film02`) on the keynote engine: real-time 3D (three.js) and motion graphics, the mix
Dev rates highest. **All new assets**: venue, machine, tank, VRF, heaters, phone, buildings, icons. Only engine helpers
(materials kit, particles, type) are shared.

## What Dev asked for, and where it lands
| Ask | Where |
|---|---|
| Introduce the machine first, then the basics | 1–2 |
| Benefits for the buyer, not generic | 3–9 (salon basins, warm floors, cool gym, showers) |
| 1,500 sq ft or more, shown whole, then **each room dissected** (lifted out, turned around, put back) | 3, 6–9 |
| Plumbing and connections made clear | 5 (x-ray: chilled pair to every ceiling unit, hot line to every tap and floor loop) |
| Machine in a back area with empty space (no shaft) | 4 (service yard behind the spa) |
| Tank only slightly smaller than AVITOR | tank height 0.9 × AVITOR |
| Turn around and "throw a little dirt" at a standard VRF | 10 (VRF + three water heaters, orbit, the honest costs) |
| Power, in plain equivalences | 11 ("up to five hair dryers, running the whole hour") |
| Hot water equivalence | 6 ("at least fifty hair washes, every hour") |
| One tap in the app, one team, one warranty vs many vendors | 13 |
| Safe mode: one room pauses, the rest keep running | 12 |
| Where it fits | 14 (day spa, salon, gym, hotel wellness floor; seven models) |
| Keep the original keynote messages | both at once, no gas inside, 40%, warranty, "Weather changes." |
| Not too bright | interiors dim and warm, blue-hour palette, highlights only on the subject |

## The venue (one plan, ~2,000 sq ft: 18 m × 10.5 m)
Front row: reception lounge · salon (3 styling chairs, 3 hair-wash basins) · gym (treadmills, bench, mats).
Back row: treatment room A · treatment room B (warm floor) · relaxation lounge · showers (4 stalls, lockers).
Behind: an open service yard with AVITOR and its hot-water tank. Ceiling cassettes in every room.

## Script
| # | Scene | Picture | Voice (Lily) |
|---|---|---|---|
| 1 | intro | AVITOR alone on a dark stage, light sweep, slow turn | "This is AVITOR." / "One machine that cools your rooms and heats your water. Both at the same time." |
| 2 | basics | Three glyphs orbit the machine: 16°, 55°, 30° | "Cool air, down to sixteen degrees. Hot water, up to fifty-five. And in winter, warm air." / "It sits outside, and runs everything inside." |
| 3 | venue | The spa rises: whole cutaway at blue hour, rooms labelled | "Now picture a premium spa. Two thousand square feet." / "A salon, treatment rooms, a gym, showers. Every one of them needs cool air and hot water, at the same time." |
| 4 | yard | Camera swings round the back: AVITOR + tank in an open yard | "Out back, one AVITOR and its hot-water tank. That's all it takes." |
| 5 | pipes | X-ray: walls dim, blue pair to every cassette, amber line to every basin, shower and floor loop | "From there, two kinds of pipe. Chilled water to a ceiling unit in every room, and back. Hot water to every basin, every shower, every heated floor." |
| 6 | salon | Salon lifts out and turns; cassette breathes cool air; basins steam | "In the salon, cool air over every chair, and hot water at every basin." / "Five hundred and seventy liters of hot water an hour. That's at least fifty hair washes, every hour." |
| 7 | treat | Treatment room lifts out; floor loop glows under the bed | "In the treatment rooms, cool air above, and a warm floor under bare feet." |
| 8 | gym | Gym + showers lift out together | "The gym stays cool through the busiest class. And there's hot water for every shower after it." |
| 9 | together | Rooms drop back; everything runs at once | "And it all runs at once. Every room, all day, from one machine." |
| 10 | vrf | Standard VRF outdoor unit + three water heaters; orbit; heat vented as particles; tags | "Most spas do this with two systems: a VRF for the air, and separate heaters for the water." / "The VRF cools your rooms while it heats the air outside. The heaters burn power to make heat all over again. Two machines, two bills, separate warranties." |
| 11 | power | Bars: VRF + heaters vs AVITOR; then five hair dryers light up | "AVITOR does both, with up to forty percent less power." / "In a busy hour, the power you save could run up to five hair dryers. At no extra cost." |
| 12 | fault | Venue again; treatment room B's cassette turns amber, its valve closes, everything else keeps flowing | "And if one room's unit ever needs attention, only that room pauses. Every other room keeps running." / "AVITOR flags it, and our team is notified automatically." |
| 13 | service | Three vendor cards fade; a phone: AVITOR app, one tap "Book service"; then the warranty | "With separate systems, that's different people to call. With AVITOR, it's one tap in our app. One team for all of it." / "And a three-year comprehensive warranty on the outdoor unit." |
| 14 | fits | Day spa, salon, gym, hotel wellness floor rise; then the seven models | "Day spas. Salons. Gyms. Hotel wellness floors." / "Seven models, from three to twenty tons, sized to your space." |
| 15 | omt | "One more thing…" then x-ray: only water in the pipes | "One more thing." / "There's no gas anywhere inside your spa. Only water." |
| 16 | close | The spa at night, all lit; end card | "Weather changes. AVITOR doesn't." |

## Numbers and how we got them (inspection)
- **570 L/hr from a 5 TR AVITOR** (locked fact).
- **≥ 50 hair washes/hour:** 570 L at 55 °C mixed with 25 °C mains to 40 °C ≈ 1,140 L of warm water. A salon wash ≈ 6 L/min × 2.5 min
  ≈ 15 L → ~75. Said as "at least fifty". Footnote: "From one 5 TR AVITOR. About 15 liters of warm water per wash."
- **Up to five hair dryers:** a 5 TR VRF at full load ≈ 17.6 kW cooling ÷ EER ~3.7 ≈ 4.7 kW; 570 L/hr heated 25→55 °C electrically
  ≈ 19.9 kW ÷ 0.95 ≈ 21 kW; total ≈ 25.7 kW. Up to 40% ≈ 10 kW saved. A professional salon dryer ≈ 2 kW → five.
  Footnote: "Illustration: one 5 TR AVITOR at full load vs a VRF and electric water heaters doing the same work. A salon dryer ≈ 2 kW.
  Savings depend on how much cooling and hot water you use together."
- Not used: the EV and phone-charge equivalences (Dev's residential examples): at spa scale they come out at ~100 car charges a
  month, which reads as fake. Hair dryers are the salon's own appliance.
- **Showers:** no number in this film, so the hair-wash and shower counts don't seem to share one 570 L.
- **Safe mode:** a valve per unit lets a room be shut off (MACHINE §5); safe mode + automatic alerts (patent, Dev). We never say
  VRF systems shut down the whole building.
- **App and one team:** Dev's brief (4 and 5 Nov). Warranty wording stays exact: "on the outdoor unit".
- **Seven models, 3–20 TR** (locked; the old keynote preview's "five, 3–16" is out of date). End card: the two office numbers.
- 55 °C ceiling respected: basins, showers, warm floors only; no steam room, no sauna.
- Comparison vs **VRF + water heaters** (DECISIONS: like-for-like), never "the only".

## v3.1 (Dev's notes on f02_v3_001, 5 Nov)
- Machine: real brand marks (wordmark with red/blue bars on the front, lockup on the side). Yard unit and tank drawn 1.7x so they read;
  tank still 0.9x AVITOR. Pipes: two blue (chilled out/back), two red (to the tank); the tank's hot line to the spa is red too.
- Type rebuilt to the AI-slop rules (`docs/research/2026-11-05_ai_slop.md`): one title at a time, no overlap, no gradient text, on the word.
  Root cause of the off-sync lines fixed: the old word lookup fell back to the wrong line when a word was in a later sentence.
- 570 explained before it's used: "While it cools your spa, a five-ton AVITOR heats up to 570 liters every hour, from heat a normal AC would
  throw away. That's about fifty hot hair washes, every hour. For free." Studio shot: AVITOR, its tank filling, the count beside it.
- Treatment rooms explained (massages, facials, body therapies). Gym is its own scene (a full class heats a room; AVITOR keeps it cool),
  then the treadmill equivalence, then showers on their own.
- Treadmill maths: 5 TR at full load, VRF ≈ 4.7 kW + electric water heating ≈ 21 kW ≈ 25.7 kW; up to 40% ≈ 10 kWh saved per hour;
  commercial treadmill at ~10 km/h ≈ 2 kW ≈ 0.2 kWh/km → up to 50 km per hour. Footnoted. Replaces the hair dryers.
- "The hard way": almost every gym, spa and salon runs twin systems; the VRF throws its heat outside (energy you paid for); heat pumps or
  geysers make heat again; you pay twice; two machines, two bills, separate warranties.
- Power: bars, then the spa at night with everything running ("ready all day, every room cool, on far less power").
- Safe mode: the paused room is greyed out; the rest keep running.
- Where it fits: buildings rebuilt with facades, signage, glazing, trees; all four in frame.
- **Flags:** "for free" is Dev's line; it's true only while cooling and hot water run together (footnoted). Saunas left out: 55 °C is the
  hot-water ceiling, a sauna needs 80–100 °C.
