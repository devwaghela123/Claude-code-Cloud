# Proof Gallery (`docs/method/proofs/INDEX.md`)

> **Zero duplicated binaries:** Every existing before/after image, comparison board, Enrich v4 still, and 720p showcase render stays at its canonical path in the repo and is linked via **contextual relative paths** below. Only the 3 freshly re-rendered **merged-library proofs** (`living_merged.png`, `court_merged.png`, `bathroom_merged.png`) are added in this folder.

---

## 1. Merged-Library Proofs (Re-rendered 2026-11-26 via Unified `std` + `archkit` + `lookdev` + `preflight` + `light_check`)

Rendered directly from [`film/keynote_v2/concepts.py`](../../../film/keynote_v2/concepts.py) + [`film/keynote_v2/home_v2.py`](../../../film/keynote_v2/home_v2.py) (`960×540 @ 28 spp`, local CPU, \$0) to prove the merged single-library pipeline runs cleanly end to end and passes both enforced code gates.

| Shot | BEFORE (Old Keynote v2 `raw` / `after`) | AFTER (Merged Single Library) | Enforced `preflight` | Measured `light_check` (BEFORE → AFTER) | What Fixed |
|---|---|---|---|---|---|
| **Living Room** | [`raw_living.jpg`](../../../00_START_HERE/screenshots/keynote_v2_after/raw_living.jpg) · [`after_living.jpg`](../../films/img/keynote_v2/after_living.jpg) | [`living_merged.png`](living_merged.png) | `PREFLIGHT PASS [interior]: 0 issues` · `MEP: 0 problems` | `p2=0.0, clip=0.26%, C=44.4, sh=13.0%` → **`PASS [interior]`**: `p2=3.6, p50=43.5, clip=0.51%, crush=0.82%, C=51.5, ceil=0.211, sh=54.8%` | Eliminated coplanar `Plinth_Core`/`Living_Floor` Z-fighting, dark 1K plaster collapse, opaque glass, lamp/sofa collision, and flat ceiling fill; added IES downlights, fluted teak wall, metric UVs, Coandă cool-air veil |
| **AVITOR Court** | [`raw_court.jpg`](../../../00_START_HERE/screenshots/keynote_v2_after/raw_court.jpg) · [`after_court.jpg`](../../films/img/keynote_v2/after_court.jpg) | [`court_merged.png`](court_merged.png) | `PREFLIGHT PASS [exterior]: 0 issues` · `MEP: 6 runs, 12 ports, 11 supports, 0 problems` | `after_court`: `FAIL [exterior] C=23.3` → **`PASS [exterior]`**: `p2=0.0, p50=65.7, clip=0.0%, crush=6.31%, C=25.7, sh=34.5%` | Removed timber slats crossing AVITOR, verified 100% unobstructed sightline, real PNG decals from `assets/standard/avitor/tex/` (Rule 7b), directional `mep.py` pipe-flow shader (`pu/pk/pd` AOVs), wall-mounted IES sconce |
| **Master Bathroom** | [`raw_bathroom.jpg`](../../../00_START_HERE/screenshots/keynote_v2_after/raw_bathroom.jpg) · [`after_bathroom.jpg`](../../films/img/keynote_v2/after_bathroom.jpg) | [`bathroom_merged.png`](bathroom_merged.png) | `PREFLIGHT PASS [interior]: 0 issues` | `raw_bathroom`: `FAIL [interior] p2=54.7, sh=1.6%` → **`PASS [interior]`**: `p2=2.8, p50=51.9, clip=0.0%, crush=1.43%, C=56.7, ceil=0.160, sh=40.6%` | Closed 4th wall behind camera (zero outdoor sky in mirrors), optically flat brass mirrors (`use_smooth=False`) with wall-aimed halo backlight, IES downlights replacing giant ceiling slab, refractive `IOR 1.333` rain shower + backlit steam |

Reproduce any merged proof locally (\$0 CPU):
```bash
blender -b --python-exit-code 1 --python film/keynote_v2/concepts.py -- living   docs/method/proofs/living_merged.png   28 960
blender -b --python-exit-code 1 --python film/keynote_v2/concepts.py -- court    docs/method/proofs/court_merged.png    28 960
blender -b --python-exit-code 1 --python film/keynote_v2/concepts.py -- bathroom docs/method/proofs/bathroom_merged.png 28 960
```

---

## 2. Side-by-Side Comparison Boards (2026-11-26 — Contextual Links)

| Board | File (Already in Repo) | What It Proves |
|---|---|---|
| **Living + Cool Air** | [`compare_01_living_airflow.jpg`](../../reviews/img_2026-11-26/compare_01_living_airflow.jpg) | Calibrated 2K plaster + daylight-passing `arch_glass()` + Light Portals + IES downlights + volumetric Coandă cool-air veil vs. dark brown-bunker interior |
| **AVITOR Court + Pipe Flow** | [`compare_02_court_waterflow.jpg`](../../reviews/img_2026-11-26/compare_02_court_waterflow.jpg) | Clear open gate + 1:1 AVITOR + `mep.py` directional pipe-flow shader (`0 problems`) vs. slatted obstruction & flat pipes |
| **Master Bathroom + Hot Water** | [`compare_03_bathroom_hotwater.jpg`](../../reviews/img_2026-11-26/compare_03_bathroom_hotwater.jpg) | Enclosed 4-wall travertine bath + sculpted IES light pools + refractive `IOR 1.333` shower & steam vs. washed ceiling slab & sky-reflecting mirror |
| **Keynote v1 → v2 Concept Board** | [`00_before_after_board.jpg`](../../films/img/keynote_v2/00_before_after_board.jpg) | Historical baseline showing why modular `arch_kit` replaced v1 box massing before the New-Method material/lighting pass |

---

## 3. Standalone 720p Showcase Renders (2026-11-26 — Contextual Links + Enforced `light_check.py` Audit)

Contact sheet: [`00_contact_sheet.jpg`](../../films/img/antigravity_renders_720p/00_contact_sheet.jpg) (`1280×720`, 48–56 spp, audited with [`film/tools/light_check.py`](../../../film/tools/light_check.py)).

| Shot | File (Already in Repo) | Mode | Enforced Audit Result (`light_check.py`) | Key Technique Demonstrated |
|---|---|---|---|---|
| **01 · Living Room** | [`01_living.png`](../../films/img/antigravity_renders_720p/01_living.png) | `interior` | **PASS** (`p2=2.4 · clip=0.26% · crush=1.62% · C=57.4 · ceil=0.455 · sh=17.7%`) | Calibrated 2K PBR, `arch_glass` + portal, IES downlights, Coandă cool air |
| **02 · AVITOR Court** | [`02_court.png`](../../films/img/antigravity_renders_720p/02_court.png) | `exterior` | `FAIL` (`p2=16.0` at threshold; `clip=0.0% · C=27.4 · sh=24.5%`; `mep=0 problems`) | Dedicated court, 1:1 AVITOR, `mep.py` directional flow shader (black anchor tightened in `court_merged.png` → `p2=0.0 PASS`) |
| **03 · Master Bathroom** | [`03_bathroom.png`](../../films/img/antigravity_renders_720p/03_bathroom.png) | `interior` | `FAIL` (`p2=27.7, sh=8.3%`; `clip=0.25% · C=39.5`) | Refractive `IOR 1.333` shower + backlit steam (exposure/contrast tightened in `bathroom_merged.png`) |
| **04 · Studio Reveal** | [`04_studio_reveal.png`](../../films/img/antigravity_renders_720p/04_studio_reveal.png) | `stage` | **PASS** (`p2=0.0 · clip=0.03% · crush=29.15% [stage exempt] · sh=68.7%`) | Dark-stage audit exception (`--mode stage`), 1:1 `STD_avitor__5tr_closed` |
| **05 · Bungalow & Pool** | [`05_bungalow_pool.png`](../../films/img/antigravity_renders_720p/05_bungalow_pool.png) | `exterior` | **PASS** (`p2=11.9 · clip=0.65% · crush=0.16% · C=43.9 · sh=18.7%`) | Blue-hour architectural lighting, steaming heated pool (scene script updated 26 Nov to enclose AVITOR in its dedicated court) |
| **06 · Master Bedroom** | [`06_bedroom.png`](../../films/img/antigravity_renders_720p/06_bedroom.png) | `interior` | `FAIL` (`clip=1.52% > 1.0%, crush=10.36%`) | Caught by `light_check.py`! Pendant emission lowered `8.5 → 4.2` in `antigravity_method/scenes/render_bedroom.py` |
| **07 · Island Kitchen** | [`07_kitchen.png`](../../films/img/antigravity_renders_720p/07_kitchen.png) | `interior` | **PASS** (`p2=0.0 · clip=0.77% · crush=5.48% · C=50.9 · ceil=0.296 · sh=45.6%`) | Brushed-brass tap pouring physical `IOR 1.333` hot water + rising steam |
| **08 · Engineering Cutaway** | [`08_cutaway.png`](../../films/img/antigravity_renders_720p/08_cutaway.png) | `stage` | **PASS** (`p2=0.0 · clip=0.20% · crush=26.99% [stage exempt] · sh=57.9% · mep=0`) | Dark-stage audit exception (`--mode stage`), 1:1 `STD_avitor__5tr_open` + water-only `mep.py` headers |

---

## 4. Historical Retired Baselines (Why We Retired Old Patterns — Contextual Links)

- **Enrich v4 contact sheet & 2D post-edit flow failures** (2026-11-25): [`00_enrich_v4_contact_sheet.jpg`](../../films/keynote_v2_pack/screenshots/enrich_v4/00_enrich_v4_contact_sheet.jpg), [`08_v4_cassette.jpg`](../../films/keynote_v2_pack/screenshots/enrich_v4/08_v4_cassette.jpg) (wall smudge tiling + 2D air), [`09_v4_wash.jpg`](../../films/keynote_v2_pack/screenshots/enrich_v4/09_v4_wash.jpg) (2D `heat_haze()`), [`30_v4insert_cas_air.jpg`](../../films/keynote_v2_pack/screenshots/enrich_v4/30_v4insert_cas_air.jpg) (naive `cool_air()`).
- **Full 15-flaw diagnostic evidence**: [`docs/reviews/2026-11-26_method_review.md`](../../reviews/2026-11-26_method_review.md).
- **Internal verification & 9 closed gaps**: [`docs/reviews/2026-11-26_analysis_of_antigravity.md`](../../reviews/2026-11-26_analysis_of_antigravity.md).
