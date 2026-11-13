# Asset Specification: `dress_office` (#139, Tier 5 B4 Dressing Pack)

Executive office, developer desk, and conference room hospitality dressing props (dual-monitor workstation, archival binder stack with brass lamp, boardroom espresso/carafe/folio kit).

- **Files:** `build.py`, `dress_office.blend`, `dress_office.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 29.57 s total on local CPU).
- **Origin:** desk/tabletop plane Z=0 per variant, front faces −Y, mm/m scale, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (mm) | Tris |
|---|---|---|
| `dual_monitor_developer_setup`: dual curved/flat monitors on articulated arm, mechanical keyboard, mouse, desk mat & mug | 1325.3 × 492.5 × 582.7 | 6,276 |
| `executive_archival_binder_stack`: 5 archival binders, brass dome desk lamp, magazine file boxes & walnut material sample tray | 921.0 × 357.0 × 457.0 | 11,544 |
| `conference_table_hospitality_kit`: boardroom center tray, speakerphone, glass carafes with cork stoppers, espresso cups, tumblers, leather folios & brass pens | 1061.9 × 443.0 × 274.0 | 11,524 |
| **Total** | | **29,344** (≤ 80k) |

## Invariants
- Pivot check passed (`3 root(s) OK`), local CPU only ($0).

