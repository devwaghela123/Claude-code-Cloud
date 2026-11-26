# split_outdoor: split AC outdoor unit, 1.5 TR inverter, side discharge (regular way, unbranded) · v1 (draft, awaiting Dev)

Root `STD_split_outdoor__1p5tr`, origin bottom centre of the feet (z = 0), front (fan grille) −Y. TRIS_SPLIT triangles.

## Size
Body **800 W × 300 D × 555 H mm** (feet 30 mm included; feet extend 15 mm front and back of the body).
Measured bounds (unit + bracket): BOUNDS_SPLIT. Valves + flare nuts stand 78 mm proud of the right side.

## Sources (1.5 TR inverter split outdoor units sold in India, W × H × D mm)
- LG TSNQ19YNZE1, 1.5 TR 5-star: 770 × 545 × 288. https://www.myg.in/air-conditioners-en/lg/1-5-ton/lg-inverter-split-ac-1-5-ton-5-star-white-tsnq19ynze1/
- Carrier 1.5 TR 3-star inverter: 790 × 540 × 270. https://suprememobiles.in/products/carrier-1-5-ton-3-star-inverter-split-ac
- Godrej SIC-18 ITC, 1.5 TR 5-star: 780 × 555 × 290. https://giriasindia.com/product/godrej/inverter-ac/sic-18-itc-5-wwd-1-5-ton-5-star-40101701-sd-01298-air-condition-inverter-godrej/67f640ce2506dfdf5c63e3b3
- Haier Kinouchi 1.5 TR (HSU18K-PYFR3BN): 860 × 550 × 350. https://jamesandco.in/products/haier-1-5-ton-3-star-kinouchi-triple-inverter-intelli-smart-split-air-conditioner-hsu18k-pyfr3bn-inv
- Haier 1.5 TR 4-star EHD: 780 × 545 × 295. https://www.haier.com/in/air-conditioners/haier-15-ton-4-star-ehd-hexa-inverter-split-air-conditioner-good.shtml
Typical 1.5 TR envelope: 770–860 W × 540–555 H × 270–350 D. Chosen: 800 × 555 × 300 (middle of the class).
Larger 5-star units with bigger coils (e.g. 845–930 W × 595–695 H) exist; scale W/H in `build()` if a film needs one.
Bracket clearance: 100 mm behind the unit for the coil intake (common installation-manual minimum).

## What is modelled
- Off-white cabinet (`reg_cabinet_split` #E4E6E6, cool, whiter than the VRF), bevelled; top cover with a 4 mm
  overhang and screws; front panel with a deep-drawn bellmouth (rolled lip) for the fan.
- Round grille: concentric rings (16.5 mm pitch) + 8 spokes + centre disc + rim, clipped on with 4 tabs and screws.
- 3-blade swept axial fan (Ø396 mm) with hub nut, motor and motor bracket; dark interior so nothing is see-through.
- Front compressor-side pressed recess + small generic rating plate (no brand, unreadable fine print).
- L-shaped coil on the back (570 mm of it) and left side: plate fins (2.6 mm geometric pitch), copper tube rows, end
  plates, behind a wire guard (24 mm horizontal, 90 mm vertical, wire frame). Solid back panel behind the compressor.
- Right side: solid panel with carry recess, terminal cover plate (wraps the front corner) with screws and a label,
  cable clamp, galvanized valve plate; liquid 2-way and gas 3-way brass service valves (stem caps, Schrader port on
  the gas valve) with factory flare nuts, flare ends pointing +X.
- Base pan with drain boss and barbed drain nipple; two pressed-steel channel feet with bolt slots.
- `wall_bracket` (child empty): two 40 × 40 × 3 mm L-brackets (arm 470 mm, leg 420 mm, diagonal brace), 2 wall anchor
  bolts each, rubber pads under the feet, unit bolts, nuts and washers. Hide it for a ground/terrace install.
  `WALL_anchor` empty marks the wall plane (y = +0.25 m).

## Ports (local −Z = the way the pipe/cable leaves)
| empty | position | direction |
|---|---|---|
| `PORT_gas_1` | flare-nut face, x = +0.468, y = −0.065, z = 0.105 | +X |
| `PORT_liquid_1` | flare-nut face, x = +0.468, y = −0.065, z = 0.175 | +X |
| `PORT_drain_1` | drain nipple end, x = −0.20, y = +0.03, z = 0.008 | −Z |
| `PORT_power_1` | cable clamp under the cover, x = +0.406, z = 0.201 | −Z |
Line sizes for 1.5 TR: gas 1/2" (12.7 mm), liquid 1/4" (6.35 mm), matching `copper_lineset`.

## Materials
Local: reg_cabinet_split, reg_grille_plastic, reg_bracket_paint, reg_fin_alu (+ corrugation), reg_coil_tube,
reg_coil_back, reg_coil_core, reg_wire_dark, reg_base_grey, reg_label_silver, reg_label_ink.
Kit: rubber, white_abs, galvanized, stainless, brass, black_plastic, fan_blade, powder_coat_dark.

## Known gaps
- Fin pitch 2.6 mm (real ~1.3–1.6 mm); fine at film distance, coarse in a macro.
- No refrigerant pipes inside the valve area (the line set connects at the flare nuts), no wiring loom.
- No dirt or rain streaks yet (add per film: outdoor units in India get dust on top and on the coil guard).
