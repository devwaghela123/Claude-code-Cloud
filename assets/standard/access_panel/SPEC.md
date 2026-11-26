# access_panel: Architectural Access Panels (Standard Kit asset #21) · v1

Wall and ceiling flush access hatches engineered for building inspection and MEP servicing.

Build command:
```bash
cd /tmp && /Users/devwaghela/bpyenv/bin/python /Users/devwaghela/JIVO\ DESK/Claude-code-Cloud/assets/standard/access_panel/build.py
```

---

## 1. Variants (roots in `access_panel.glb` / `access_panel.blend`)

| Root | Variant | Clear Opening W × H (mm) | Outer Envelope W × D × H (mm) | Tris | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `STD_access_panel__beaded_frame` | Beaded Frame | 600 × 600 | 690 × 71 × 660 | 9,564 | Flush seamless plasterboard ceilings & dry-lined walls |
| `STD_access_panel__picture_frame` | Picture Frame | 450 × 450 | 500 × 47 × 500 | 6,396 | Surface-mounted powder-coated architectural inspection panel |
| `STD_access_panel__fire_rated` | Fire Rated | 600 × 600 | 650 × 139 × 650 | 10,104 | 2-Hour fire & acoustic rated ceiling compartment hatch |

*All 3 variants are co-located in `access_panel.blend` and `access_panel.glb` with clear X offsets (-0.85 m, 0.00 m, +0.85 m).*

---

## 2. Real Dimensions & Engineering Sources
- **Profab Access Ltd — 1000 Series & 4000 Series (BS 476: Part 22: 1987 / BS EN 1364-2: 1999):**
  - Structural clear openings: 600 × 600 mm (12.5 mm plasterboard infill) and 450 × 450 mm (metal face).
  - Picture frame flange: 25 mm picture surround with 45° mitred corner joints.
  - Beaded frame: 25 mm perforated dry-wall skim flange with Ø5 mm circular keying perforations at 32 mm pitch.
  - Frame depths: 50 mm (beaded), 45 mm (picture), 75 mm (2-hour fire rated).
- **Ceildoor Products UK — Fire & Acoustic Rated Ceiling Hatches:**
  - 2-Hour fire integrity: 50 mm deep insulated door tray packed with 100 kg/m³ rockwool / mineral wool core.
  - Intumescent seals: 15 × 2 mm graphite expanding fire seal strip plus continuous hollow-bulb acoustic gasket.
  - Europrofile cylinder lock with 3-point shoot-bolt locking mechanism engaging top, bottom, and side frame rebates.
  - Retaining safety scissor stay: Articulated zinc-plated steel stay arm preventing accidental drop on opening.

---

## 3. What is Modelled
- **Variant 1 (`beaded_frame`):**
  - Perforated galvanized skim bead perimeter flange (with authentic punch holes).
  - 12.5 mm Gyproc plasterboard door leaf inset with feathered joint tape reveal.
  - Dual concealed touch push-latches (press to open / push to lock) in frame rebate.
  - Concealed stainless steel pivot pins allowing leaf removal.
  - Aircraft braided steel safety retaining cable with quick-release carabiner.
  - Rear Z-channel mounting lugs with screw holes.
- **Variant 2 (`picture_frame`):**
  - 25 mm visible picture frame profile in RAL 9010 white powder coat with mitred corners.
  - Flush 1.2 mm zintec steel door leaf with 15 mm return folds.
  - Square budget key lock with chrome outer escutcheon, black inner sleeve, and 7 mm square socket.
  - Reverse rotating steel cam latch tongue and continuous piano hinge knuckles.
  - Internal hat-channel door stiffener and closed-cell acoustic foam perimeter rebate gasket.
- **Variant 3 (`fire_rated`):**
  - Heavy 1.5 mm structural steel frame (75 mm depth).
  - 50 mm deep double-walled door pan with dense mineral wool acoustic insulation core.
  - Perimeter intumescent graphite fire seal strip and hollow-bulb acoustic smoke gasket.
  - Europrofile key cylinder lock with rotating brass barrel and 3-point locking shoot-bolt rods.
  - Articulated zinc-plated steel safety scissor retaining arm with pivot pin.
  - Embossed metal certification data plate on reverse leaf ("2-HR FIRE RATED BS EN 1364-2").

---

## 4. Materials
- **Frames & Panels:** `std_ap_powder_white` (RAL 9010 white, rough 0.30) & `std_ap_powder_warm` (RAL 9002 off-white).
- **Beaded Flanges & Chassis:** `std.M("galvanized")` hot-dip spangle sheet metal.
- **Plasterboard Face:** `std_ap_gypsum_face` (#F3F2ED warm plasterboard).
- **Insulation Core:** `std_ap_mineral_wool` (#B6A275 dense fibrous rockwool).
- **Fire Seals:** `std_ap_graphite_seal` (#1C1C1F intumescent graphite) & `std.M("rubber")`.
- **Hardware & Fasteners:** `std.M("stainless")`, `std.M("chrome")`, `std.M("steel_brushed")`, `std.M("brass")`.

---

## 5. Origin & Conventions
- Origin `(0, 0, 0)` is at the bottom centre of the frame.
- Front finished face is at `Y = 0` facing `-Y` into the room.
- Body and plenum frame extend into `+Y` (into ceiling / wall cavity).
- Metres scale, Z-up.

---

## 6. Performance & Render Benchmarks
- Total triangle count (all 3 variants): 26,064 tris (Hero limit: ≤ 250k; Small parts limit: ≤ 20k).
  - Beaded frame: 9,564 tris
  - Picture frame: 6,396 tris
  - Fire rated: 10,104 tris
- Render time: 26.5 s per 720p frame on Apple Silicon local CPU (Cycles, 48 spp, AgX color transform, total 100.97 s for 3-view 2160x720 sheet).
- Memory / File size: `.blend` file 167 KB compressed (limit: < 25 MB). `.glb` file 570 KB.
