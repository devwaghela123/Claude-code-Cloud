# service_door · v1 (12 Nov 2026)

Louvred MEP plantroom and electrical service doorsets for HVAC ventilation, acoustic attenuation, and rooftop access. Asset #31 in the AVITOR Standard Kit (Tier 3: Installation and Building Fabric).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/service_door/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| single louvred steel door | 900 x 2100 mm leaf in 1000 x 2150 x 100 mm frame | 1000 x 125 x 2150 mm | BS EN 13030 / IS 4351 Steel Louvred Doorsets |
| chevron louvre blades | Inverted-V weatherproof blades (58% free airflow) | 700 x 45 x 35 mm (48 mm pitch, 37 blades) | Ruskin / Greenheck Industrial Weather Louvres |
| stainless insect / bird mesh | 1.2 mm fine stainless wire mesh with perimeter frame | 700 x 3 x 1800 mm internal screen | AMCA 500-L Louvre Airflow & Screen Resistance |
| double acoustic doorset | Double leaf plantroom doorset in 150 mm acoustic frame | 1800 x 165 x 2400 mm (leaf 837 x 75 x 2332 mm) | ISO 10140 / BS EN ISO 717-1 Acoustic Doors |
| acoustic aerofoil louvres | Perforated blades with 45 kg/m³ mineral wool (RW 26 dB) | 657 x 65 x 80 mm (95 mm pitch, 42 blades total) | IAC Acoustics / Caice Acoustic Louvre Systems |
| shoot bolts & hardware | Inactive leaf top & bottom flush brass shoot bolts | 24 x 15 x 160 mm bolt bodies with lever arms | Architectural Plantroom Ironmongery Standards |
| weathered access panel | Galvanized outdoor rooftop plantroom curb panel | 960 x 182 x 1390 mm (with 150 mm concrete curb) | SMACNA / Industrial Rooftop Equipment Curbs |
| weather-drip head shed | 100 mm sloped canopy Z-flashing hood with drip lip | 920 x 100 x 45 mm drip shed | NRCA Roofing & Waterproofing Details |
| stamped louvre vents | 4 rows of horizontal weather-deflecting louvres | 500 x 18 x 35 mm louvre hoods | NEMA 3R / IP55 Outdoor Enclosure Standards |
| hazard warning plate | Caution hazard plate with warning header & rivets | 420 x 5 x 200 mm with black chevron borders | ANSI Z535 / OSHA 1910.145 Danger/Caution Signs |
| padlock hasp & staple | Forged steel case-hardened hasp with brass padlock | 110 x 8 x 35 mm hasp, 50x20x42 mm padlock body | Master Lock Industrial Padlocks & Hasps |

## Bounds & Stats
- `STD_service_door__single_louvred`: 1000.0 x 125.0 x 2150.0 mm, **4,836 tris**
- `STD_service_door__double_acoustic`: 1800.0 x 165.0 x 2400.0 mm, **21,204 tris**
- `STD_service_door__weathered_panel`: 960.0 x 182.0 x 1390.0 mm, **7,764 tris**
- Total combined triangles across all 3 variants: **33,804 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~22.6 s / frame** (Total 3-view contact sheet 69.47 s).

## Variants
1. `single_louvred`:
   - Single-leaf galvanized steel service door (900 x 2100 mm leaf, 1000 x 2150 x 100 mm frame, `galvanized`).
   - Hollow tubular steel perimeter frame with 200 mm kick rail at base and 100 mm head and stiles.
   - 37 continuous inverted-V (chevron) weatherproof louvre blades at 48 mm vertical pitch, delivering 58% free aerodynamic airflow area (Class A weather resistance under BS EN 13030).
   - Internal fine stainless steel insect and bird mesh screen (1.2 mm wire mesh) riveted behind louvres with retaining perimeter angle frame.
   - Heavy commercial stainless steel lever handle on rose, Euro-profile deadlock cylinder, and 3x heavy-duty stainless butt hinges (102 mm).
2. `double_acoustic`:
   - Double-leaf acoustic louvred plantroom doorset (1800 x 2400 x 150 mm, `steel_plant_grey`) engineered for high-noise HVAC chillers and plantrooms.
   - Deep aerofoil perforated acoustic louvre blades (75 mm depth, 95 mm pitch) packed with 45 kg/m³ resin-bonded acoustic mineral wool media faced with glass tissue, achieving RW 26 dB sound reduction.
   - Dual perimeter neoprene compression seals running around frame and meeting stiles.
   - Inactive left leaf fitted with top and bottom heavy brass flush shoot bolts embedded in the meeting stile.
   - Active right leaf fitted with stainless steel lever handle on escutcheon and mortise nightlatch.
   - 4 pairs of heavy-duty stainless ball-bearing pivot hinges (120 mm) supporting the heavy acoustic leaves.
3. `weathered_panel`:
   - Outdoor rooftop plantroom galvanized access panel (800 x 1200 x 60 mm panel, `galv_weathered_rooftop`) mounted on a 150 mm concrete roof curb upstand.
   - Heavy sloped weather-drip head shed / z-flashing canopy hood (100 mm projection with downward drip lip) shedding rainwater clear of the opening.
   - Door face features 4 rows of stamped horizontal weather louvres with shadow intake slots.
   - High-contrast safety yellow hazard warning sign plate ("CAUTION: ELECTRICAL / HVAC PLANT - AUTHORIZED PERSONNEL ONLY") with black chevron hazard borders, embossed lettering, and 4 corner stainless rivets.
   - Case-hardened forged steel padlock hasp and staple with a heavy industrial brass padlock (50 x 20 x 42 mm) and hardened steel shackle.
   - Continuous full-height stainless steel piano hinge along the left jamb.

## Origin & Orientation
- **Origin:** (0, 0, 0) at finished floor level centre. Front faces `-Y` (viewer looks towards exterior louvre face / access panel front).

## Materials
- Metals: `galvanized`, `galv_weathered_rooftop` (#76797C, rough 0.55, metal 0.75), `steel_plant_grey` (#4A4E52, rough 0.45), `stainless`, `brass`, `forged_steel_hasp` (#2E3033, metal 0.85, rough 0.42), `padlock_heavy_brass` (#C49A45, metal 0.95, rough 0.25)
- Functional Components: `insect_wire_mesh` (#8C9094, metal 0.85, rough 0.40), `acoustic_mineral_wool` (#323538, rough 0.92), `neoprene_gasket_black` (#151617, rough 0.70)
- Signage: `hazard_plate_yellow` (#F5B800, rough 0.35), `hazard_text_black` (#111213, rough 0.40)

## Sources
- BS EN 13030 (Ventilation for buildings - Terminals - Performance testing of louvres subject to simulated rain)
- ISO 10140 Parts 1-5 (Acoustics - Laboratory measurement of sound insulation of building elements)
- BS EN ISO 717-1 (Acoustics - Rating of sound insulation in buildings and of building elements)
- IS 4351 (Specification for Steel Door Frames)
- Ruskin / Greenheck Architectural & Industrial Louvred Doors Specifications
- IAC Acoustics Acoustic Louvre Doorsets (RW 26-33 dB Rating Technical Data)
- OSHA 1910.145 / ANSI Z535 (Specifications for accident prevention signs)
