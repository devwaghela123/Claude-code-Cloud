# Film 01 v9 proof clip (5 Nov 2026, take 2): one 4BHK flat, four shots, 16 s, 1080p30

Take 1 (re-used Video 1 interior + the old terrace/tank) was rejected by Dev: old clips, cheap terrace, no flat, no floor heating.
Take 2 is a fresh set: `film/scenes/film01_v9_flat.py` (bpy 5.2), new Poly Haven furniture and textures, nothing from earlier renders.

**Set:** a high-rise Mumbai 4BHK living room at dusk: polished large-format marble, glass wall onto a private service deck,
city below (procedural towers and lit windows, haze). AVITOR + satin stainless tank stand on the deck; the four-pipe bundle
climbs the wall and enters the false ceiling through UPVC sleeves.

| # | Frames | Camera | Picture | On screen | Facts |
|---|---|---|---|---|---|
| 0 room | 120 (4 s) | 26 mm, slow push across the living room towards the glass | Sofa, chair, ottoman, marble; through the glass the deck with AVITOR and the city at dusk; pipes entering the opened ceiling | (picture only) | — |
| 1 deck | 120 (last 4 s of 5) | 28 mm, slow push along the glass onto the machine | AVITOR + tank on the flat's deck, pipe bundle up the wall, city lights below | "One machine. Both at once." | deck s.4 |
| 2 ceiling | 120 (4 s) | 20 mm, rising tilt into the opened false ceiling | Four insulated pipes on strut hangers; chilled pair turns to a 1-way linear cassette, hot pair runs on to the bathrooms; condensate drain; soft pulses show water moving | "Water, not gas." · pinned "chilled water", "hot water" | drawings, install pack, Dev (copper + UPVC) |
| 3 floor | 120 (4 s) | 26 mm, low push down to the cut-open floor | Marble cut away: insulation board and a serpentine warm-floor loop fed by the hot water | "Warm floors, from the same hot water." | Dev 5 Nov (floor heating from the hot water) |

## Inspection (one line each)
- Facts: no numbers, no temperatures on the floor loop, no "instant hot water", no VRF-route claim.
- Picture implies: only water inside the flat; the gas stays in the machine on the deck. OK.
- Readability: one headline per shot, two labels with leader lines, every headline out before the cut (no ghost text).
- Taste: real furniture and materials, no cards, no void, no delta, AgX + light grade, one dusk palette for all four shots.
- Make-ability: Modal L40S, 8 GPUs per shot in parallel, 160 spp; cut with `film/tools/film01_v9_proof_cut.py`.
- Fixed on first frames: the deck/sky fill lights showed through the glass as a white sheet → made invisible to camera, glass and reflections.
- Open: floor loop pipe is dark grey (real PEX is often white/orange); bundle insulation is plain black.
