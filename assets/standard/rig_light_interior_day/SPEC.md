# Asset Specification: `rig_light_interior_day` (#126, Tier 5 B3 Lighting Rig)

Interior daylighting rig modules with window portal bays, skylight coffers, bounce cards, museum diffusion silks, and Macbeth/chrome/clay/gloss calibration plinths.

- **Files:** `build.py`, `rig_light_interior_day.blend`, `rig_light_interior_day.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 35.01 s total on local CPU).
- **Origin:** room bay floor Z=0 per variant, front faces −Y, mm/m scale, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (mm) | Tris |
|---|---|---|
| `morning_soft_east_daylight`: warm low-angle east window portal with bounce card on C-stand and calibration spheres | 3336.5 × 2400.0 × 2500.0 | 26,042 |
| `high_noon_crisp_zenith`: overhead skylight coffer with diffuser panel, zenith sun gizmo, and dual window portals | 2807.5 × 2400.0 × 2928.3 | 24,150 |
| `overcast_museum_diffused`: overcast sky canopy, dual softboxes, and museum silk frame on stands | 2910.0 × 2400.0 × 2590.0 | 27,164 |
| **Total** | | **77,356** (≤ 80k) |

## Invariants
- Pivot check passed (`3 root(s) OK`), local CPU only ($0).

