# AVITOR Standard Kit

> **AVITOR SOURCE OF TRUTH (Dev, 13 Nov):** `avitor/` v4 is the only AVITOR for any render (rule 7b in `docs/QUALITY_STANDARD.md`).
 (v1, started 12 Nov 2026)

One source of truth for every object that recurs across the AVITOR films. **Films load these. They never rebuild them.**
Why: every film had its own AVITOR, indoor units and kit, so nothing matched and everything looked improvised
(Dev, 12 Nov; see `docs/QUALITY_STANDARD.md`).

## Layout
```
assets/standard/
  _lib/std.py          shared helpers: UV-mapped bevelled primitives, calibrated PBR & arch_glass, Poly Haven loader, HDRI + 1:1 crop proof
  _lib/ies/            canonical LM-63-1995 IES profiles (downlight_36deg, downlight_55deg, sconce_updown)
  _retired/            banned legacy FX assets (fx_airflow, fx_waterflow, flow_ribbons — see _retired/README.md)
  <asset_id>/
    build.py           builds the asset from scratch (bpy 5.2.2), deterministic; variants as parameters
    <asset_id>.glb     for Remotion / three.js (modifiers applied, Y-up export)
    <asset_id>.blend   for Cycles (compressed; only if < 25 MB, else rebuild with build.py)
    proof*.jpg         per-variant HDRI studio proof (3/4 front · front · 1:1 material close-up crop)
    SPEC.md            real dimensions + sources, variants, triangle count, materials, origin, known gaps
```
Build: `cd /tmp && /home/user/bpyenv/bin/python /home/user/Claude-code-Cloud/assets/standard/<id>/build.py`
(run from /tmp: never name a script after a Python module, e.g. `inspect.py`; that crashes bpy).

## Conventions (all assets)
- **Metres, Z up, real-world scale.** Every dimension comes from a source (a datasheet, our deck or CAD, a measured
  product), written in SPEC.md. Never eyeballed.
- **The front faces −Y**: the fan or grille face, the outlet louvres, the screen, the side the viewer should see.
- **Origin:**
  - floor units: bottom centre;
  - wall units: wall plane, body towards −Y;
  - ceiling units: ceiling plane (z = 0), body above (+Z, inside the ceiling void), visible panel flush at z = 0
    facing down.
- **Hierarchy:** one root empty `STD_<asset_id>` per variant (`STD_<id>__<variant>`). Child names are readable
  (`fan_guard`, `port_chw_supply`).
- **Ports** (pipe connection points) are empties named `PORT_<kind>_<n>` (kinds: `chw_supply`, `chw_return`,
  `hw_supply`, `hw_return`, `gas`, `liquid`, `drain`, `power`). Their local −Z points along the pipe direction, so
  `film/lib/mep.py` can connect to them.
- **Realism floor (updated 26 Nov, see `docs/method/NEW_WAYS.md`):**
  - bevels on every hard edge + weighted normals (`std.rbox()` / `std.bevel()`);
  - real metric UVs on every mesh (`std.rbox()` writes cube-projected metric UVs automatically);
  - calibrated PBR materials via `std.pbr_mat()` (2K-first maps, linear albedo clamped `0.03–0.80`) or `std.M(key)`;
  - daylight-passing glass via `std.arch_glass()` (never plain `Transmission = 1.0` in windows/enclosures);
  - real details at the scale they'll be seen: screws, seams, vents, labels, gaskets, drain pans;
  - no floating parts, no clipping; wear only where real units get it.
- **Brand:** only the AVITOR has a brand (v4: real PNG decals from `assets/standard/avitor/tex/` — colour delta top right + wordmark, rule 7b). Regular-way kit is **unbranded**.
- **Budget:** hero ≤ 250k triangles; secondary units ≤ 80k; small parts ≤ 20k.
- **Pivot rule (12 Nov):** each variant root sits under its own object, unparented. `std.finish()` enforces it (`check_pivots`). Sets load assets only via `std.load_variant()` + `std.place()` (and CC0 Poly Haven `.blend`s via `std.load_polyhaven_blend()`).

## QA before an asset is "approved"
1. Dimensions match SPEC.md sources (±5 mm).
2. **Per-variant HDRI proof + 1:1 material crop** (`std.proof()`) checked at 100% by a reviewer who did not build the asset: real surface texture/micro-roughness visible in the 1:1 crop (not flat plastic), edges catch light, no blown/crushed areas, nothing floating, logos crisp.
3. Reads clearly at film distance (a third of the frame) and in close-up.
4. Ports in the right places and directions.
5. Triangle budget met.
6. Dev approves → freeze (record the version in SPEC.md; any later change bumps the version).

## Assets (v1 list)
| id | what | variants |
|---|---|---|
| `avitor` | AVITOR outdoor unit, the hero (v4) | `5tr_closed` / `5tr_open` (1:1 body only, Rule 7b; sizes named in type) |
| `hw_tank` | AVITOR hot-water storage tank | 300 / 500 L |
| `geyser` | electric storage water heater (regular way) | vertical 25 L / horizontal 25 L |
| `power_socket` | Indian modular switch + socket plate | 6 A / 16 A |
| `cassette_4way` | ceiling cassette, 4-way, standard 840 body / 950 panel | — |
| `cassette_compact` | ceiling cassette, 4-way compact (600 grid) | — |
| `cassette_1way` | ceiling cassette, 1-way slim | — |
| `wall_split_indoor` | wall-mounted split AC indoor unit (regular way) | — |
| `vrf_outdoor` | VRF outdoor unit, top discharge (regular way) | single fan / twin fan |
| `split_outdoor` | split AC outdoor unit, side discharge (regular way) | 1.5 TR |
| `copper_lineset` | refrigerant gas + liquid copper pair, black insulation, flare / brazed joints | modules |
| `pipe_kit` | insulated chilled (blue) / hot (red) pipe modules, elbow, tee, valve, hanger, flexible hose, UPVC drain | modules |
| `phone` | generic iPhone-style phone, screen material slot | — |

## Status (12 Nov, 10:30 UTC; agents stopped by Dev, work in progress)
| id | state |
|---|---|
| avitor | **v4 active (Rule 7b):** domed wire fan guard, fan visible behind it, real PNG decals (`assets/standard/avitor/tex/`), `5tr_closed` & `5tr_open` 1:1 only (12 Nov "no fan visible" note superseded) |
| hw_tank, power_socket, pipe_kit, copper_lineset | modelled + proofs; SPEC.md missing |
| cassette_4way, cassette_compact, cassette_1way, wall_split_indoor, vrf_outdoor, split_outdoor | modelled + proofs + SPEC.md |
| geyser, phone | not built |
Known fixes: copper_lineset insulation renders black/white striped (must be plain black); AVITOR pipes and grille per Dev (docs/QUALITY_STANDARD.md).
Review sheet: `KIT_v1_contact_sheet.jpg`. How it was made: 5 parallel agents on the shared `_lib/std.py`, local CPU only ($0).
