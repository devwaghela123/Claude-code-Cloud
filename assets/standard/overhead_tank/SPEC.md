# overhead_tank · v1 (12 Nov 2026)

Rooftop roto-moulded plastic water storage tanks: 500 L UV black, 1000 L food-grade white with sight glass, and 2000 L commercial twin-outlet black. Asset #27 in the AVITOR Standard Kit (Tier 3: Installation & Building Fabric).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/overhead_tank/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| 500 L tank assembly | 500 L vertical cylindrical UV polyethylene tank | 940 x 1140 x 1266 mm (barrel Ø820 x 1050 mm) | IS 12701 Class A / ASTM D1998 Type I |
| 1000 L tank assembly | 1000 L food-grade white polyethylene tank | 1170 x 1370 x 1536 mm (barrel Ø1050 x 1320 mm) | IS 12701 Class A / FDA 21 CFR 177.1520 |
| 2000 L tank assembly | 2000 L commercial large capacity tank | 1470 x 1670 x 1896 mm (barrel Ø1350 x 1650 mm) | IS 12701 Heavy Commercial Tank Standards |
| concrete / brick plinth | Structural raised equipment plinth | Ø940-1470 mm x 120-150 mm height | CPWD Building Specifications Plinth Guidelines |
| brass float valve | Equilibrium ballcock float valve assembly | 3/4" to 1.25" BSP, Ø120 mm copper float sphere | BS 1212 Part 1 / IS 1703 Ballvalves for Water |
| brass gate valve | Heavy brass wedge gate valve with handwheel | 1" to 1.5" BSP, Ø90 mm red cast handwheel | BS 5154 / IS 778 Copper Alloy Gate Valves |
| overflow bellmouth | UPVC overflow pipe with insect screen | Ø32-50 mm pipe with downturn 90° elbow | Uniform Plumbing Code (UPC) Section 607 |
| inspection lids | Threaded screw-on lid with breather cowl | Ø380-500 mm threaded neck, radial grip ribs | Rotomoulded Tank Inspection Access Standards |
| sight glass gauge | Transparent tubular liquid level indicator | Ø20 mm tube with red indicator float ball | Commercial Water Tank Level Gauge Standards |

## Bounds & Stats
- `STD_overhead_tank__tank_500L_black`: 940.0 x 1140.0 x 1265.5 mm, **18,760 tris**
- `STD_overhead_tank__tank_1000L_white`: 1170.0 x 1370.0 x 1535.5 mm, **21,608 tris**
- `STD_overhead_tank__tank_2000L_black`: 1470.0 x 1670.0 x 1895.5 mm, **24,864 tris**
- Total combined triangles across all 3 variants: **65,232 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple CPU, 48 samples): **~13.8 s / frame** (Total 3-view contact sheet 41.65 s).

## Critical Engineering Constraints
- **Strictly UNBRANDED:** The asset contains absolutely NO manufacturer names, logos, or commercial branding marks (clean, generic engineering compliance).
- **Integral Engineering Details Included:**
  1. Brass float valve assembly (threaded bulkhead, brass lever arm, hollow float sphere).
  2. UPVC overflow pipe with 90° downturn elbow, vertical drop pipe, and fine wire insect screen.
  3. Heavy brass isolation gate valve with cast red handwheel on service outlet runs.
  4. Bottom sediment washout drain cock for periodic tank flushing.
  5. Threaded inspection access lid with radial finger grip ribs and central raised breather vent hood.
  6. Integral moulded hoisting / lifting lugs with through-holes for rooftop craning.
  7. Circumferential hoop reinforcement corrugation ribs along the barrel body.
- **MEP Port Compatibility:** All inlet and outlet connections define `PORT_<kind>_<n>` empties with local -Z oriented along the departing pipe axis.

## Variants
1. `tank_500L_black`:
   - 500 L vertical cylindrical UV-stabilized carbon-black multi-layer polyethylene tank (`tank_pe_black`, Ø820 x 1050 mm) on a 120 mm raised concrete plinth.
   - 4 circumferential hoop reinforcement corrugation ribs moulded into the barrel body.
   - Threaded inspection access neck with Ø380 mm ribbed screw lid and central breather cowl.
   - 2 integral top lifting lugs with through-holes.
   - 3/4" BSP brass float valve on upper sidewall (`PORT_water_cold_in_1`).
   - 1" BSP bottom service outlet with heavy brass gate valve and red cast handwheel (`PORT_water_cold_out_1`).
   - 1" UPVC overflow pipe with downturn elbow and insect screen (`PORT_overflow_1`).
   - 3/4" BSP bottom washout drain cock (`PORT_drain_1`).
2. `tank_1000L_white`:
   - 1000 L vertical cylindrical food-grade virgin white polyethylene tank (`tank_pe_white`, Ø1050 x 1320 mm) on a 120 mm raised concrete plinth.
   - 5 circumferential hoop reinforcement ribs and 2 integral top lifting lugs.
   - Ø450 mm threaded inspection screw lid with mushroom breather hood.
   - Transparent acrylic/glass sight tube level indicator mounted on the front-right quadrant between two brass isolation cocks, featuring an internal buoyant red float ball resting at 72% capacity.
   - 1" BSP brass float valve inlet on upper sidewall (`PORT_water_cold_in_1`).
   - 1.25" BSP bottom service outlet with brass gate valve and red handwheel (`PORT_water_cold_out_1`).
   - 1.25" UPVC overflow pipe with downturn elbow (`PORT_overflow_1`).
   - 1" BSP bottom washout drain connection (`PORT_drain_1`).
3. `tank_2000L_black`:
   - 2000 L large commercial/apartment storage tank (`tank_pe_black`, Ø1350 x 1650 mm) on a 150 mm heavy reinforced concrete plinth.
   - Stepped perimeter reinforcement base skirt ring and 6 deep circumferential hoop corrugation ribs.
   - 4 heavy integral top lifting lugs for crane rigging.
   - Ø500 mm heavy threaded screw lid with baffled air vent.
   - 1.25" BSP brass float valve inlet (`PORT_water_cold_in_1`).
   - Twin service outlets: dual 1.5" BSP outlet stubs fitted with heavy brass gate valves and red handwheels for feeding twin plumbing risers (`PORT_water_cold_out_1` and `PORT_water_cold_out_2`).
   - 1.5" large-bore UPVC overflow pipe with flared bellmouth and wire insect mesh (`PORT_overflow_1`).
   - 1" BSP bottom sediment washout drain connection (`PORT_drain_1`).

## Origin & Orientation
- **Origin:** (0, 0, 0) at ground/roof level beneath the plinth center.
- **Front:** Faces `-Y`, displaying the float valve, gate valves, level sight tube, and inspection lid.
- **Top:** Reaches `Z = +1.266 m` (500 L), `Z = +1.536 m` (1000 L), and `Z = +1.896 m` (2000 L).
- **MEP Ports:**
  - `PORT_water_cold_in_1`: Cold water replenishment supply from mains/pump, facing `-Y`.
  - `PORT_water_cold_out_1`: Gravity service supply to building/riser, facing `-Y`.
  - `PORT_water_cold_out_2`: Secondary riser supply on 2000 L tank, facing `-Y`.
  - `PORT_overflow_1`: Overflow discharge pointing downward `(0, 0, -1)`.
  - `PORT_drain_1`: Sediment washout drain pointing downward `(0, 0, -1)`.

## Materials
- Tank Bodies: `tank_pe_black` (#191A1C, rough 0.44, bump 0.04), `tank_pe_white` (#EBEBE5, rough 0.38, bump 0.03)
- Valves & Bulkheads: `std_brass` (#C9A55A, metal 1.0, rough 0.30), `std_steel_brushed` (#B8BBBE, metal 1.0), `std_copper` (#C77B4E, metal 1.0)
- Valve Handwheels & Indicator: `tank_handwheel_red` (#C02020, rough 0.35), `tank_float_red` (#E11D48, rough 0.25)
- Level Sight Tube: `tank_sight_glass` (trans 0.92, rough 0.04, ior 1.50)
- Structural Plinths: `tank_plinth_conc` (#85878A, rough 0.88, bump 0.08)
- Overflow Pipe: `std_upvc_white` (#E8E8E4, rough 0.30)

## Sources
- Indian Standard IS 12701 — Rotomoulded Polyethylene Water Storage Tanks Specifications
- ASTM D1998 — Standard Specification for Polyethylene Upright Storage Tanks
- British Standard BS 1212 — Float Operated Valves (Ballvalves) Specifications
- British Standard BS 5154 — Specification for Copper Alloy Globe, Globe Stop and Check, Check and Gate Valves
- US FDA 21 CFR 177.1520 — Food Contact Polymers (Virgin Polyethylene)
