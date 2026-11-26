# fx_waterflow: UV-Driven Water Flow Pulse Shaders & MEP AOV Pipe Loops (Standard Kit asset #132) · v1

UV-driven directional water flow pulse shaders (`FX_waterflow_chw_7c_supply`, `FX_waterflow_chw_12c_return`, `FX_waterflow_hw_60c_supply`, `FX_waterflow_hw_45c_return`) and routed insulated pipe assemblies engineered for direct compatibility with `film/lib/mep.py` network UV maps (`flow`: U = distance in metres, V = circumferential 0..1) and compositor AOV outputs (`pu`, `pk`, `pd`).

Build command:
```bash
cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/fx_waterflow/build.py"
```

---

## 1. Variants (roots in `fx_waterflow.glb` / `fx_waterflow.blend`)

| Root | Variant | Outer Envelope W × D × H (mm) | Tris | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `STD_fx_waterflow__chilled_water_7c_supply_pulse` | 7 °C Chilled Water Supply Pulse | 1620.0 × 642.5 × 1403.0 | 11,328 | Cobalt-blue insulated DN50 pipe cutaway with luminous cyan-blue (`#00F5FF`) directional chevrons and `pd = +1`, `pk = (0, 0, 1)` AOVs |
| `STD_fx_waterflow__hot_water_60c_recovery_pulse` | 60 °C Hot Water Recovery Pulse | 1620.0 × 642.5 × 1403.0 | 12,204 | Crimson-red insulated DN50 pipe cutaway with glowing amber-red (`#FFAB00`) thermal recovery pulses and `pd = +1`, `pk = (1, 0, 0)` AOVs |
| `STD_fx_waterflow__dual_header_counterflow_manifold` | Dual-Header Counterflow Manifold | 2040.0 × 780.0 × 1551.0 | 14,408 | 4-header bidirectional supply & return manifold skid demonstrating simultaneous counterflow pulses (`+X` supply / `-X` return) and AOV diagnostic panel |

*All 3 variants are co-located in `fx_waterflow.blend` and `fx_waterflow.glb` at X offsets (0.0 m, 2.2 m, 4.6 m).*

---

## 2. Real Dimensions, MEP UV Mapping & AOV Specification
- **MEP Swept Pipe & Insulation Dimensions (IS 1239 / ASTM A53 & Armaflex Class O Nitrile Foam):**
  - Loop variants (`chilled_water_7c_supply_pulse`, `hot_water_60c_recovery_pulse`): DN50 (60.3 mm OD / 80 mm flow visualization core) + 32 mm closed-cell nitrile insulation with 180° front cutaway window (total outer Ø124 mm) mounted on 41 × 41 mm Unistrut galvanized frames.
  - Manifold variant (`dual_header_counterflow_manifold`): Four horizontal headers at Z = 350, 680, 1050, 1380 mm with 4 vertical zone branch risers, stainless ANSI B16.5 flanges, brass union ball valves, and inline sight-glass flowmeters.
- **`film/lib/mep.py` Shader & Compositor AOV Contract:**
  - Every swept pipe mesh carries the `flow` UV layer where `U` = cumulative distance along the pipe network in metres and `V` = `[0..1]` around the circumference.
  - Each shader includes an animatable `flow_phase_offset` Value node (`ShaderNodeValue`) combined with a `PINGPONG(V, 0.5)` chevron wave distortion and `FRACT` sawtooth ramp to drive traveling directional pulses without re-meshing.
  - Each shader writes the three standard MEP View Layer AOVs via `ShaderNodeOutputAOV`:
    - `pu` (`VALUE`): Network arc-length distance `U` in metres from the AVITOR outdoor unit.
    - `pk` (`COLOR`): Circuit kind coverage — Hot `(1, 0, 0)`, Gas `(0, 1, 0)`, Cold `(0, 0, 1)`.
    - `pd` (`VALUE`): Flow direction sign — `+1.0` for Supply (`S`, away from machine), `-1.0` for Return (`R`, towards machine).

---

## 3. What is Modelled
- **Variant 1 (`chilled_water_7c_supply_pulse`):**
  - Serpentine routed DN50 loop on a galvanized Unistrut floor stand with cobalt-blue outer cladding (`cladding_cobalt_blue`) cut open along the front `-Y` face.
  - Inner UV-pulsing core (`FX_waterflow_chw_7c_supply`) + 3D luminous cyan directional chevron rings (`fx_chevron_cyan_7c`), brass isolation ball valve with cyan lever, sight-glass ultrasonic flowmeter, stainless end flanges, and `PORT_chw_supply_1` / `PORT_chw_supply_2` empties.
- **Variant 2 (`hot_water_60c_recovery_pulse`):**
  - Serpentine routed DN50 heat-recovery loop with crimson-red outer jacket (`cladding_crimson_red`) cut open along the front `-Y` face.
  - Inner UV-pulsing core (`FX_waterflow_hw_60c_supply`) + 3D luminous amber-gold directional chevrons (`fx_chevron_amber_60c`), brass union ball valve, inline sight-glass flowmeter, brass flanges, and `PORT_hw_supply_1` / `PORT_hw_supply_2` empties.
- **Variant 3 (`dual_header_counterflow_manifold`):**
  - 4-tier horizontal manifold (7 °C CHW Supply `pd:+1`, 12 °C CHW Return `pd:-1`, 60 °C HW Supply `pd:+1`, 45 °C HW Return `pd:-1`) with 4 vertical tee-branch risers and front AOV diagnostic legend (`pu(m) pk(RGB) pd(+1/-1)`).

---

## 4. Materials
- **UV Waterflow Pulse Shaders:** `FX_waterflow_chw_7c_supply`, `FX_waterflow_chw_12c_return`, `FX_waterflow_hw_60c_supply`, `FX_waterflow_hw_45c_return`.
- **Luminous Chevron Accents:** `fx_chevron_cyan_7c` (emis #00E5FF, strength 5.5), `fx_chevron_ice_12c` (emis #40C4FF), `fx_chevron_amber_60c` (emis #FF9100, strength 5.5), `fx_chevron_red_45c` (emis #FF1744).
- **Cladding & Hardware:** `cladding_cobalt_blue` (#0D47A1), `cladding_crimson_red` (#B71C1C), `cutaway_edge_cyan`, `cutaway_edge_amber`, `std_galvanized`, `std_stainless`, `std_brass`, `std_glass`.

---

## 5. Origin & Conventions
- Origin `(0, 0, 0)` at floor level.
- Front cutaway windows, flowmeters, and AOV legends face `-Y`.
- Metres scale, Z-up.

---

## 6. Performance & Render Benchmarks
- Total triangle count (all 3 variants): **37,940 tris** (Budget: ≤ 80,000 tris).
  - `STD_fx_waterflow__chilled_water_7c_supply_pulse`: 11,328 tris
  - `STD_fx_waterflow__hot_water_60c_recovery_pulse`: 12,204 tris
  - `STD_fx_waterflow__dual_header_counterflow_manifold`: 14,408 tris
- File sizes: `fx_waterflow.blend` = 226 KB (< 25 MB limit), `fx_waterflow.glb` = 1.1 MB (< 20 MB limit).
