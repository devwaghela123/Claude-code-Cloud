# cassette_1way · v1 (12 Nov 2026, awaiting Dev approval)

1-way slim ceiling cassette for narrow rooms and corridors, chilled-water connections (AVITOR side). One long outlet
along the front (−Y) throwing air forward along the ceiling; return grille behind it. Generic, no brand marks.
Build: `cd /tmp && /home/user/bpyenv/bin/python /home/user/Claude-code-Cloud/assets/standard/cassette_1way/build.py`

## Dimensions
| part | size | source |
|---|---|---|
| body | 1102 x 360 x 185 mm | Mitsubishi MLZ-KP SlimFit 1-way cassette: unit 185 H x 1102 W x 360 D |
| decoration panel | 1200 x 424 x 24 mm | MLZ-KP panel 24 x 1200 x 424 |
| outlet | 940 x 68 mm slot, one long louvre open 30°, centre support + end pins | |
| return grille | 940 x 240 mm, bars along the length at 10.5 mm pitch, filter behind | |
| end caps | seams at x = ±490 mm | |
| display | right end cap, front side, reads from the room | |
| water / drain | 3/4" BSP brass CHW IN / CHW OUT, PVC drain Ø26 (pump-lifted), on the +X end | connection sizes as the 4-way (Daikin FWF-B) |
| hangers | 4 brackets on the long sides 60 mm from the ends, M10 rods to 200 mm above the body | |

Bounds: 1.204 x 0.478 x 0.415 m. The brief's "1,200-1,300 x 450-500" panel is the class; the slim class
(MLZ, 1200 x 424) is used. A deeper 1-way exists (Daikin FXEQ panel 1350 x 550 x 80; Toshiba / Panasonic 1-way
panel 1230 x 800) if a bigger unit is needed.

## Origin, orientation, ports
- Origin: ceiling plane centre; z = 0 = underside of the ceiling board, panel face at z = −0.024 facing down, body above.
- Front (outlet side, air throw) towards −Y. Long axis along X.
- Ports (local −Z along the pipe, all pointing +X): `PORT_chw_supply_1` (0.603, −0.075, 0.095) ·
  `PORT_chw_return_1` (0.603, 0.025, 0.095) · `PORT_drain_1` (0.601, 0.115, 0.125).
- `internals` empty: cross-flow fan + motor, inclined coil, copper links, drain pan, drain pump (x-ray only).

## Materials
As `cassette_4way` (glossier panel frame, `white_abs` grille and louvre, `black_plastic` outlet well).

## Stats
Triangles ≈ 15k (budget 80k); exact figure in the build log line `STD cassette_1way`.

## Sources
- Mitsubishi Electric NZ, MLZ SlimFit one-way cassette (185 mm high) — https://www.mitsubishi-electric.co.nz/publications/heat-pump/MLZ-SlimFit-One-Way-Cassette-Series ; retailer data unit 185 x 1102 x 360, panel 24 x 1200 x 424 — https://shop.kaeltefischer.ch/en/catalogue/mitsubishi-electric-m-series-1-way-ceiling-cassettes-mlz-kp-122527?va=121196
- Daikin Australia FXEQ single-flow cassette, BYEP panels 80 x 1350 x 550 / 80 x 950 x 550 — https://www.daikin.com.au/sites/default/files/PVVMT1707.pdf
- Panasonic D1 1-way cassette 1230 x 800 panel — https://www.panasonic.com/content/dam/pim/my/en/VR/VRF-S-/VRF-S-MD1-SPP/D1_Type_1-Way_Cassette_Dimension.pdf

## Known gaps
- MLZ is a refrigerant (DX) unit; its envelope is used for the chilled-water version. Hydronic 1-way cassettes exist
  but no datasheet was verified in this pass.
- Thin 24 mm panel gives a shallow (25 mm) outlet well; it reads dark but has less depth than the 4-way.
