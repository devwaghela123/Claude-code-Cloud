# AVITOR for Hotels: director's shot script (30 Nov 2026, for Dev's greenlight)

**An explainer, made like Enrich and the keynote, that also moves people, but never the way a regular advert does.** It shows how AVITOR works inside an
Indian **upper-midscale to luxury full-service hotel**: rooms, an all-day restaurant, banquets, a commercial kitchen,
a spa, a pool and a gym.

- **Format:** Blender, new method, no humans. **about 3:24, 1920×1080, native 60 fps (about 12,240 frames).**
- **Timing:** timecodes are written to the planned voice. They are re-locked to Lily's word times once the lines are
  recorded, with every cut landing just before its word (as in the keynote script).
- **Cut-downs:** 60 s and 30 s, plus 4:5 / 9:16 versions with captions. Every shot is framed centre-safe for a 4:5
  crop.

## How it makes people feel (no advert clichés)
- **No:** smiling families, slow-motion, swelling stock music, sunsets for their own sake.
- **The emotion comes from three places:**
  1. **the hotelier's stakes:** the 7 am rush, when every hotel holds its breath, and the wedding night, when
     everything must work at once;
  2. **sound and light:** showers starting one by one, a front-desk console lighting up, a sleeping corridor, a
     banquet hall coming alive;
  3. **relief and pride:** the same 7 am, and this time the front desk stays quiet.
- **The emotional spine:**

  | Beat | Feeling |
  |---|---|
  | 7 am rush | tension |
  | You pay twice | frustration |
  | AVITOR | clarity |
  | 2 am night shift | calm care |
  | 7 am again | relief |
  | Wedding night | joy |
  | Peace of mind | confidence |
  | Close | pride |

- **Music:** silence and room sound carry most of the film. One quiet score with a single Indian instrument
  (santoor or sarangi) carries a 3–4 note AVITOR motif.
  - It enters only at the AVITOR reveal, returns softly at the night shift, rises with the wedding night (where the
    dhol is diegetic, from the hall), and resolves on the close.
  - Licensed or generated: Dev's call.
- **Voice:** warm, unhurried, with real pauses (ElevenLabs v3 emotion tags, per-line takes). Never a sales read.

## The hotel (one site, our own invention: no real brand, name or logo)
- **The building:** a 100-key city hotel in an Indian metro, eight guest floors over a podium.
  - **Podium:** the lobby, an all-day restaurant, a banquet hall, meeting rooms, the commercial kitchen, a spa, a gym,
    a laundry, and a pool deck.
  - **Roof:** the plant court.
  - Built from `arch_kit` with the new method.
- **Look:** contemporary Indian, restrained, between upper-midscale and luxury.
  - **Materials:** stone, brass, teak, terrazzo.
  - **Indian cues:** a carved stone jaali in the lobby, a brass urli of floating marigolds at the porte-cochère.
  - Not a palace pastiche, and not a Western boutique.
- **Lived-in, with no people:**
  - a chai tray and a newspaper (no real masthead) outside doors;
  - robes and slippers;
  - a "Do not disturb" hanger;
  - a set banquet with marigold garlands;
  - steam on the restaurant's live counter;
  - wet footprints in the spa;
  - towels on the pool loungers.

  Off-screen sound: a lift chime, a trolley, kitchen clatter, a distant dhol.
- **The AVITOR plant court (roof):** a walled court with louvres, holding **two rows of AVITORs side by side** plus
  **three insulated hot-water tanks**.
  - Every unit is `avitor_5tr_closed`, 1:1, with real decals, fully in frame, no type on it.
  - The bodies are never counted on screen; sizes are named in type only.
  - Pipes run as four-pipe bundles into the riser, via `mep.py`, insulated, supply + return.
  - Sizing is in the appendix (from `docs/CALCULATIONS.md`).
- **Camera / light / type:**
  - rule 3b: 24–50 mm, level, lens shift, f/4–5.6; slow eased dollies, or locked frames where the world moves. Never a
    zoom on a still;
  - 5b: motivated light, warm practicals against cool daylight / blue hour;
  - 4b: one idea at a time, ≥ 24 px, tags pinned to objects, comparisons as one split image, footnotes on a dark band.
- **Physical flow only:**
  - cassette air moving curtains and garlands;
  - refractive water and steam;
  - clear pipe sections showing flow;
  - fans turning.
  - Nothing glows.
- **Sound:** Lily (or an Indian-English voice; Dev's choice), −16 LUFS, Foley for everything that moves, and the
  score described above.

---

## 1 · HOOK (0:00–0:12)
**1A · 0:00–0:04 · The hotel at dawn.**
- **Camera:** 35 mm from across the street, eye level, slow dolly in.
- **Picture:** blue hour turning to dawn. The porte-cochère with the brass urli, and guest-room windows lighting up
  floor by floor.
- **On screen:** lower third "6:55 am".
- **Voice:** none.

**1B · 0:04–0:08 · A guest floor wakes.**
- **Camera:** 35 mm, locked down the corridor; chai trays outside the doors.
- **Picture:** bathroom light spills from under door after door.
- **Sound:** shower after shower starting, building into a chorus.
- **Voice:** "Seven in the morning. Every guest. Every shower. At once."

**1B2 · 0:08–0:12 · The front desk holds its breath.**
- **Camera:** 50 mm, locked, across the reception counter in the empty lobby.
- **Picture:** the room-phone console. One line lights, then a second, then a third (lights only; no words, no
  complaint text).
- **Sound:** a soft ring under the shower chorus.
- **Voice:** "This is the hour every hotel holds its breath."

**1C · 0:12–0:15 · The answer, shown.**
- **Camera:** roof plant court, 35 mm, slow lateral dolly along the row.
- **Picture:** the AVITORs in their hero light, fans turning.
- **On screen:** "Cool air. Hot water. One system."
- **Voice:** "Cool air. And hot water. One system."
- **Music:** the AVITOR motif, first time, three notes.

## 2 · THEIR DAY (0:15–0:40), shown more than said
Six locked or slowly moving frames, about 4 s each, all at midday:
1. the lobby: jaali, cool air moving a linen panel;
2. a guest room: cassette air, a sheer curtain lifting;
3. the all-day restaurant: steam from the live counter, chilled glass;
4. the banquet hall being set: garlands, round tables;
5. the commercial kitchen: pot-wash sinks steaming;
6. the spa: a warm hydro pool, a cool treatment room beyond.

- **On screen:** a small place tag on each ("Lobby", "Rooms", "Restaurant", "Banquet", "Kitchen", "Spa").
- **Voice (over 2.3–2.6):** "Rooms, restaurants, banquets, a busy kitchen, a spa. All day and all night, a hotel
  cools, and a hotel heats water."

## 3 · THE REGULAR WAY (0:40–1:08)
**3A · 0:40–0:48 · Today's roof.**
- **Camera:** 50 mm.
- **Picture:** the same hotel's roof shown "today": air-cooled chillers or VRF outdoor units, fans spinning, hot
  exhaust visibly bending the skyline (physical plume, ≤ 2.5 px).
- **Voice:** "Today, that usually takes two plants. The cooling plant throws its heat into the sky…"

**3B · 0:48–0:55 · The boiler room.**
- **Camera:** basement, 35 mm, slow push (`asm_boiler_room`).
- **Picture:** a boiler and its hot-water tanks, flue rising, pressure gauges.
- **Voice:** "…and a boiler burns more energy to make that heat all over again."

**3C · 0:55–1:02 · Above the guest rooms.**
- **Camera:** corridor ceiling cut away, 35 mm, lateral move.
- **Picture:** copper refrigerant lines branching to every room's indoor unit (VRF, F13). Factual: no sparks, no
  menace.
- **Voice:** "With VRF, refrigerant gas runs above every guest room."

**3D · 1:02–1:08 · Two plants, one image.**
- **Picture:** one split image: left, the cooling plant on the roof; right, the boiler room.
- **On screen:** "Two plants. Two bills."
- **Voice:** "You pay twice."

## 4 · AVITOR (1:08–1:52)
**4A · 1:08–1:18 · The plant court.**
- **Camera:** 35 mm crane down into the roof court.
- **Picture:** two rows of AVITORs, the three insulated tanks, the four-pipe bundles dropping into the riser. Every
  unit fully in frame when the move ends.
- **Voice:** "AVITOR does both, at the same time. It cools your hotel, and keeps that heat to make your hot water."

**4B · 1:18–1:28 · Only water goes in.**
- **Camera:** a section through the building, slow crane down the riser.
- **Picture:** insulated blue chilled-water pipes branch to the cassettes in every room and corridor; insulated red
  hot-water pipes (supply + return) branch to every bathroom.
- **On screen:** pinned tags on a blue pipe ("Chilled water") and a red one ("Hot water").
- **Voice:** "Only water goes into the building. Chilled water to every room. Hot water to every bathroom."

**4C · 1:28–1:46 · Four outputs, one picture each (4.5 s).**
1. **Guest room:** cassette air moving the curtain; "16 °C" beside the cassette.
2. **Suite bathroom:** rain shower running, steam; "55 °C".
3. **Banquet hall:** the air-handling unit (`ahu`) behind a service door, chilled water feeding its coil, garlands
   stirring; "7 °C chilled water".
4. **A winter evening in the room:** warm air from the cassette; "30 °C".

- **Voice:** "Cool air, down to 16 degrees. Hot water, up to 55. Chilled water at 7, for the big halls. And in
  winter, warm air, up to 30."

**4D · 1:46–1:52 · The tanks.**
- **Camera:** 50 mm, slow push.
- **Picture:** a clear section on the tank inlet shows warm water flowing in.
- **On screen:** "The more it cools, the more hot water it makes."
- **Voice:** the same line.

## 5 · THE NIGHT SHIFT (1:52–2:10)
**5A · 1:52–1:58 · 2:00 am.**
- **Camera:** 28 mm, locked.
- **Picture:** a "Do not disturb" hanger on a door. Inside, cool moonlight and the cassette moving the sheer.
- **On screen:** lower third "2:00 am".
- **Voice:** "All night, AVITOR cools your guest rooms…"

**5B · 1:58–2:04 · The banked heat.**
- **Picture:** the roof tanks. Warm water flows in through the clear section. A pinned tag climbs "45 °C → 55 °C".
- **Voice:** "…and banks that heat in the tanks."

**5C · 2:04–2:10 · 7:00 am again.**
- **Picture:** the corridor from 1B; showers start behind every door.
- **On screen:** lower third "7:00 am".
- **Voice:** "So when every guest showers at once, the hot water is already there."

**5D · 2:10–2:14 · The front desk, the same morning.**
- **Camera:** the same 50 mm frame as 1B2.
- **Picture:** the console stays dark. A brass bell, a marigold in a bowl, morning light crossing the counter.
- **Sound:** showers distant, the lobby calm.
- **Voice:** "And the front desk stays quiet."

The relief beat, the payoff of the hook.

## 6 · THE BUSIEST NIGHT (2:14–2:32): a wedding, all at the same time
Lower third: "8:04 pm · Sangeet".
1. **2:14–2:19:** the banquet hall comes alive. Set and silent at first; then the house lights dim, the stage
   warms, the doors swing open, and footsteps and a rising murmur fill the room (sound only). The dhol kicks in.
   Garlands stir in the cool air from the ceiling units. The emotional peak: the hall is full and the air stays
   cool.
2. **2:19–2:23:** the kitchen at full service, steam from the pot-wash sinks.
3. **2:23–2:27:** the spa's warm hydro pool.
4. **2:27–2:32:** a guest room with a lehenga on the bed, the shower running hot, the room cool.

- **Voice:** "And on a wedding night, the banquet hall stays cool, the kitchen has hot water, the spa stays warm, and
  every room is comfortable. All at the same time."

## 7 · SAVINGS (2:32–2:42)
**7A.**
- **Picture:** one split image: left, today's two plants (from 3D); right, the AVITOR court.
- **On screen:** "Up to 40% less power*". Footnote on a dark band: "*Compared with a separate air conditioner and
  water heater doing the same work; savings depend on use. Terms and conditions apply."
- **Voice:** "Using up to 40% less power than a separate AC and water heater."

## 8 · PEACE OF MIND (2:42–3:06), four pictures, 6 s each
**8A · No gas in the rooms.**
- **Picture:** the corridor-ceiling cut-away again, now with only insulated water pipes. The refrigerant stays sealed
  inside the AVITORs on the roof (F6, F20).
- **Voice:** "No refrigerant gas above any guest room. Only water."

**8B · Safe mode.**
- **Picture:** the roof row. One unit's status light turns amber and its fan slows to a stop; every other unit keeps
  running.
- **Voice:** "If one unit needs attention, it goes into safe mode, and the rest keep running."
- **Fact:** confirm the depiction with Jivo (F11).

**8C · The alert.**
- **Camera:** the chief engineer's office, 50 mm, locked.
- **Picture:** a logbook and a walkie-talkie. The phone (`phone` asset) lights with a generic AVITOR alert.
- **Voice:** "You get an alert on your phone, and our team is always ready."

**8D · Standard parts.**
- **Picture:** one AVITOR open (`avitor_5tr_open`), side panel off, evenly lit, whole unit in frame.
- **Voice:** "Built from standard, proven parts, so any trained technician can work on it."

## 9 · SIZES (3:06–3:16)
**9A.**
- **Camera:** roof court at sunset, wide, slow pull-back. The rows read as a plant.
- **On screen:** "Seven models · 3 to 20 TR · side by side".
- **Voice:** "Seven models, from 3 to 20 tons, side by side, and sized for your hotel by our engineers."

## 10 · CLOSE (3:16–3:24)
**10A · 3:16–3:20.**
- **Picture:** the hotel at blue hour, from 1A's position. Every floor lit; the court's wall light glowing on the
  roof.
- **Voice:** "Your guests will never see it. They'll only feel it." Then a pause, and "Weather changes. AVITOR
  doesn't."
- **Music:** the motif resolves.

**10B · 3:20–3:24 · End card.**
- **On screen:**
  - AVITOR wordmark;
  - "3-year warranty on the outdoor unit*" and "*Terms and conditions apply.";
  - PATENT APPLIED;
  - +91 98201 12340 | +91 91526 13999;
  - the Ghatkopar address.

---

## The voice (Lily, 15 lines, ~290 words)
1. "Seven in the morning. Every guest. Every shower. At once."
1b. "This is the hour every hotel holds its breath."
2. "Cool air. And hot water. One system."
3. "Rooms, restaurants, banquets, a busy kitchen, a spa. All day and all night, a hotel cools, and a hotel heats water."
4. "Today, that usually takes two plants. The cooling plant throws its heat into the sky, and a boiler burns more
   energy to make that heat all over again."
5. "With VRF, refrigerant gas runs above every guest room."
6. "You pay twice."
7. "AVITOR does both, at the same time. It cools your hotel, and keeps that heat to make your hot water."
8. "Only water goes into the building. Chilled water to every room. Hot water to every bathroom."
9. "Cool air, down to 16 degrees. Hot water, up to 55. Chilled water at 7, for the big halls. And in winter, warm air,
   up to 30."
10. "The more it cools, the more hot water it makes."
11. "All night, AVITOR cools your guest rooms, and banks that heat in the tanks. So when every guest showers at once,
    the hot water is already there. And the front desk stays quiet."
12. "And on a wedding night, the banquet hall stays cool, the kitchen has hot water, the spa stays warm, and every room
    is comfortable. All at the same time."
13. "Using up to 40% less power than a separate AC and water heater."
14. "No refrigerant gas above any guest room. Only water. If one unit needs attention, it goes into safe mode, and the
    rest keep running. You get an alert on your phone, and our team is always ready. Built from standard, proven
    parts, so any trained technician can work on it."
15. "Seven models, from 3 to 20 tons, side by side, and sized for your hotel by our engineers. Your guests will never
    see it. They'll only feel it. Weather changes. AVITOR doesn't."

## What we never show or say
- Anything above 55 °C: no steam room, sauna, dishwasher final rinse or laundry hot wash.
- "All your hot water", "instant hot water", "silent", "any hotel".
- Any number beyond 16 / 30 / 55 / 7 °C, up to 40%*, 3–20 TR, seven models and 3 years*.
- Real hotel brands; people; rupee maths.

## Appendix · sizing of the film's hotel (`docs/CALCULATIONS.md`)
| | |
|---|---|
| Conditioned area | 100 keys × 330 sq ft = 33,000; corridors 6,000; lobby + lounge 3,000; restaurant 3,000; banquet 5,000; meeting 1,500; spa 2,500; gym 1,000 → **55,000 sq ft** |
| Indoor units | 55,000 × 8.75 / 1,000 = **481 TR** |
| Outdoor | ÷ 1.4 diversity (the top of the allowed 120–140%: rooms peak at night, banquet in the evening) = **344 TR** → **17 × 20 TR + 1 × 5 TR = 18 units, two rows of nine** |
| Tanks | three insulated tanks (Jivo's sizing software decides the volume; not stated on screen) |

Jivo engineering to confirm:
- the diversity for hotels;
- parallel operation of 18 units;
- tank sizing;
- **Legionella** (hotel hot water is expected at ≥ 60 °C storage or periodic disinfection; our ceiling is 55 °C).

The Legionella answer is needed before this film is published.

## Open for Dev
1. **A row of 18 AVITORs on the roof for a hotel.** The "one machine on screen" rule was written for single homes and
   salons; hotels need many (F8). OK?
2. **Voice:** Lily, or an Indian-English voice for this audience.
3. **Music bed:** generated or licensed.
4. **Fonts / information system:** the same open decision as the keynote.
5. **Budget:** about 12,000 frames on Modal. I'll quote after a ~$0.50 calibration render, before spending, since
   `CLAUDE.md` still carries the $10 cap.
