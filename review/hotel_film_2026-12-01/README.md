# AVITOR for Hotels: everything made so far (internal review, not for distribution)

A complete record of the hotel film work from 30 Nov to 1 Dec 2026: every video, the scripts, the plans, Dev's
verdict on each, what went wrong, and what it cost. It's written so anyone can review it and judge; nothing is
presented as better than it is.

**Dev's verdict on every version so far: rejected.**

**Analysis of all five videos (measured: shots, motion, pace, loudness): `ANALYSIS.md`. Next version: `docs/films/08_hotel_spa/V3_PLAN.md`.**

## Contents
| Folder | What |
|---|---|
| `videos/` | Every hotel video, in order (numbered) |
| `sheets/` | A contact sheet per video (evenly spaced frames with timestamps), for judging without playing |
| `plans_and_scripts/` | The stills script (v3), the v1 film spec, the take 3 plan, the internal review rounds and the hotel research |
| `voice/` | Every voice take (WAV) and its text (`vo.json`), per version |
| `stills/` | The hotel stills previews (v3, then v4 after the palette notes) |

## The videos
| # | File | Length / format | Intent | Dev's verdict (his words, shortened) | Compute |
|---|---|---|---|---|---|
| 0 | `0_v1_first30_test_720p30.mp4` | 30 s, 720p30 | Pipeline test for v1 (titles over the first scenes) | Not shown to Dev | ≈ $0.8 |
| 1 | `1_v1_full_film_3m30_1080p60.mp4` | 3:30, 1080p60 | Full film: needs, today's cost, one machine, the hotel cut open, winter, smarter, peace of mind, sizes, close | "Pace so fast it feels like a robot reading out text"; "every scene feels like some stupid claim without showing proof"; "still images and sliding the camera around"; "tower AC don't look like this"; segments (homes, defence…) off-topic in a hotel film; gym, pool and hot tub not used; tanks too big; text "feels like a suggestion" | ≈ $9.7 (≈ $2.85 real money, the rest free credit) |
| 2 | `2_v2_first30_take1_1080p60.mp4` | 32 s, 1080p60 | A redo: slower voice, animated proof (cool air veil, swaying sheers, filling bath, moving pool water, hot tub) | "You aren't supposed to start with 16 degrees… cover all the places of a hotel… make build-ups… an elite dinner, not an all-you-can-eat buffet" | ≈ $3.8 (free credit) |
| 3 | `3_v2_first30_take2_720p30.mp4` | 30.6 s, 720p30 | Dev's example script: four needs, then "the standard HVAC system… only cools your air. That's it." | "Soul-less, just repeating"; the voice isn't like the keynote's Lily; "camera angles are random, not planned"; "cold air, hot air" is bland copy-paste | ≈ $0.9 (free credit) |
| 4 | `4_v2_first30_take3_720p30.mp4` | 31 s, 720p30 | Planned first (`plans_and_scripts/v2_opening_take3_plan.md`): the keynote's voice settings, a spoken script, level planned cameras | "Terrible too" | ≈ $0.9 (free credit) |

## The scripts, as voiced
### v1 (full film), Lily: speed 1.0, stability 0.5, style 0.15, short lines
- `h01` (3.4 s): Every hotel needs three things. All day, and all night.
- `h02` (4.8 s): Cool air. In the lobby, the corridors, every room, the restaurant, and the gym.
- `h03` (4.7 s): Hot water. Not just for showers. For the kitchen, the laundry, and the spa.
- `h04` (3.5 s): And warmth. Warm rooms, and warm floors, when winter comes.
- `h05` (6.6 s): Today, that takes separate machines. A cooling system cools your rooms, and throws all of their heat into the sky.
- `h06` (4.1 s): Then a boiler burns fuel, to make that heat all over again. You pay twice.
- `h07` (6.7 s): And with a standard system, refrigerant gas runs through copper pipes, in the ceiling above every guest's bed.
- `h08` (6.4 s): So we built one machine. A cooling system. A water heater. And an energy saver. We call it Avitor.
- `h09` (11.1 s): Avitor cools your hotel, and instead of throwing that heat away, it heats your water. Cooling and heating, at the same time. That is exactly what it was built for.
- `h10` (11.1 s): Only water goes into your hotel. Chilled water to every room. Hot water to every tap. The gas stays sealed inside the machine, on the roof.
- `h11` (3.1 s): Cool air, down to sixteen degrees, in every room.
- `h12` (4.1 s): Hot water, up to fifty-five degrees, for the kitchen, and the laundry.
- `h13` (16.2 s): Now the hot water, done properly. One twenty-ton Avitor heats about two thousand litres an hour. Two of them, with two big tanks filled through the night, cover the morning rush: about a hundred hot showers, plus the kitchen, the laundry, and the spa.
- `h14` (9.1 s): And when winter comes, the same system warms your rooms, up to thirty degrees, and warms your floors. In summer, the floors can run cool.
- `h15` (6.9 s): Day and night, it switches by itself. All night, as it cools your guests' rooms, it stores that heat for the morning.
- `h16` (13.0 s): A standard cooling system cools your air. That's it. In the same space, Avitor also warms your air, heats your water, chills water for the big halls, and warms your floors and your pool.
- `h17` (4.3 s): And it uses up to forty percent less power, than a separate AC and water heater.
- `h18` (10.9 s): Oh, and one more thing. There is no gas above any guest. Only water. If one room's unit stops, only that room is affected. Every other guest stays comfortable.
- `h19` (8.5 s): If an Avitor needs attention, it goes into safe mode, the others keep running, and you get an alert on your phone. Our team is always ready.
- `h20` (4.1 s): Built from standard, proven parts, so any trained technician can work on it.
- `h21` (11.6 s): Homes. Hotels. Hospitals. Offices. Industry. Defence. Seven models, from three to twenty tons, side by side, sized for your hotel by our engineers.
- `h22` (3.4 s): And every Avitor comes with a three-year warranty on the outdoor unit.
- `h23` (1.8 s): Weather changes. Avitor doesn't.

### v2 take 1 (first 30 s), Lily: speed 0.9, stability 0.62, style 0.08, SSML breaks
- `a01` (4.2 s): Every hotel needs three things. <break time="0.7s" /> All day, and all night.
- `a02` (4.4 s): Cool air. <break time="0.5s" /> In every room, <break time="0.3s" /> down to sixteen degrees.
- `a03` (3.2 s): And in the gym, <break time="0.3s" /> even at the busiest hour of the morning.
- `a04` (5.6 s): Hot water. <break time="0.5s" /> Up to fifty-five degrees, <break time="0.3s" /> for every bath and every shower.
- `a05` (5.6 s): And warmth. <break time="0.5s" /> A heated pool. <break time="0.4s" /> And a hot tub, <break time="0.3s" /> ready all year.

### v2 take 2 (first 30 s): the same settings as take 1, from Dev's example script
- `b01` (3.3 s): Every hotel needs four things. <break time="0.8s" /> Constantly.
- `b02` (0.7 s): Chilled air.
- `b03` (0.8 s): Hot water.
- `b04` (0.7 s): Warm air.
- `b05` (1.0 s): And chilled water.
- `b06` (3.3 s): Today, <break time="0.3s" /> that takes a whole, complicated system.
- `b07` (6.2 s): And the standard HVAC system at its heart <break time="0.3s" /> only cools your hotel's air. <break time="1.0s" /> That's it.

### v2 take 3 (first 30 s), Lily with the keynote's exact settings (multilingual v2, stability 0.5, similarity 0.75, style 0.15, speed 1.0)
- `k01` (3.7 s): Every great hotel runs on four things. Every hour, of every day.
- `k02` (13.3 s): Rooms that stay cool, however hot it gets outside. Hot water, the moment a guest turns the tap. Warm air, on a cold winter morning. And chilled water, running quietly behind every wall.
- `k03` (8.9 s): Today, that takes a whole system of separate machines. And the standard HVAC system at its heart only cools your air. That's it.

## Plans and reasoning, round by round
1. **Stills (30 Nov).** A script reviewed in five internal rounds (`plans_and_scripts/internal_review_rounds/`), then
   Blender stills.
   - Dev's notes, and the changes made:
     - "brown / tan, hollow" → a cool white, grey and charcoal palette, with furnished rooms;
     - "rooms empty" → furniture added;
     - the floor x-ray idea → a scan beam over the floor.
2. **v1 film (overnight, Dev asleep, due 9 am).**
   - **Built:** 29 shots on the stills library. The roof court was rebuilt (two AVITORs and two tanks), and indoor-unit types appear in passing.
   - **Hot-water maths:** shown for a 20 TR machine.
   - **Pipeline:** rendered on Modal through a GitHub runner.
   - **What went wrong:**
     - too much information packed into 3:30 with a fast voice;
     - most shots are slow camera moves over static scenes;
     - claims are stated, not demonstrated;
     - the hotel-specific stories (gym peak, pool, hot tub) aren't told;
     - off-topic segment list.
3. **v2 take 1.**
   - **Changed:** animated proof (air, water, steam) and a slower voice.
   - **What went wrong:** it still led with facts and numbers (16 °C, 55 °C) instead of building up. Slowing the voice
     with SSML breaks made it sound mechanical.
4. **v2 take 2.**
   - **Changed:** followed Dev's example structure.
   - **What went wrong:**
     - one-word voice lines ("Chilled air.") with forced pauses, so it read like a list;
     - Lily's settings differed from the keynote's;
     - cameras tilted up at ceilings and down onto the bath, so the angles had no intent.
5. **v2 take 3.**
   - **Changed:** a written plan first, the keynote's exact voice settings, conversational lines, level cameras with one job per shot.
   - **Dev's verdict:** "terrible".
   - **The gap that remains, by my assessment:** the pictures still don't show the hotel's life or the problem with any
     drama. Many shots are a static set with a slow move, and the scenes are thin compared with a real hotel.

## Lessons recorded (Dev's notes across the three days)
- **Voice:** the keynote's Lily, with natural sentences and pauses from the edit. "AVITOR" is said "AAV-e-tor", quick.
- **Story:** build up, don't list facts; flatter the hotel; no numbers before the story has earned them; one thing at a time.
- **Show it working:** air, water and heat must move on screen. No stills with a camera slide.
- **Cameras:** planned, level, a reason for every move. No random angles.
- **Hotel only:** gym at peak hour, pool, hot tub, kitchen, laundry. No list of other segments.
- **Look:** no tower ACs, no oversized tanks, no brown or tan palette, no empty rooms.
- **Wording:**
  - "standard HVAC system", never "VRF";
  - never "comprehensive";
  - warranty: "3-year warranty on the outdoor unit*".
- **Text:** confident and readable, never louder than the picture.

## Open facts that need Jivo before anything is public
- Floor cooling: the water temperature, if it's shown at all.
- Legionella: hotels expect hot water stored at 60 °C or more, and AVITOR's ceiling is 55 °C.
- The 20 TR heat output and the tank sizes used in v1's maths (both estimates).
- The ElevenLabs plan's commercial licence for the voice.

## Where the code is
- **Scenes:** `film/hotel/hotel_stills.py`.
- **v1:** `film/hotel/hotel_film.py`, `hotel_cut.py`, `hotel_vo.py`.
- **v2:** `film/hotel/v2/` (`film_v2.py`, `cut_v2.py`, `vo_v2.py`, `vo_k.py`).
- **Modal:** `film/tools/modal_hotel_film.py`, started by `.github/workflows/hotel-film-modal.yml`
  (push `render/hotel_jobs/<name>.json`).
- **Raw clips per batch:** `render/hotel_film/<batch>/`.

## Spend
- **Real money:** ≈ $2.85 on 30 Nov (projetx tests ≈ $1.19; forbiddenelon ≈ $1.65 after its free credit ran out).
- **On the December free credit:** about $16 (list price).
