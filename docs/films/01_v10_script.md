# Film 01 v10: residential & commercial, full film: shot script (5 Nov 2026) · greenlit by Dev (≈ $6, ≤ 1 h of Modal)

~2:03 · 1080p30 · Lily (ElevenLabs Starter, commercial use OK) · Cycles on Modal · one 4BHK flat + one commercial plant deck.
Built on the v9 proof set (`film/scenes/film01_v9_flat.py`). No frames or models from earlier films except the AVITOR unit.
Words are ours, rewritten from v8.1 (Dev, 5 Nov). Jobs's structure (villain → one machine → threes → proof), an
industrial machine's tone (plain, calm, specific; no gadget theatrics). Research: `docs/research/2026-11-05_jobs_and_odu_placement.md`.

**Rules this cut keeps.**
- **No explaining by pointing.** No part tags, arrows or callouts; at most one headline per shot. Colour carries the
  meaning: blue is chilled water, orange is hot water, copper is gas. The voice says the rest.
- **Like-for-like comparison.** The same flat is shown twice: the VRF version first (a slightly cooler grade), then the
  AVITOR version. Each flat's outdoor unit sits in its own louvred shaft at its own floor. The VRF unit is a plain,
  unbadged top-discharge box of realistic size.

| # | Time | Camera | Picture | On screen | Voice (Lily) | Facts |
|---|---|---|---|---|---|---|
| 1 | 0:00–0:08 | 50 mm, slow push from across the street to one floor | Dusk Mumbai. A premium tower; on every floor a flat's glass, and beside it a louvred shaft | — | "Every home, and every building, needs two things, all day. Cool air. And hot water." | deck s.1 |
| 2 | 0:08–0:24 | 18 mm in the shaft → 20 mm up into the opened ceiling | **VRF version.** A plain VRF unit in the same shaft; copper gas lines rise and run into the ceiling, branch joints to each cassette | "Gas in every ceiling." | "Many premium homes use two systems. A VRF cools your rooms, and heats the air outside as it does. Its gas runs through copper, into every ceiling." | F13, F17; Daikin VRV Home |
| 3 | 0:24–0:36 | 24 mm, slow push into the master bathroom | **VRF version.** Marble bathroom, a geyser on the wall, its lamp on | "It only cools." | "But it only cools. So every bathroom still needs a geezer, burning power to make heat again. You pay for heat twice." | F15, deck s.3 |
| 4 | 0:36–0:48 | 18 mm, slow drift in the shaft (v9 shot, longer) | **AVITOR version.** The same shaft: AVITOR and its tank, louvres on two sides, city through them | "One machine. Both at once." | "AVITOR does both. In one machine. At the same time. It cools your rooms, keeps that heat, and puts it into your hot water." | deck s.4; TASTE wording |
| 5 | 0:48–1:02 | 20 mm, rising into the ceiling (v9) | The four water pipes, blue and orange pulses; the chilled pair turns to the cassette | "Water, not gas." | "Only water goes into your home. Chilled water for the rooms. Hot water for the bathrooms. The gas stays sealed inside the machine." | DECISIONS 5 Nov (1–3) |
| 6 | 1:02–1:08 | Same frame as shot 3 | **The big moment:** the geyser fades off the wall; the shower runs, steam | **"No geysers."** (large, held 3 s) | "So the geezers go." | Dev: headline claim |
| 7 | 1:08–1:24 | Four 4 s shots, **one clock "8:40 PM" held across all four** (so they read as the same moment) | Bedroom cassette (cool, still curtains) → shower steam → kitchen tap steam → warm-floor loop | "570 liters an hour" (on the last shot) | "Cool bedrooms. Hot showers. A hot kitchen tap. Warm floors. All at once. Up to five hundred and seventy liters of hot water an hour, from a five-ton AVITOR." | F3; Dev (floor heating); TASTE "both at the same time" |
| 8 | 1:24–1:38 | Living room (v9 room shot), soft | Two meters drawn in the frame's sky through the glass: "AC + geysers" and "AVITOR"; AVITOR's turns visibly slower | **"Up to 40% less power.\*"** · footnote all beat: "\*vs separate AC and geysers. Savings depend on how much cooling and hot water you use together." | "And with one machine doing both jobs, it uses up to forty percent less power than a separate AC and geezers." | F2 (baseline as Dev's own wording) |
| 9 | 1:38–1:54 | 35 mm crane over a hotel's plant deck → 24 mm along the row | Four AVITORs + tanks side by side on a hotel roof at blue hour, pipe headers, the hotel's lit windows below | "Hotels. Hospitals. Offices." | "Bigger buildings run bigger models, several side by side. Hotels, hospitals and offices get their cooling and their hot water from the same machines." | F8; DECISIONS (higher TR first) |
| 10 | 1:54–2:08 | 50 mm macro along the pipes → 35 mm on the floor | Insulated pipes on hangers, a gauge holding "10 bar"; then one water drop on the marble | "Tested for 24 hours." | "Every pipe is insulated, hung, and tested with water for a full day before the ceiling closes. If water ever leaks, it's a wet patch you can see. Not gas you can't." | install pack (24 h, 7–10 bar); F19 |
| 11 | 2:08–2:16 | Shaft at night, 35 mm on the unit's controller | The controller's status light pulses once | "Our team is alerted." | "If anything needs attention, AVITOR tells our team, automatically." | F20 (Dev), patent IoT alarms |
| 12 | 2:16–2:30 | Back out of the shaft to the tower at night → end card | Every flat lit; end card: AVITOR wordmark · "Seven models · 3 to 20 TR" · "3-year comprehensive warranty" · Patent applied · jivoscs.com · numbers | "Weather changes. AVITOR doesn't." | "Seven models, from three to twenty tons. A three-year comprehensive warranty on the outdoor unit. Weather changes. AVITOR doesn't." | F4, F5 |

Sound: no music. Room tone; a soft unit hum in both shafts (equal: both are outdoor units); the geyser element's tick
in shot 3; water in shots 6–7; a warm low chord under 12. Voice -16 LUFS, delivered at 48 kHz.

## Ruthless inspection (pass 1)
| # | Finding | Type | Fix |
|---|---|---|---|
| 1 | v8.1's "One leak usually shuts the whole system down" is an attack and not always true (newer VRFs isolate) | fair | Dropped; the VRF gets three true, calm facts |
| 2 | "Most are VRFs": an outsider doubts it (Indian homes mostly use splits) | fact | "Many premium homes use…" |
| 3 | "Water in your ceiling? Every AC already drains water there" raises a fear nobody had | taste | Dropped; the leak line stays, as a contrast |
| 4 | "Throws the heat from your rooms outside" was rejected | words | "Heats the air outside as it does" / "keeps that heat" (TASTE) |
| 5 | Meters in shot 8 must not say VRF: the 40% is against separate AC + geysers (B1 still open) | fair | Labels "AC + geysers"; footnote held the whole beat |
| 6 | Shot 7's four rooms one after another could read as "one at a time" | implied | Same clock in all four, VO "All at once" |
| 7 | Seven differently sized units would invent proportions we don't have | fact | One hero unit; the model range as type only |
| 8 | VRF unit must not copy a brand | fair | Plain, unbadged, top-discharge |
| 9 | Plant deck count | fact | "Several" (four shown); sizing via Jivo's calculator |
| 10 | "Tested for 24 hours" with "10 bar" must match the pack (24 h at 7–10 bar) | fact | Gauge at 10, no other numbers |
| 11 | Shots 2–3 and 4–6 share the same cameras, so the VRF → AVITOR change is the only thing that moves | read | Same camera paths, two states of one set |
| 12 | Installation and servicing kept to one line each (the v8 review: 13 % of the film was install steps) | taste | Shot 10 and 11 only |

## Make and cost
- New builds: tower exterior with stacked louvred shafts; VRF state of the shaft and ceiling (copper lines, branch
  joints); master bathroom with geyser and shower; bedroom with a cassette; kitchen tap corner; hotel plant deck with four
  AVITORs; meters and end card in the cut tool.
- Frames: ~4,300 at 1080p30. Cycles on L40S, ~4–5 s a frame, 8 GPUs per shot, about 16 at once.
- **Estimate: US$9–13 of Modal credit, ~25–35 min of render time.** Voice ~1,700 characters of the 30,091 left this month.

## As built (5 Nov)
- **Voice as recorded:** `film/tools/film01_v10_vo.py`, 12 lines, 1:47.
  - Changes from the table above: line 4 adds "When the tank is full, it switches by itself." (deck s.6; honest about
    spare heat).
  - Line 5 says "The gas stays inside the machine." (MACHINE §7: never "sealed").
  - Line 7 is reordered so the brand isn't heard as "Avatar": "A five-ton Avitor makes up to 570 liters…".
- **Scenes:**
  - `film/scenes/film01_v9_flat.py` covers the flat, in two states (`STATE=avitor|vrf`): room, shaft, shaft2, ceiling,
    pipes (10 bar gauge), drop (wet patch), alert (controller light), vrf_shaft, vrf_ceiling.
  - The other sets: `film01_v10_rooms.py` (bathroom with geyser / rain shower, bedroom, kitchen tap),
    `film01_v10_tower.py` (tower at dusk, louvred shaft on every floor), `film01_v10_deck.py` (hotel plant deck, four
    AVITORs on shared headers).
  - New libraries: `film/lib/city.py`, `film/lib/vrf.py` (plain, unbadged top-discharge VRF unit).
- **Render:** `film/tools/modal_batch.py`, with one batch for all 18 shots, chunks interleaved and the OptiX cache on
  the volume. 64 spp looked the same as 160 spp in a side-by-side, at about 2.4 s a frame instead of 4.7 s.
- **Cut:** `film/tools/film01_v10_cut.py`.
  - Picture: the VRF shots get a slightly cooler, flatter grade. "No geysers." is a dissolve on the same bathroom frame.
    One clock, 8:40 PM, is held across the four "all at once" shots. The meters are labelled "AC + geysers" vs AVITOR,
    with the footnote "*Illustration…".
  - End card: wordmark, seven models, warranty, patent applied, web, phones, address.
  - Sound: generated (city, equal unit hum on both sides, the geyser ticking, water, a low chord). −16 LUFS, 48 kHz.
- **The VRF jab, as built:** "it only cools", "gas in every ceiling" (bare brazed copper joints, no glow: gas is
  invisible), "not gas you can't" see. No shutdown claim.
- **Delivered:** `film/out/drafts/film01_v10_1080p30.mp4` (2:03). Modal: $5.48 batch + $0.14 tests. One frame lost to a full disk (deck_crane f14) was blended from its neighbours.
- **Open:** the brand line in v07 transcribes as "Avatar" with a small model (fine with the brand prompt), so check it by ear. The VRF and AVITOR ceilings share one camera on purpose. Steam in the shower and at the tap is faint.
