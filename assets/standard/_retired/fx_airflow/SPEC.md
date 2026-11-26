# Asset Specification: `fx_airflow` (#131, Tier 5 B3 Visual FX)

Stylized HVAC airflow & thermal plume FX overlays (4-way cassette cool air curtains & return intake ribbons, FCU linear-slot laminar throw streamlines, AVITOR outdoor discharge plume cones).

- **Files:** `build.py`, `fx_airflow.blend`, `fx_airflow.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 72.32 s total on local CPU).
- **Origin:** unit/floor reference Z=0 per variant, front faces −Y, mm/m scale, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (mm) | Tris |
|---|---|---|
| `cassette_4way_cool_air_curtains`: 4-way ceiling cassette with cool supply air curtains & directional streamlines | 2300.0 × 2300.0 × 2300.0 | 25,472 |
| `fcu_linear_slot_laminar_throw`: linear-slot diffuser with Coanda sheet & 5 laminar throw streamlines | 2100.0 × 2300.0 × 2300.0 | 10,460 |
| `avitor_outdoor_discharge_plume`: AVITOR outdoor unit with helical discharge ribbons & plume sheet | 2100.0 × 2485.8 × 2019.9 | 14,384 |
| **Total** | | **50,316** (≤ 80k) |

## Invariants
- Pivot check passed (`3 root(s) OK`), local CPU only ($0).
