# locker_bench · v1 (12 Nov 2026)

Gym & spa locker room storage lockers and bench seating assembly. Asset #44 in the AVITOR Standard Kit (Tier 4: Salon / Spa / Gym pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/locker_bench/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| luxury spa wood locker | 4-door cedar locker bank with slatted bench | 1800 x 800 x 1950 mm (bench seat H: 450 mm) | Hollman Luxury Club & Spa Lockers |
| modern industrial locker | 8-compartment perforated double-tier unit | 1800 x 810 x 1950 mm (bench seat H: 450 mm) | Lyon Workspace / Penco Products Steel Lockers |
| communal locker island | Freestanding double-sided locker spine | 1880 x 860 x 1894 mm (perimeter bench H: 420 mm) | Prospec Marathon Athletic Locker Systems |
| locker column width | Single-tier full-height compartment | 435 x 480 x 1440 mm | Commercial athletic club locker standards |
| double-tier compartment | Half-height student/gym locker | 435 x 480 x 700 mm | Institutional fitness facility specifications |
| bench seating depth | Ergonomic dressing bench depth | 340–380 mm depth x 420–450 mm height | Architectural locker room ADA accessibility guidelines |
| electronic keypad lock | RFID / PIN digital locker lock | 55 x 15 x 120 mm keypad with brass bezel | Digilock / Ojmar Electronic Locker Locks |

## Bounds & Stats
- `STD_locker_bench__luxury_spa_wood`: 1800.0 x 800.0 x 1950.0 mm, **5,636 tris**
- `STD_locker_bench__modern_industrial`: 1800.0 x 810.0 x 1950.0 mm, **11,656 tris**
- `STD_locker_bench__communal_island`: 1880.0 x 860.0 x 1894.0 mm, **6,260 tris**
- Total combined triangles across all 3 variants: **23,552 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~11.4 s / frame** (Total 3-view contact sheet 34.29 s).

## Variants
1. `luxury_spa_wood`:
   - 4-column single-tier locker bank in rich Western Red Cedar (`wood_cedar_spa`, 1800 x 480 x 1480 mm).
   - Brushed champagne brass electronic RFID / PIN keypad locks (`brass_champagne_hardware`) with integrated matte black touch screens and vertical brass bar handles.
   - Solid brass robe hooks on door brows.
   - Projecting front bench assembly with 5 continuous solid teak wood slats (`wood_teak_slats`) supported on a recessed cedar plinth.
   - 4 open shoe storage cubby cavities beneath the bench illuminated by warm recessed LED downlight strips.
2. `modern_industrial`:
   - Heavy-duty powder-coated black steel double-tier locker chassis (`steel_black_perforated`) with 8 lockable compartments (4 columns x 2 tiers).
   - Stamped ventilation louvre slots on each door face.
   - White enamel locker number badges (01 through 08) and chrome cam key locks.
   - Integrated solid natural light oak bench slab (`wood_oak_natural`, 42 mm thick) supported on blackened steel square-tube legs.
   - Lower steel wire shelf tier for shoe and bag ventilation storage.
3. `communal_island`:
   - Freestanding double-sided locker island featuring a central American walnut spine cabinet (`laminate_walnut_club`) with back-to-back compartments.
   - Matte slate grey laminate doors (`laminate_slate_grey`) with recessed finger-pull grooves and brass rotary combination locks.
   - Surrounding low perimeter walnut plinth with natural oak bench ledges on both front and rear sides.
   - Overhead brushed champagne brass garment hanging rail mounted on dual tubular stanchions.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level against back wall (wall is at `Y = 0`, lockers project into `-Y`, front faces `-Y`).

## Materials
- Woods & Laminates: `wood_cedar_spa` (#8A5034, rough 0.45), `wood_teak_slats` (#744426, rough 0.48), `wood_oak_natural` (#C8A882, rough 0.42), `laminate_walnut_club` (#3C281C, rough 0.40), `laminate_slate_grey` (#36383B, rough 0.38)
- Metals: `steel_black_perforated` (#1E2022, rough 0.45), `brass_champagne_hardware` (#C6A468, metal 1.0, rough 0.25), `chrome`, `stainless`
- Trim & Lighting: `keypad_matte_black`, `number_plate_white`, `led_shoe_strip` (warm 2700K accent)

## Sources
- Hollman Club & Spa Wood Locker Collections — https://www.hollman.com
- Prospec Marathon Wet & Dry Area Locker Systems — https://www.prospec.co.uk
- Lyon Workspace Commercial & Institutional Steel Lockers — https://www.lyonworkspace.com
- Digilock Electronic Keypad & RFID Locker Security — https://www.digilock.com
