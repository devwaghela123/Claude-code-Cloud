# Asset Specification: `rig_light_studio` (#129, Tier 5 B3 Lighting Rig)

Keynote & engineering studio cyclorama lighting rigs with overhead softboxes, truss frames, strip lights, scrims, turntable plinths, and chrome/18% grey calibration probes.

- **Files:** `build.py`, `rig_light_studio.blend`, `rig_light_studio.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 45.95 s total on local CPU).
- **Origin:** stage floor Z=0 per variant, front faces −Y, mm/m scale, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (mm) | Tris |
|---|---|---|
| `keynote_dark_cyclorama_sweep`: dark cyc sweep, overhead 3×1.5 m softbox on truss, left/right strip lights, floor baffles & turntable | 3400.0 × 3060.0 × 2678.0 | 11,136 |
| `high_key_white_engineering_stage`: white infinity cyc, wing scrims, overhead softbox & calibration probes | 3400.0 × 3060.0 × 2678.0 | 10,948 |
| `dramatic_split_warm_cool_stage`: split 2800 K warm / 6500 K cool LED banks, cove bars & thermodynamic cyc | 3400.0 × 3060.0 × 2678.0 | 11,136 |
| **Total** | | **33,220** (≤ 80k) |

## Invariants
- Pivot check passed (`3 root(s) OK`), local CPU only ($0).

