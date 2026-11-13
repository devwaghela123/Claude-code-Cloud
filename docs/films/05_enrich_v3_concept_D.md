# Enrich v3, concept D: "Front of house, back of house" (script proof, 13 Nov; not rendered)

**Idea.** Every great salon has two sides: the calm the client sees, and the machinery that makes the calm possible.
The film is a quiet, cinematic walk from front of house to back of house. AVITOR is the reveal behind the door. No
gimmicks, no split screens, no heat FX as the subject: comfort in front, one machine behind.

**Look.** 2.39:1 letterbox, golden hour into early evening, motivated light only (low sun through the shopfront,
2,700 K downlights, mirror halos). Exposure believable: warm pools, dark corners, nothing lifted. Long lenses (50–85 mm),
shallow depth of field, rack focus, foreground parallax, slow dolly moves. One match cut. Grade: warm mids, deep
shadows, cool blue only where cooling is shown.

**Sound.** Room tone, distant traffic, a door latch, water, a soft compressor hum behind the door, a sparse piano and
pulse bed. Lily, new takes ("Ah-vee-tor"), warm and unhurried; she speaks on 5 of the 7 shots.

| # | Time | Shot (lens · height · move) | Picture: what the viewer must understand | Voice | Sound |
|---|---|---|---|---|---|
| 1 | 0–4 s | EXT, across the street · 50 mm · 1.6 m · slow push | The Enrich shopfront at golden hour: the fascia glowing, a warm interior through the glass, a street lamp coming on (`street_kit`, `dress_signage` brand slot, Enrich logo plate) | "Front of house." | Traffic, a scooter passes |
| 2 | 4–9 s | INT, retail shelf → styling floor · 85 mm · 1.4 m · lateral dolly + rack focus | Foreground products sharp, then focus pulls to the styling floor: chairs facing lit mirrors. A cassette in the ceiling, its **cool-air curtain** soft and blue over the chairs (`fx_airflow`) | "Cool, quiet, unhurried." | Room tone, soft music enters |
| 3 | 9–13 s | INT, wash zone · 50 mm · 1.1 m · slow push | Water running into a basin (`fx_waterflow` hot pulse at the tap), a towel stack, warm downlight on the green wall | "Hot water at every basin. All day." | Water |
| 4 | 13–17 s | INT, the staff door · 35 mm · 1.5 m · dolly to the door, the door swings open | A plain service door at the back. Match cut on the door opening | "And back of house…" | Latch, the hum gets louder |
| 5 | 17–20 s | EXT, back alley of a regular building · 35 mm · 1.6 m · static | What usually sits there: a row of AC outdoor units on brackets, copper lines on the wall, water heaters' cables (`asm_regular_vrf`, split units). Real, dressed, not empty | "…usually a wall of machines." | Fans droning |
| 6 | 20–26 s | EXT, Enrich's yard · 85 mm long lens · 1.3 m · slow push, rim light | Two AVITORs side by side with the tank, pipes connected, the units at about half the frame height. Type: "Cools the salon. Heats its water. At the same time." | "Here, one machine. It cools the salon and heats its water, at the same time." | A low, clean hum |
| 7 | 26–30 s | Back inside, wide · 35 mm · 1.6 m · slow pull back to the door | The whole salon in evening light. Type: "Up to 40% less power.*" Then the end card: AVITOR × Enrich, seven models 3–20 TR, 3-year warranty on the outdoor unit | "Weather changes. AVITOR doesn't." | Music resolves |

Footnote on screen (≥ 16 px): *Compared with a separate AC and water heaters. Savings depend on use.

**Render plan when approved:** 30 s at 30 fps = 900 frames, one 30 s block, Modal projetx (estimate ~$0.40 from A's
measured $0.00042 a frame). New VO via the `XI_KEY` GitHub secret.
**Weakness:** the regular-way alley (shot 5) is a new small set; it must be as dressed as the salon or it repeats A's problem.

## Review of the v1 proof (13 Nov) and what v2 changes (built and preflighted, not rendered)
| # | v1 fault | Cause | v2 |
|---|---|---|---|
| 1 | Neon blue air arcs everywhere | unvetted `fx_airflow` asset | banned; no air FX (two volume attempts failed) |
| 2 | Tombstone slabs mid-salon, chairs looking wrong | wall-only stations used as an island | double-sided industrial island, chairs both sides (9 stations); semantic check |
| 3 | AC units "on a table" in the alley | split origin is the bracket; placed at z 0 | wall-mounted under windows on 3 floors; floor check |
| 4 | Alley read as a room | one wall, interior light | two walls, windows, copper + drains, VRF at ground, daylight |
| 5 | Wash: one basin, bare wall, no water | not dressed; claim not shown | backbar + towels; real tap stream (from the spout's world position) + faint steam |
| 6 | Door shot blocked, blank walls | no subject check | centred door + STAFF ONLY plaque; dryers moved; shot check |
| 7 | 2 s of blur; card-like leaves | focus timing; low-poly plant | shallow-focus dolly held on the island; Poly Haven plant at the edge |
| 8 | No open piping | dropped from the script | close: ceiling cut away, pipes lit (as in style test A) |
| 9 | Red pipe "goalpost" | tank out of frame; high routing | tank in frame; low wall entry; clamp-ring supports |
| 10 | Runner build failed | hand-kept sparse list | builder `REQUIRES` read by the workflow |
Preflight (local): layout 0 · semantic 0 · shot 0 issues; previs sheet checked shot by shot.
