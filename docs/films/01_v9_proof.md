# Film 01 v9 proof clip (5 Nov 2026, take 2): one 4BHK flat, four shots, 16 s, 1080p30

Take 1 (re-used Video 1 interior + the old terrace/tank) was rejected by Dev: old clips, cheap terrace, no flat, no floor heating.
Take 2a put AVITOR on the balcony; Dev: premium high-rises give it a dedicated HVAC shaft, never the balcony. Fixed: corner shaft
(`docs/research/2026-11-05_hvac_service_shafts.md`).
Take 2 is a fresh set: `film/scenes/film01_v9_flat.py` (bpy 5.2), new Poly Haven furniture and textures, nothing from earlier renders.

**Set:** a high-rise Mumbai 4BHK living room at dusk: polished large-format marble, glass wall onto the balcony, city below
(procedural towers and lit windows, haze). AVITOR + satin stainless tank live in the flat's corner HVAC shaft beside the
balcony: full-height louvres on both outside faces, fan to the louvres, service door from the balcony. The four pipes rise in
the shaft and enter the false ceiling through UPVC sleeves.

| # | Frames | Camera | Picture | On screen | Facts |
|---|---|---|---|---|---|
| 0 room | 120 (4 s) | 26 mm, slow push across the living room towards the glass | Sofa, chair, ottoman, marble; balcony and the city at dusk through the glass; no machine in sight; pipes in the opened ceiling | (picture only) | — |
| 1 shaft | 120 (4 s) | 18 mm, slow drift in the shaft's corner | AVITOR from behind its working space, louvres on two sides with the city through them, chilled and hot pipes rising | "One machine. Both at once." | deck s.4; HK BD AC-platform guideline |
| 2 ceiling | 120 (4 s) | 20 mm, rising tilt into the opened false ceiling | Four insulated pipes on strut hangers; chilled pair turns to a 1-way linear cassette, hot pair runs on to the bathrooms; condensate drain; soft pulses show water moving | "Water, not gas." · pinned "chilled water", "hot water" | drawings, install pack, Dev (copper + UPVC) |
| 3 floor | 120 (4 s) | 26 mm, low push down to the cut-open floor | Marble cut away: insulation board and a serpentine warm-floor loop fed by the hot water | "Warm floors, from the same hot water." | Dev 5 Nov (floor heating from the hot water) |

## Inspection (one line each)
- Facts: no numbers, no temperatures on the floor loop, no "instant hot water", no VRF-route claim.
- Picture implies: only water inside the flat; the gas stays in the machine in its shaft; the balcony stays a balcony. OK.
- Readability: one headline per shot, two labels with leader lines, every headline out before the cut (no ghost text).
- Taste: real furniture and materials, no cards, no void, no delta, AgX + light grade, one dusk palette for all four shots.
- Make-ability: Modal L40S, 8 GPUs per shot in parallel, 160 spp; cut with `film/tools/film01_v9_proof_cut.py`.
- Fixed on first frames: machine moved off the balcony into a louvred HVAC shaft (fan to the louvres, so its air leaves the building).
- Fixed on first frames: the deck/sky fill lights showed through the glass as a white sheet → made invisible to camera, glass and reflections.
- Open: the logo faces the louvres, so the shaft shot shows the unit's back; the brand isn't in frame in this proof.
- Open: floor loop pipe is dark grey (real PEX is often white/orange); bundle insulation is plain black.
