# fcu_ducted · v1 (12 Nov 2026, awaiting Dev review)

Concealed ceiling ducted fan-coil unit with an architectural 2-slot linear supply diffuser, insulated supply transition boot, and rear return air plenum. Chilled-water hydronic unit (AVITOR loop). Generic premium design, unbranded.

Build command:
```bash
cd /tmp && /Users/devwaghela/bpyenv/bin/python assets/standard/fcu_ducted/build.py
```

---

## 1. Variants (roots in `fcu_ducted.glb` / `fcu_ducted.blend`)
| Root | Class / Application | Chassis Size W × D × H | Diffuser Size | Tris |
| :--- | :--- | :--- | :--- | :--- |
| `STD_fcu_ducted__slim` | Hotel guestrooms & low-bulkhead luxury homes | 900 × 620 × 200 mm | 1,000 × 115 mm (2-slot linear) | 11,568 |
| `STD_fcu_ducted__high_static` | Multi-room & high-CFM living areas | 1,150 × 750 × 260 mm | 1,200 × 140 mm (2-slot linear) | 12,248 |

*Total evaluated asset geometry: 23,816 triangles (well within the 80k secondary unit budget).*

---

## 2. Real Dimensions & Engineering Sources
The two variants match the standard dimensions of major commercial and residential ducted hydronic lineups:

- **Slim Profile (200 mm chassis height):**
  - **Daikin FXDQ / FWD Series:** 200 mm body height, 700–900 mm width, 620 mm depth. Designed for ultra-tight ceiling voids (fits in 240 mm bulkhead). [Daikin UK FXDQ Submittal Data](https://www.daikintech.co.uk)
  - **Mitsubishi Electric SEZ-M Series:** 200 mm chassis height across 1.0–2.0 TR models, 790–990 mm width, 700 mm depth. [Mitsubishi Electric SEZ-M Technical Manual](https://library.mitsubishielectric.co.uk)
- **High-Static Profile (260 mm chassis height):**
  - **Carrier 42HS Series (High Static Chilled Water):** Low-profile compact frame 245–260 mm height, 1,000–1,200 mm width, 750 mm depth. [Carrier Commercial 42HS Product Guide](https://www.carrier.com)
  - **Daikin FXSQ / FDR Series:** 245–260 mm height chassis, up to 150 Pa external static pressure.
- **Architectural Linear Slot Diffuser:**
  - 2-slot extruded aluminium diffuser (Titus / Price Industries / Ruskin standard profile), 25 mm slot opening, directional aerodynamic pattern controller vanes.

---

## 3. What is Modelled
- **Ceiling Interface (z = 0):**
  - Linear 2-slot supply diffuser sits flush at $z = 0$ (underside of false ceiling board), finished in satin white (`diffuser_white`) with black directional air vanes (`slot_black`).
  - Acoustically lined galvanised supply cushion head box (plenum boot) directly above the linear diffuser.
- **Concealed Ducted Chassis (+Z):**
  - Lock-formed galvanised casing (`galvanized`) with embossed stiffening diagonal cross-breaks.
  - Front rectangular supply duct collar with sheet metal drive cleats, connected to the diffuser boot via an acoustic flexible transition duct with reinforcement bands.
  - Rear return air plenum with synthetic pleated filter media (`synthetic_filter_media`) and slide-in filter rails.
  - Extended insulated condensate drain pan (`drain_pan_poly`) beneath the coil block.
  - Centrifugal blower wheels (`fan_blade`) inside curved scroll housings (`fan_scroll`).
  - 2/3-row chilled-water coil with corrugated aluminium fins (`aluminium_fin`) and copper hairpin return bends (`copper`).
  - Suspension brackets at all 4 corners with M10 threaded rods, neoprene vibration isolators, and steel hex nuts.
  - Electrical enclosure on -X with cable gland and warning decal.

---

## 4. Connection Ports
Empties parented to the variant root, local -Z pointing in the direction of pipe/cable departure:

| Port Empty | Function | Location (Slim) | Direction | Size |
| :--- | :--- | :--- | :--- | :--- |
| `PORT_chw_supply_1` | Chilled water supply from AVITOR | +X panel, $z = 0.110\text{ m}$ | +X | 3/4" BSP female brass union |
| `PORT_chw_return_1` | Chilled water return to AVITOR | +X panel, $z = 0.180\text{ m}$ | +X | 3/4" BSP female brass union |
| `PORT_drain_1` | Gravity / pump condensate drain | +X pan side, $z = 0.028\text{ m}$ | +X | Ø26 mm (VP20) UPVC socket |
| `PORT_power_1` | Mains / thermostat control lead | -X electrical box bottom | -Z | M16 cable gland |

---

## 5. Materials
- **Cabinet & Plenum:** `std.M("galvanized")`
- **Linear Diffuser:** `std.M("white_abs", rough=0.25, coat=0.2)`
- **Slot Vanes:** `std.M("black_plastic", rough=0.5)`
- **Acoustic Duct:** `duct_acoustic_wrap` (#2D3136, rough 0.75, bump 0.12)
- **Fittings:** `std.M("brass")`, `std.M("copper")`, `std.M("aluminium_fin")`
- **Drain:** `std.M("upvc_white")`
- **Hangers:** `std.M("steel_brushed")`, `std.M("rubber")`

