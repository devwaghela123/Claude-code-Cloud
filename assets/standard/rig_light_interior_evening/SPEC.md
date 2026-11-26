# Asset Specification: `rig_light_interior_evening` (#127, Tier 5 B3 Lighting Rig)

Interior evening lighting rig modules combining warm 2700 K recessed downlights, practical pendants/sconces/floor lamps, exterior blue-hour window portals, and calibration probe plinths.

- **Files:** `build.py`, `rig_light_interior_evening.blend`, `rig_light_interior_evening.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 40.88 s render on local CPU).
- **Origin:** bay floor Z=0 per variant, front faces −Y, metres, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Description |
|---|---|
| `warm_downlights_blue_hour` | 4× recessed 2700 K downlight cans, back-wall warm cove valance, exterior blue-hour window portal & calibration spheres |
| `practical_pendants_evening` | Twin brass practical pendant lamps, warm linen wall sconces, exterior blue-hour window portal & calibration spheres |
| `hospitality_lounge_amber` | Brass/linen floor lamp practical, 3× recessed gimbal spots, exterior blue-hour window portal & calibration spheres |
| **Combined** | **9.400 × 2.200 × 2.670 m**, **16,004 tris** (≤ 80k) |

## Invariants
- Pivot check passed (`3 root(s) OK`), local CPU only ($0).

