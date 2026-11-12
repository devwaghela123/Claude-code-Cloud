# vrf_outdoor: VRF outdoor unit, top discharge (regular way, unbranded) · v1 (draft, awaiting Dev)

## Variants (roots, both at the origin, bottom centre, front −Y)
| root | W × D × H (mm) | fans | tris |
|---|---|---|---|
| `STD_vrf_outdoor__single` | 930 × 765 × 1,690 | 1 × Ø630 mm, 4 blades | TRIS_SINGLE |
| `STD_vrf_outdoor__twin` | 1,240 × 765 × 1,690 | 2 × Ø524 mm, 4 blades | TRIS_TWIN |

Measured bounds: cabinet 930 / 1,240 wide (screw heads add ≤ 2.5 mm a side); depth 765 + 88 mm of copper stubs and
the cable gland ahead of the front; height 1,689 mm to the top of the fan-guard dome.

## Real dimensions (sources)
Single-module VRF heat pumps of the four main makers converge on 930 W × 765 D × ~1,690 H (single fan) and
1,240 W × 765 D × 1,690 H (twin fan):
- Daikin VRV IV (RXYQ-T8 / RXYQ-U): 930 × 765 × 1,685 mm (W × D × H); wider modules 1,240.
  https://www.daikin.eu/en_us/products/product.table.html/RXYQ-T8.html · https://www.daikin.eu/en_us/products/product.table.html/RXYQ-U.html
- LG Multi V 5: 930 × 1,690 × 760 and 1,240 × 1,690 × 760 mm (W × H × D), e.g. 16 HP ARUN160LLS5 = 1,240 × 1,690 × 760.
  https://www.lg.com/ph/business/hvac/commercial-solutions/vrf-system/outdoor-unit/multi-v-5-pro/arun160lls5 ·
  https://cdn.shopify.com/s/files/1/0614/8161/5614/files/Unitherm_LG_Spec_Multi_V_5.pdf
- Samsung DVM S2 (R32): 930 × 1,695 × 765 mm net (W × H × D).
  https://samsung-climatesolutions.com/gb/b2c/products/dvm/dvm-s2-r32-outdoor.html
- Mitsubishi Electric City Multi PUHY: 920 W × 740 D × 1,858 H (1,798 without legs).
  https://library.mitsubishielectric.co.uk/pdf/download_full/3686
Chosen: 930 / 1,240 × 765 × 1,690 (the common envelope; Mitsubishi is the outlier).

## What is modelled
- Cool light-grey powder-coat cabinet (`reg_cabinet_cool` #DCDFE1, distinct from the AVITOR's warm #D6D3CB).
- U-shaped finned coil on left, back and right (z 122–1,400 mm): real plate fins (3 mm geometric pitch, real is
  ~1.6–2 mm; doubled for budget and moiré), copper tube rows through the fins (2 staggered rows, 21 mm pitch), fin
  end plates, mid-grey back row; fin material has a fine corrugation bump so it reads as coil at an angle.
- Welded wire guard over each coil face (42 mm horizontal × ~110 mm vertical wires, wire frame, screwed tabs).
- Solid fan-chamber band (1,400 mm to top) with a pressed groove; corner posts; top plate with the fan opening(s).
- Top: black bellmouth with rolled lip, 4-blade swept axial fan + hub, motor and bracket bars, domed guard of
  concentric rings (24 mm pitch) on 12 radial spokes, flange ring and 4 clamps.
- Front: service panel (lower) + upper panel (twin: two doors), lap seam, finger pulls, stainless screws, rating
  plate (unreadable fine print, no brand), electrical hazard sticker, display window.
- Pipe outlet (bottom right): recessed galvanized box, brass gas + liquid service valves (stem caps, Schrader ports,
  red/blue tags), copper stubs 88 mm proud with brazing sockets. Cable gland in a knock-out to the left.
- Base frame (dark grey) with forklift slots, four feet with anchor bolts.

## Ports (local −Z = the way the pipe/cable leaves)
| empty | position (single) | direction |
|---|---|---|
| `PORT_gas_1` | stub end, x = +0.30, z = 0.215, 88 mm ahead of the front | −Y |
| `PORT_liquid_1` | stub end, x = +0.20, z = 0.215 | −Y |
| `PORT_power_1` | cable gland, x = +0.065, z = 0.18 | −Y |
(Twin: same offsets from the right edge.) Stub sizes: gas Ø22.2 mm, liquid Ø9.5 mm (10–12 HP class).

## Materials
Local (`std._principled`): reg_cabinet_cool, reg_base_grey, reg_wire_dark, reg_coil_core, reg_fin_alu (+ corrugation),
reg_coil_back, reg_coil_tube, reg_label_silver, reg_label_ink, reg_warn_yellow, reg_window_dark.
Kit (`std.M`): galvanized, stainless, brass, copper, black_plastic, grey_plastic, fan_blade, powder_coat_dark,
label_red, label_blue.

## Known gaps
- Fin pitch is 3 mm (real ~1.6–2 mm): reads as coil from 0.5 m out; in an extreme macro the pitch looks coarse.
- No condensate/drain details on the base, no anti-vibration pads, no lifting holes in the base frame.
- Fan is static geometry (spin it about local Z at the fan centre for motion: object `fan`, `fan.001`).
- Rating plate is geometry bars, not readable text (on purpose: no brand, no fake data).
- Glb exports both variants at the origin; pick the node by root name.
