# Asset Specification: `asm_avitor_bank` (#118, Tier 5 B2 System Assembly)

Modular multi-unit rooftop AVITOR array for hotels, hospitals & factories (duplex 10 TR hotel array, triplex 15 TR hospital skid, quad 32 TR industrial plant with gantry & dual 1000 L buffer tanks).

- **Files:** `build.py`, `asm_avitor_bank.blend`, `asm_avitor_bank.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 49.15 s render on local CPU).
- **Origin:** structural skid / curb base Z=0 per variant, front faces −Y, metres, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Description |
|---|---|
| `duplex_10tr_hotel_array` | 2× AVITOR 5 TR units side-by-side on galvanized channel skid with 1000 L insulated hot water buffer vessel and reverse-return hydronic header |
| `triplex_15tr_hospital_skid` | 3× AVITOR 5 TR units in linear bank with duty/standby twin inline flanged pumps, butterfly valves, and stainless insulated manifold |
| `quad_32tr_industrial_plant` | 4× AVITOR 8 TR units back-to-back with central maintenance walkway grating, overhead pipe gantry bridge, dual 1000 L tanks, and master PLC cabinet |
| **Combined** | **20.395 × 2.870 × 2.755 m**, **68,156 tris** (≤ 80k) |

## Invariants
- Air-cooled AVITOR heat-pump array (no cooling tower / condenser water riser loops), pivot check passed (`3 root(s) OK`), local CPU only ($0).

