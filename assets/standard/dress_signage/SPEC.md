# Asset Specification: `dress_signage` (#144, Tier 5 B4 Dressing Pack)

Architectural wayfinding and signage modules with brand slots (projecting illuminated blade lightbox, walnut & aluminum reception directory totem, and wall-mounted brass/safety plant-room plaques).

- **Files:** `build.py`, `dress_signage.blend`, `dress_signage.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 28.91 s render on local CPU).
- **Origin:** base/floor Z=0 per variant, front faces −Y, metres, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Description |
|---|---|
| `illuminated_blade_lightbox` | Projecting double-sided backlit acrylic blade sign box on steel wall bracket with brand slot |
| `reception_directory_totem` | Freestanding walnut & brushed-aluminum directory monolith with backlit brand header and 6 floor wayfinding slats |
| `wall_plaque_and_safety_signs` | Wall-mounted brushed-brass room plaque, yellow plant-room warning sign, and blue PPE notice plate |
| **Combined** | **4.677 × 0.340 × 2.020 m**, **6,252 tris** (≤ 80k) |

## Invariants
- Pivot check passed (`3 root(s) OK`), local CPU only ($0).

