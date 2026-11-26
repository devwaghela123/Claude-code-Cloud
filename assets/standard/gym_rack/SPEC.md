# gym_rack · v1 (12 Nov 2026)

Strength training half rack, dumbbell saddle rack, and modular fitness storage station. Asset #46 in the AVITOR Standard Kit (Tier 4: Salon / Spa / Gym pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/gym_rack/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| commercial half rack | 75x75 mm 11-gauge steel tube power station | 2130 x 1505 x 2250 mm (barbell W: 2200 mm) | Rogue Monster Lite HR-2 / Eleiko Prestera |
| dumbbell saddle rack | 3-tier angled dumbbell storage with hex dumbbells | 1580 x 740 x 965 mm (shelves at 14° angle) | Hammer Strength 3-Tier Dumbbell Rack |
| modular fitness storage | Multi-tier rig for kettlebells, balls & foam | 1611 x 600 x 1825 mm | Rogue Modular Functional Rig Storage |
| Olympic barbell | IPF/IWF standard 20 kg competition bar | Ø28 mm knurled shaft x 2200 mm, Ø50 mm sleeves | International Weightlifting Federation Specs |
| bumper plates | Full-size rubber competition bumper plates | Ø450 mm discs (25 kg Red, 20 kg Blue, etc.) | Eleiko / Rogue Competition Bumper Standards |
| hex dumbbells | Graduated pairs (5 kg to 30 kg) | Knurled chrome handles with rubber hex heads | Commercial free weight fitness standards |
| kettlebells | Cast iron kettlebells (8 to 24 kg) | Spherical iron bells with overhead loop handles | Standard competition kettlebell dimensions |

## Bounds & Stats
- `STD_gym_rack__power_half_rack`: 2130.0 x 1505.0 x 2250.0 mm, **10,764 tris**
- `STD_gym_rack__dumbbell_tier`: 1580.0 x 740.0 x 965.0 mm, **7,460 tris**
- `STD_gym_rack__modular_storage`: 1611.0 x 600.0 x 1825.0 mm, **5,908 tris**
- Total combined triangles across all 3 variants: **24,132 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~24.3 s / frame** (Total 3-view contact sheet 73.08 s).

## Variants
1. `power_half_rack`:
   - Heavy-duty commercial 75 x 75 mm structural steel tube half rack chassis (`steel_rack_powder_black`, 2250 mm upright height) with 4 ground anchor flange plates.
   - Overhead multi-grip pull-up bar assembly combining straight fat/skinny bar and dual angled wide-grip handles.
   - Pair of UHMW-lined steel J-cups at bench/squat height and 600 mm reach safety spotter arms with rubber protective pads.
   - 20 kg Olympic barbell (2200 mm long, knurled chrome shaft with rotating Ø50 mm sleeves) loaded with IWF color-coded bumper plates: 25 kg Red (`bumper_plate_red_25kg`) and 20 kg Blue (`bumper_plate_blue_20kg`).
   - 6 rear upright plate storage horns staged with Green 10 kg, Yellow 15 kg, and Blue 20 kg bumper plates.
2. `dumbbell_tier`:
   - 3-tier heavy-duty commercial angled saddle rack (`steel_rack_powder_black`) with triangular A-frame stanchions.
   - 3 forward-angled trays (sloped 14° for ergonomic dumbbell retrieval) fitted with individual contoured thermoplastic dumbbell saddles (`dumbbell_saddle_poly`).
   - Complete graduated set of rubber hex dumbbells (pairs of 5 kg, 10 kg, 15 kg, 20 kg, 25 kg, and 30 kg) featuring ergonomic knurled chrome handles and molded black rubber hex heads.
3. `modular_storage`:
   - Commercial functional fitness modular storage rig (60 x 60 mm steel uprights in matte charcoal).
   - Top tier: 4 cast iron kettlebells (`cast_iron_kettlebell`, 8 kg to 24 kg) with looped handles.
   - Middle tier: Double-tube ball cradle shelf holding 3 heavy textured leather/rubber slam balls (`medicine_ball_leather`, Ø300 mm).
   - Lower tier: High-density textured EVA foam rollers (`foam_roller_eva`, Ø140 x 440 mm).
   - Side accessory pegs holding looped latex resistance bands (`resistance_band_red` and `resistance_band_black`).

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` (lifter approaches from `-Y` facing `+Y`, barbell and dumbbell trays face `-Y`).

## Materials
- Racks & Frames: `steel_rack_powder_black` (#1B1C1E, rough 0.45), `steel_rack_charcoal` (#27292C, rough 0.40), `aluminum_knurled` (metal 0.9, rough 0.30), `chrome`, `stainless`
- Bumper Plates & Free Weights: `bumper_plate_red_25kg` (#C8242A), `bumper_plate_blue_20kg` (#1E56A0), `bumper_plate_yellow_15kg` (#D8A018), `bumper_plate_green_10kg` (#248A3D), `rubber_hex_bumper` (#141415, rough 0.70), `cast_iron_kettlebell` (#1E1F21, rough 0.55)
- Functional Accessories: `medicine_ball_leather` (#161718, rough 0.65), `foam_roller_eva` (#2C3E50, rough 0.75), `resistance_band_red`, `resistance_band_black`, `dumbbell_saddle_poly`

## Sources
- Rogue Fitness Monster Lite Half Rack HR-2 Specifications — https://www.roguefitness.com
- Eleiko Prestera Strength Station & Competition Barbells — https://www.eleiko.com
- Hammer Strength Commercial Dumbbell & Weight Storage Racks — https://www.lifefitness.com
- International Weightlifting Federation (IWF) Technical Rules & Barbell Specifications
