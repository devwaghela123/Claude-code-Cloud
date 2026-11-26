# Asset Specification: `dress_plants` (#143, Tier 5 B4 Dressing Pack)

Indian-plausible architectural potted plant pack (Areca palm in brass drum planter, Sansevieria snake plant in ceramic pot, Fiddle-leaf fig in terracotta pot).

- **Files:** `build.py`, `dress_plants.blend`, `dress_plants.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 26.25 s render on local CPU).
- **Origin:** planter base Z=0 per variant, front faces −Y, metres, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Description |
|---|---|
| `areca_palm_brass_planter` | Multi-cane Areca palm in brushed brass drum planter on dark steel 4-leg stand |
| `snake_plant_ceramic_pot` | Upright Sansevieria sword leaves in matte off-white ceramic cylinder pot |
| `fiddle_leaf_terracotta_pot` | Forked-trunk Ficus lyrata with broad leaves in rimmed terracotta planter |
| **Combined** | **3.653 × 1.116 × 1.357 m**, **14,820 tris** (≤ 80k) |

## Invariants
- Pivot check passed (`3 root(s) OK`), local CPU only ($0).

