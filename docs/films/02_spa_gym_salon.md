# Film 02 · Premium spas, gyms & salons (1,500 sq ft and up) · plan + script v1 (5 Nov 2026)

**Goal:** an owner or developer of a premium wellness venue sees, in one viewing, that their business runs cooling and
hot water all day at the same time, and that one AVITOR does both for less power, with no gas inside. They call.
**Default answer (rejected):** a keynote-style deck of icons, charts and labelled diagrams (that's what v8 was).
**What a top studio would do:** one beautiful place, filmed like a product film. One world, one palette, every shot a
moving camera; the product big and accurate; numbers shown by the world itself; few words; real sound.

## Art direction (one look, the whole film)
- **World:** a premium wellness club at blue hour: travertine and teak, brass, linen, green plants, warm cove light.
  Zones along one glazed corridor: treatment room, relaxation lounge with a heated plunge pool, shower suite, salon
  wash stations, training studio; AVITOR on the roof terrace with its tank.
- **Camera:** eased push-ins and long lateral glides, one axis at a time, 6–14 s per shot, slight drift. No cuts inside
  a beat; dissolves only between times of day.
- **Type:** SF Pro, white, in the frame's negative space, never on a card; max one line; numbers large.
- **Sound:** room tone, water, the outdoor-unit hum on the roof, soft swells; Lily (ElevenLabs) with real pauses.
- **Never shown:** steam rooms or saunas (hot water tops out at 55 °C), pipe materials or install steps (niche films stay
  at "what it does", decision 2 Nov), icons, charts, cards, black voids.

## Script (≈3:00, ≈270 spoken words)
| # | Time | Shot | Words on screen | Lily |
|---|---|---|---|---|
| 1 | 0:00–0:16 | Exterior, blue hour: slow push towards the glowing club | — | "A great spa feels effortless. Cool air in every room. Hot water wherever it's needed. All day, for every guest." |
| 2 | 0:16–0:36 | Roof today: a row of AC outdoor units, heat shimmering off them; beside them water heaters glowing | "You pay twice." | "Today that takes two systems. Air conditioners that cool your rooms while they heat the air outside. And water heaters that burn power to make heat all over again." |
| 3 | 0:36–0:52 | Same roof, same camera: the clutter dissolves; one AVITOR and its tank; push in on the machine | "AVITOR" | "AVITOR does both, in one machine. It cools your rooms, and instead of heating the air outside, it heats your water." |
| 4 | 0:52–1:02 | Low glide along the machine, the tank glowing warm | "Both. At the same time." | "Both, at the same time. Effortlessly." |
| 5 | 1:02–1:40 | One long glide down the glazed corridor, each room alive as we pass: treatment room (cool), lounge (warm floor), plunge pool (heated), shower suite, salon wash basins, training studio | small tags in the world: "16°", "Warm floors", "Heated pool", "Hot showers", "Hot water at every basin" | "Cool treatment rooms. Warm floors in the lounge. A heated pool. Hot showers after every class, and hot water at every basin in the salon. All of it at once, all day, from one machine." |
| 6 | 1:40–1:58 | Shower suite: the camera tracks along ten rain showers as they come on one by one | "570 liters an hour" | "A five-ton AVITOR heats up to five hundred and seventy liters an hour. About ten hot showers, every hour." |
| 7 | 1:58–2:16 | Roof, the heat made visible: the plume that used to leave the units now flows into the tank | "Up to 40% less power.*" footnote readable | "Because the heat is put to work, it uses up to forty percent less power than separate air conditioning and water heating." |
| 8 | 2:16–2:34 | Treatment room, close and calm; then the guest corridor | "No gas inside. Only water." | "And there's no gas inside your spa. Only water." |
| 9 | 2:34–2:46 | Phone on the reception desk lights up: "Safe mode. Our team has been notified." | — | "If anything needs attention, AVITOR goes into safe mode, not breakdown, and our team is notified automatically." |
| 10 | 2:46–2:54 | Pull back over the roof: several AVITORs side by side for a large club; the club in its street | "1,500 sq ft and up" | "From day spas to hotel wellness floors. Seven models, three to twenty tons. A three-year comprehensive warranty." |
| 11 | 2:54–3:04 | End card in the same blue-hour world | AVITOR wordmark · "Weather changes. AVITOR doesn't." · Patent applied · +91 98201 12340 · +91 91526 13999 · A701, 7th Floor, Integrated Arcade, Ghatkopar (E), Mumbai 400 077 | "Weather changes. AVITOR doesn't." |

## Facts (all from the deck/docs unless marked)
570 L/hr from 5 TR (deck s.3, F3); ≈10 showers (keynote); 16 °C air (deck s.5); heated pool and warm floors (deck s.7);
spas in hospitality (deck s.8); "up to 40% less power"* with the deck's footnote (s.5); safe mode, alerts (s.5, s.9);
team notified automatically (Dev); no gas inside (s.7); seven models 3–20 TR (Dev, TASTE); 3-year warranty (s.9);
1,500 sq ft and up (Dev); patent applied, phones, address (keynote end card).

## Flags
- **Legionella:** spas store hot water; a careful engineer may ask about 55 °C storage. The film makes no hygiene claim.
- **Voice:** ~1,900 characters; ElevenLabs free plan has 547 left and is non-commercial. Upgrade (Starter) needed.
- Budget: renders on Modal L40S, target ≤ US$5.

## Proof 1 (5 Nov): procedural Blender set, rejected by Claude
`docs/films/02_proof_blender_rejected.jpg`: box furniture, ball trees, blown mirror lights, empty dark rooms. The free
asset libraries have no premium spa, salon or gym furniture, so a primitive-built club lands at "2016 game" quality.
Switch: photoreal stills of the spaces (consistent art direction), moved with depth-based 2.5D camera moves (no AI
morphing), our accurate Blender AVITOR for every product shot, type and sound composited. Needs Dev's choice of image
source and the ElevenLabs upgrade.

## Proof 2 (5 Nov): 10-second test, `render/film02/f02_test_001.json`
Dev: images from anywhere, only through GitHub. Pipeline (`.github/workflows/film02.yml`): photoreal plates from
RealVisXL v4 (OpenRAIL++, commercial use allowed) + Depth-Anything-V2 depth on a Modal L40S; 2.5D eased moves (zoom or
one-axis glide, near layers move more); the AVITOR hero from our Blender model (`m_hero2`, warm key + cool rim); Lily;
room tone, water, hum, one swell; one grade and grain over all. Shots: exterior push 3.6 s · lounge glide 3.4 s · hero
3.4 s, hard cuts on the voice. Worst case ~$0.70. Plates, frames and voice are cached on Modal for the full cut.

## Full cut v1 (5 Nov): `render/film02/f02_full_001.json`, changes from the script, and why
- Test 002 seen: plates photoreal, no people or text; lounge came out in daylight → every interior prompt now forces
  blue hour. The white wordmark over the hero competed with the unit's own logo → wordmark only on the end card.
- On-screen words cut where they repeated Lily ("Both. At the same time.", "No gas inside. Only water."). Kept only
  what the voice doesn't say or what must be read: "You pay twice.", "570 liters an hour", "Up to 40% less power*"
  with its footnote, the end card.
- The one long corridor glide became five room plates cut on the voice (treatment, lounge, gym, salon, corridor);
  showers "coming on" are told by sound (three water layers), not by frozen water in a still.
- Dropped: the phone UI (no clean way to put it on a generated phone) and several AVITORs on one roof (we only show
  our real model, never a generated one).
- Warranty line: "on the outdoor unit" (TASTE). 40% footnote: "*vs separate AC and water heaters. Savings depend on
  how much cooling and hot water you use together."
- Shot lengths follow the real voice lengths (lead + lines + tail), with quiet beats so it lands near 3:00.

## Inspection of full cut v1 (2:47, $0.62) → fixed in v2 (`f02_full_002.json`)
- BLOCKER picture vs words: rooftop plate showed round white water tanks under "Air conditioners that cool your
  rooms…" → new prompt (row of box condensers with fan grilles + water heater tanks), 4 seeds, tanks/domes negated.
- Shower plate showed one shower, a bathtub and a vanity under "about ten hot showers" → row of eight shower bays.
- Taste: depth moves bent straight lines (wavy window mullions, "AI morph") → depth smoothed to its broad layout,
  near/far difference cut (worst-case bend 194 px → 7 px), exterior push 1.16 → 1.10.
- Corridor plate had a blue carpet runner → the travertine seed.
- Length 2:47 → quiet beats lengthened to ~3:00 (no extra words).
- Cut moved to Modal CPUs (one container per shot); the runner took 38 min for v1.

## Full cut v2 delivered (5 Nov): `render/results/film02/f02_full_002/f02_full_002.mp4`, 3:00
Spend: v1 $0.62 (plates $0.12, Blender $0.50) + v2 $0.33 (plates $0.08, cut $0.25) ≈ **$0.95 total** on Modal.
Passed: no bent lines, rooftop shows rows of AC units, shower room with several showers, one blue-hour look, 23 lines
with none clipped. Known weak: rooftop shows no water heaters (only the voice names them); the studio behind AVITOR
is still dark; plates are AI stills, so no motion inside the frame (water, people) apart from the camera.
