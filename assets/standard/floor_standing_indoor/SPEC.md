# floor_standing_indoor · v1 (28 Nov 2026, awaiting Dev approval)

Floor-standing ("pillar" / tower) indoor unit, AVITOR side: a hydronic fan-coil (chilled / hot water in, no refrigerant
indoors). Unbranded white, generic premium design.
Build: `cd /tmp && /home/user/bpyenv/bin/python <repo>/assets/standard/floor_standing_indoor/build.py` (PROOF_RES=360 quick)

## Dimensions
| part | size | source |
|---|---|---|
| body | 520 W x 1800 H x 330 D mm, 40 mm off the wall | real tower units: Panasonic CS-J28FFP8 500 x 1680 x 298 and CS-J45FFP8 600 x 1880 x 350 ([dimension sheet](https://www.panasonic.com/content/dam/pim/id/id/PA/PAC-CS/PAC-CS-NINV-FS-2-SPP/Non-Inverter_Floor_Standing_Dimension_ID_EN.pdf)); Hisense 580 x 1870 x 380 ([leaflet](https://hisense.co.za/wp-content/uploads/2024/08/Hisense-HVAC-Floor-Standing-Air-Conditioner.pdf)); Samsung AC048BNPDKC 610 x 1850 x 400 ([product page](https://samsung.com/ph/c/p/AC048BNPDKC/TC)) |
| outlet column | 150 x 690 mm, 16 louvres tilted 18° down, 4 vertical swing vanes, thin grey frame | |
| display | smoked window, "24" set temperature, blue run lamp, 800 mm up | |
| intake | front grille 22 slots (lower front), side grilles 26 slots each side | |
| water | CHW supply / return Ø15 copper, Ø34 black insulation, brass unions; grey drain hose Ø17 | AVITOR: only water inside the home |

## Origin, orientation, ports
- Origin: wall plane (y = 0), centred in X, z = 0 on the floor. Body towards -Y (front faces -Y).
- Ports (all pointing +X along the wall, 150 mm right of the unit): `PORT_chw_supply_1` (z 0.24) · `PORT_chw_return_1` (z 0.18) · `PORT_drain_1` (z 0.10).

## Stats
Bounds 0.674 x 0.394 x 1.800 m (tails included), 20,480 tris. Files: `floor_standing_indoor.glb`, `.blend`, `proof.jpg`.
