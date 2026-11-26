# DO NOT (`docs/method/DONT.md`)

Short hard-stop list. Every line links directly to the proof showing why.

1. **Don't multiply dark 1K diffuse maps by dark tints** — collapses white plaster to linear `0.14` ("brown bunker"). Always use `std.pbr_mat(..., target_albedo=...)`. Proof: [`after_living.jpg`](../films/img/keynote_v2/after_living.jpg) vs. [`01_living.png`](../films/img/antigravity_renders_720p/01_living.png).
2. **Don't build UV-less architectural boxes** — tangent normal maps smear without UVs. Always use `std.rbox()` or `archkit.box()`. Proof: [`docs/reviews/2026-11-26_method_review.md`](../reviews/2026-11-26_method_review.md) Flaw #2.
3. **Don't put plain Principled `Transmission = 1.0` glass in windows** — with `caustics_refractive = False` it blocks 100% of sky/sun daylight. Always use `std.arch_glass()` + `lookdev.add_window_portal()`. Proof: [`01_living.png`](../films/img/antigravity_renders_720p/01_living.png).
4. **Don't light rooms with giant invisible 1–2.5 m ceiling area slabs** — kills shadow contrast and creates a 2017 mobile-game look. Use `lookdev.add_recessed_downlight()` with canonical IES files. Proof: [`03_bathroom.png`](../films/img/antigravity_renders_720p/03_bathroom.png).
5. **Don't draw air as arrows, NURBS ribbons, tubes, or 2D blurred ovals** (`fx_airflow`, `flow_ribbons`, `cool_air()` are retired). Use `lookdev.add_coanda_airflow()`. Proof: [`01_living.png`](../films/img/antigravity_renders_720p/01_living.png).
6. **Don't draw pipe flow as floating 2D dots or standalone neon pipes** (`flow()`, `fx_waterflow` are retired). Route via `film/lib/mep.py` (`mep.check() == 0`) with `lookdev.pipe_flow_material()`. Proof: [`02_court.png`](../films/img/antigravity_renders_720p/02_court.png), [`08_cutaway.png`](../films/img/antigravity_renders_720p/08_cutaway.png).
7. **Don't fake running water with opaque cylinders or 2D shimmer** (`heat_haze()` is retired). Use real `IOR 1.333` geometry + backlit steam via `lookdev.add_water_stream_and_steam()`. Proof: [`07_kitchen.png`](../films/img/antigravity_renders_720p/07_kitchen.png).
8. **Don't leave interior rooms unenclosed behind the camera** — mirrors reflect empty sky. `preflight.check_enclosure()` now blocks this. Proof: [`after_bathroom.jpg`](../films/img/keynote_v2/after_bathroom.jpg) vs. [`bathroom_merged.png`](proofs/bathroom_merged.png).
9. **Don't stack coplanar floor/plinth faces at the same Z** — creates black Z-fighting patches. `preflight.check_coplanar()` now blocks this. Proof: [`after_living.jpg`](../films/img/keynote_v2/after_living.jpg) vs. [`living_merged.png`](proofs/living_merged.png).
10. **Don't smooth flat mirror disc caps** — cylinder smoothing turns flat mirrors into funhouse convex domes. Set `use_smooth = False` on flat mirror faces.
11. **Don't place screen bars, walls, or furniture across the sightline to AVITOR** — `preflight.check_subject_unblocked()` now blocks this. Proof: [`after_court.jpg`](../films/img/keynote_v2/after_court.jpg) vs. [`court_merged.png`](proofs/court_merged.png).
12. **Don't place AVITOR bare beside a house wall** — in every home shot it sits inside its dedicated walled + louvred court (Dev, 26 Nov). Proof: [`court_merged.png`](proofs/court_merged.png).
13. **Don't scale, restyle, or swap 3/8 TR AVITOR bodies** — Rule 7b: only `STD_avitor__5tr_closed` (or `open` for cutaways) at 1:1 scale with real decals from `assets/standard/avitor/tex/`. `preflight.check_avitor_rule7b()` enforces this.
14. **Don't create a second material/render library beside `std.py` and `film/lib/lookdev.py`** — one stack only.
15. **Don't let the scene builder act as its own final reviewer, and don't skip `preflight` + `light_check`** — run cheap checks first, fix every failure, then submit to GPU.
16. **Don't use ffmpeg `minterpolate` or render finals at 16–32 spp** — produces `0.44–0.86` boiling (`light_check.py --boiling` requires `< 0.30`).
17. **Don't quote unverified GPU cloud prices as facts or spin up auto-billing vendors without Dev's sign-off** — Modal remains the only approved cloud (ask above US\$2.50/job).
