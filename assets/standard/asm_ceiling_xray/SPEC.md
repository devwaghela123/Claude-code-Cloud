# Asset Specification: `asm_ceiling_xray` (#119, Tier 5 B2 System Assembly)

Cutaway / ghost-ready ceiling + indoor unit + routed blue/red hydronic pipework module ("show the pipes" assembly for x-ray and cutaway film beats).

- **Files:** `build.py`, `asm_ceiling_xray.blend`, `asm_ceiling_xray.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 20.53 s render / 21.81 s total on local CPU).
- **Origin:** ceiling module centre per variant, front faces −Y, metres, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (m) | Tris |
|---|---|---|
| `gypsum_cutaway_4way_cassettes`: cutaway gypsum ceiling grid (6.0 × 4.5 m) with 2× 4-way cassettes, saturated cobalt-blue CHW supply & crimson-red return runs on trapeze hangers, brass balancing valves, sloped PVC condensate drain | 6.000 × 4.500 × 0.734 | 18,948 |
| `armstrong_grid_compact_cassettes`: 600 × 600 mm acoustic T-bar grid with lifted/ghosted tiles revealing 4× compact cassettes, reverse-return insulated hydronic loop, and Unistrut P1000 supports | 4.824 × 4.824 × 0.706 | 32,020 |
| `concealed_ducted_fcu_plenum`: cutaway hotel corridor soffit revealing 2× concealed ducted FCUs, insulated supply-air plenum boots, linear slot diffusers, and CHW header connections | 5.600 × 2.740 × 0.680 | 19,580 |
| **Total** | | **70,548** (≤ 80k) |

## Invariants
- Zero refrigerant in occupied ceiling voids (100% water-based hydronic loop), pivot check passed (`3 root(s) OK`), local CPU only ($0).

