# Asset Specification: `fx_xray` (#130, Tier 5 B3 Visual FX)

Architectural x-ray / ghosted / blueprint / section-box cutaway shells revealing concealed hydronic risers, FCU plenums, and pipework.

- **Files:** `build.py`, `fx_xray.blend`, `fx_xray.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 45.96 s total on local CPU).
- **Origin:** slab floor Z=0 per variant, front faces −Y, mm/m scale, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (mm) | Tris |
|---|---|---|
| `ghosted_glass_architecture`: Fresnel-edged ghosted glass partition/ceiling shell revealing FCU, CHW/HW risers, circulation pump & condensate drain | 2200.0 × 1600.0 × 2190.0 | 11,576 |
| `wireframe_blueprint_cutaway`: CAD-style wireframe structural & ceiling grid cutaway highlighting internal MEP runs | 2240.0 × 1640.0 × 2186.0 | 16,196 |
| `section_box_boolean_reveal`: architectural section-box cutaway with highlighted cut faces and full concealed pipework | 2320.0 × 1620.0 × 2227.5 | 16,840 |
| **Total** | | **44,612** (≤ 80k) |

## Invariants
- Pivot check passed (`3 root(s) OK`), local CPU only ($0).

