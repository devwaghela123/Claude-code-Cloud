# Asset Specification: `fx_thermal` (#133, Tier 5 B3 Look & Visual FX Preset)

False-color infrared thermography / FLIR thermal-camera shader presets for Film 04 factory & heat-recovery visualization, demonstrated on heat-exchanger / vessel / pipe assemblies with calibrated thermal scale bars.

- **Files:** `build.py`, `fx_thermal.blend`, `fx_thermal.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 29.47 s total on local CPU).
- **Origin:** base centre per variant rig, front faces −Y, metres, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (mm) | Tris |
|---|---|---|
| `ironbow_industrial_thermography`: classic FLIR Ironbow palette (deep violet/black 15 °C -> magenta -> orange -> yellow/white 65 °C) mapped by surface temperature | 1700.0 × 780.0 × 1292.0 | 13,008 |
| `rainbow_high_contrast_delta`: scientific Rainbow thermal gradient showing precise delta-T across a coiled heat exchanger and pipe joints | 1660.0 × 780.0 × 1390.0 | 12,156 |
| `arctic_heat_recovery_split`: custom AVITOR keynote thermal shader contrasting ice-blue chilled-water absorption against glowing gold-crimson hot-water recovery | 1820.0 × 820.0 × 1458.0 | 14,508 |
| **Total** | | **39,672** (≤ 80k) |

## Invariants
- No humans, no noisy particle emitters, pivot check passed (`3 root(s) OK`), local CPU only ($0).

