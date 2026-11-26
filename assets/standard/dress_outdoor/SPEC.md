# Asset Specification: `dress_outdoor` (#142, Tier 5 B4 Dressing Pack)

Outdoor/service-yard/street-curb dressing props: Indian electric scooter + bicycle, service yard utility cluster (wet/dry bins, hose reel, rainwater gully trap), and architectural concrete & Corten trough planters.

- **Files:** `build.py`, `dress_outdoor.blend`, `dress_outdoor.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 30.86 s total on local CPU).
- **Origin:** ground plane Z=0 per variant, front faces −Y, mm/m scale, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (mm) | Tris |
|---|---|---|
| `indian_electric_scooter_and_bicycle`: parked Indian EV scooter + commuter bicycle | 1471.5 × 1740.0 × 1187.8 | 24,012 |
| `service_yard_utility_cluster`: blue/green wet-dry wheeled waste bins, wall-mounted hose reel on standpipe, and IS 1726 cast-iron rainwater gully trap in granite kerb | 1763.3 × 919.4 × 1063.0 | 28,388 |
| `architectural_concrete_planter_row`: trio of board-formed concrete & Corten steel trough planters with pebbles & hedge foliage | 2463.0 × 492.0 × 901.1 | 19,344 |
| **Total** | | **71,744** (≤ 80k) |

## Invariants
- Pivot check passed (`3 root(s) OK`), local CPU only ($0).

