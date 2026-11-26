# asm_avitor_yard: Pre-Connected AVITOR Service Yard System Assemblies (Standard Kit asset #116) · v1

Drop-in pre-connected exterior service yard system assemblies integrating the AVITOR outdoor hydronic unit (`avitor`), hot-water storage tank (`hw_tank`), concrete/steel vibration-isolated plinth (`equipment_pad`), louvred plantroom service door & acoustic screen (`service_door`), and complete CHW/HW valve, gauge, Y-strainer, and manifold trim entering building wall sleeves.

Build command:
```bash
cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/asm_avitor_yard/build.py"
```

---

## 1. Variants (roots in `asm_avitor_yard.glb` / `asm_avitor_yard.blend`)

| Root | Variant | Plinth / Skid Footprint W × D (mm) | Outer Envelope W × D × H (mm) | Tris | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `STD_asm_avitor_yard__standard_5tr_300l_yard` | Standard 5 TR + 300 L Yard | 2,800 × 1,250 × 160 | 3,100 × 1,550 × 2,350 | 25,304 | Standard villa / light-commercial exterior service yard |
| `STD_asm_avitor_yard__compact_3tr_corner_nook` | Compact 3 TR Corner Nook | 2,350 × 1,450 × 140 | 2,390 × 1,490 × 2,433 | 23,552 | Residential L-shaped masonry corner nook with screen |
| `STD_asm_avitor_yard__heavy_8tr_500l_commercial_pad` | Heavy 8 TR + 500 L Commercial Pad | 3,200 × 1,350 × 220 | 3,200 × 1,430 × 2,450 | 24,852 | Commercial I-beam skid with twin pumps & manifold |

*All 3 variants are co-located in `asm_avitor_yard.blend` and `asm_avitor_yard.glb` with clear X offsets (-3.60 m, 0.00 m, +3.60 m). Total combined triangles: **73,708 tris** (≤ 80,000 tris budget).*

---

## 2. Real Dimensions & Engineering Sources
- **Linked Standard Kit Sub-Assemblies:**
  - `avitor`: 3 TR (990 × 460 × 1,100 mm), 5 TR (990 × 460 × 1,450 mm), and 8 TR (1,250 × 460 × 1,820 mm) outdoor hydronic units with circular slotted left-half fan grille (`FX = -0.095 / -0.115 / -0.135 m`) and left-side BSP unions (`CHW = 0.37 H`, `HW = 0.22 H`).
  - `hw_tank`: 300 L (Ø620 × 1,640 mm) and 500 L (Ø750 × 1,740 mm) insulated hot water tanks with red identification band, dial T/P gauge, top hot-water outlet boss, and T&P relief blow-down pipe.
  - `equipment_pad`: Reinforced concrete inertia plinth (160 mm thick) with Mason Industries Super W waffle neoprene pads and pea-gravel drainage border; W6x9 / HEA 140 hot-dip galvanized structural steel I-beam skid on concrete pedestals with seismic mounts.
  - `service_door`: 900 × 2,100 mm single-leaf galvanized chevron-louvred plantroom service door and dark-bronze acoustic louvred yard screen fence.
- **ASHRAE HVAC Systems & Equipment Handbook (Hydronic Trim & Wall Penetrations):**
  - Full-bore brass isolation ball valves with red/blue quarter-turn lever handles, Ø56 mm stainless dial pressure gauges, and forged brass inline Y-strainers on return lines.
  - Twin cast-iron vertical inline circulation pumps (duty/standby), Ø370 × 640 mm red diaphragm expansion vessel on tripod stand, and DN80 stainless steel flanged manifold headers with wafer butterfly valves.
  - Intumescent red firestop wall sleeves at all building wall pipe penetrations.

---

## 3. What is Modelled
- **Variant 1 (`standard_5tr_300l_yard`):**
  - AVITOR 5 TR unit + 300 L hot water tank mounted on a reinforced concrete plinth with waffle neoprene vibration pads and pea-gravel border.
  - Pre-connected insulated hot water loop (red jacket) and chilled water loop (blue jacket) with brass isolation ball valves, dial pressure gauges, and inline Y-strainers entering rear building wall firestop sleeves.
  - Weatherproof IP65 yellow/red rotary electrical isolator switch with galvanized EMT conduit connected to the AVITOR power gland, adjacent to a galvanized louvred steel service door.
- **Variant 2 (`compact_3tr_corner_nook`):**
  - Compact AVITOR 3 TR unit + 300 L tank tucked into an L-shaped exterior masonry service yard corner with concrete wall copings.
  - Dark architectural bronze acoustic louvred screen fence along the front-left and right perimeters.
  - Galvanized Unistrut overhead pipe bridge carrying the insulated CHW and HW lines cleanly into the rear masonry wall.
- **Variant 3 (`heavy_8tr_500l_commercial_pad`):**
  - High-capacity AVITOR 8 TR unit + 500 L hot water tank mounted on a hot-dip galvanized structural steel I-beam skid frame with 6 concrete pedestals and seismic mounts.
  - Twin duty/standby cast-iron inline circulation pumps, red diaphragm expansion vessel, and dual horizontal stainless steel flanged manifold headers with butterfly valves entering the plantroom wall.

---

## 4. Connection Ports
Root-parented empties with local `-Z` pointing along the pipe departure direction into the building:
- `PORT_chw_supply_1`, `PORT_chw_return_1`, `PORT_hw_supply_1`, `PORT_cold_in_1`, `PORT_power_1`.

---

## 5. Materials & Conventions
- Uses standard kit palette (`std.M("powder_coat")`, `std.M("galvanized")`, `std.M("jacket_blue")`, `std.M("jacket_red")`, `std.M("brass")`, `std.M("stainless")`) plus architectural concrete, masonry, cast-iron pump, and expansion vessel finishes.
- Origin `(0, 0, 0)` at ground/plinth bottom centre per variant. Front faces `-Y`, Z is up.
