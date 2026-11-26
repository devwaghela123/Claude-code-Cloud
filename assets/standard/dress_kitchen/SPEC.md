# Asset Specification: `dress_kitchen` (#138, Tier 5 B4 Dressing Pack)

Commercial prep pass & Indian modular kitchen counter dressing props (gastronorm pans, HACCP boards, mixie + jars, kettle, masala dabba, and heavy cookware).

- **Files:** `build.py`, `dress_kitchen.blend`, `dress_kitchen.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 31.61 s total on local CPU).
- **Origin:** counter/surface plane Z=0 per variant, front faces −Y, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (mm) | Tris |
|---|---|---|
| `commercial_prep_gastronorm_set`: EN 631 GN 1/1 & 1/2 stainless pans, HACCP board rack, knife bar & bain-marie | 735.5 × 530.0 × 400.8 | — |
| `residential_counter_appliance_nook`: Indian modular kitchen nook with 750 W mixie + 3 jars, electric kettle, open masala dabba & oil tray | 667.3 × 365.0 × 436.7 | — |
| `cookware_pot_rack_stack`: tri-ply stockpot, copper-bottom saucepan, cast-iron skillet & brass khalbatta | 666.2 × 442.0 × 252.0 | — |
| **Total** | | **31,908** (≤ 80k) |

## Invariants
- Pivot check passed (`3 root(s) OK`), local CPU only ($0).

