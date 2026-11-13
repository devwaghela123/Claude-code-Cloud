# Asset Specification: `grade_presets` (#135, Tier 5 B3 Color Grade Presets)

Look-dev & compositor color-grade calibration rigs (24-patch Macbeth ColorChecker easels, chrome/18% grey/90% white/4% black probe spheres, material wedges, and reference emitters) for Film 01, Film 02, and Film 04 looks.

- **Files:** `build.py`, `grade_presets.blend`, `grade_presets.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 42.36 s total on local CPU).
- **Origin:** bay floor Z=0 per variant, front faces −Y, mm/m scale, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (mm) | Tris |
|---|---|---|
| `film01_residential_warm_evening`: 2900 K warm evening residential look-dev bay with Macbeth chart & calibration probes | 1720.0 × 1042.5 × 1500.0 | 17,804 |
| `film02_spa_keynote_clean`: clean keynote spa look-dev bay with Macbeth chart & calibration probes | 1720.0 × 1042.5 × 1500.0 | 16,600 |
| `film04_factory_steel_precision`: cool industrial steel & SS316 process pipe look-dev bay with safety hazard bar, epoxy floor & calibration probes | 1720.0 × 1042.5 × 1500.0 | 18,368 |
| **Total** | | **52,772** (≤ 80k) |

## Invariants
- Pivot check passed (`3 root(s) OK`), local CPU only ($0).

