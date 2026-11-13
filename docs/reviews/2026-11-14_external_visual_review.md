# 2026-11-14 · External visual review (Gemini), assessed

Source: Dev's paste of the reviewer's visual answer. The longer second review is not processed yet. Each point was
checked against our actual rules and code.

| # | Reviewer point | Verdict | What changed |
|---|---|---|---|
| 1 | The light gate (median < 0.45, ≥ 15% of pixels < 0.18) pushes dark "cave" rooms; use floor bounce, IES, light tree, ≥ 4 diffuse bounces | **Accepted.** `film/tools/light_check.py` really does gate on median and shadow share, and `set_salon` caps total bounces at 4 | Rule 5b: no-cave check instead of median / shadow share; IES on downlights; light tree; diffuse ≥ 4, total ≥ 8; camera-invisible bounce fill allowed |
| 2 | Gobos (leaf shadow) and architectural transitions (skirting, ceiling shadow gaps, plinth gravel) | **Accepted** | Rules 5b (gobo) and 5c (no naked 90° junctions) |
| 3a | Albedo above ~0.8 washes out bevels | **Accepted, with a correction:** the AVITOR powder coat `#D6D3CB` is already ~0.67 linear (fine). `white_gloss` / `white_abs` are ~0.85–0.89 linear (too high). Hex values are sRGB, not linear | Rule 5c: albedo 0.03–0.80; `std.M()` clamps (to implement) |
| 3b | Wall saturation ≤ 0.35; Enrich green deeper with a satin coat | **Accepted** | Rule 5c |
| 3c | Pipes: dark charcoal insulation with coloured bands instead of blue / red jackets | **Open, Dev's call:** blue / red pipes are Dev's visual language (TASTE). Realistic option: blue / red PVC cladding at moderate saturation, satin, with glow only in the x-ray reveal | Not changed yet |
| 4 | "Depth of field off" makes a pinhole, video-game look; use f/5.6 / f/4 locked to the subject; keep the camera level + lens shift | **Accepted.** v3's fault was f/1.4–2 on close-ups, not depth of field itself | Rule 3b rewritten |
| 5 | Denoiser wax and raw CG edges: grain, glare, AgX contrast look | **Accepted, partly:** AgX Medium High Contrast is already used; glare and grain added. **Rejected:** mixing the raw noisy pass back in (it brings back the boiling we removed) | New rule 5d |
| 6 | 60 fps reads as a video game and doubles cost; render 3D at 30 fps with more samples | **Open, Dev's call:** Dev chose 1080p60 on 13 Nov. Product films are usually mastered at 24 / 30 fps. 30 fps would halve the frames (~6,000 for 3:20) and could fund 96–128 spp for about the same money | Not changed yet |

Also stale and to fix when the code is touched:
- `film/tools/light_check.py` must follow the new 5b checks;
- `std.M()` must clamp albedo;
- the room builder must add skirting boards and shadow gaps;
- `TECHNICALS.md` final render settings must match the fps decision.
