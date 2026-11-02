# Film 01: Residential and commercial spaces (plan, v1, 2 Nov 2026)

~100 s, 16:9 master + 9:16 + a 20–30 s cut-down. Voice: Lily (ElevenLabs). Taste: `docs/TASTE.md`. Facts: `HANDOFF.md`.

## Who it's for
Two buyers watch this one: the **owner** (a family home, an office, a showroom) and the **people who choose the system
for a whole building** (developers, architects, MEP consultants). The film speaks to both by ending each benefit on the
level it matters to: a home, an office, a building.

## The idea: one building, day and night
A Mumbai **mixed-use building**: offices and a showroom below, homes above, the most common city building in India.
One story covers both "residential" and "commercial" without splitting the film in two:
the offices are cooled all day, the homes all evening, and the hot water never stops, from one machine on the roof.

## Beat sheet with draft voice-over (~230 words, about 100 s at Lily's pace)
| s | Beat | Voice-over (draft) | Picture |
|---|---|---|---|
| 0–8 | Hook | "Every building needs two things. Cool air, and hot water." | Dusk; the building with offices lit below, homes lit above; slow push-in. |
| 8–22 | Today | "Today, that takes two systems. The air conditioning cools the rooms, and pushes their heat into the street. Then a geyser in every bathroom burns power to make that heat all over again." | Facade crowded with outdoor units breathing heat haze; cut to a geyser on a bathroom wall; two meters spinning. No villain music, just plain. |
| 22–42 | AVITOR | "AVITOR is one machine. It chills, heats and saves power, all at the same time. The heat it takes out of the rooms becomes the building's hot water. Offices cool through the day, homes through the night, and hot water at every tap." | The facade units disappear; one AVITOR on the roof. Building cut open: cool air in the office and the bedroom, hot tap in the kitchen, shower upstairs, **all at once** (never one by one). |
| 42–64 | The install | "Both need pipes. A VRF's pipes carry refrigerant gas to every room: brazed, pressure-tested and charged on site. AVITOR's pipes carry water, laid and tested by the same people who plumb the building. Its gas stays sealed in the outdoor unit, so a leak is just a wet patch you can see. And the geysers come off the walls." | The building split down the middle: left half VRF (copper lines to every room, brazing sparks, gas bottle, geyser + power point in each bathroom); right half AVITOR (one unit, water pipes, ceiling cassettes, clean bathroom walls). |
| 64–84 | What it means | "For a home: hot water in every bathroom, warm air when the weather turns, warm floors, even a warm pool. For an office or a showroom: the same cool air, on up to forty percent less power. For the whole building: fewer machines on the facade, and no gas behind the ceilings." | Three short vignettes, each in its own space: a bathroom + warm floor, an office floor at noon, the clean facade from the street. "Up to 40% less power*" as one quiet line, footnoted. |
| 84–100 | Close | "Seven models, from three to twenty tons. One for a home, a few for a whole building. A three-year warranty on the outdoor unit. Weather changes. AVITOR doesn't." | Seven units in a row, small to large; end card: wordmark, "Patent applied", office numbers, address. |

## Claims check (nothing goes on screen until it's green)
| Claim | Status |
|---|---|
| Cools and makes hot water at the same time; 16 / 30 / 7 / 55 °C; up to 40% less power*; seven models 3–20 TR; 3-year warranty; only water inside | locked (HANDOFF) |
| VRF: refrigerant pipes brazed, nitrogen-tested, vacuumed and charged on site | researched (`docs/research/2026-11-02_niche_films.md`) |
| AVITOR arrives charged: no gas work on site | norm for packaged water units (`docs/research/2026-11-02_installation_pack.md`); **one-line confirmation from engineering** |
| Water side: pipes joined, water-tested 24 h at ~7–10 bar, flushed, insulated | from the installation pack |
| Water pipes | UPVC, concealed (Dev); hot-water lines to confirm CPVC/PPR (UPVC is a cold-water pipe). Indoor units: copper coil, water inside |
| Several units side by side for one building | yes; 16 and 20 TR exist so fewer machines are needed (Dev) |
| Retrofit into a building that already has VRF | **not yet** (in development): don't claim it |
| Hot-water storage | one big tank or several; sized per building by usage and tonnage with Jivo's own calculator (Dev). Say "sized for your building", no litres |
| No rupee, tariff or install-time numbers | rule (research found no reliable figures) |

## How it gets made (proposal; depends on the render device)
- **Building, rooms, facade, bathrooms:** photoreal AI stills in the brochure-photo style (same prompts discipline:
  no people, no logos, steam for hot, faint blue lines for cold), moved with image-to-video or 2.5D camera moves.
- **AVITOR, the cut-open building, the split install comparison, the seven-unit lineup:** our own 3D (keynote world in
  Remotion + three.js, our accurate machine), so the product and diagrams are exact.
- **Prove it first:** two 3-second test clips (the dusk building push-in and the split install) before the full film.

## Open
- Commercial beat could add the second comparison: a traditional chiller plant (cooling tower, plant room, separate boiler) vs AVITOR on the roof.
- The render device (GPU, Blender version, any AI-video subscription).
- Engineering answers above.
- ElevenLabs paid plan before release.
