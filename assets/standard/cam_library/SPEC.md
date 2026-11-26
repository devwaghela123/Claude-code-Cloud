# Asset Specification: `cam_library` (#134, Tier 5 B3 Camera Library)

Reusable cinema camera rigs, dolly/crane/macro motion rails, frustum guides, and target pedestals for AVITOR film beats.

- **Files:** `build.py`, `cam_library.blend`, `cam_library.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 51.50 s total on local CPU).
- **Origin:** rig floor Z=0 per variant, front faces −Y, mm/m scale, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (mm) | Tris |
|---|---|---|
| `hero_dolly_push_and_orbit`: curved/linear dolly track rig with cinema camera, frustum pyramid, and target pedestal | 2076.8 × 1437.4 × 2331.0 | 15,736 |
| `architectural_crane_elevate_reveal`: jib/crane column with low-start & high-reveal 35 mm cinema cameras and frustums | 1173.9 × 1520.0 × 3896.4 | 12,446 |
| `macro_mep_pipe_tracker`: 65 mm macro pipe-tracker slider rig aimed at CHW/HW target pipes & wall sleeves | 1720.0 × 1094.8 × 2426.3 | 13,114 |
| **Total** | | **41,296** (≤ 80k) |

## Invariants
- Pivot check passed (`3 root(s) OK`), local CPU only ($0).

