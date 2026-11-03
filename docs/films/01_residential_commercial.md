# Film 01: Residential and commercial spaces (script v2, 2 Nov 2026)

A new film for this niche (not a re-cut). ~100 s, 16:9 master + 9:16 + a 20–30 s cut-down. Voice: Lily (ElevenLabs),
natural pace. **Technical depth = the keynote's:** say what it does, never how the cycle works; no servicing talk.
Visual language = the keynote's (blue-hour palette, 3D world, words landing on the spoken word, small topic timers).
Taste: `docs/TASTE.md`. Facts: `HANDOFF.md`, `docs/MACHINE.md` §7.

## Who it's for
Owners (a family home, an office, a clinic, a showroom) and the people who choose the system for a whole building
(developers, architects, consultants). One building carries both: a Mumbai **mixed-use building**, work below, homes above.

## Script (~225 words)
| Time | Voice-over | Picture | On screen |
|---|---|---|---|
| 0:00–0:09 | "Homes and workplaces have one thing in common. They both need cool air, and hot water." | Blue hour. A mixed-use building: a showroom and offices lit below, homes lit above. Slow push-in. | "Cool air." · "Hot water." |
| 0:09–0:22 | "Today, that takes two separate machines. The AC cools your rooms, while its outdoor unit heats the air outside. Then a geyser burns power, to make heat all over again. You pay twice." | Facade full of outdoor units, warm haze rising off them. A geyser on every bathroom wall. Two meters turning. | "Two machines." · "You pay twice." |
| 0:22–0:40 | "AVITOR is one machine. It cools your rooms, and instead of heating the air outside, it heats your water. Cooling, heating, and saving power, all at the same time." | The facade units fade away; one AVITOR on the roof. The building opens up: office cool, kitchen tap hot, bedroom cool, shower hot, **all running at once**. | "One machine." · "All at the same time." |
| 0:40–0:52 | "At home, every room is cool when you want it, and warm when the weather turns. Hot water at every tap. A warm floor. Even a warm pool." | The home floors: a cool bedroom, the living room's warm floor, a steaming shower, the terrace pool. | Pins: "16° cool air" · "30° warm air" · "55° hot water" |
| 0:52–1:02 | "At work, offices, clinics and showrooms stay cool all day, and the washrooms and the pantry get their hot water from the same machine. On up to forty percent less power." | The office floor at noon, the showroom, a pantry tap steaming. | "Up to 40% less power*" |
| 1:02–1:20 | "It goes in differently, too. A VRF carries refrigerant gas through every floor, to every room. AVITOR keeps its gas outside, in the machine. Inside, only water flows, through pipes just like your plumbing. And in a home that's already built, it uses the geyser lines already in the walls." | The building split down the middle: left, VRF gas lines to every room; right, AVITOR on the roof, water pipes inside. Then an existing bathroom: the geyser lifts off the wall, the same pipe now runs hot from AVITOR. | "VRF + geysers" \| "AVITOR" · "Only water inside." |
| 1:20–1:31 | "Every building is different, so we size AVITOR to yours, the machine and the tank, with our own calculator. Seven models, from three to twenty tons." | The calculator (Dev's app screenshots, production), then seven units in a row, small to large. | "3 · 5 · 8 · 10 · 12 · 16 · 20 TR" |
| 1:31–1:40 | "A three-year warranty on the outdoor unit. Weather changes. AVITOR doesn't." | The building at night, every window lit; end card. | Wordmark · "Patent applied" · office numbers · address · *Savings footnote |

## Claims check
| Claim | Status |
|---|---|
| Cools and heats water at the same time; 16 / 30 / 55 °C; up to 40% less power*; seven models 3–20 TR; 3-year warranty | locked (HANDOFF) |
| The AC's outdoor unit heats the air outside; AVITOR heats your water instead | approved keynote wording (m02c, m07c) |
| VRF carries refrigerant gas to every room | researched |
| AVITOR's gas stays in the outdoor machine; only water inside | Dev. **Refrigerant is handled on site at the machine** (not fully preloaded), so never say "arrives sealed" or "no gas work on site" |
| Pipes "just like your plumbing" | Dev: concealed UPVC. Name no pipe material on screen |
| Existing homes reuse the geyser lines | Dev |
| Sized per building with our own calculator | Dev; screenshots at production |
| Warm floor, warm pool | deck (underfloor heating, pool heating) |
| No VRF retrofit, no litres of storage, no rupees, no install times | rules |

## Making it
Keynote-style 3D world (Remotion + three.js) for the building, the cut-open views, the split install and the lineup,
so the machine and diagrams stay exact; photoreal AI rooms only where a beat needs them (the home floors, the pantry).
Prove it with two 3-second test clips (the hook push-in and the split install) before the full film.

## Storyboard v1 (concept for Dev's review, 3 Nov 2026; nothing built yet)
Keynote world (Remotion + three.js, blue-hour palette). Reuses the keynote's AVITOR unit, tank (red stripe, four
insulated pipes), flows, floor heat, pool, buildings and VRF models; new: the mixed-use building, geysers, gas-line
paths, the calculator panel, the seven-unit lineup. No people. Small topic timers top-right.
| # | Time | Shot |
|---|---|---|
| 1 | 0:00–0:05 | Blue-hour street; slow push-in to the mixed-use building (showroom, two office floors, homes above, terrace). "Cool air." · "Hot water." land on the words. |
| 2 | 0:05–0:09 | Camera rises up the facade; windows show a lit office floor, then a lit living room. |
| 3 | 0:09–0:15 | Outdoor units pop onto every ledge, one by one, until the facade is crowded. "Two machines." |
| 4 | 0:15–0:19 | One floor cut open: cool blue air inside, warm haze streaming out of its outdoor unit into the street. |
| 5 | 0:19–0:22 | A geyser glows on each bathroom wall; a meter spins. "You pay twice." |
| 6 | 0:22–0:28 | The outdoor units vanish in reverse; tilt up to the terrace: one AVITOR, big in frame, tank beside it. "One machine." |
| 7 | 0:28–0:40 | The front wall dissolves: blue flows to the cassettes on every floor, warm flows to taps and showers, all at once. "All at the same time." |
| 8 | 0:40–0:52 | Glide through the homes: cool bedroom (16°), warm floor (30°), steaming shower (55°), warm terrace pool. |
| 9 | 0:52–1:02 | Office floor at noon, the showroom, a steaming pantry tap. "Up to 40% less power*". |
| 10 | 1:02–1:10 | The building splits: left, glowing gas lines climb to every room (VRF + geysers); right, the gas stays in the box on the roof. |
| 11 | 1:10–1:14 | Right half: water pipes in the walls, like plumbing. "Only water inside." |
| 12 | 1:14–1:20 | An existing bathroom: the geyser fades off the wall; the same pipe now runs warm from AVITOR. |
| 13 | 1:20–1:27 | The calculator (Dev's app screens) floating in the scene, settling on a size. |
| 14 | 1:27–1:31 | Seven units in a row, small to large: 3 · 5 · 8 · 10 · 12 · 16 · 20 TR. |
| 15 | 1:31–1:40 | Pull back to the building at night, every window lit; warranty line; end card. |

**Render target (Dev):** 720p, 60 fps (6,000 frames), on Modal CPU fan-out with enough containers to finish in 5–8 min
(~US$1). Modal is blocked from the cloud session's network; the laptop's Claude Code session can launch it instead.
**Before the full film:** two 3-second test clips (shots 1 and 10).
