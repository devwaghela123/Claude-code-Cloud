# AVITOR for Hotels, v3: plan (1 Dec 2026, for Dev's OK on the words)

Written after the analysis of all five rejected videos (`review/hotel_film_2026-12-01/ANALYSIS.md`).

## What this plan fixes

| Why v1 and v2 failed | The fix |
|---|---|
| The same seven sets in every version | New sets for the key beats; the old sets are used as geometry only, dressed and re-lit |
| No villain | **"You pay twice"** is the spine: heat thrown into the sky, then fuel burnt to make it again |
| A list of needs | One morning in one hotel, building up to the 7 am rush |
| An empty, closed-looking hotel | No people (TASTE), but every frame shows that guests are there: lights, steam, robes, chai trays, sounds |
| Effects that read as smoke or neon | Real physics: refraction shimmer, steam, filling water, risers that fill with colour |
| Slides of text | At most one short line on screen at a time, numbers only after the picture proves them |
| 3:30 at 168 wpm, talking 76 % of the time | **About 100 s, about 150 words (about 140 wpm), talking about 60 % of the time** |

## The film: one morning at The Wrenfield (about 100 s)
**Voice:** Lily, with the keynote's settings. "Avitor" is spoken "AAV-e-tor", quick. Pauses come from the edit, not from SSML.

**Fact tags:**
- [F1] cooling and water heating at the same time;
- [F2] only water inside, R134a sealed in the outdoor unit;
- [F3] up to 40 % less power*;
- [F4] safe mode, phone alert;
- [F5] warms pools;
- [F6] 3-year warranty on the outdoor unit*.

### 1 · Hook (0–9 s), no voice
- **Picture:** Delhi before dawn, the tower in blue light. Windows light up floor by floor, bottom to top.
  - The reflecting pool, the bronze ring sculpture and the marigold urli are at the door.
  - The time **6:58** sits small in one corner.
- **What moves:** the lights, ripples on the pool, one early bird.
- **Sound:** city hush, a lift chime, a kettle starting.
- **Text:** none.

### 2 · The need (9–18 s)
- **Voice:** "At seven, a whole hotel wakes up. And everyone wants hot water. At the same time."
- **Picture:** the cut-open section. Warm orange fills the hot-water risers floor by floor, and showers start in room after room.
  - Then a close-up of one shower: steam on the glass, a robe on the hook, slippers.
- **Sound:** a hundred showers, building up.

### 3 · The villain: "You pay twice" (18–36 s) [F1]
- **Voice:** "Up on the roof, your AC cools every room, and throws all that heat into the sky. Down in the basement, a boiler burns fuel to make that heat again. You pay twice."
- **Picture:**
  - On the roof, standard outdoor units, with real heat shimmer rising off them and bending the skyline. The waste must be visible.
  - Cut to the basement: a boiler's burner flame through its sight glass, and a gas meter dial spinning.
  - "You pay twice." lands on a hard cut back to the shimmer.
- **Text:** "You pay twice." Large, once.
- **Palette:** the basement is charcoal and steel, never brown.

### 4 · The turn (36–50 s) [F1, F2]
- **Voice:** "Avitor keeps that heat. As it cools your rooms, it heats your water. And all night, it fills the tanks for the morning."
- **Picture:**
  - The same roof framing, now with an AVITOR court. The shimmer is gone, and a pipe carries hot water down to the tank.
  - A night time-lapse: the tank's level gauge climbs and the sky turns from night to dawn.
- **Sound:** the music bed rises here for the first time.

### 5 · The morning, handled (50–74 s) [F1, F5]
- **Voice:** "So the morning rush is easy. Hot showers on every floor. The kitchen, the laundry, the spa. A cool gym at its busiest hour. A warm pool, even in January."
- **Picture:** five quick, planned shots, one claim each, each with something moving:
  1. A shower, with steam.
  2. The kitchen pot-wash: steam rises off the sink and a chai tray waits on the pass.
  3. The laundry: drums turning and folded linen.
  4. The gym: treadmill belts running, a towel over a rail, a cool-air shimmer at the outlet. No people.
  5. The pool and hot tub: steam over the water on a cold January morning.
- **Text:** none, or one word per shot at most.

### 6 · Peace of mind (74–88 s) [F2, F4]
- **Voice:** "And only water runs through your hotel. The gas stays sealed in the machine, on the roof. If one ever needs attention, it goes into safe mode, and tells you."
- **Picture:**
  - The section again. Blue and red water loops run through the floors, the roof court is marked "R134a stays here", and no gas lines run inside.
  - Then the general manager's phone on a desk lights up: a quiet safe-mode alert with a clear message.

### 7 · Close (88–100 s) [F3, F6]
- **Voice:** "Up to forty percent less power. One system, for the whole hotel. Weather changes. Avitor doesn't."
- **Picture:** the tower in full morning light, every window lit, flags moving. Then the end card.
- **Text:** "Up to 40% less power*", then the end card:
  - "3-year warranty on the outdoor unit*", "*Terms and conditions apply.";
  - PATENT APPLIED;
  - the two numbers;
  - the address.

**Word count:** about 150 words, about 60 s of speech in a 100 s film. Every number comes after its picture.

## What gets built before anything renders
1. **Dawn exterior.**
   - The tower re-lit for blue hour. Window lights are driven per floor, so the lighting-up is animated, not faked in the edit.
   - The reflecting pool, ring sculpture and marigold urli are moved close to the lens.
   - The plaza is no longer an empty grey slab: planting, kerbs, a drop-off, a parked car.
2. **Roof shimmer.**
   - A refractive heat volume over the standard units: a noise-driven IOR volume, not an emissive glow.
   - The same framing is used for the AVITOR court.
3. **Basement boiler room.**
   - Charcoal and steel.
   - A flame visible through the sight glass.
   - A gas meter with a turning dial.
4. **Tank gauge and the night time-lapse.**
5. **Section v2.**
   - Pipes three times thicker.
   - Risers fill with animated colour (orange for hot water, blue for chilled water).
   - The rooms are dressed, so they are not grey blocks.
6. **Lived-in pass on every interior:**
   - robes;
   - slippers;
   - a chai tray;
   - a "Do not disturb" sign;
   - folded linen;
   - wet footprints in the spa.
7. **Air and water effects to replace the ones that failed.**
   - No coloured haze on ceilings.
   - Cool air shows as a faint refraction ripple plus sheers or a ribbon moving.
   - Warm air shows as warm-lit rooms against a grey winter haze outside.
   - Steam is a volume with real density.
   - Bath and shower water use proper water (IOR 1.333) flowing from the spout.
8. **Removed:** the tower AC, the pink kitchen white balance, the neon floor loops, the off-topic segment list, and "instantly".

## Approval gates (the process fix)
| Gate | What Dev approves | Cost | Time |
|---|---|---|---|
| G1 | This plan's words and beats | $0 | now |
| G2 | **Animatic:** 480p, Workbench or Eevee, the scratch voice, every beat timed | $0 (local) | about 3 h |
| G3 | **Three look frames at 1080p:** the dawn exterior, the roof shimmer, the shower steam | about $0.50 or local | about 1 h |
| G4 | The full render, 1080p, 6,000 frames (100 s at native 60 fps) | **about $4.80 at list price** on projetx's December credit (v1 cost about $0.0008 a frame). Over the $2.50 GPU rule, so Dev's OK is needed. | about 1 h on Modal |
| G5 | The cut: sound design, the music bed rising at beat 4 and the close, −16 LUFS | $0 | about 1 h |

Nothing goes to Modal before G2 is approved.

## Facts Jivo must confirm before the film is public
1. **Legionella.** Hotels expect hot water stored at 60 °C or more; AVITOR's ceiling is 55 °C. Do we show storage at all, or
   say "pre-heats your water" with the hotel's own booster or cycle? This decides beat 4's wording.
2. **Pool heating at hotel scale.** Is "a warm pool, even in January" true for one AVITOR court, or only with sizing?
3. **Overnight tank charging.** Are "fills the tanks for the morning" and the sizes behind it confirmed by Jivo's sizing software?
4. **The safe-mode alert.** What exactly does the phone show? Use the real text, or a neutral "AVITOR 2 · safe mode · other units running".
5. **The voice licence.** Does the ElevenLabs plan's commercial licence cover this film?
