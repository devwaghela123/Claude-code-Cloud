# manicure_table · v1 (12 Nov 2026)

Professional nail technician workstation with integrated downdraft dust extraction. Asset #36 in the AVITOR Standard Kit (Tier 4: Salon / Spa / Gym pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/manicure_table/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| single table envelope | Standard technician workstation | 1100–1150 x 480–498 x 780–820 mm | REM UK / Whale Spa / Alfalfa Nail Supply Specifications |
| double station envelope | 2-person commercial salon nail bar | 2000 x 500 x 780–813 mm | Commercial nail salon architectural planning standards |
| dust extraction grille | Flush stainless/brass downdraft vent | 240 x 180 mm plate / Ø180 mm circular | Salon source-capture nail dust extraction guidelines (OSHA / HSE) |
| client wrist rest | Acetone-resistant padded cushion | 360 x 90 x 40–42 mm | Ergonomic nail salon technician guidelines |
| drawer pedestal | 3-drawer technician supply carcase | 340 x 460 x 720 mm | Standard salon cabinetry modular sizing |
| task lamp | Minimalist tubular LED gooseneck | 260 mm arm projection, Z = 1160 mm | High-CRI 5000K daylight salon task lighting specs |

## Bounds & Stats
- `STD_manicure_table__professional_vented`: 1100.0 x 498.0 x 820.0 mm (with wrist rest), **4,752 tris**
- `STD_manicure_table__nordic_wood`: 1150.0 x 480.0 x 1160.5 mm (with task lamp), **7,160 tris**
- `STD_manicure_table__double_station`: 2000.0 x 500.0 x 813.0 mm (2-person station), **9,656 tris**
- Total combined triangles across all 3 variants: **21,568 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~10.0 s / frame** (Total 3-view contact sheet 29.62 s).

## Variants
1. `professional_vented`:
   - High-gloss white chemical-resistant laminate carcase (`white_gloss_laminate`).
   - Polished clear tempered glass worktop overlay with pencil edges.
   - Flush stainless steel downdraft dust extraction vent grille with underside vacuum plenum box.
   - Contoured padded client wrist rest in acetone-resistant black vinyl (`wristrest_black_vinyl`).
   - Right-side 3-drawer supply pedestal with extruded aluminum bar pull handles.
   - Left-side tubular chrome U-loop leg frame with adjustable leveling glides.
   - Recessed pop-up dual power grommet.
2. `nordic_wood`:
   - Solid light ash timber frame (`light_ash_timber`) with 4 turned cylindrical legs.
   - Calacatta quartz work surface (`calacatta_quartz_top`) with soft pencil bevel.
   - Flush circular brushed brass dust extraction vent grille (`brass_champagne`).
   - Padded client wrist rest in warm cognac leatherette (`wristrest_cognac`).
   - Solid ash rear 2-tier display riser holding rows of luxury nail polish bottles (red lacquer, nude pink, gold shimmer with brass caps).
   - Architectural brushed brass tubular gooseneck LED task lamp casting clean daylight illumination.
3. `double_station`:
   - 2-person commercial salon nail bar (2000 x 500 x 780 mm).
   - Three architectural support pedestals wrapped in vertical smoked oak half-round tambour fluting (`fluted_smoked_oak`).
   - Center pedestal houses 3 shared lockable supply drawers facing the technicians.
   - Dual workstations (Station 1 & Station 2) each equipped with flush stainless dust extraction grilles, dual padded black wrist rests, and pop-up dual power hubs.
   - Brushed bronze footrest stretcher rails connecting the pedestals.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` (client sits at `-Y` facing technician at `+Y`).

## Materials
- Surfaces: `white_gloss_laminate` (#F2F2EF, rough 0.15, coat 0.8), `glass_tempered_top` (trans 0.92, ior 1.52), `calacatta_quartz_top` (#F4F3F0, rough 0.10, coat 0.8), `top_matte_black` (#1E1F21)
- Timber: `light_ash_timber` (#C2A27A, rough 0.45), `fluted_smoked_oak` (#5D4632, rough 0.42)
- Upholstery: `wristrest_black_vinyl` (#161617, rough 0.45), `wristrest_cognac` (#8C4E28, rough 0.40)
- Metals: `chrome`, `stainless`, `brass_champagne` (#C8A563, metal 1.0, rough 0.22), `bronze_accent` (#A88152, metal 1.0), `steel_black_matte`
- Lighting & Displays: `led_task_daylight` (5000K, emis 14.0), `polish_red_lacquer`, `polish_nude_pink`, `polish_gold_shimmer`

## Sources
- REM UK Salon Furniture Technical Specifications (Manicure desks & ventilation units) — https://www.rem.co.uk
- Whale Spa Nail Station Catalog (Valentin / Modern Lux manicure table specs) — https://whalespa.net
- OSHA / NIOSH Guidelines: Controlling Chemical Hazards During the Application of Artificial Fingernails (Downdraft ventilation requirements) — https://www.cdc.gov/niosh
- Alfalfa Nail Supply Commercial Manicure Tables Technical Data.
