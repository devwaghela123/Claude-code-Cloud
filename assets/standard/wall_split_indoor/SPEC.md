# wall_split_indoor · v1 (12 Nov 2026, awaiting Dev approval)

Wall-mounted split AC indoor unit, 1.5 TR class: "the regular way". Unbranded white, generic premium design.
Build: `cd /tmp && /home/user/bpyenv/bin/python /home/user/Claude-code-Cloud/assets/standard/wall_split_indoor/build.py`

## Dimensions
| part | size | source |
|---|---|---|
| body | 998 W x 345 H x 210 D mm | LG India 1.5 TR (US-Q19ANZE, US-Q19ZWZE1, 5.0 kW): indoor 998 x 345 x 210, 11 kg. Range check: Daikin FTKM50U 885 x 298 x 229; FTKM50XV16 1065 x 325 x 280 |
| front panel | gloss, wraps over the top-front radius, 972 mm wide | |
| top intake | 54 slots 7 x 85 mm, dark plenum below | |
| outlet | 800 mm wide scroll duct, 19 vertical vanes, horizontal flap open 35° (front edge 70 mm below the casing) | |
| display | smoked window, "24" set temperature (lit), blue run lamp, front right | |
| refrigerant tails | gas 1/2" (12.7 mm) + liquid 1/4" (6.35 mm) copper, black insulation Ø32 / Ø22, flare nuts; grey drain hose Ø17 | typical 1.5 TR pipe sizes (not verified against one datasheet in this pass) |

Tails leave the back and run out of the right-hand side along the wall, ending 150 mm past the unit (where an
installer would tape and continue them). Bounds: 1.148 x 0.217 x 0.415 m (tails and open flap included).

## Origin, orientation, ports
- Origin: wall plane (y = 0), centred in X, z = 0 at the underside of the casing (flap closed). Body towards −Y.
  Mount it so z = 0 sits at the install height (typically 2.1-2.3 m, 150+ mm below the ceiling).
- Ports (local −Z along the pipe, all pointing +X along the wall): `PORT_gas_1` (0.649, −0.020, 0.055) ·
  `PORT_liquid_1` (0.649, −0.020, 0.024) · `PORT_drain_1` (0.649, −0.048, 0.016).

## Materials
Casing `white_abs`; front panel `white_gloss`; duct and intake `black_plastic`; vanes and flap `white_abs`;
insulation `insulation_black`; copper `copper`; flare nuts `brass`; drain hose `grey_plastic`; display local
`ind_smoked_window` + `ind_led_digits`, run lamp `led_blue`.

## Stats
Triangles ≈ 21k (budget 60k); exact figure in the build log line `STD wall_split_indoor`.

## Sources
- LG India US-Q19ANZE — https://www.lg.com/in/air-conditioners/split-air-conditioners/us-q19anze/ ; US-Q19ZWZE1 — https://www.lg.com/in/air-conditioners/split-air-conditioners/us-q19zwze1/
- Daikin FTKM50U 298 x 885 x 229 (Croma listing) — https://www.croma.com/daikin-1-5-ton-5-star-inverter-split-ac-copper-condenser-anti-microbial-filter-ftkm50tv-/p/225038

## Known gaps
- No mounting plate or wall-hole sleeve modelled (both hidden behind the unit).
- Drain hose ribs are rings, not a true corrugation.
- Pipe sizes are the common 1.5 TR values, not checked against a specific maker's sheet.
