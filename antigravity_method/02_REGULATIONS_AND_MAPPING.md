# 02 — Historical Proposal: Regulations & Mapping (Superseded 2026-11-26)

> **Merged into repo standards (2026-11-26):** These proposals have now been integrated into `CLAUDE.md`, `docs/QUALITY_STANDARD.md`, `docs/TECHNICALS.md`, `docs/INSPECTION.md`, `assets/standard/README.md`, and the canonical method record in **`docs/method/`**.
> Note: NM-7 dark-stage exception is now enforced in `film/tools/light_check.py --mode stage`; NM-8 (delivery frame rate) is **NOT** a settled rule and remains an **Open Decision for Dev** in `docs/method/README.md`.

---

## Part A — Existing Repo Regulations Used & Honored (Compliance Matrix)

| Existing Rule & Source | Requirement | How We Honored It | Status |
| :--- | :--- | :--- | :---: |
| **`CLAUDE.md` Rule 7b (AVITOR 1:1 Lock)** | Use only `STD_avitor__5tr_closed` from `assets/standard/avitor/build.py` at 1:1 scale, never restyled or resized | Imported and executed `avitor/build.py:build_unit(5, "closed")` unmodified (only patched Blender 4.2 `use_nodes` + redirected missing slim-branch decal PNGs to exact extracted `proof.jpg` marks) | **100% Honored** |
| **`CLAUDE.md` / `TECHNICALS.md` Rule 7 (`mep.py` Pipe Gate)** | All pipes routed strictly via `film/lib/mep.py`; `mep.check()` must pass with 0 problems | Routed all 5 runs (CHW S/R, HW to/from tank, DHW to house), 10 ports, 7 supports, 3 brass ball valves, and 3 wall sleeves through `film/lib/mep.py`. Verified **`MEP CHECK: 5 runs, 10 ports, 7 supports, 0 problems`** | **100% Honored** |
| **`QUALITY_STANDARD.md` Rules 3 & 3b (Unobstructed Hero)** | Hero subject unobstructed; brand wordmark & fan guard clearly legible | Removed timber prison bars from in front of AVITOR; moved Burma-teak louver screen gracefully to the right side so 100% of AVITOR + logo + `hw_tank` read cleanly | **100% Honored** |
| **`QUALITY_STANDARD.md` Rule 5b / `TECHNICALS.md` §5 (Light & Highlight Control)** | Motivated light sources, real-sized practicals, mirrors `metallic=1 / rough<=0.03`, glass `IOR 1.45–1.52`, water `IOR 1.33`, no blown-out hero highlights | Used real recessed IES downlights, ceramic lamp, backlit mirrors, sconce, and shadow-transparent glass (`IOR 1.52`), mirror (`rough=0.004`), water (`IOR 1.333`). AVITOR court measured **`0.00%` clipped** (vs. `17.66%` in Enrich v4) | **100% Honored** |
| **`TECHNICALS.md` §6 (Physical Effects, Never Neon Tubes)** | Never use `fx_airflow` v1 neon tubes; real water `IOR 1.33`; low-density steam; volumetric air only after lookdev approval | Retired all 2D painted ovals/dots and neon tubes; implemented lookdev-approved Coandă volume mist (`cassette_4way`), shader-driven `mep.py` directional pipe waves, and real `IOR 1.333` shower streams + rising steam | **100% Honored** |
| **`TECHNICALS.md` §0 & §1 (Local CPU \$0 Preflight & Lookdev First)** | Zero cloud GPU spend before local preflight + visual lookdev check passes | Rendered all drafts, checks, and final `1280×720` showcase stills locally on CPU for **\$0**; caught and fixed 3 major bugs during fast 12-spp audit passes before final renders | **100% Honored** |
| **Hard Constraints (No AI Video/Images, No Pushing to `main`, No Deleting Work)** | Genuine Cycles renders only; separate branch; zero deletions | 100% real Blender 4.2.4 LTS Cycles ray-tracing; pushed exclusively to `antigravity/method-review-2026-11-26` inside isolated `antigravity_method/` folder | **100% Honored** |

---

## Part B — Existing Repo Rules We Flagged as Contradicted or Outdated

| Existing Rule | Problem Found in Phase 1 Audit | Proposed Replacement |
| :--- | :--- | :--- |
| `arch_kit/archkit.py` box projection + dark tint multiplier | Multiplies dark 1K plaster map by `(0.80, 0.76, 0.70)` → `0.18` linear brown cave; zero UVs break Tangent-Space `NormalMap` | Enforce **Rule NM-1** (calibrated linear albedo `0.68–0.74` for plaster) and **Rule NM-2** (real metric UVs + 2K PNG maps) |
| `arch_kit` opaque `kit_glass` | `Principled BSDF(Transmission=1.0)` with `caustics_refractive=False` blocks 100% of window daylight | Enforce **Rule NM-3** (shadow/diffuse-transparent architectural glass + mandatory window `Light Portal`) |
| `film/f05v4/edit_film.py` 2D flow FX (`heat_haze`, `flow`, `cool_air`) | Paints hard red boxes (`+46.4` step), floating off-pipe dots, and blurry blue ovals | Enforce **Rule NM-5** (ban all 2D post-painted flow overlays; require 3D physical/shader/AOV flow) |
| `edit_film.py` FFmpeg `minterpolate` `30 → 60 fps` | Causes jelly-warping on thin vertical teak slats, pipes, and wire fan guards | Enforce **Rule NM-8** (render **native 60 fps** on RTX 4090/5090, OR `30 → 60` via GPU **RIFE v4.x** — never `minterpolate`, never `45 fps`) |
| `TECHNICALS.md` §4 (`Lens 35–85 mm`) | Too tight for real Mumbai bungalow interiors (clips ceiling cassettes & forces camera into walls) | Allow **`23–35 mm` architectural wide lenses** indoors with level vertical horizon (`shift_y` instead of camera pitch tilt); keep `35–85 mm` for product hero & close-ups |
| Self-review by the same agent without numeric gates | Shipped Z-fighting floors, missing bathroom walls, floating nightstands, and `17.66%` clipped AVITOR | Enforce **Rule NM-7** (mandatory fast `check` render + automated `audit_frame()` numeric gate + independent visual inspection before any final GPU run) |

---

## Part C — New Method Regulations (Enforceable Spec)

- **NM-1 — Calibrated Albedo Floor/Ceiling:** Interior walls/ceilings must measure **`0.65–0.76` linear albedo** before lighting; exterior stucco `0.55–0.70`; matte black plastic/metal never `< 0.015` (pure `0.0` kills bounces).
- **NM-2 — Real Metric UVs & Universal Micro-Bevels:** No architectural box may use UV-less `BOX` projection with a `NormalMap`. Every visible architectural edge must carry a `2–8 mm` bevel + `WEIGHTED_NORMAL`.
- **NM-3 — Shadow-Transparent Glass & Window Portals:** Every exterior window and interior glass partition must pass `Is Shadow Ray` and `Is Diffuse Ray` through `Transparent BSDF`, and every exterior window opening must carry an inward-facing `AREA` Light Portal (`cycles.is_portal = True`).
- **NM-4 — Physical Motivated Lighting & IES Normalization:** No invisible giant (`> 0.3 m`) floating ceiling fill planes inside rooms. Recessed downlights and sconces must use physical housing geometry + LM-63 `.ies` profiles with normalized `Strength = 0.0025` (for `1000 cd` peak IES files) and Kelvin temperatures via `ShaderNodeBlackbody` (`2650–3000 K` interior practicals vs. `6000–6800 K` exterior dusk/daylight).
- **NM-5 — Physical 3D Air & Water Flow Only:**
  - Cool air: forward-scattered `Principled Volume` (`Anisotropy >= 0.65`, `Volume Bounces = 0`, `visible_diffuse = False`, `visible_shadow = False`) anchored to actual louver slots + subtle backlit motes.
  - Pipe water: directional comet-tail pulse driven by `mep.py` `flow.U` (`pu`) & `pd` inside the pipe shader (zero off-pipe 2D overlays, 100% occluded by clamps/valves).
  - Shower/tap hot water: refractive `IOR 1.333` falling streams + dark wet surface (`roughness <= 0.14`, `Coat >= 0.8`) + backlit rising steam volume (`Volume Bounces = 0`, `visible_diffuse = False`).
- **NM-6 — Clean Asset Ingestion & Room Enclosure:** Every appended CC0 `.blend` must strip `*stash*`, `_LOD1/_LOD2/_LOD3`, and `geometry_nodes` helper objects and auto-ground `bbox.min.z == ground_z`. Every interior room must enclose all 4 walls + floor + ceiling (zero open sky visible in mirrors).
- **NM-7 — Mandatory Pre-Final Audit Gate (`audit_frame`):** Before any final GPU render, pass a fast `check` pass (`480×270 @ 12 spp`) verifying:
  - `clipped_pct (RGB >= 254)` **`< 1.0%`** (and `0.0%` on AVITOR cabinet)
  - `crushed_pct (luma <= 2)` **`< 2.0%`** (catches Z-fighting black planes immediately)
  - `p50` between `70` and `135` (no dark mud cave, no blown-out washout)
  - `mep.check() == []` on every scene containing pipework
  - Visual inspection of the `check` PNG confirming unobstructed subject, zero floating props, clean reflections.
- **NM-8 — Frame Rate & Cloud GPU Guardrails:** Deliver **`60 fps` native** (or **`30 fps` + GPU RIFE v4.x**); ban FFmpeg `minterpolate` and non-divisor rates like `45 fps`. On rented VM GPU clouds (Vast.ai / RunPod), run **1 Blender process per GPU**, verify `driver >= 575` for RTX 5090, enable `-nooverwrite` checkpointing, and enforce an automatic `EXIT` trap that destroys the instance on finish or error.
