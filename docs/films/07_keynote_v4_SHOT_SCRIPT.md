# Keynote v4: director's shot script (30 Nov 2026, for Dev's greenlight)

**Fixed timeframe: 3:10.7 (190.7 s), the original keynote's own length and scene timing, 1920×1080, native 60 fps.**
This film replaces `film/out/AVITOR_keynote_FINAL_1080p60.mp4` (3:10.7): same 19 beats, same order, same scene starts and pauses (`film/mg/src/timeline.json`).
- Every cut is pinned to the word times of the existing Lily takes: `render/results/f05v3/kv2_vo/vo/*.wav`, dropped into the original
  keynote's scene slots (`film/mg/src/timeline.json`). Each new take is within ±0.3 s of the original take, so every beat
  lands where it did in the original.
- Word times were measured with Whisper (±0.1 s). A cut lands 0.1–0.2 s before its word, never after.
- The voice is the original keynote, word for word, with the agreed fixes: seven models; "3-year warranty on the
  outdoor unit"; no "comprehensive".

Nothing renders until Dev signs this off.

## The world (applies to every shot)
- **One home, one evening.** A contemporary Juhu bungalow of an HNI family, built from `arch_kit` with the new method.
  - Materials: exposed concrete, travertine, teak, big glass.
  - Grounds: a lawn and a lit pool.
  - The AVITOR lives in **its own walled court** at the side: 2.4 m walls, a louvred gate, paving, a drain and a wall
    light. The 500 L tank and the four-pipe bundle (via `mep.py`, insulated) are in the court too.
  - The film moves from blue hour (start) to night (end). One continuous evening; the light never jumps back to day.
- **Rooms**, all furnished HNI-contemporary, with no antiques and no empty rooms:
  - living room (ceiling cassettes, sofa set, rug, art);
  - master bedroom (cassette, fluted bed wall);
  - master bathroom (rain shower);
  - guest bathroom;
  - kitchen (stone island, tap);
  - hallway (wall controller).
- **The neighbour** (the "regular way", scenes 2–3): the apartment block across the lane. Its facade has split outdoor
  units on brackets with real refrigerant pipes. Inside: one flat's bedroom with a wall split, its bathroom with an
  electric geyser, and its stairwell meter.
- **The Stage:** black, three travertine plinths, one AVITOR. Used only for the abstract beats (three things, one
  machine, 40%, VRF, seven models, warranty, recap).
- **Places** (scenes 14–15): 6 place types and 5 home types, built from `arch_kit` at "seen for one second" detail.
  Each has its AVITOR in a court or on a roof.
- **The AVITOR:** always `avitor_5tr_closed`, 1:1, real decals, fully inside the frame, never with type on it. The
  fan turns whenever the machine is on.
- **Camera (3b):** 24–50 mm, level, lens shift for framing, f/4–5.6 focused on the subject. **Every shot is a real 3D
  move or a locked camera with motion in the picture. No zooms on still images.**
- **Motion in every water / air beat:**
  - cassette air: volume against backlight, plus curtains stirring;
  - water: refractive streams and steam;
  - pipe water: a clear section with flowing water (no glow);
  - fan rotation;
  - pool ripples;
  - rain.
- **Type:**
  - statements as one centred line, low (option B);
  - facts pinned beside their object (option C);
  - footnotes on a dark band, ≥ 24 px;
  - only numbers from the facts register.
  - Fonts are still your open decision; swapping them costs $0.
- **Sound:** Lily's voice at −16 LUFS, a restrained score, and real Foley for every visible action (louvre motor, water
  on, steam, fan, rain).

---

## 1 · INTRO (00:00.0–00:06.9): "Every home needs two things, cool air and hot water."
**1A · 00:00.0–00:03.2 · The house wakes up.**
- **Camera:** 35 mm, 1.6 m high, across the lawn. Slow dolly forward (0.3 m/s) past the pool edge.
- **Picture:**
  - blue hour;
  - room lights come on one by one (living room, then upstairs);
  - pool ripples catch the sky;
  - the court's wall light glows at the side.
- **Voice:** "Every home needs two things," (1.5–2.9).
- **On screen:** nothing. The hook is the motion.

**1B · 00:03.2–00:04.6 · Cool air.**
- **Camera:** master bedroom, 28 mm, locked. Bed and cassette in frame.
- **Picture:** the cassette's four louvres swing open. A thin cool air volume falls through the window light, and the
  sheer curtain lifts.
- **Voice:** "cool air" (4.2).
- **Sound:** louvre motor, soft air.

**1C · 00:04.6–00:06.9 · Hot water.**
- **Camera:** master bathroom, 35 mm, slow push toward the glass enclosure.
- **Picture:** the rain shower turns on. The streams are refractive, steam rises against the warm niche light, and the
  stone darkens where it's wet.
- **Voice:** "and hot water." (4.7–5.6).
- **Sound:** water on.

## 2 · WASTE (00:06.9–00:16.1): "Today, that takes two separate machines. Your AC cools your room while its outdoor unit heats up the air outside."
**2A · 00:06.9–00:10.1 · Across the lane.**
- **Camera:** from our home's upper terrace, 50 mm. Slow pan right along the neighbour block's facade.
- **Picture:** a wall dotted with split outdoor units on brackets, pipes and cables running down the facade, and geyser
  vents.
- **Voice:** "Today, that takes two separate machines." (7.3–9.3).
- **Picture against words:** you see two kinds of machine on one wall.

**2B · 00:10.1–00:12.2 · Inside the neighbour's flat.**
- **Camera:** 28 mm, locked.
- **Picture:** a wall split above a bed, its flap swinging, the curtain stirring.
- **Voice:** "Your AC cools your room" (10.5–11.9).

**2C · 00:12.2–00:16.1 · The heat it throws out.**
- **Camera:** outside that flat, 50 mm, slow arc.
- **Picture:** its outdoor unit on the bracket, fan spinning. Hot exhaust visibly bends the facade behind it (a
  physical refractive plume, ≤ 2.5 px; no 2D paint). The pipes run into the wall properly.
- **Voice:** "while its outdoor unit heats up the air outside." (12.2–14.7).
- **Sound:** outdoor-unit drone.

## 3 · TWICE (00:16.1–00:23.3): "Then your geyser burns power to make that heat all over again. You pay twice."
**3A · 00:16.1–00:20.7 · The geyser.**
- **Camera:** neighbour's bathroom, 35 mm, slow push.
- **Picture:** an electric geyser on the tiled wall. Its red heating lamp clicks on. A cut-away of the shell shows the
  element heating (physical, dull red). Steam rises from a bucket below the tap.
- **Voice:** "Then your geyser burns power to make that heat all over again." (16.4–20.0).

**3B · 00:20.7–00:23.3 · The meter.**
- **Camera:** stairwell, 50 mm, locked.
- **Picture:** the flat's electricity meter. Its digits run fast; no readable number.
- **Voice:** "You pay twice." (20.9–21.2).
- **On screen:** "You pay twice." (centred, low).

## 4 · THREE (00:23.3–00:31.8): "So today, we are introducing three things, a cooling system, a water heater and an energy saver."
**4A · 00:23.3–00:27.0 · The Stage, dark.**
- **Camera:** 50 mm, slow dolly in, plinth height.
- **Picture:** three plinths in silhouette, one rim light.
- **Voice:** "So today, we are introducing three things," (23.9–26.1).

**4B · 00:27.0–00:28.5.**
- **Picture:** the key light finds the **cassette**; its louvres swing.
- **On screen:** pinned "A cooling system".
- **Voice:** (27.2–27.6).

**4C · 00:28.5–00:30.2.**
- **Picture:** light on the **hot tap**; water starts into a stone basin and steam rises. No flame anywhere.
- **On screen:** "A water heater".
- **Voice:** (28.7–29.1).

**4D · 00:30.2–00:31.8.**
- **Picture:** light on the **energy meter**; its bars ease down. No number.
- **On screen:** "An energy saver".
- **Voice:** (30.4–31.0).

## 5 · AGAIN (00:31.8–00:38.1): "A cooling system, a water heater, an energy saver. Are you getting it?"
**5A · 00:31.8–00:36.7.**
- **Camera:** 35 mm, lateral track along the three plinths.
- **Picture:** each object re-lights on its word (32.0 / 33.8 / 35.2), faster this time.

**5B · 00:36.7–00:38.1.**
- **Camera:** high wide.
- **Picture:** the three key lights slide to the centre and merge into one empty pool of light.
- **Voice:** "Are you getting it?" (36.9–37.3).

## 6 · ONE (00:38.1–00:47.1): "These are not three separate machines. This is one machine, and we call it AVITOR."
**6A · 00:38.1–00:40.9.**
- **Picture:** the three objects go dark one by one, on "three / separate / machines" (39.0 / 39.5 / 40.0).

**6B · 00:40.9–00:47.1 · The reveal.**
- **Camera:** 50 mm, a real dolly in that stops with the whole unit and plinth in frame.
- **Picture:** one key light rises on centre stage: the **AVITOR**, 1:1. Its fan spins up.
- **Voice:** "This is one machine, and we call it AVITOR." (41.1–43.8).
- **On screen:** the AVITOR wordmark as a lower third under the plinth line, appearing on "AVITOR" (43.8). **Never
  over the machine.**

## 7 · BOTH (00:47.1–01:04.2): "AVITOR cools your rooms too, but instead of heating the air outside, it simultaneously heats your water. Cooling and heating, both at the same time, effortlessly, because that is exactly what it was built for."
**7A · 00:47.1–00:49.9 · Living room cools.**
- **Camera:** 28 mm, slow push.
- **Picture:** the ceiling cassette's air falls visibly against the window backlight. The curtain moves. Evening, warm
  lamps on.
- **Voice:** "AVITOR cools your rooms too," (47.7–49.2).

**7B · 00:49.9–00:52.4 · The court: no hot air.**
- **Camera:** from the louvred gate, 35 mm, slow arc.
- **Picture:** the AVITOR's fan turns and the air above it is clear. No plume, the opposite of 2C.
- **Voice:** "but instead of heating the air outside," (50.1–51.4).

**7C · 00:52.4–00:55.3 · Heat goes into the water.**
- **Camera:** in the court, 50 mm, slow push.
- **Picture:** the insulated hot-water line to the tank. One clear section shows the water flowing toward the tank.
- **Voice:** "it simultaneously heats your water." (52.6–54.3).

**7D · 00:55.3–00:59.0 · Both at once.**
- **Picture:** a true split screen (vertical divide): left, the living-room cassette cooling; right, the master shower
  running. Both are moving.
- **On screen:** "Cooling and heating. At the same time."
- **Voice:** (55.5–58.2).

**7E · 00:59.0–01:04.2 · Built for it.**
- **Camera:** court wide at night, slow lateral move past the gate. The machine is calm, the wall light warm.
- **Voice:** "effortlessly, because that is exactly what it was built for." (59.2–62.4).

## 8 · LITRES (01:04.2–01:16.1): "A five-ton AVITOR warms about 570 litres of water every hour. That is around ten hot showers, every single hour."
**8A · 01:04.2–01:11.0 · 570.**
- **Camera:** court, 35 mm, slow push.
- **Picture:** the 500 L tank, and the hot outlet to the house with a clear section of flowing water.
- **On screen:** a count-up beside the outlet, landing on **570** at 67.4 and holding 3.5 s. "litres of hot water an
  hour · 5 TR AVITOR". Pinned, no box.
- **Voice:** (64.7–70.2).
- **Fact:** F-570 is a heating rate, not tank size. The tank never "fills to 570".

**8B · 01:11.0–01:16.1 · Ten showers.**
- **Picture:** the master rain shower running; on "every single hour" (73.1) cut to the guest shower running.
- **On screen:** "Around 10 hot showers, every hour."
- **Voice:** (71.2–74.5).

## 9 · POWER (01:16.1–01:22.5): "And it uses up to 40% less power than a separate AC and geyser."
**9A · 01:16.1–01:22.5.**
- **Camera:** Stage, 35 mm, slow dolly.
- **Picture:** left plinth: split outdoor unit + geyser; right plinth: one AVITOR. A meter on each; on "40" (77.4)
  the right meter settles lower.
- **On screen:**
  - top: "Up to 40% less power*";
  - footnote on a dark band: "*Compared with a separate air conditioner and water heater doing the same work; savings
    depend on use. Terms and conditions apply."
- **Voice:** (76.5–80.7).

## 10 · TEMPS (01:22.5–01:35.3): "Cool air, down to 16 degrees. Warm air, up to 30. Hot water, up to 55. Day and night. It switches by itself."
**10A · 01:22.5–01:25.9.**
- **Picture:** master bedroom, now night, lit cool (moonlight through the sheer). The cassette's air moves.
- **On screen:** "16 °C" pinned beside the cassette, on "16" (84.4).

**10B · 01:25.9–01:28.3.**
- **Picture:** living room, warm lamps, cassette blowing warm, the throw on the sofa stirs.
- **On screen:** "30 °C" on "30" (87.4).

**10C · 01:28.3–01:31.0.**
- **Picture:** kitchen island tap running, steam rising.
- **On screen:** "55 °C" on "55" (89.8).

**10D · 01:31.0–01:32.5.**
- **Picture:** exterior time-lapse, locked: blue hour to night over the house.
- **Voice:** "Day and night." (91.3–91.7).

**10E · 01:32.5–01:35.3.**
- **Camera:** hallway, 50 mm.
- **Picture:** the wall controller (`controller_panel`) changes its mode icon by itself, cool to heat.
- **Voice:** "It switches by itself." (92.6–93.4).

## 11 · HEATER (01:35.3–01:42.8): "And when winter comes, it warms your rooms too, like a heater, up to 30 degrees."
**11A · 01:35.3–01:42.8.**
- **Camera:** 28 mm, slow push.
- **Picture:** the same living room in winter: rain on the glass and mist outside. The cassette's warm air moves the
  curtain.
- **On screen:** "30 °C" on "30" (100.3).
- **Voice:** (95.7–100.8).

## 12 · COMPARE (01:42.8–01:55.9): "A standard VRF can cool your air. That's it. AVITOR also warms your air, heats your water, chills water, and even warms your floors, and your pool."
**12A · 01:42.8–01:47.1.**
- **Picture:** Stage split: left a VRF outdoor unit (lit), right the AVITOR (dark).
- **On screen:** "Cools your air" pinned left. On "That's it." (106.3) nothing else happens; a held beat.

**12B · 01:47.1–01:48.2.**
- **Picture:** the AVITOR lights up. Voice: "AVITOR also".

**12C · 01:48.2–01:55.9 · Five inserts, cut on each verb (about 1.4 s each).**
1. "warms your air" (108.4): living-room cassette, warm air moving the curtain.
2. "heats your water" (109.7): kitchen tap with steam.
3. "chills water" (111.1): an insulated CHW pipe with a clear section of cold water flowing.
4. "warms your floors" (112.7): living-room floor cut-away, warm water moving in the loops.
5. "and your pool" (114.3): the pool at night, steam lifting off the water.

Each insert carries a pinned verb tag.

## 13 · PROPERTY (01:55.9–02:14.3): "Picture it at home…"
| Shot | TC | Voice | Picture |
|---|---|---|---|
| 13A | 01:55.9–01:57.6 | "Picture it at home," (116.3) | Night drone approach over the lawn toward the lit house, 35 mm. |
| 13B | 01:57.6–01:59.5 | "a chilled bedroom," (117.8) | Master bedroom, cool light, cassette air moving. |
| 13C | 01:59.5–02:02.0 | "a living room with warm floors," (119.7) | Living room, floor cut-away beside the rug; warm water moving in the loops. |
| 13D | 02:02.0–02:04.2 | "a hot shower upstairs," (122.2) | Master shower, steam. |
| 13E | 02:04.2–02:07.3 | "a cool kitchen with hot water at the tap," (124.4) | Kitchen: cool evening light, cassette above, tap running hot with steam. |
| 13F | 02:07.3–02:09.6 | "a warm pool outside," (127.5) | Pool, steam lifting, ripples. |
| 13G | 02:09.6–02:14.3 | "all at the same time, anywhere across your property." (129.8–132.4) | Drone pull-back: the whole home, every room lit, the AVITOR court at the side. |

## 14 · WHO (02:14.3–02:26.0): "Homes, hotels, hospitals, offices, industry, defence. Seven models, from 3 to 20 tons."
**14A–F · 02:14.3–02:21.7 · Six cuts, one per word.**
- **Camera:** the same high three-quarter dusk angle in every cut, 35 mm, with a small push.
- **Picture:** each place with its AVITOR in a court or on a roof:
  1. Homes (134.7): our home;
  2. hotels (135.8): a hotel tower's roof court;
  3. hospitals (137.0): a hospital block;
  4. offices (138.2): an office tower;
  5. industry (139.3): a factory yard;
  6. defence (140.4): a plain service building, no insignia.
- **On screen:** the place name pinned to each.

**14G · 02:21.7–02:26.0.**
- **Picture:** Stage, the one AVITOR, 1:1.
- **On screen:** "Seven models" and below it "3 · 5 · 8 · 10 · 12 · 16 · 20 TR", on "7 models" (142.0). Sizes in type
  only.

## 15 · FITS (02:26.0–02:36.4): "Flats, bungalows, villas, row houses, penthouses. AVITOR is tailored to fit every home."
**15A–E · 02:26.0–02:32.2 · Five cuts on each word, dusk street level, 35 mm, each with a lateral move.**
1. Flats (146.5): an apartment block with a rooftop court.
2. Bungalows (147.6): a side court.
3. Villas (148.7): a garden court.
4. Row houses (149.8): a backyard unit.
5. Penthouses (150.9): a terrace court.

**15F · 02:32.2–02:36.4.**
- **Picture:** back to our home, wide; the court gate in the foreground.
- **Voice:** "AVITOR is tailored to fit every home." (152.4–154.4).

## 16 · RECAP (02:36.4–02:44.8): "So, three things. Cool air, hot water, less power. One machine."
**16A · 02:36.4–02:42.3.**
- **Picture:** Stage, the three plinths. Each lights on its word: cool air (158.9), hot water (160.0), less power
  (161.1).

**16B · 02:42.3–02:44.8.**
- **Picture:** on "one machine" (162.5) the three lights snap off and the AVITOR's light comes on.

## 17 · ONE MORE THING (02:44.8–02:48.9): "Oh, and one more thing."
**17A.**
- **Camera:** crane down from the night house to the court.
- **Picture:** the AVITOR alone, fan turning, wall light on. A silent beat after "thing" (167.7).

## 18 · PROMISE (02:48.9–02:59.4): "There is no gas inside your home, only water. And every AVITOR comes with a three-year warranty on the outdoor unit."
**18A · 02:48.9–02:52.6 · The section.**
- **Camera:** 35 mm, slow lateral move along a cut through the court wall and the house wall.
- **Picture:** the AVITOR open (`avitor_5tr_open`). Its refrigerant circuit stays sealed inside the box. Only the four
  insulated water pipes cross into the house. On "only water" (171.6), a clear section shows water flowing.
- **On screen:** "No gas inside your home. Only water."

**18B · 02:52.6–02:59.4.**
- **Picture:** Stage, the AVITOR.
- **On screen:** "3-year warranty on the outdoor unit*" (top) and "*Terms and conditions apply." (bottom, dark band).
- **Voice:** (172.8–176.7).

## 19 · CLOSE (02:59.4–03:10.7): "Weather changes. AVITOR doesn't."
**19A · 02:59.4–03:03.0.**
- **Picture:** monsoon rain on the home at night: rain on the pool, the glass and the lawn. Warm rooms inside.
- **Voice:** "Weather changes." (181.6–181.9).

**19B · 03:03.0–03:06.2.**
- **Picture:** the court in the rain. The AVITOR keeps running, fan turning; water sheets off the louvres.
- **Voice:** "AVITOR doesn't." (183.2–183.7). Hold.

**19C · 03:06.2–03:10.7.**
- **On screen:** end card: AVITOR logo, PATENT APPLIED, +91 98201 12340 | +91 91526 13999, the Ghatkopar address.

---

## Inspection (docs/INSPECTION.md, one line each)
- **Facts.**
  - 570 L/hr per 5 TR is shown as a rate, beside a 500 L tank, never as tank contents.
  - 16 / 30 / 55 °C; "up to 40%" with its footnote.
  - Seven models, sizes in type only.
  - The warranty wording is exact, with its asterisk.
  - No other numbers on screen (no 20 °C or 32 °C).
- **What the picture implies.** "Defence" shows a plain service building, with no flags or insignia. Each place shows
  a plausible court or roof position.
- **Fair comparison.** Scene 9 compares the same work (AC + geyser against one AVITOR). The neighbour's flat is a
  normal home, not a slum.
- **Cascade.** "AVITOR" is pronounced differently across takes. The transcriber heard "Avita" / "Arvita" in lines 06,
  08, 15, 18 and 19. Re-voice those five with one locked pronunciation (needs your reference), then re-lock these
  timecodes (±0.3 s).
- **Readability.** All type ≥ 24 px at 1080p, kept off the machine and off highlights; footnotes on a dark band.
- **Make-ability (biggest builds).**
  1. The home and its 6 rooms + court, on the new method.
  2. The neighbour block and flat.
  3. The 11 place / home-type exteriors.
  4. Rain, steam, cassette air and pipe-flow sections.

  The 11 exteriors are kit-built at background detail. Fallback if time is short: scenes 14–15 on the Stage with real
  miniatures. Your call.

## Open for Dev
1. How "AVITOR" is pronounced (for the re-voice of 5 lines).
2. Fonts / information system (B + C assumed).
3. People: none assumed (a throw, a cup, lived-in hints only).
4. Budget: native 60 fps for 11,444 frames on Modal. Estimate after sign-off, with a ~$0.50 calibration render first.
