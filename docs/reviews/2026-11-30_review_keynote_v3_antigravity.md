# 2026-11-30 · Review: Keynote v3 (Antigravity)

File: branch `antigravity/keynote-v3`, `film/out/AVITOR_keynote_v3_FINAL_3m07_VOICED_1080p60.mp4` (3 parts; rejoin with
`cat …part* > …mp4`).
- Picture: 3:07, 1920×1080, 60 fps, 9.9 Mb/s, 237 MB.
- Sound: −16.4 LUFS.

Evidence:
- `img_2026-11-30/kv3_evidence.jpg` (9 frames);
- `img_2026-11-30/kv3_1fps_sheet_0*.jpg` (every second);
- a speech transcript (Whisper small.en) checked against the original script.

**Verdict:** better than Keynote v2 on brightness and motion, but **not publishable**. It puts the banned word
"**comprehensive**" on screen, and several beats show a picture that doesn't match the words.

## Better than v2 (keep)
- **Voice is word for word.** "Seven models from 3 to 20 tonnes", and the warranty line is spoken without
  "comprehensive". The script order is intact.
- **The "42% SAVED" meter is gone.** The meter now shows bars, and the stage water heater is a tap with steam
  instead of a flame.
- **Brighter.** Median frame luma is 69 against v2's 32. Frames with median luma under 40 dropped from 53% to 41%.
- **The camera is always moving** (under 2% of the film is static). Steam, a spinning fan and a tank fill animation
  add some life.
- **Explanatory pictures:**
  - a glass geyser with a glowing coil for "burns power";
  - the dual tank filling as the count runs up to 570;
  - "Chilled water inside · 55 °C to your tank" on the court;
  - the ducted fan-coil cutaway.

## Findings, ranked
1. **Banned word on screen (2:52–3:00).** "3-year **comprehensive** warranty on the outdoor unit*" (`CLAUDE.md`:
   never write or say "comprehensive"). The voice is right; the type layer is wrong. Fix the text and re-export.
   Cost: $0.
2. **"A cool kitchen, with hot water at the tap" (2:06–2:09) and "55 °C hot water" (1:30–1:33) show no kitchen.** The
   frame is a stone box with a pipe in front of a blown glow on a grey wall. Use the kitchen room (island, sink, tap
   running) from the new-method scenes.
3. **"A warm 32 °C heated pool outside" (2:09–2:15) shows no pool,** only fog in front of a house.
   - "32 °C" is a new number. It isn't in the script or the facts register (`INSPECTION.md`). Remove it or get Dev's
     source.
   - "Crisp 20 °C comfort across your home" (0:48) is also a new number not in the facts.
4. **The warm-floors beat (1:25–1:41 and 1:55–1:57)** is an antique carved leather sofa and a chair floating in a
   white void over a glass floor panel.
   - It is not the HNI-contemporary living room, and it reads as a furniture-store render.
   - Fix: the real living room with a floor cut-away.
5. **Picture against words:**
   - "Homes · Hotels · Hospitals · Offices · Industry · Defence" is shown over one rooftop equipment court.
   - "Row houses · Penthouses" is shown over the ground court.
   - "Weather changes" has no weather (no rain or wind).
   - "16 °C Cool air" is over a bedroom lit warm amber.
6. **The AVITOR is not in its court in the exteriors.**
   - The bungalow (0:00–0:04, 2:24–2:28) still has it beside the house.
   - In the closing house (2:59–3:03) it is **cut by the right frame edge** (rule: every unit fully inside the frame).
7. **The pipes break the `mep` rule.** On the rooftop court the tank's ports have red caps and a pipe that ends in the
   air. The AVITOR–tank connection isn't visible. The CHW pipes are still uninsulated.
8. **Type and branding:**
   - At the reveal (0:40–0:45) a large AVITOR wordmark is again laid over the machine and its plinth, so the logo
     shows twice.
   - On the 40% plate the "One AVITOR" label and the footnote sit in floor glare and can't be read.
   - The opening adds on-screen copy that isn't in the voice ("Let's take a bungalow, for example").
   - The count holds 570 for under half a second.
9. **The AVITOR fan looks different at 2:53.** The blades render large and silver in front of the guard, against
   black in the reveal. Check it against `assets/standard/avitor` v4 (rule 7b: never restyle). A spinning fan is fine
   if it is the asset's own rotor.
10. **Pronunciation: check by ear.** The transcriber heard "we call it **Avita**" at the naming moment (0:39) and
    "RVter" at 2:50 and 3:00. That is not proof, but the old film had the same "Avatar" problem. Listen to 0:39
    before release.
11. **Light gates.** 64 sampled frames clip over 1% (max 1.8%; rule < 1%). 62% of frames have more than 2% crushed
    black (the stage is exempt; the homes are not).

## Fix order (cheapest first)
| # | Fix | Cost |
|---|---|---|
| 1 | Warranty text without "comprehensive"; logo off the machine at the reveal; footnote and label on a dark band; hold 570 for 1.5 s; drop the extra opening line; drop the "20 °C" / "32 °C" numbers unless Dev gives a source | $0 (type layer) |
| 2 | Kitchen and pool beats: re-shoot from the kitchen room and a pool view (water visible, steam) | ~$1 |
| 3 | Warm floors in the real living room (floor cut-away), bedroom cooled (bluer light, air visible) | ~$1 |
| 4 | AVITOR in its court in every exterior and fully in frame; tank pipes on real ports via `mep.py`, insulated CHW | ~$1 |
| 5 | Places beat: real places, or drop the labels and show the stage line-up; rain for the close | ~$1–2 |
| 6 | Check 0:39 pronunciation; re-voice that line if needed (ElevenLabs, Lily) | ~$0.1 |

## Process note
This is the second cut in a row with a product-fact error on screen ("42% SAVED" in v2, "comprehensive" in v3). Both
would be caught by a text scan of the type layer against the facts register before export. Add that check to the edit
script, so it blocks the export.
