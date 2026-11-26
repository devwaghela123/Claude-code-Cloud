# TECHNICALS: how we build, check and render (the engineering bar)

Mandatory for every set, shot and film. Read with `docs/QUALITY_STANDARD.md` (what good looks like),
`docs/method/README.md` (why every technique works + proofs), and `docs/CALCULATIONS.md` (sizing).
Updated **26 Nov 2026** to unify the New-Method stack into one codebase and enforce every gate in code.

## 0. The rule above all rules
**Nothing goes to GPU / Modal that hasn't passed both code gates locally:**
1. **`film/lib/preflight.py`** (`run_preflight(..., strict=True)`) — coplanar Z-fighting, room enclosure, subject unobstructed, prop grounding, Rule 7b AVITOR 1:1 check, and `mep.check() == []`.
2. **`film/tools/light_check.py`** (`audit_frame(..., mode=interior|exterior|stage)` + `--boiling`) — exposure, clipping (`< 1%`), blacks, colourfulness (`>= 25`), ceiling bounce (`>= 0.08`), and temporal stability (`< 0.30`).

A failed check is fixed in the scene, never waived "for a proof".

## 1. Pipeline and gates
| Stage | Output | Gate (must pass to move on) |
|---|---|---|
| 1 Brief & references | Shot script in `docs/films/` + 1 real architectural reference photo per room/shot | Inspection (`docs/INSPECTION.md`) |
| 2 Golden lookdev room | 1 hero room built from `archkit.py` + `std.py` + `lookdev.py` | `preflight.py` (0 issues) + `light_check.py` (PASS) |
| 3 Cheap check stills | `480×270 @ 10 spp`, local CPU (\$0, ~15–30 s/shot) | Every shot passes `preflight.py` + `light_check.py` + eye check |
| 4 Independent review | `1920×1080` lookdev still + 1:1 crops reviewed by a **separate reviewer (never the builder)** | All blocking flaws fixed |
| 5 Proof block | First 30 s block on GPU (Modal; ask Dev above US\$2.50) | `light_check.py --boiling` (< 0.30) + Dev's go |
| 6 Production blocks | 30 s blocks, one segment each (< 100 MB) | Frame count + `light_check.py` + shot check |
| 7 Edit & mix | Cut + type (no boxes, rule 4b) + VO + Foley | −14/−16 LUFS, true peak ≤ −1 dBTP, phone-size watch |

## 2. One canonical library (never create a second material or render helper)
- **Materials, UVs, glass & assets (`assets/standard/_lib/std.py`):**
  - Every architectural surface uses `std.pbr_mat()` (2K-first PNG/EXR with automatic `target_albedo` calibration into linear `0.03–0.80`, metric UVs, stretched roughness, macro anti-tiling, 2-sample local crevice AO). Never multiply raw 1K diffuse maps by dark tints.
  - Every window/slider/shower glass uses `std.arch_glass()` (transparent to Shadow & Diffuse rays so sky/sun enter).
  - Every box uses `std.rbox()` or `archkit.box()` (real metric cube-projected UVs baked by default).
  - Standard kit assets load strictly via `std.load_variant()` / `std.place()` / `std.world_of()`. Never trust `matrix_world` on excluded collections.
  - CC0 Poly Haven `.blend` models load strictly via `std.load_polyhaven_blend()` (strips `Sphere_stash`, `LOD1–3`, `GeometryNodes`, auto-grounds).
- **Buildings (`assets/standard/arch_kit/archkit.py`):** build buildings from modular kit geometry (never bare boxes). `archkit.window()` and `archkit.slider()` automatically attach `std.arch_glass()` and Cycles Light Portals.
- **Cycles, lighting, compositor & physical flow (`film/lib/lookdev.py`):**
  - `lookdev.setup_cycles()` — auto-selects `METAL` / `OPTIX` / `CUDA` / `CPU`, AgX Medium High Contrast, Light Tree, OIDN `RGB_ALBEDO_NORMAL` Accurate, `diffuse >= 6`, `glossy >= 4`, `transmission >= 8`, `sample_clamp_indirect = 8.0`, persistent data.
  - `lookdev.setup_compositor()` — Linear HDR `FOG_GLOW` (`threshold=1.35`, `mix=-0.88` = 6% blend) + subtle lens distortion (`-0.002`) + dispersion (`0.0012`) + vignette (`0.12`), evaluated BEFORE AgX.
  - `lookdev.add_recessed_downlight()` — physical dark-baffle fixture + canonical LM-63 IES profile from `assets/standard/_lib/ies/` (`IES_STRENGTH = 2.5 / 1000 cd = 0.0025`, verified by `verify_ies_calibration()`). Never use giant invisible 1–2.5 m ceiling area slabs.
- **Dependencies & determinism:** declare `REQUIRES = [...]` at top of every film builder; fixed random seeds; target `bpy 5.2.2` cleanly with zero runtime monkey-patch layers.

## 3. Enforced scene preflight (`film/lib/preflight.py`)
`preflight.run_preflight(sc, mode=..., subjects=..., grounded_props=..., floor_z=..., check_mep=True, strict=True)` exits non-zero on:
- **Coplanar Z-fighting** (`check_coplanar`): distinct floor/plinth/slab/ceiling top faces within `2.5 mm` overlapping `>= 0.15 m²`.
- **Unclosed interiors** (`check_enclosure`): `< 75%` of horizontal/upward rays behind an interior camera hitting geometry (prevents open sky in mirrors).
- **Blocked subjects** (`check_subject_unblocked`): non-glass geometry occluding `> 50%` of camera-to-subject sightlines.
- **Ungrounded props** (`check_grounded`): floor props sinking `> 3.5 cm` or floating `> 4.5 cm`.
- **AVITOR Rule 7b** (`check_avitor_rule7b`): any AVITOR other than `STD_avitor__5tr_closed` / `open` at `1.0 ± 0.005` scale.
- **MEP errors**: any failure from `film/lib/mep.check()`.

## 4. Camera (`lookdev.aim_camera`, Rule 3b)
- Lenses `24–50 mm` (`85 mm` only for one product hero); eye level `1.2–1.7 m` indoors; level verticals (`level=True`, pitch `0°`, frame via `shift_y`); physical DoF `f/4–5.6` locked to subject distance; smooth eased moves `<= 0.6 m/s`.

## 5. Effects: physical in Cycles, never 2D/neon hacks
- **Air:** `lookdev.add_coanda_airflow()` — restrained anisotropic single-scatter volumetric veil (`Anisotropy = 0.62`, density `<= 0.14`, `volume_bounces = 0`). **Retired & banned:** `fx_airflow`, `flow_ribbons`, 2D `cool_air()`.
- **Pipe water:** route strictly via `film/lib/mep.py` (`mep.check() == []`) using `lookdev.pipe_flow_material()` (directional comet-tail wave driven by `flow.U` / `pu` & `pd`, emitting exact `pu/pk/pd` AOVs, zero sub-pixel AOV aliasing). **Retired & banned:** `fx_waterflow`, 2D `flow()`.
- **Tap / shower / pool water:** `lookdev.add_water_stream_and_steam()` — real refractive `IOR 1.333` geometry + backlit low-density steam volume. **Retired & banned:** 2D `heat_haze()`.

## 6. Enforced frame audit (`film/tools/light_check.py`)
Run `python film/tools/light_check.py --mode <interior|exterior|stage> [--boiling] <frames...>` (exit 1 on fail):

| Metric | `interior` | `exterior` | `stage` (dark cyclorama exception) |
|---|---|---|---|
| Black anchor (`p2`) | `< 12 / 255` | `< 16 / 255` | `< 10 / 255` |
| Clipped (`>= 254`) | `< 1.0%` | `< 1.0%` | `< 1.0%` |
| Crushed (`<= 2`) | `< 8.0%` | `< 8.0%` | Exempt (backdrop is dark); subject ROI (`L > 0.04`) must be `>= 8%` area & `p95 >= 140` |
| Colourfulness (Hasler–Süsstrunk) | `>= 25` | `>= 25` | Evaluated on subject (no colour floor on monochrome obsidian stage) |
| Ceiling bounce (top 20% mean) | `>= 0.08` | — | — |
| Shadow presence (`L < 0.18`) | `>= 12%` | `>= 12%` | `>= 20%` |
| Temporal boiling (`--boiling`) | `< 0.30` grey levels | `< 0.30` grey levels | `< 0.30` grey levels |

## 7. Render tiers & compute
| Tier | Resolution | Samples | Use |
|---|---|---|---|
| Check | `480 × 270` | `10` adaptive `0.035` | Local CPU (\$0, ~15–30 s), framing + preflight + audit |
| Lookdev | `1280 × 720` | `48–56` adaptive `0.018` | Local CPU or Apple Silicon Metal (\$0), reviewer sign-off |
| Final | `1920 × 1080` | `64–96` adaptive `0.015` + OIDN Accurate | GPU (Modal approved; ask Dev above US\$2.50/job) |

- **Frame rate:** **Open decision for Dev** (`24` / `30` / `native 60` / `30 → 60` via RIFE — see `docs/method/README.md`). Never use ffmpeg `minterpolate` (causes boiling & ghosting). Keep `motion_blur = True` (`shutter = 0.5`) on moving shots.
- **Blocks of 30 s**, one segment each (< 100 MB), artifact backup before push, spend guard set on every Modal job.

## 8. Edit and sound
- Cut on voice and beat map; type ≥ 24 px at 1080p (≥ 16 px at 720p), inside 5% safe area, no floating boxes (rule 4b).
- Voice: new takes per film, phonetic spelling ("Ah-vee-tor"), checked by ear.
- Mix: VO −16 LUFS, music ducked under VO, master −14/−16 LUFS, true peak ≤ −1 dBTP, subtle film grain (`noise=alls=2:allf=t+u`) on final encode.

## 9. Asset acceptance & retired list
Every standard asset proof (`std.proof()`) renders **one variant per file** under a real CC0 HDRI + a **1:1 close-up material crop**.
- **Retired & moved to `assets/standard/_retired/`:** `fx_airflow`, `fx_waterflow`, `flow_ribbons`.
- **Banned in films:** `asm_avitor_bank` (non-v4 AVITOR), legacy `film/lib/avitor.py`, `dress_plants` fiddle-leaf in close-ups (use Poly Haven CC0 plants via `std.load_polyhaven_blend()`).
- **AVITOR decals:** production loads ONLY real PNGs from `assets/standard/avitor/tex/` (Rule 7b).

## 10. Pre-GPU checklist (copy into the job's commit message)
1. `REQUIRES` complete; `preflight.run_preflight(..., strict=True)` passed locally (0 issues).
2. `light_check.py` passed on lookdev still for every shot (with `--mode stage` only on dark cycloramas).
3. Independent reviewer (not the builder) approved 1080p lookdev stills + 1:1 crops.
4. Active branches checked (no duplicate spend); Modal spend guard set & Dev OK if `> US$2.50`.
