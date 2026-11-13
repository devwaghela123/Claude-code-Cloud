# Asset Specification: `dress_spa` (#137, Tier 5 B4 Dressing Pack)

Scatter-ready luxury spa dressing groups: hot basalt stone aromatherapy tray, freestanding bamboo/brass spa linen & bathrobe valet rack, and zen pillar-candle & Tibetan singing bowl cluster.

- **Files:** `build.py`, `dress_spa.blend`, `dress_spa.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 27.81 s total on local CPU).
- **Origin:** floor/countertop centre of each variant group, front faces −Y, metres, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (mm) | Tris |
|---|---|---|
| `hot_stone_aromatherapy_tray`: teak tray with bamboo stone warmer box, smooth black basalt massage stones, ceramic essential oil burner, amber dropper bottles | 500.0 × 340.0 × 181.2 | 20,616 |
| `spa_linen_robe_valet_rack`: bamboo/brass valet stand with draped waffle-weave spa bathrobe, stacked plush bath sheets, and woven spa slippers | 700.8 × 396.0 × 1450.5 | 12,460 |
| `zen_candle_singing_bowl_cluster`: relaxation console grouping with multi-height pillar candles in hurricane glass cylinders, hammered brass singing bowl on silk cushion, rolled towels | 520.0 × 340.0 × 319.0 | 12,364 |
| **Total** | | **45,440** (≤ 80k) |

## Invariants
- No humans, no loose particles/dust, unbranded vessels, pivot check passed (`3 root(s) OK`), local CPU only ($0).

