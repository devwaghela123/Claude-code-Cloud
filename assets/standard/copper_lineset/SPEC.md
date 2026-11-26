# copper_lineset · v1 (12 Nov 2026)

Refrigerant copper pair line set (comparison "regular way" split AC installation).
Pair consists of suction/gas line and liquid line, each individually insulated in plain black closed-cell elastomeric nitrile foam (Armaflex / K-Flex class), joined side-by-side. Modular kit covers straight runs, 90° bends, wall penetrations, flared unit connections, and brazed field couplings.

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python assets/standard/copper_lineset/build.py`

## Dimensions (metres in the file)
| component | specification | dimensions | source |
|---|---|---|---|
| **Gas / Suction Line** | 1/2" ACR seamless annealed copper tube | OD 12.70 mm (0.0127 m), wall 0.81 mm | ASTM B280 (1/2" nominal refrigeration tube) |
| **Liquid Line** | 1/4" ACR seamless annealed copper tube | OD 6.35 mm (0.00635 m), wall 0.76 mm | ASTM B280 (1/4" nominal refrigeration tube) |
| **Thermal Insulation** | Closed-cell flexible nitrile rubber foam | 9.0 mm wall thickness on both tubes | ASTM C534 Type I Grade 1 tubular insulation |
| **Gas Insulated OD** | Outer insulated tube diameter | OD 30.70 mm (R = 15.35 mm) | 12.7 mm core + 2x 9 mm wall |
| **Liquid Insulated OD** | Outer insulated tube diameter | OD 24.35 mm (R = 12.18 mm) | 6.35 mm core + 2x 9 mm wall |
| **Centre-line Spacing** | Horizontal pair separation | Y axis spacing 27.5 mm | Tubes pressed tangent |
| **Bend Radius** | 90° smooth centre-line radius | R = 200 mm | Industry standard tube bender bend radius |
| **Wall Sleeve** | UPVC conduit through 230 mm masonry wall | OD 63.0 mm, length 250 mm | Standard 2.5" building sleeve |
| **Flare Nuts** | Forged brass 45° SAE flare nuts | 1/2" (hex 24 mm) & 1/4" (hex 17 mm) | SAE J513 / ASME B16.26 |

## Modules in Kit
1. `STD_copper_lineset__straight`: 1.0 m continuous run along +X.
2. `STD_copper_lineset__bend90`: 90° long-radius bend turning from +X up to +Z ($R = 200\text{ mm}$).
3. `STD_copper_lineset__wall_sleeve`: 63 mm sleeve in 230 mm wall with grey sealing putty and white trim collars.
4. `STD_copper_lineset__end_flare`: Flared copper tube ends with staggered brass flare nuts and internal sealing lip.
5. `STD_copper_lineset__brazed_joint`: Insulation cut back with brazed socket coupling (gas) and swaged expansion joint (liquid), silver braze fillets, heat oxidation tinting, and flux residue.

## Origin, orientation, ports
- **Origin:** Axis centre at `(0, 0, 0)` per module. Gas line runs at $Y > 0$, Liquid line runs at $Y < 0$.
- **Ports / Empties:**
  - `JOINT_a` (entry face, local -Z points into departure direction)
  - `JOINT_b` (exit face, local -Z points along run departure)
  - `END_gas` & `END_liquid` at flare nut faces.

## Materials
- Insulation: `insulation_black` (`#1A1A1A`, rough 0.85, procedural micro-cellular bump 0.25). Plain solid black without zebra striping.
- Sealing tape: `reg_pvc_tape` (`#1C1D1F`, black vinyl tape at end bands, rough 0.32, coat 0.25).
- Copper: `copper` (`#C77B4E`, metallic 1.0, rough 0.30).
- Heat tint: `reg_copper_heat` (`#7A4632`, metallic 1.0, rough 0.45).
- Braze filler: `reg_braze_fillet` (`#D9C9A0`, metallic 1.0, rough 0.33).
- Flare nuts: `brass` (`#C9A55A`, metallic 1.0, rough 0.30).
- Wall sleeve: `upvc_grey` (`#6B7280`).
- Putty: `reg_sealing_putty` (`#8C8F8A`, rough 0.75, bump 0.3).

## Stats
- Triangles: 2,800 to 5,200 triangles per module (~18k total for all 5 modules).

## Sources
- ASTM B280: Standard Specification for Seamless Copper Tube for Air Conditioning and Refrigeration Field Service.
- ASTM C534: Standard Specification for Preformed Flexible Elastomeric Cellular Thermal Insulation in Sheet and Tubular Form.
- SAE J513: Refrigeration Tube Fittings.

