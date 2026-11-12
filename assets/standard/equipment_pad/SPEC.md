# equipment_pad: Vibration-Isolated Equipment Plinths & Dunnage (Standard Kit asset #23) · v1

Outdoor equipment mounting plinths and elevated structural dunnage engineered for mechanical vibration isolation and acoustic decoupling of condensing units, hydronic heat pumps (AVITOR 5 TR), and air-cooled chillers.

Build command:
```bash
cd /tmp && /Users/devwaghela/bpyenv/bin/python /Users/devwaghela/JIVO\ DESK/Claude-code-Cloud/assets/standard/equipment_pad/build.py
```

---

## 1. Variants (roots in `equipment_pad.glb` / `equipment_pad.blend`)

| Root | Variant | Plinth / Frame Footprint W × D (mm) | Outer Envelope W × D × H (mm) | Tris | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `STD_equipment_pad__roof_plinth` | Roof Plinth | 1,250 × 680 × 100 | 1,500 × 900 × 344 | 17,624 | Rooftop cast concrete slab with open spring mounts |
| `STD_equipment_pad__yard_pad` | Yard Pad | 1,350 × 750 × 150 | 1,750 × 1,150 × 208 | 9,704 | Ground utility yard plinth with waffle neoprene & gravel |
| `STD_equipment_pad__steel_dunnage` | Steel Dunnage | 1,400 × 800 × 450 | 1,400 × 840 × 722 | 22,336 | Elevated structural W-beam frame with seismic springs |

*All 3 variants are co-located in `equipment_pad.blend` and `equipment_pad.glb` with clear X offsets (-1.80 m, 0.00 m, +1.80 m).*

---

## 2. Real Dimensions & Engineering Sources
- **Mason Industries Vibration Isolation Engineering Standards:**
  - **SLF Open Spring Mounts:** 25 mm (1.0 inch) nominal static deflection, high-tensile alloy steel helical spring (wire Ø12 mm, coil OD 62 mm), ductile iron baseplate (120 × 80 × 12 mm), ribbed neoprene friction pad, and ductile iron load cup with neoprene acoustic isolation bushing.
  - **SLR Seismic Restrained Mounts:** Welded heavy structural steel box housing with vertical and lateral seismic/wind uplift restraint stops, internal high-deflection spring, and M14 levelling stud.
  - **Super W Waffle Neoprene Pads:** 100 × 100 × 20 mm thick molded neoprene, 50 Durometer Shore A, dual-sided square waffle suction grid preventing acoustic flanking transmission.
- **ASHRAE HVAC Applications Handbook (Chapter 48: Sound and Vibration Control):**
  - Minimum inertia plinth thickness: 100 mm reinforced concrete for equipment up to 5 TR.
  - Clear working elevation for rooftop dunnage: ≥ 450 mm above finished roof membrane for waterproof inspection, re-coating, and underside MEP pipe trapeze routing.
- **AISC Steel Construction Manual & CPWD High-Rise Standards:**
  - W6x9 / HEA 100 structural wide-flange beams (100 mm depth, 100 mm flange width, hot-dip galvanized finish).
  - Column pedestal legs: SHS 80 × 80 × 5 mm structural steel tube with 160 × 160 × 12 mm baseplates and 4 M16 anchor bolts each.
  - Equipment mounting channels: Galvanized C-channels 75 × 40 mm.

---

## 3. What is Modelled
- **Variant 1 (`roof_plinth`):**
  - Structural reinforced concrete roof deck slab (1,500 × 900 × 60 mm).
  - 4 mm APP torch-on bituminous waterproofing membrane with heat-welded lap seam.
  - Cast-in-place C30 reinforced concrete inertia plinth (1,250 × 680 × 100 mm) with 20 mm 45° chamfered top edges.
  - 4 Mason Industries SLF open spring isolators:
    - Cast ductile iron baseplates with M12 galvanized expansion anchors.
    - True 3D helical open springs (yellow epoxy powder-coat).
    - Upper load cups with neoprene acoustic isolation cups.
    - M12 threaded levelling studs with dual locknuts.
  - Dual parallel galvanized steel equipment mounting C-channels spanning across the spring mounts.
- **Variant 2 (`yard_pad`):**
  - Surrounding pea-gravel drainage border: 150 mm wide washed river gravel trench (1,650 × 1,050 mm) retained by 100 × 50 mm treated timber curbs.
  - Monolithic cast concrete utility plinth (1,350 × 750 × 150 mm above grade) with 25 mm chamfered curbs and 1:100 drainage slope.
  - 4 Mason Industries Super W waffle neoprene anti-vibration isolation pads (100 × 100 × 20 mm) with cross-ribbed waffle suction pattern.
  - Galvanized equipment foot load spreader plates with stainless M10 anchor studs and neoprene acoustic isolation collars.
  - Solid brass corner earthing / grounding terminal lug with green/yellow braided copper bond cable.
- **Variant 3 (`steel_dunnage`):**
  - Structural elevated dunnage frame elevated 450 mm above roof level.
  - Main W6x9 / HEA 100 wide-flange longitudinal beams (hot-dip galvanized finish with spangle).
  - Transverse PFC 100x50 mm cross-beams with bolted connection gusset angles.
  - Diagonal structural angle iron cross-bracing (L40x40x4 mm) for seismic/wind stability.
  - 4 SHS 80x80 mm column pedestal legs on concrete roof pedestals with baseplates and M16 anchor bolts.
  - 4 Seismic-rated restrained spring mounts (SLR class) with heavy red structural steel vertical limit stop housings and internal springs.
  - Underside Unistrut P1000 trapeze channel with M10 drop rods for MEP riser pipe clearance.

---

## 4. Materials
- **Concrete:** `std_ep_concrete_plinth` (#8C8A85), `std_ep_concrete_deck` (#75736E).
- **Waterproofing & Site:** `std_ep_roof_membrane` (#28292B), `std_ep_pea_gravel` (#98948E), `std_ep_timber_curb`.
- **Structural Steel & Metals:** `std.M("galvanized")` hot-dip spangle, `std.M("steel_brushed")`, `std_ep_steel_cast`.
- **Springs & Seismic Housings:** `std_ep_spring_yellow` (#F5B800) & `std_ep_seismic_red` (#C62828).
- **Isolation Rubbers:** `std_ep_neoprene_cup` (#161718), `std_ep_neoprene_waffle` (#1C1D1F), `std.M("rubber")`.
- **Hardware & Electrical:** `std.M("stainless")`, `std.M("brass")`, `std_ep_earth_wire` (#4CAF50).

---

## 5. Origin & Conventions
- Origin `(0, 0, 0)` is at the bottom centre of each assembly.
- Front faces `-Y`, Z is up.
- Equipment mounting footprint: 840 mm W × 400 mm D (centered on isolator centers at `x = ±0.420 m, y = ±0.200 m`), matching standard outdoor units including the AVITOR 5 TR base skid.
- Metres scale, real-world metric dimensions.

---

## 6. Performance & Render Benchmarks
- Total triangle count (all 3 variants): 49,664 tris (Hero limit: ≤ 250k; Secondary unit limit: ≤ 80k each).
  - Roof plinth: 17,624 tris
  - Yard pad: 9,704 tris
  - Steel dunnage: 22,336 tris
- Render time: 24.8 s per 720p frame on Apple Silicon local CPU (Cycles, 48 spp, AgX color transform, total 74.56 s for 3-view 2160x720 contact sheet).
- Memory / File size: `.blend` file 186 KB compressed (limit: < 25 MB). `.glb` file 1.05 MB.
