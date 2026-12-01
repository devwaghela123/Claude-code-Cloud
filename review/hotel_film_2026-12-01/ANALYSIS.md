# Hotel film: analysis of all five videos (1 Dec 2026)

An independent review of every hotel video, made after Dev's "rejected" on all of them. It is measured, not guessed:
- `analysis/measure_shots.py` finds the cuts, the shot lengths, the motion inside each shot, the loudness and the silence;
- `analysis/*_every_shot.jpg` shows the middle frame of every shot, with its start, its length and its motion;
- `analysis/*_full_frames.jpg` shows full-size frames.

**Verdict:** Dev's rejections are right. Voice settings and wording were not the core fault, though most of the fixing
went there. The core fault: **the pictures never changed, and the pictures were never the hotel the script promised.**

## The numbers
| Video | Length | Shots | Average shot | Near-still time* | Voice | Loudness |
|---|---|---|---|---|---|---|
| 0 · v1 first-30 test | 30.1 s | 9 | 3.3 s | 0 % | (v1 lines) | −16.0 LUFS, LRA 5.2 |
| 1 · v1 full film | 3:30.6 | 33 | 6.4 s | **71 s (34 %)** | **168 wpm, talking 76 % of the film** | −16.1, LRA 5.4 |
| 2 · v2 take 1 | 32.2 s | 5 | 6.4 s | 6 s (20 %) | SSML breaks | −15.9, LRA 3.5 |
| 3 · v2 take 2 | 30.6 s | 7 | 4.4 s | 0 % | one-word lines | −16.2, LRA 6.2 |
| 4 · v2 take 3 | 31.0 s | 7 | 4.4 s | 0 % | 158 wpm; one line runs 13.3 s | −16.2, **LRA 2.0** |

\*Near-still time counts shots whose median frame-to-frame change is under 1.5. In those shots the camera barely drifts and nothing moves.

**Near-still shots in v1:**

| Shot | Start | Length | What it is |
|---|---|---|---|
| Roof court | 58 s | 17.4 s | |
| "Same space" | 135 s | 15.0 s | A five-line text slide |
| Section | 156 s | 12.0 s | Motion 0.42 |
| Hero AVITOR | 48 s | 9.7 s | |
| "One AVITOR 20 TR" | 98 s | 9.6 s | Maths over the tank |
| Standard parts | 177 s | 5.2 s | |

The film looks still for a third of its length. That is Dev's "still images and sliding the camera around", measured.

## Root causes, in order of weight
1. **The same seven sets in every version.**
   - Every video uses one small library: the tower front, the guest room, the bath, the lounge, the gym, the cut-open
     section and the roof of standard units.
   - Take 2 and take 3 are the same seven set-ups in the same order. Only the words and the titles changed.
   - Four rejections on the same pictures mean the pictures are the limit. Rewording cannot fix them.
2. **The screen never delivered what SCRIPT.md promised.** The approved script (`docs/films/08_hotel_spa/SCRIPT.md`) describes:
   - a Delhi NCR hotel with a reflecting pool, a brass urli of marigolds and a sky lounge;
   - lived-in traces (chai trays, robes and slippers, wedding garlands, a "Do not disturb" sign, wet footprints in the spa);
   - real sounds (water, fans, washers, a lift chime, a distant dhol);
   - a music bed that rises only at "One system" and at the close.

   On screen:
   - a generic grey tower on an empty grey plaza;
   - bare beds;
   - no traces of guests;
   - one flat sound level (take 3's loudness range is 2.0 LU, so nothing rises).

   Because the rule is "no humans" (TASTE), the traces are the only thing that makes a hotel look open. Without them it reads as
   closed, and Dev has banned pictures that imply a business is closed.
3. **No real villain, so no story.**
   - v1's best line, "You pay twice", was the real problem: the AC throws heat into the sky, then a boiler burns fuel to make it again.
   - Takes 2 and 3 dropped it for "The standard HVAC system… only cools your air. That's it." A hotel owner doesn't feel
     that as a problem.
   - The roof of standard units looks clean and harmless. Nothing in the picture shows waste.
4. **The needs are the wrong list.** "Four things: cool rooms, hot water, warm air, chilled water."
   - Chilled water is how the system works, not something a guest or an owner needs. It confuses the build-up.
   - The real hotel needs, and the scenes for them, are the 7 am rush, the gym at peak hour, the kitchen, the laundry, and the pool and hot tub.
5. **The "proof" effects read as something else.**
   - The cool-air veil is a blue haze stuck to the ceiling.
   - The warm-air veil is a brown smear on the ceiling that reads as smoke or a stain (take 3, 14 s).
   - The bath water is a flat green slab with stripes. Running water and steam don't read at this size.
   - The floor-heating loops are glowing neon lines, close to the retired neon-effects look.
6. **Information shown as slides.**
   - v1 shows "Same space" (five lines of small type over the sky, 15 s), the morning-rush table (seven lines) and the
     "One AVITOR 20 TR" maths, with footnotes too small to read.
   - In take 3, a 13.3 s line carries all four needs in a row.
7. **Breaks in the rules Dev set.**
   - **Tower AC in the lounge:** v0 and v1 (8 s, 22 s and 123 s). Dev: "tower AC don't look like this".
   - **Brown boiler room:** v1, 34 s. The brown/tan palette is banned.
   - **Pink white balance in the kitchen pot-wash:** v0 and v1, 17 s.
   - **"Homes. Hotels. Hospitals… Defence"** in v1: off-topic.
   - **"Hot water, instantly"** (take 3): a claim AVITOR can't make. How fast hot water reaches a tap depends on the pipe run.
8. **Openings.** All five videos open on the same wide, front-on, evenly lit tower. None hooks within the first 10 s.

## Per video, one line each
- **0 · v1 test:** a pipeline test. The tower AC, the pink kitchen and the neon floor are already visible here.
- **1 · v1 full film:**
  - the most information and the least feeling;
  - 3:30 for what can be told in under two minutes;
  - maths and comparison slides in place of pictures;
  - a third of it is near-still.
- **2 · take 1:**
  - the best motion of the five: pool water, sheers, the gym;
  - it leads with numbers (16 °C, 55 °C) before the story has earned them;
  - the SSML pauses sound robotic.
- **3 · take 2:**
  - one-word lines ("Chilled air.") over labels that repeat the voice word for word;
  - tilted cameras;
  - the weakest of the five.
- **4 · take 3:**
  - the cleanest camera work and voice;
  - the same pictures as take 2;
  - the warm-air smear;
  - a villain that isn't one.

## What is worth keeping
- **The cut-open hotel section.** It is the only picture that explains the system, but it needs live flow (risers filling with water) and much bigger, readable pipes.
- **"You pay twice"** and the keynote's voice settings (multilingual v2, stability 0.5, similarity 0.75, style 0.15, speed 1.0).
- **The pool and hot-tub water** from take 1.
- **Fact discipline:**
  - no "comprehensive";
  - no "VRF";
  - the warranty asterisk;
  - Legionella flagged.
- **The pipeline:**
  - one job per shot;
  - titles applied in the cut, so wording fixes don't need a re-render;
  - Modal through the GitHub runner.

## What changes the result
The fix is in the process, not only in the film. Every version went straight from a written script to a full render, so
Dev could only judge after money and a night of work were spent. **The plan is
`docs/films/08_hotel_spa/V3_PLAN.md`:**
- **Approval gates:** the words first, then a $0 animatic, then three look frames, and only then the full render.
- **A new story built on "You pay twice"**, about 100 s long.
- **A build list that replaces the seven reused sets.**
