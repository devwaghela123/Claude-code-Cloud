# office_workstation: Commercial Bench Cluster, Executive Veneer Suite & Sit-Stand Desk (Standard Kit asset #82) · v1

Commercial office benching systems with acoustic PET screens, executive American walnut veneer L-desk suites, and dual-motor electric sit-stand workstations.

Build command:
```bash
cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/office_workstation/build.py"
```

---

## 1. Variants (roots in `office_workstation.glb` / `office_workstation.blend`)

| Root | Variant | Outer Envelope W × D × H (mm) | Tris | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `STD_office_workstation__benching_4person_acoustic` | 4-Person Acoustic Bench Cluster | 2794.0 × 2480.0 × 1195.0 | 20,512 | 4-person face-to-face bench with O-leg frame, PET acoustic divider, cable troughs, 4 mesh chairs, and 4 dual-monitor arms |
| `STD_office_workstation__executive_l_desk_veneer` | Executive L-Desk Walnut Suite | 2200.0 × 1925.0 × 1225.0 | 6,192 | American walnut chamfered L-desk with return credenza, brass hardware, leather pad, 34" ultrawide monitor, and cognac leather chair |
| `STD_office_workstation__height_adjustable_sit_stand` | Dual-Motor Electric Sit-Stand Desk | 1600.0 × 1234.6 × 1448.3 | 5,416 | 3-stage telescopic T-leg desk at 980 mm height with white oak top, OLED memory paddle, CPU tower cradle, and active balance stool |

*All 3 variants are co-located in `office_workstation.blend` and `office_workstation.glb` at X offsets (0.0 m, 3.8 m, 6.8 m).*

---

## 2. Real Dimensions & Engineering Sources
- **BIFMA X5.5 / Herman Miller Layout Studio / Steelcase Migration SE:**
  - 4-person benching footprint: 2800 × 1600 mm desk core (two 1400 × 755 mm worktops per side with central 90 mm cable/screen spine gap, 750 mm desk height; 2480 mm overall depth including chairs).
  - Central pinnable 28 mm recycled PET felt acoustic screen extending to 1150 mm AFF with transverse cross-baffle fin.
- **Geiger / Knoll Studio Executive Veneer Casegoods:**
  - 2200 × 950 × 750 mm primary desk with 45° chamfered knife-edge profile, architectural modesty panel with recessed brushed brass reveal, and 1800 × 580 × 660 mm return storage credenza.
- **Linak DL6 / Steelcase Ology Dual-Motor Sit-Stand Desk:**
  - 1600 × 800 × 28 mm solid white oak top on 3-stage telescopic rectangular lifting columns (650–1250 mm stroke, posed at 980 mm standing-perch height) with programmable 4-preset digital OLED memory paddle.

---

## 3. What is Modelled
- **Variant 1 (`benching_4person_acoustic`):**
  - 3 closed-loop powder-coated anthracite steel O-leg portal frames (with recessed central shared leg for knee clearance) and twin longitudinal under-desk structural beams.
  - Folded steel dual-sided central cable management trough, articulated vertical floor-to-trough cable umbilical spine, and 4 brushed aluminium flip-top desktop power hatches.
  - Central longitudinal and transverse recycled PET acoustic privacy screens with steel desk clamps.
  - 4 dual-monitor post arms (8 × 24" slim-bezel displays, keyboards, and mice) and 4 ergonomic 5-star mesh task chairs with synchro-tilt mechanisms, 3D armrests, and lumbar bands.
- **Variant 2 (`executive_l_desk_veneer`):**
  - Chamfered American walnut veneer main desktop, slab left gable leg with brushed brass floor sabot, and floating modesty panel with brass reveal strip.
  - Integrated return credenza featuring a brushed brass bridge riser, 3-drawer pedestal stack, and twin hinged storage cabinets with brass pulls.
  - Stitched black saddle-leather desk blotter pad, brushed brass cable grommet, 34" ultrawide monitor on brass stand, and high-back cognac leather executive chair with walnut rear shell and polished aluminium 5-star base.
- **Variant 3 (`height_adjustable_sit_stand`):**
  - Dual 3-stage white powder-coated telescopic T-leg columns, bevelled steel feet, twin expandable crossbars, and central motor controller box.
  - 1600 × 800 mm natural white oak top with front-right sloped digital memory controller paddle and cyan OLED height display.
  - Under-desk steel cable tray, suspended swivel CPU holder carrying a workstation mid-tower PC, single gas-spring monitor arm with 27" 4K display, and tilted terracotta active balance perching stool.

---

## 4. Materials
- **Timber & Surfaces:** `melamine_arctic_white` (#F3F4F6), `natural_white_oak` (#C8A97E), `american_walnut_veneer` (#4A3222, coat 0.25), `walnut_chamfer_grain` (#362216).
- **Metals:** `steel_powder_anthracite` (#26292E), `steel_powder_white` (#ECEEF0), `aluminium_polished` (#D4D8DC, metal 1.0), `brushed_brass_hardware` (#C5A059, metal 1.0), `std_chrome`.
- **Textiles & Leather:** `pet_acoustic_felt_grey` (#6C7A80, rough 0.85), `ergo_mesh_charcoal`, `seat_fabric_slate`, `executive_leather_cognac` (#6E3B23), `saddle_leather_pad_black`, `balance_stool_terracotta` (#B85D43).
- **Electronics:** `monitor_bezel_matte`, `lcd_screen_workspace` (emissive #1E4E79), `oled_height_readout` (emissive #00E5FF).

---

## 5. Origin & Conventions
- Origin `(0, 0, 0)` at floor centre per variant.
- Primary visitor/front elevation faces `-Y`.
- Metres scale, Z-up.

---

## 6. Performance & Render Benchmarks
- Total triangle count (all 3 variants): **32,120 tris** (Budget: ≤ 80,000 tris).
  - `benching_4person_acoustic`: 20,512 tris
  - `executive_l_desk_veneer`: 6,192 tris
  - `height_adjustable_sit_stand`: 5,416 tris
- Render time: 64.14 s for 3-view 2160×720 studio contact sheet on Apple Silicon CPU (Cycles, 48 spp, AgX).
