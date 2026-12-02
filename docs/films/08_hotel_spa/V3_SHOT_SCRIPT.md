# AVITOR for Hotels v3: shot script (2 Dec 2026)

**Format:** 3:20.6 (193.6 s of picture + a 7 s end card), 1080p, native 60 fps, Lily.

**Code:**
- `film/hotel/v3/film_v3.py`: the picture, every set new.
- `film/hotel/v3/cut_v3.py`: the cut.
- `film/hotel/v3/vo_v3.py` and `vo_lines.json`: the voice.

**Audience:** owners and operators of mid-to-upper hotels, the Lemon Tree tier and a step above: rooms, restaurant, banquet, pool and spa, plus a real laundry.

**The film's spine:** it shows the process.
1. The hotel's needs.
2. How heat moves today: out of the rooms, up the riser and into the sky, then a boiler burns fuel to make it again ("You pay twice").
3. How AVITOR moves the same heat into the hot water.
4. Where that water goes: showers, kitchen, laundry, pool.
5. Winter, the numbers, the same-space comparison, safe mode, the close.

## Voice (Lily)
- **Recipe:** the original keynote's: multilingual v2, stability 0.5, similarity 0.75, style 0.15, the name written "Avitor".
- **Check:** every "Avitor" was measured against the seven in AVITOR_keynote_FINAL. The chosen takes are 12.6–13.9 away, against the keynote's own 10.8–12.9. Listen to `render/hotel_v3/vo/avitor_check.wav`.
- **The competitor:** we never attack it by name. It is always "the standard HVAC system" (Dev's line).

## Shots (start s · key · camera · picture · moving · voice · title · facts)

| s | Key | Camera / picture | What moves | Voice | Title |
|---|---|---|---|---|---|
| 0.0 | H01 | Walk in from the porte-cochère, through sliding glass doors, into the lobby at golden hour | Doors part, camera glides | L01 "A great hotel runs on comfort…" | none |
| 11.0 | H03 | Corridor walk → turn through our room's open door → the room, evening | Camera, sheers | L02 "Cool air, in the lobby, the rooms…" | none |
| 17.4 | H04 | Through the bathroom glass: rain shower running | Water, steam | "Hot water, for every shower…" | none |
| 21.9 | H16b | The hot tub | Steam, water | "And warmth, for the pool, the spa…" | none |
| 27.4 | H05 | Room with the ceiling turned to glass: copper gas lines run to the corridor riser | Flow toward the riser | L03 "Today, the standard HVAC system pulls the heat out…" | "Heat pulled out of every room" |
| 32.4 | H05b | Rise up the service riser | Camera rises, copper flow | "carries it up to the roof" | none |
| 34.6 | H05c | Roof: standard outdoor units, heat haze rising off them | Haze rises | "and throws it into the sky" | "…and thrown into the sky" |
| 40.0 | H06 | Basement boiler room: the flame through its window, flue, hot pipe | Flame flicker | L04 "Then, down in the basement…" | "A boiler burns fuel…", then **"You pay twice."** |
| 48.6 | H07 | Dark studio: the light rises on AVITOR (1:1) | Lights, fan, water in its pipes | L05 "So we built one machine…" | none |
| 55.6 | H08 | The room x-ray again: blue chilled water to the cassette and back | Flow both ways, cool air | L06 "Here is how it works…" | "Chilled water to every room…" |
| 64.6 | H09 | AVITOR opened (5tr_open), slow arc | Water in / out of its four nozzles | L07 "Inside, a sealed circuit…" | "A sealed circuit lifts that heat" · "Rooms: colder water back / Tanks: hotter" |
| 74.6 | H10 | Roof court at dusk: three AVITORs + tanks, every pipe on a real nozzle | Fans, flows | L08 "Cooling and heating, at the same time…" | "Cooling + hot water, at the same time" |
| 82.2 | H11 | Over the bed, x-ray ceiling: only water pipes above the guest | Flow | L09 "And only water ever goes into your hotel…" | "Only water inside… gas sealed on the roof" |
| 92.6 | H12 | Roof court at night | Fans, flows | L10 "All night…" | "Night: heat banked in the tanks" |
| 98.6 | H13 | Morning: the shower running | Water, steam | "So when the morning rush comes…" | "7 am: hot water already waiting" |
| 103.2 | H14 | Kitchen pot-wash: tap running hot, steam, plates | Water, steam | L11 "In the kitchen…" | "Kitchen: hot water for every wash" |
| 107.5 | H15 | Laundry walk: washer-extractors fed by the hot main | Camera, flow, ironer steam | "And in the laundry, every sheet and every towel…" | "Laundry: every sheet and towel washed warm" |
| 114.0 | H15b | Laundry: folding tables piled with linen, dryers | Camera | "…on heat the hotel already made" | none |
| 118.0 | H16 | Pool hall, evening: warm pool, hot tub steaming | Water, steam | L12 "And the heat that used to go into the sky…" | "Pool + hot tub, warmed by the same heat" |
| 124.6 | H17 | Room in winter: grey haze outside, x-ray shows hot water to the cassette | Flow (red) | L13 "When winter comes…" | "Winter: rooms up to 30 °C" · "Warm floors too" |
| 135.4 | H18 | Roof, day: dolly along the three modules | Fans, flows | L14 "Cool air, down to sixteen…" | 16 °C · 55 °C · **"Up to 40% less power\*"** + footnote |
| 145.6 | H19 | Roof, today's units (same framing as H20) | Haze | L15 "The standard HVAC system cools your air. That's it." | "Standard HVAC system: cools your air" |
| 151.0 | H20 | Roof, AVITOR modules (same framing) | Fans, flows | "Avitor cools your air, heats your water…" | "AVITOR: cools · heats water · warms pool and floors" · "Same space." |
| 160.0 | H21 | Close on the middle module: its amber safe-mode lamp lights | Lamp, fans | L16 "Several Avitors work side by side…" | "Safe mode · the others keep running · an alert on your phone" |
| 169.8 | H23 | The opened machine, orbit | Flows | L17 "It is built from standard, proven parts…" | "Standard, proven parts" |
| 176.0 | H24 | Crane up and back off the roof court to the city | Camera | "Seven models, from three to twenty tons…" | "Seven models · 3 to 20 TR · side by side" |
| 182.6 | H25 | Lobby in the evening, looking out | Camera | L18 "Oh, and one more thing…" | "3-year warranty on the outdoor unit\*" + "\*Terms and conditions apply." |
| 189.2 | H26 | AVITOR in the studio | Fan | L19 "Weather changes. Avitor doesn't." | none |
| 193.6 | End | Wordmark (no ®), line, PATENT APPLIED, warranty\*, numbers, address | Fade | none | none |

## Inspection (one line per finding)

**Facts**
- Every number is on the facts register: 16 / 30 / 55 °C, "up to 40% less power\*" with its footnote, seven models from 3 to 20 TR, and "3-year warranty on the outdoor unit\*" with "\*Terms and conditions apply."
- "Comprehensive" and "VRF" appear nowhere, and nothing claims instant hot water.
- **Open (Jivo):**
  - Tanks "banked overnight" against the Legionella norm: hotels store at 60 °C or more, and AVITOR's ceiling is 55 °C.
  - Pool heating at hotel scale.
- **What the picture implies:** AVITOR is the 5tr_closed / 5tr_open body at 1:1 (rule 7b). Three modules stand for a hotel bank, and no count is claimed.
- **Fair comparison:** today's units use the same roof, the same framing and the same light as AVITOR. The haze shows only the heat their units reject.
- **Cascades:**
  - Every roof pipe starts on a real nozzle along that nozzle's own axis (the tank's coil, hot-water out, return and cold-in included).
  - Supports are at 1.5 m or closer, and `mep.check() == 0`.
  - Kitchen and laundry pipes hang from the ceiling, with drops to the tap and to each washer.
- **Readability:** one short line at a time, low-left, with a large statement in the centre only for "You pay twice.", "Up to 40%" and the warranty.
- **Taste:**
  - Golden hour, evening and night light, shaped by practicals and a low sun; no flat noon.
  - Furnished rooms: bed, slats, nightstands, TV wall, desk, armchair, tray, luggage, art, drapes.
  - No people (TASTE), and no black tank.
- **Make-ability:** 11,616 frames on L40S at 1080p, 24 spp, about $9 list price on projetx's December credit ($0 real). Screenshots, then a 30 s test at 720p30, both before the full run.

## Delivered (2 Dec, morning)

**Film:** `film/out/AVITOR_for_Hotels_v3_1080p60.mp4`
- 3:20.6, 1920 × 1080, native 60 fps (11,616 rendered frames plus the end card), Lily, −16 LUFS.
- The full-quality master is sent in chat; the copy in the repo is the web version.

**Review:**
1. Screenshots of every shot (1080p, Modal).
2. A 30 s test at 720p30, cut with the voice and reviewed at one frame a second. Fixed: x-ray reading, steam density, hot tub, bath light.
3. The full render, then 84 in / mid / out stills plus 100 frames from the cut.
4. Re-rendered after that review: H04, H05, H05c, H11, H13, H14, H19, H25. Titles enlarged.

**Spend:** list price, all on December free credit (estimated $0 real money).

| Batch | Account | List price |
|---|---|---|
| Screenshots | projetx | $0.83 |
| 30 s test | projetx | $1.46 |
| Half A | forbiddenelon | $6.04 |
| Half B | projetx | $5.07 |
| Fix batch C | projetx | $1.21 |
| Fix batch D | projetx | $3.09 |
| **Total** | | **≈ $17.70** |

By account: projetx ≈ $11.66, forbiddenelon ≈ $6.04.

**Still open for Jivo** (unchanged):
- Legionella: hot water is "banked" overnight at AVITOR's 55 °C ceiling, against hotels' 60 °C or more.
- Pool heating at hotel scale.
- The ElevenLabs commercial licence.
