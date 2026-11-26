# jacuzzi · v1 (12 Nov 2026)

Commercial spa hydrotherapy whirlpool hot tub & thermal plunge. Asset #43 in the AVITOR Standard Kit (Tier 4: Salon / Spa / Gym pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/jacuzzi/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| sunken timber whirlpool | Sunken acrylic tub in raised teak platform | 2100 x 2100 x 478 mm (total depth 920 mm) | Jacuzzi Custom Commercial In-Ground Spas |
| freestanding slate spa | Multi-person cabinet hot tub with lounger | 2188 x 2370 x 1118 mm (with folded cover) | Jacuzzi J-400 / Sundance Spas Optima Series |
| round plunge soaking tub | Japanese-style cedar barrel plunge & ladder | 1820 x 2340 x 1024 mm (with 2-step stairs) | Traditional Japanese Hinoki Ofuro / Klafs Cold Plunge |
| acrylic tub shell | Gloss white sanitary acrylic basin | 1740 x 1740 x 400 mm, 260 mm perimeter seat | Lucite / Aristech Acrylic Spa Sheet Specifications |
| composite slate cabinet | Architectural charcoal slate cladding | 2100 x 2100 x 860 mm body on ABS base pan | Commercial outdoor/indoor spa cabinet standards |
| thermal spa cover | High-density EPS marine vinyl insulated cover | 2140 x 1020 x 195 mm (folded half) with lifter | ASTM F1346 Standard Safety Covers for Spas |
| cedar barrel staves | Clear Western Red Cedar tongue-and-groove | Ø1800 x 1000 mm cylinder, 40 mm stave thickness | Wooden hot tub cooperage craftsmanship standards |
| tension banding hoops | 316 stainless steel compression bands | 35 x 5 mm bands with heavy tension lug clamps | Industrial wooden tank & cooperage engineering |

## Bounds & Stats
- `STD_jacuzzi__sunken_timber`: 2100.0 x 2100.0 x 477.5 mm, **12,752 tris**
- `STD_jacuzzi__freestanding_slate`: 2188.0 x 2370.0 x 1117.5 mm, **8,712 tris**
- `STD_jacuzzi__round_plunge`: 1820.0 x 2340.0 x 1024.0 mm, **8,744 tris**
- Total combined triangles across all 3 variants: **30,208 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~11.2 s / frame** (Total 3-view contact sheet 33.53 s).

## Variants
1. `sunken_timber`:
   - Raised nautical oiled teak wood platform deck surround (`teak_deck_marine`, 2100 x 2100 x 420 mm) with individual plank caulked seams.
   - Recessed gloss white acrylic whirlpool basin (`acrylic_white_gloss`) with top rim flange and continuous 260 mm submerged seating ledge.
   - Refractive cyan whirlpool water mass (`water_whirlpool_cyan`, IOR 1.333).
   - 24 multi-directional chrome hydrotherapy jets arranged in therapeutic clusters across all 4 interior walls.
   - 4 underwater illuminated chromotherapy LED fixtures emitting ambient cyan glow.
   - 4 contoured soft EVA foam corner headrest pillows (`pillow_eva_grey`).
   - Top deck amenities: wide chrome waterfall cascade weir spout and digital glass touchscreen keypad console.
2. `freestanding_slate`:
   - Heavy-duty commercial spa cabinet wrapped in textured architectural charcoal slate composite panels (`slate_composite_cabinet`) over an impact-resistant ABS base pan.
   - Multi-tier molded ergonomic pearl white acrylic shell (`acrylic_pearl_spa`) featuring:
     - 1 full-body reclining ergonomic lounger seat with calf roll contour and 12 lumbar/calf jets.
     - 3 deep contoured bucket seats with back hydrotherapy jet arrays (total 32 chrome jets).
   - Marine-grade charcoal vinyl insulated thermal spa cover (`vinyl_cover_charcoal`) folded back along rear rim.
   - Anodized aluminum tubular cover-lifter pivot arms and gas shock brackets.
   - 4 integrated contoured neck and headrest cushions.
   - Digital Balboa / Jacuzzi touchscreen topside controller panel.
3. `round_plunge`:
   - Authentic cylindrical barrel tub constructed from vertical Western Red Cedar staves (`cedar_wood_plunge`, Ø1800 x 1000 mm high) with a comfort-beveled rounded top rim rail.
   - 3 heavy-duty 316 brushed stainless steel tension banding hoops (`stainless_tension_band`) with mechanical clamping lugs and hex tension bolts.
   - Interior submerged circular cedar bench seating ring supported on sturdy cedar leg posts.
   - Deep crystal-clear plunge water pool with stainless overflow suction drain box.
   - Exterior matching Western Red Cedar 2-step access ladder with grooved non-slip treads.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` (lounger, access stairs, and primary user controls face `-Y`).
- **Ports:**
   - `PORT_water_supply_1`: Water fill connection point.
   - `PORT_drain_1`: Main bottom suction / gravity waste drain.
   - `PORT_power_1`: High-power electrical service connection point (240V / 50A) for pump, heater, and ozonator systems.

## Materials
- Shells & Water: `acrylic_white_gloss` (#F6F7F9, rough 0.05, coat 1.0), `acrylic_pearl_spa` (#EDEFF2, rough 0.06), `water_whirlpool_cyan` (trans 0.88, ior 1.333), `water_plunge_crystal` (trans 0.90, ior 1.333)
- Woods & Claddings: `teak_deck_marine` (#7C4A26, rough 0.45), `cedar_wood_plunge` (#925536, rough 0.50), `slate_composite_cabinet` (#2A2C2F, rough 0.55), `vinyl_cover_charcoal` (#222426, rough 0.65)
- Foams & Plastics: `pillow_eva_grey` (#323438, rough 0.50), `chassis_dark_pan` (#161718, rough 0.60), `keypad_glass_screen` (#090A0B, rough 0.04)
- Metals & Lighting: `chrome` (metal 1.0, rough 0.05), `stainless` (metal 1.0, rough 0.18), `aluminum_anodized` (#B4B7BA, metal 0.9, rough 0.25), `led_chromotherapy_cyan` (cyan glow, emis 12.0)

## Sources
- Jacuzzi Inc. Commercial Whirlpool Spas & Hot Tubs — https://www.jacuzzi.com
- Sundance Spas (Optima / Cameo Series Technical Manuals) — https://www.sundancespas.com
- Hot Spring Spas (Highlife Collection Engineering Specifications) — https://www.hotspring.com
- Japanese Hinoki & Cedar Ofuro Soaking Tubs — https://www.japanesebathtubs.com
- Klafs Hydrotherapy Pools & Thermal Cold Plunge Specifications — https://www.klafs.com
