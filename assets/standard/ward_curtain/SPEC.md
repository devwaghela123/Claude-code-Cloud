# ward_curtain: Hospital Cubicle Privacy Curtains & Mobile Screens (Standard Kit asset #80) · v1

Hospital bed privacy cubicle track systems, flame-retardant antimicrobial pleated curtains with top sprinkler mesh panels, and mobile 4-leaf folding partition screens.

Build command:
```bash
cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/ward_curtain/build.py"
```

---

## 1. Variants (roots in `ward_curtain.glb` / `ward_curtain.blend`)

| Root | Variant | Outer Envelope W × D × H (mm) | Tris | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `ceiling_track_antimicrobial` | L-Shaped Ceiling Track Curtain | 2390.0 × 2202.0 × 2700.0 | 14,020 | Corner bed bay L-track with suspended ceiling drop rods, gliders, and mint antimicrobial drape |
| `mobile_folding_screen` | 4-Leaf Mobile Folding Screen | 2517.1 × 535.6 × 1742.5 | 10,732 | Mobile ward partition screen on antistatic castors with washable flame-retardant vinyl panels |
| `u_shaped_privacy_cubicle` | U-Shaped Privacy Cubicle | 2819.5 × 2254.0 × 2700.0 | 9,772 | 3-sided full bed enclosure with closed blue drape, gathered stack, and wall tie-back restraint |

*All 3 variants are co-located in `ward_curtain.blend` and `ward_curtain.glb` at X offsets (0.0 m, 3.5 m, 7.5 m).*

---

## 2. Real Dimensions & Engineering Sources
- **HTM 66 (Cubicle Track Systems) / Silent Gliss 6100M / Marlux Medical:**
  - Extruded aluminium cubicle track profile: 24 × 32 mm rectangular channel hung at 2600 mm AFF from 2900 mm structural ceiling using Ø20 mm stainless steel suspension drop rods and Ø75 mm ceiling escutcheon plates.
  - Smooth 300 mm radius 90° corner bends for continuous low-friction glider travel.
  - Floor clearance: 200 mm bottom hem clearance above floor for mopping and infection control.
- **BS 5867 Part 2 Type C / NFPA 701 (Flame-Retardant Healthcare Curtains):**
  - Upper 410 mm perforated open-weave sprinkler ventilation mesh zone (Z = 2150 to 2560 mm) allowing unobstructed fire sprinkler discharge and HVAC airflow.
- **Mobile Ward Folding Screens (Sunflower Medical / Siddharth):**
  - 4-panel accordion hinged tubular steel frame (each leaf 580 × 1650 mm) with 360° brass pivot hinges and twin 50 mm antistatic swivel castors on stabilizing outrigger feet.

---

## 3. What is Modelled
- **Variant 1 (`ceiling_track_antimicrobial`):**
  - L-shaped white powder-coated aluminium cubicle track with 300 mm radius corner bend, wall anchor bracket, and chrome end stop.
  - 4 stainless steel tubular ceiling suspension drop rods with ceiling flanges and track clamp collars.
  - 36 individual wheeled nylon gliders and chrome suspension hooks spaced along the track path.
  - Volumetric 3 mm thick sinusoidal pleated curtain mesh with dual material zones: opaque pastel mint antimicrobial body and translucent upper sprinkler mesh.
- **Variant 2 (`mobile_folding_screen`):**
  - 4-panel zigzag folding frame in white epoxy-coated Ø25 mm steel tubing set at alternating ±18° stability angles.
  - Opaque white washable flame-retardant vinyl infill panels (540 × 6 × 1580 mm).
  - Heavy-duty brass 360° pivot hinges (3 per leaf joint) and transverse base outriggers with twin Ø50 mm braked antistatic castors.
- **Variant 3 (`u_shaped_privacy_cubicle`):**
  - 3-sided U-shaped cubicle track with dual 300 mm radius bends, wall brackets, and 4 ceiling suspension drop rods.
  - Closed privacy curtain run spanning the right side and front face in clinical pastel blue with top sprinkler mesh band.
  - Drawn-back high-density gathered curtain stack on the left track held neatly by a wall-mounted indigo tie-back strap and stainless steel magnetic anchor disk.

---

## 4. Materials
- **Medical Textiles:** `curtain_antimicrobial_mint` (#A3E4D7, rough 0.65, sheen 0.35), `curtain_antimicrobial_blue` (#90CAF9, rough 0.65, sheen 0.35), `sprinkler_vent_mesh_white` (trans 0.72, rough 0.30), `screen_vinyl_opaque_white` (#F0F4F4).
- **Tracks & Hardware:** `track_extrusion_white` (#F5F7F8, rough 0.22), `drop_rod_stainless` (#D4D8DC, metal 1.0), `nylon_glider_white`, `hinge_pivot_brass` (#D4AF37, metal 1.0), `chrome_hardware`, `rubber_castor_grey`, `curtain_tieback_strap` (#5C6BC0).

---

## 5. Origin & Conventions
- Origin `(0, 0, 0)` at floor level.
- Front faces `-Y`, rear wall anchors at `Y = 0`.
- Metres scale, Z-up.

---

## 6. Performance & Render Benchmarks
- Total triangle count (all 3 variants): **34,524 tris** (Budget: ≤ 80,000 tris).
  - `ceiling_track_antimicrobial`: 14,020 tris
  - `mobile_folding_screen`: 10,732 tris
  - `u_shaped_privacy_cubicle`: 9,772 tris
- File sizes: `ward_curtain.blend` 194 KB (< 25 MB limit), `ward_curtain.glb` 811 KB (< 20 MB limit).
