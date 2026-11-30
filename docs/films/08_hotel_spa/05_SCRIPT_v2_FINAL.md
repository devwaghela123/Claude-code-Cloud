# AVITOR · Hotels & Spas: "The Night Shift" · director's script v2 (for Dev's greenlight)

v1 was rewritten after the evil review (`02_EVIL_REVIEW.md`), the research (`docs/research/2026-11-30_hotel_spa_commercials.md`)
and the regulations check (`03_REGULATIONS_CHECK.md`). It was re-set on 30 Nov to Dev's steer: **Indian premium,
full-service hotels** (the Lemon Tree Premier / Aurika / ITC / Welcomhotel tier), with banquets, restaurants, kitchens,
laundry, a spa, a pool and a gym. Not rooms-and-a-restaurant hotels, and not a Western boutique look.

**Master: 1:30.0, 1920×1080, native 60 fps (5,400 frames).**
- **Cut-downs:** 30 s, 15 s, and 4:5 / 9:16 versions with burned-in captions. Every shot is framed centre-safe for a
  4:5 crop.
- **Timing:** timecodes are written to the planned voice. They are re-locked to the word times once Lily records the
  10 lines.

## The idea in one line
All night, while it cools every guest room, AVITOR keeps that heat and banks it as hot water, so at 7 am, when every
guest showers at once, it's already waiting. On a wedding night, rooms, banquet, kitchen and spa all run at the same
time, with no gas in any guest room.

## Who it's for
- The owner / GM / chief engineer of an **Indian upscale or premium full-service hotel**: a city business hotel or a
  resort that does weddings and MICE.
- The heavy users of both cooling and hot water at once: the banquet halls, all-day dining, the commercial kitchen, the
  laundry, the spa, the pool and the gym.

## The world
- **One site:** a contemporary Indian premium hotel in a metro (Mumbai / Bengaluru / NCR feel).
  - **Materials:** stone and brass, teak, terrazzo, a carved stone **jaali** screen in the lobby, a brass urli of
    floating marigolds at the entrance. Restrained, not a palace pastiche.
  - **No real hotel brand, name or logo appears** (rule: no impersonation). It is our own invented hotel.
- **Sets** (built with `arch_kit` and the new method):
  - a guest corridor;
  - a suite (bedroom + bathroom);
  - a twin-vanity bathroom;
  - the banquet hall dressed for a sangeet: marigold garlands, a stage, round tables;
  - the commercial kitchen: pot-wash sinks with hot water;
  - the spa: a treatment room with brass bowls, a changing room with showers, a warm hydro pool;
  - the lobby;
  - **the roof plant court:** a row of AVITORs side by side, insulated tanks, four-pipe bundles via `mep.py`, walls
    and louvres. Indian roof truth around it: water tanks, a parapet, the city skyline;
  - a section through one guest floor;
  - the chief engineer's office;
  - a neighbouring building's roof (the old way: condensing units, a boiler flue).
- **AVITOR:** every unit is `avitor_5tr_closed`, 1:1, with real decals, fully in frame, and no type on it. Several
  identical units side by side (F8). Sizes are named in type only.
- **No people.** Indian guest traces in every shot:
  - a chai tray and an Indian newspaper (no real masthead) outside doors;
  - a robe and slippers;
  - a "Do not disturb" hanger;
  - wedding garlands on a chair back;
  - wet footprints on spa stone;
  - a mehendi cone left on a table.

  Off-screen life: a lift chime, distant dhol from the sangeet, the clink of a kitchen, a trolley.
- **Camera:** 24–50 mm, level, lens shift, f/4–5.6. Either **locked frames where the world moves** (steam, water,
  curtains, marigolds stirring in the air, fans, light) or slow eased dollies. No zoom on a still image, ever.
- **Honest limits on screen:**
  - hot water up to 55 °C;
  - no steam room, sauna or hammam;
  - no dishwasher final rinse, and no laundry hot-wash claim (both need more than 55 °C);
  - kitchen = pot-wash sinks only;
  - only facts F1, F2, F4, F5, F6, F8, F20.
- **Sound:**
  - Lily, quiet and warm, 10 lines (an Indian-English voice is an option for Dev);
  - a sound-led opening;
  - Foley for everything that moves;
  - a 3–4 note AVITOR sound mark;
  - −16 LUFS.
  - Music: a calm score, generated or licensed (Dev's call). The sangeet's dhol stays distant and diegetic.
- **Type (4b):**
  - time kickers as lower thirds ("7:00 am", "2:00 am", "8:00 pm");
  - statements as one line in planned empty space;
  - the number beside its subject with a footnote on a dark band, ≥ 24 px.
  - Fonts are Dev's open choice.

---

## A · THE RUSH (0:00.0–0:09.0)
**A1 · 0:00.0–0:03.5 · The corridor wakes.**
- **Camera:** 35 mm, locked, centred down a long guest corridor. Dawn glows in the window at the far end. A chai tray
  and a folded newspaper wait outside a door.
- **Picture:** under each door, bathroom light spills on, one by one toward camera.
- **Sound:** one shower starts, then two, then five: a building chorus. A lift chime.
- **On screen:** kicker "7:00 am".
- **Voice:** none. The hook is sound and light.

**A2 · 0:03.5–0:06.0 · Suite bathroom.**
- **Camera:** 35 mm, slow push.
- **Picture:** the rain shower running (refractive streams), steam blooming on the mirror, a robe on its hook.

**A3 · 0:06.0–0:09.0 · Twin vanity bathroom.**
- **Camera:** 28 mm, locked.
- **Picture:** the shower behind glass, the basin tap running, a wedding garland hung on the door.
- **Voice:** "Seven in the morning. Every room wants hot water. At once."

## B · THE NIGHT SHIFT (0:09.0–0:30.0)
**B1 · 0:09.0–0:13.0 · Hours earlier.**
- **Camera:** 35 mm, slow lateral move.
- **Picture:** the hotel at night, seen from the pool deck: a few rooms lit, the pool rippling, the city glow behind.
- **On screen:** kicker "2:00 am".
- **Voice:** "It was ready hours ago."

**B2 · 0:13.0–0:17.0 · A sleeping suite.**
- **Camera:** 28 mm, locked.
- **Picture:** cool moonlight. A "Do not disturb" hanger in the foreground on the door handle. The cassette's air
  moves the sheer curtain.
- **Voice:** "All night, AVITOR cools every room…"

**B3 · 0:17.0–0:23.0 · The roof court.**
- **Camera:** 35 mm, slow dolly along the row.
- **Picture:** a row of AVITORs side by side in their walled roof court: fans turning, wall lights on, four insulated
  pipe bundles to the riser, the city skyline beyond the parapet. Every unit is fully in frame by the end of the move.
- **Voice:** "…and keeps that heat."
- **Sound:** the AVITOR sound mark, once, soft.

**B4 · 0:23.0–0:30.0 · Banking it.**
- **Camera:** 50 mm, slow push.
- **Picture:** the insulated hot-water tanks. A clear pipe section shows warm water flowing into the tank (no glow).
- **On screen:** pinned tag "Hot water, up to 55 °C" (F1).
- **Voice:** "By morning, the hot water is waiting."

## C · THE OLD WAY (0:30.0–0:40.0)
**C1 · 0:30.0–0:36.0 · Across the road.**
- **Camera:** 50 mm, from our roof, slow pan.
- **Picture:** a neighbouring building's roof in daylight, among the black water tanks: condensing units with fans
  spinning and hot exhaust visibly bending the skyline (physical plume ≤ 2.5 px), and a boiler flue.
- **Voice:** "A normal system throws that heat into the sky, then burns more energy to heat water all over again."

**C2 · 0:36.0–0:40.0.**
- **Picture:** locked on the plume.
- **On screen:** "You pay twice." (one line, low).
- **Voice:** "You pay twice."

## D · THE WEDDING NIGHT, ALL AT ONCE (0:40.0–0:58.0)
Everything in this sequence happens at **8:00 pm on a sangeet night**, because "at the same time" must look like the
same time. This is the Indian hotel's biggest load.

**D1 · 0:40.0–0:45.0 · The banquet hall, before the guests walk in.**
- **Camera:** 35 mm, slow dolly between round tables.
- **Picture:** marigold garlands stirring in the cool air from the ceiling units, the stage lit, a distant dhol.
- **On screen:** kicker "8:00 pm".
- **Voice:** "One machine. A cool banquet hall."

**D2 · 0:45.0–0:49.0 · The commercial kitchen at full service.**
- **Camera:** 28 mm, locked.
- **Picture:** steam from the pot-wash sinks, the hot tap running, stainless steel, tickets on the rail.
- **Voice:** "Hot water in the kitchen."

**D3 · 0:49.0–0:53.0 · The spa.**
- **Camera:** 35 mm, slow push.
- **Picture:** the warm hydro pool steaming softly under low light; brass bowls in the treatment room beyond.
- **Voice:** "A warm spa."

**D4 · 0:53.0–0:58.0 · A suite upstairs.**
- **Camera:** 28 mm, locked.
- **Picture:** a lehenga laid on the bed, the shower running hot behind the glass, the cassette cooling the room.
- **Voice:** "Cool rooms upstairs. All at the same time."

## E · FOR THE OWNER (0:58.0–1:16.0)
**E1 · 0:58.0–1:06.0 · Only water.**
- **Camera:** 35 mm, slow crane down a section cut through one guest floor and the roof.
- **Picture:** the AVITORs on the roof, their refrigerant sealed inside. Only insulated water pipes (supply + return)
  run down the riser and branch into the rooms. Each room's cassette carries water.
- **On screen:** "No gas in any guest room. Only water."
- **Voice:** "No gas in any guest room. Only water."

**E2 · 1:06.0–1:12.0 · The number.**
- **Picture:** the roof court at dusk, the row of AVITORs.
- **On screen:** big "Up to 40% less power*" beside the row. Footnote on a dark band: "*Compared with a separate air
  conditioner and water heater doing the same work; savings depend on use. Terms and conditions apply."
- **Voice:** "Up to 40% less power than a separate AC and water heater."

**E3 · 1:12.0–1:16.0 · The chief engineer's office at night.**
- **Camera:** 50 mm, locked.
- **Picture:** a logbook, a walkie-talkie on charge, the plant drawings pinned up. The phone (standard asset) lights
  up with a generic AVITOR app alert.
- **Voice:** "Alerts on your phone. Our team, always ready."
- **Fact:** the alert text must be cleared with Jivo (F11, F20).

## F · CLOSE (1:16.0–1:30.0)
**F1 · 1:16.0–1:21.0 · 7:00 am again.**
- **Picture:** the corridor from A1. Chai trays at every door. Steam escapes as a bathroom door opens (the door moves;
  nobody is seen).
- **Voice:** "Let our engineers size your hotel."

**F2 · 1:21.0–1:25.0 · Sunrise on the roof.**
- **Camera:** wide, 35 mm, slow pull-back.
- **Picture:** the AVITOR row, wordmarks readable, the city waking behind.
- **On screen:** "Seven models · 3 to 20 TR · side by side".
- **Sound:** the sound mark resolves.

**F3 · 1:25.0–1:30.0 · End card.**
- **On screen:**
  - AVITOR wordmark;
  - "3-year warranty on the outdoor unit*" and "*Terms and conditions apply.";
  - PATENT APPLIED;
  - +91 98201 12340 | +91 91526 13999;
  - address.

---

## The 10 voice lines (≈ 100 words)
1. "Seven in the morning. Every room wants hot water. At once."
2. "It was ready hours ago."
3. "All night, AVITOR cools every room…"
4. "…and keeps that heat."
5. "By morning, the hot water is waiting."
6. "A normal system throws that heat into the sky, then burns more energy to heat water all over again. You pay twice."
7. "One machine. A cool banquet hall. Hot water in the kitchen. A warm spa. Cool rooms upstairs. All at the same time."
8. "No gas in any guest room. Only water."
9. "Up to 40% less power than a separate AC and water heater."
10. "Alerts on your phone. Our team, always ready. Let our engineers size your hotel."

## Cut-downs
- **30 s:** A1–A3 (7 am rush) → B2–B4 (night shift) → E1 (only water) → F2–F3.
- **15 s:** A1 → B3 → F2 → F3.
- **4:5 / 9:16:** the same edits, recomposed centre-safe, with captions burned in.
- **Optional:** a wedding-season cut built around D (banquet + kitchen + spa), for October–February.

## Open for Dev (needed before the render)
1. **Legionella answer from Jivo engineering** (booster or thermal disinfection above 55 °C). This blocks
   **publishing**, not rendering.
2. **Typical hotel configuration:** how many units side by side and what tank sizes, for a believable roof court. I
   propose 4 units, shown and not counted.
3. App alert wording (E3).
4. Voice: Lily (British) or an Indian-English voice for this audience.
5. Music: generated or licensed; sound mark yes/no.
6. Fonts / information system (same open decision as the keynote).
