# 2026-11-30 · Review: Keynote v2 film (published 28 Nov)

File: `film/out/AVITOR_keynote_v2_1080p60.mp4` (3:18.7, 1920×1080, native 60 fps, 11,924 frames, H.264 3.6 Mb/s,
−16.4 LUFS). It was built overnight 27–28 Nov on Antigravity's new method, using its rooms. The commits are authored
by a Claude session (log: `docs/films/keynote_v2_build/PROGRESS.md`, shots: `SHOTS.md`).

Evidence: `img_2026-11-30/kv2_film_evidence.jpg` (9 frames) and `img_2026-11-30/kv2_film_1fps_sheet_0*.jpg` (every
second).

**Verdict:** a large step up from the old keynote, but **not ready to publish**. It has one product-fact error on
screen. It reads as a **slideshow of still renders** (only 5 real camera moves; nothing in the world moves). Several
pictures don't show what the voice says. It is dark on average.

## What works (keep)
- **Script and voice.** The script is word for word, with only the agreed fixes: seven models (3·5·8·10·12·16·20 TR),
  "3-year warranty on the outdoor unit*" with "*Terms and conditions apply.", and AVITOR said right. Lily's voice;
  loudness −16.4 LUFS, LRA 6.1.
- **AVITOR.** Always the v4 body at 1:1, fully in frame on the stage. Clipping 0 frames over 1% (max 0.7%).
- **Cuts.** 43 cuts against the old film's 1. One idea per beat. Type without boxes. The count-up to 570 works.
- **"Up to 40% less power\*"** sits on a fair side-by-side (AC + geyser vs one AVITOR) with a footnote.
- **The cutaway reads clearly:** only water pipes go into the house.
- **Cost and frames.** $3.06 real money plus $0.33 free credit. Native 60 fps with no interpolation.

## Findings, ranked (fix the first five before anyone sees it)
1. **Fact error on screen, 0:24–0:35 and the recap, 2:44–2:50.** The "energy saver" meter reads **"42% SAVED"**.
   - That is more than our claim ("up to 40%") and has no footnote.
   - Root cause: the library asset `energy_meter_display` variant `premium_busy` (`build.py:61`).
   - Fix the asset (text ≤ "40%", or no number at all), then re-render the 3 stage plates.
2. **The film barely moves.**
   - Plates are 2560×1440 stills pushed slowly in the edit. Only 5 native moves (`m_pool`, `m_wastehot`, `m_one`,
     `m_court`, `m_cutaway`).
   - No fan spins and no water runs. No curtain, steam drift or air is seen moving. There are no people.
   - For a film about cool air and hot water, this is the biggest miss. The new method's physical air and water were
     only ever used as stills.
   - Fix: re-render the water / air beats as short native-60 shots of 2–4 s:
     - shower and tap running;
     - steam drifting;
     - the cassette's air volume moving;
     - the fan turning;
     - the pulse travelling inside the pipe.
2b. **Repetition.**
   - The living room plate is used in 5 beats, the bungalow in 5, the court in 4.
   - About 25 unique pictures carry 3:19. It feels like a loop.
3. **The picture contradicts the words.**
   - 0:10–0:17 "heats the air outside": no heat is visible (the shimmer is too faint). The split unit's valves have
     **no pipes connected** (rule: every pipe on a real port).
   - 0:17–0:24 "burns power": the geyser does nothing on screen.
   - 2:05 **"A chilled bedroom"** is lit warm amber, with no cooling seen.
   - 2:22 "Hotels · Hospitals · Offices" is shown over a residential block. 2:27 **"Industry · Defence"** is shown over
     indoor units on the stage.
   - 2:40 **"Villas"** is shown over the equipment court.
   - 3:07 "Weather changes" has no weather (the plan said monsoon rain).
4. **The AVITOR is not in its court in the home exteriors** (0:00–0:07, 2:14, 2:30, 3:07).
   - In the bungalow it sits in a gap beside the house, with leaves across its fan.
   - Rule: its own walled court with a louvred gate in every home shot (Dev, 26 Nov). Antigravity's bungalow scene was
     flagged for this on 26 Nov and used anyway.
5. **Type over the product and over highlights.**
   - At 0:47–0:51 a large AVITOR wordmark is laid over the machine and its plinth. The machine already carries its
     wordmark, so the logo appears twice.
   - At 1:31–1:41 "Day and night…" is crossed by the kitchen's light strip, and "55" shows a ghost of the previous
     number.
   - The 40% footnote fades into the floor reflection on its right half.
6. **The time of day jumps.** The film opens at dusk. The study (0:51–1:04 and 1:28–1:32) and the regular-way flats are
   bright midday, then back to dusk. Pick one evening, as the plan says.
7. **Dark on average.**
   - Median frame luma is 32/255. 53% of the film has median luma below 40, and 81% of sampled frames have more than 2%
     crushed blacks.
   - About a third of the runtime is the black stage; the rest is dusk.
   - Lift the home shots so the median luma is about 70–110 (the new rule's range) and keep the stage for stage beats
     only.
8. **The "2017 game" look returns in the plates not built by Antigravity.**
   - The geyser wall (0:17–0:24) is a monochrome brown speckle.
   - The study is bare and has two floating white spheres.
   - The bungalow perimeter walls are flat grey.
   - The bungalow sofa is an ornate carved antique (not the HNI-contemporary look). Weeds are dotted on the paving.
9. **The stage "water heater" is a flame / smoke cloud on a box.** Read next to "No gas inside your home", a flame
   suggests combustion. Use a water-heater object with steam (a tap with steam, or the tank).
10. **The stage indoor-unit line-up looks like props on sticks.**
    - Cassettes sit tilted on rods.
    - The wall unit is cut by the frame at 2:27 (rule: every unit fully inside the frame).
    - The floor-heating block is cut at the right edge.
11. **Hook.** The first 7 s are three still plates with a slow push. No hook in the first 10 s (rule).
    - Fix: open on a moving water/air moment, for example the shower starting or the steam rising, then the house.
12. **Pipes.** In the court and the cutaway the pipes are glossy and bare. Chilled-water lines are not insulated (an
    HVAC buyer notices). Use the `pipe_kit` jackets.

## Fix plan (cheapest that changes what Dev sees most)
| # | Fix | Where | Est. cost |
|---|---|---|---|
| 1 | Meter text ≤ 40% (or none); re-render 3 stage plates | `assets/standard/energy_meter_display`, `kv2_stage.py` | ~$0.10 |
| 2 | 8–10 native-60 motion shots (shower, tap, steam, cassette air, fan, pipe pulse, curtain) to replace the repeated plates | `film/keynote_v2/` | ~$2–4 at 48 spp, 2–4 s each |
| 3 | AVITOR in its walled court in every exterior; foliage clear of the fan | bungalow scene + `home_v2.court` | re-render 4 exteriors ~$0.5 |
| 4 | Match picture to words: heat shimmer you can see + piped split unit; a running geyser + meter; a cooler, bluer bedroom with visible air; real places for hotels / industry, or drop the labels; rain for the close | `kv2_regular.py`, scenes | ~$1–2 |
| 5 | Type: nothing on the machine; keep lines off bright areas (preflight check on luma behind the text box); fix the 16→55 ghost; footnote on a dark band | `kv2_edit.py` | $0 |
| 6 | One evening for the whole film; home shots median luma 70–110 | scenes / `light_check.py` | in the re-renders |
| 7 | Insulated CHW jackets; water-heater icon not a flame; line-up units fully in frame | `mep.py` style, stage | in the re-renders |

These fit inside the hard cap ($10 real on projetx, $6.94 left, before the forbiddenelon credit resets on 1 Dec).

## Why these slipped (method)
- **Builder = reviewer again.** The film was built and approved overnight by one session with "no 3-pass loops"
  (Dev's speed rule). The ruthless inspection (`docs/INSPECTION.md`) was not run on the cut. A fact check would have
  caught "42% SAVED" in seconds.
- **Picture ↔ word check.** It is not in `preflight.py` or `light_check.py`. Add a shot-script check: every voice line
  has a picture tag that shows it.
- **Library assets can carry claims.** Add the product-facts register (`INSPECTION.md`) as a text scan over asset
  `build.py` / `SPEC.md` (numbers, "comprehensive", refrigerant names).
