# hvac_shaft: High-Rise HVAC Service Shaft & Ledge (Standard Kit asset #22) · v1

Architectural high-rise building service ledge and enclosure engineered specifically to house the AVITOR 5 TR outdoor hydronic unit in its home position with exterior louvres directly facing the fan discharge, maintenance access door, and vertical rising MEP lines.

Build command:
```bash
cd /tmp && /Users/devwaghela/bpyenv/bin/python /Users/devwaghela/JIVO\ DESK/Claude-code-Cloud/assets/standard/hvac_shaft/build.py
```

---

## 1. Variants (roots in `hvac_shaft.glb` / `hvac_shaft.blend`)

| Root | Variant | Clear Interior W × D × H (mm) | Outer Envelope W × D × H (mm) | Tris | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `STD_hvac_shaft__precast_concrete` | Precast Concrete Ledge | 1,650 × 1,150 × 2,600 | 1,950 × 1,626 × 2,900 | 23,180 | High-rise residential cantilever balcony / ledge |
| `STD_hvac_shaft__aluminium_louvre` | Full-Height Aerofoil Louvre | 1,700 × 1,200 × 2,600 | 1,860 × 1,360 × 2,680 | 28,252 | Architectural commercial & luxury facade enclosure |
| `STD_hvac_shaft__steel_grating` | Industrial Plant Deck | 1,700 × 1,200 × 2,600 | 1,830 × 1,360 × 2,600 | 31,684 | Rooftop plant deck & industrial MEP services shaft |

*All 3 variants are co-located in `hvac_shaft.blend` and `hvac_shaft.glb` with clear X offsets (-2.40 m, 0.00 m, +2.40 m).*

---

## 2. Real Dimensions & Engineering Sources
- **AVITOR 5 TR Hydronic Unit (Slide 10 Deck & SPEC.md):**
  - Physical machine footprint: 990 W × 460 D × 1,450 H mm.
  - Front fan aperture: Ø472 mm centered at `FX = -0.115 m` in the upper half (`z = 1.05 m`).
  - Left-hand nozzle block: Chilled water supply & return (`z = 0.470 m`), hot water supply & return (`z = 0.279 m`), drain (`z = 0.010 m`).
- **CPWD & National Building Code (NBC India 2016) AC Ledge Guidelines:**
  - Clear working width: ≥ 1,600 mm (permitting 990 mm machine + 350 mm pipe riser envelope + 250 mm maintenance access).
  - Clear service depth: ≥ 1,100 mm (permitting 460 mm machine + 250 mm rear coil airflow clearance + 400 mm front discharge walkway).
  - Clear floor-to-ceiling height: 2,600 mm (permitting 1,450 mm unit + cantilever drop beam + ceiling penetration firestop collars).
  - Cantilever floor slab: 150 mm reinforced precast concrete with 100 mm upturn waterproof curb and drip mould.
- **Colt International Storm & Aerofoil Louvres (Universal Louvre 1UL & 2UL Series):**
  - Storm louvre blade pitch: 75 mm Z-profile blades with 45° drainage slope.
  - Aerofoil louvre blade pitch: 85 mm curved aerodynamic extruded blades with 55% free airflow area.
  - Stainless steel insect screen: 18 × 16 mesh (0.9 mm wire diameter).
- **Fisher & Ludlow 19-W-4 Industrial Bar Grating:**
  - 32 × 5 mm galvanized steel bearing bars at 30 mm pitch; twisted square cross rods at 100 mm pitch.
  - Perimeter structural curbs: ISMC 150 mm hot-dip galvanized steel channels.
  - Safety handrail: Ø42 mm tubular posts, top rail at 1,100 mm, mid rail at 550 mm, 150 mm continuous steel kickplate.

---

## 3. What is Modelled (AVITOR Home Fit & Integration)
- **Genuine AVITOR 5 TR Unit in Home Position:**
  - Fully modelled AVITOR 5 TR outdoor hydronic unit sitting inside each shaft variant on vibration-isolated mounting rails.
  - Warm grey powder-coat cabinet, horizontal seam at 0.45 H, circular slotted fan grille bezel facing directly towards the front exterior louvres.
  - Full-width finned air coil with expanded mesh guard on the rear face with 200 mm clearance to rear wall.
  - Left panel nozzles connected via branch piping into the rising MEP lines.
- **Vertical MEP Riser Stack (4 continuous pipes rising floor to ceiling):**
  - 1. Chilled Water Supply: 2" / Ø60 mm blue jacketed insulated steel pipe.
  - 2. Chilled Water Return: 2" / Ø60 mm blue jacketed insulated steel pipe.
  - 3. Condensate Drain: Ø40 mm UPVC grey drainage stack with connection from unit drain pan.
  - 4. Electrical Power: Ø25 mm galvanized EMT conduit with IP65 rotary isolator disconnect switch.
  - Structural Unistrut P1000 riser support channel with steel cushion clamps.
  - Intumescent firestop penetration collars (red RAL 3000) at slab floor and ceiling penetrations.
- **Service & Maintenance Access:**
  - Variant 1: 2-hour fire-rated insulated acoustic steel door (750 × 2,050 mm) swung ajar with stainless lever handle.
  - Variant 2: Integrated flush louvred full-height access door with stainless hardware.
  - Variant 3: Self-closing industrial safety swing gate with heavy return spring.
- **Drainage & Weathering:**
  - Cantilever perimeter drip curb, bituminous waterproofing membrane, and cast chrome floor drain hopper.

---

## 4. Connection Ports
All MEP riser departure points are defined as root-parented empties with local -Z along pipe departure direction:

| Port Empty | Function | Location (Relative to Root) | Direction | Size / Type |
| :--- | :--- | :--- | :--- | :--- |
| `PORT_chw_supply_1` | Chilled water supply to building risers | `(-0.620, -0.160, 2.600)` | +Z (Vertical up) | 2" Insulated Pipe |
| `PORT_chw_return_1` | Chilled water return from building risers | `(-0.620, 0.000, 2.600)` | +Z (Vertical up) | 2" Insulated Pipe |
| `PORT_drain_1` | Condensate drain stack departure | `(-0.620, 0.160, 0.000)` | -Z (Vertical down) | Ø40 mm UPVC |
| `PORT_power_1` | Electrical conduit power feed | `(-0.580, 0.280, 2.600)` | +Z (Vertical up) | Ø25 mm EMT |

---

## 5. Materials
- **Concrete & Structural Elements:** `std_hs_concrete_precast` (#85837F), `std_hs_concrete_dark`, `std_hs_waterproof_membrane`.
- **Louvres & Subframe:** `std_hs_louvre_bronze` (#38393C dark architectural powder coat) & `std_hs_steel_dark`.
- **Grating & Handrails:** `std.M("galvanized")` hot-dip spangle finish.
- **AVITOR Unit:** `std.M("powder_coat")` (#D6D3CB warm grey), `std_hs_avitor_grille`, `std.M("aluminium_fin")`.
- **MEP Piping:** `std.M("jacket_blue")` (CHW), `std.M("upvc_grey")` (drain), `std_hs_firestop_collar` (#B71C1C).
- **Screens & Lighting:** `std_hs_insect_mesh` & `std_hs_service_led`.

---

## 6. Origin & Conventions
- Origin `(0, 0, 0)` is at the floor centre of the shaft.
- Front louvred exterior facade is at `Y = -0.60 m` facing `-Y` (exterior).
- AVITOR fan discharges forward towards `-Y` directly through the louvres.
- MEP risers are situated on the left (`-X`) side.
- Metres scale, Z-up.

---

## 7. Performance & Render Benchmarks
- Total triangle count (all 3 variants): 83,116 tris (Hero limit: ≤ 250k; Secondary unit limit: ≤ 80k each).
  - Precast concrete ledge: 23,180 tris
  - Aluminium aerofoil enclosure: 28,252 tris
  - Steel grating industrial deck: 31,684 tris
- Render time: 34.3 s per 720p frame on Apple Silicon local CPU (Cycles, 48 spp, AgX color transform, total 102.97 s for 3-view 2160x720 contact sheet).
- Memory / File size: `.blend` file 266 KB compressed (limit: < 25 MB). `.glb` file 1.66 MB.
