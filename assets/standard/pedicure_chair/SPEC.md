# pedicure_chair · v1 (12 Nov 2026)

Professional pedicure spa chair with integrated foot soaking basin and client armchair. Asset #35 in the AVITOR Standard Kit (Tier 4: Salon / Spa / Gym pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/pedicure_chair/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (L x W x H) | source |
|---|---|---|---|
| overall spa chair envelope | Complete pedicure station with basin & chair | 1320–1340 x 760–960 x 1036–1375 mm | Continuum Pedicure / Living Earth Crafts Technical Specs |
| foot soaking basin | Pipeless acrylic basin or copper soaking bowl | 480–500 mm diameter/width x 210–240 mm depth | Whale Spa / Continuum foot tub standards |
| client seat cushion | Ergonomic seat height and cushion depth | 540–620 x 480–540 x 140–160 mm at Z = 310–520 mm | Commercial pedicure seating ergonomics |
| massage backrest | Full-body shiatsu massage reclining backrest | 540 x 120 x 720 mm (rises to Z = 1375 mm) | Living Earth Crafts high-back massage chair standards |
| swivel manicure trays | Fold-out client service trays | 300 x 140 x 18 mm with integrated cup holder | Salon industry dual-service manicure tray standards |
| adjustable footrest | Center height-adjustable footpad | 260 x 120 x 40 mm at Z = 380–460 mm | Ergonomic pedicure technician standards |

## Bounds & Stats
- `STD_pedicure_chair__luxury_whirlpool`: 960.0 x 1320.0 x 1375.1 mm (with outward swivel trays), **7,548 tris**
- `STD_pedicure_chair__minimalist_plinth`: 790.0 x 1340.0 x 1062.1 mm, **5,120 tris**
- `STD_pedicure_chair__modern_bench`: 760.0 x 1340.0 x 1036.0 mm, **5,416 tris**
- Total combined triangles across all 3 variants: **18,084 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~25.5 s / frame** (Total 3-view contact sheet 75.36 s).

## Variants
1. `luxury_whirlpool`:
   - High-gloss white acrylic tub base chassis (`acrylic_white_gloss`) with recessed black toe-kick plinth.
   - Pipeless magnetic whirlpool foot basin with submerged LED chromotherapy aquatic glow (`led_chroma_aquatic`).
   - Dual magnetic whirlpool jet impellers with stainless steel center rotors.
   - Center adjustable height footrest with chrome stem and textured black rubber pad.
   - Front deck chrome single-lever mixer tap and pull-out hand shower spray wand.
   - Technician side touch-control keypad with stainless buttons.
   - Full-body shiatsu massage armchair in cognac leather (`leather_massage_cognac`) with multi-segment lumbar rolls and contoured headrest.
   - Dual swivel manicure armrest trays with built-in stainless steel cup holders.
2. `minimalist_plinth`:
   - Raised architectural terrazzo plinth base platform (`terrazzo_honed_white`, 1340 x 760 x 220 mm).
   - Freestanding deep hammered copper soaking bowl (`copper_hammered`, Ø480 x 210 mm) with rolled copper rim bead.
   - Natural teak wood slatted foot bridge board resting across the bowl.
   - Floor-mounted freestanding brushed brass gooseneck mixer tap (`brass_brushed_spa`) with vintage cross-handles.
   - Relaxed day-spa lounge armchair upholstered in coarse natural oatmeal linen (`linen_oatmeal_spa`) with loose lumbar pillow and solid timber armrest ledges.
3. `modern_bench`:
   - Scandinavian light ash timber frame platform (`ash_timber_scandi`) with 6 turned cylindrical timber legs.
   - Twin recessed matte white porcelain foot soaking basins (`porcelain_white_matte`) with matte black pop-up waste stoppers.
   - Central timber divider strip and deck-mounted matte black architectural mixer tap.
   - Plush warm grey textured bouclé cushions (`boucle_warm_grey`), slatted vertical ash timber backrest frame (7 slats), and cylindrical neck bolster pillow.
   - Integrated side towel cubby box.

## Origin, Orientation & Ports
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` (client sits facing `-Y`, feet forward in front soaking basin).
- **Ports:**
  - `PORT_hw_supply_1`: Hot water domestic supply inlet empty `(0.120, 0.550, 0.150)`.
  - `PORT_drain_1`: Gravity waste drain outlet empty `(0.000, 0.550, 0.080)`, pointing `-Z`.
  - `PORT_power_1`: Electrical supply connection point for magnetic whirlpool jets, massage rollers, and LED chromotherapy.

## Materials
- Composites & Stone: `acrylic_white_gloss` (#F5F5F2, rough 0.08, coat 1.0), `terrazzo_honed_white` (#E2DFD8, rough 0.28), `porcelain_white_matte` (#EDEDEA, rough 0.20)
- Metals: `copper_hammered` (#C87245, metal 1.0, rough 0.28), `brass_brushed_spa` (#C6A25D, metal 1.0, rough 0.25), `chrome`, `stainless`, `steel_black_matte`
- Upholstery & Fabrics: `leather_massage_cognac` (#8A4E2A, rough 0.38), `linen_oatmeal_spa` (#D6CEC2, rough 0.75), `boucle_warm_grey` (#ABA7A4, rough 0.80)
- Timber: `ash_timber_scandi` (#B89872, rough 0.45)
- Lighting: `led_chroma_aquatic` (485nm cyan/blue, emis 10.0)

## Sources
- Continuum Pedicure Spas (Echo SE / Bravo / Maestro pedicure chair dimensions and pipeless magnetic jet specs) — https://www.mycontinuumpedicure.com
- Living Earth Crafts Hydrotherapy & Pedicure Furniture Catalog — https://www.livingearthcrafts.com
- Whale Spa Technical Specifications — https://whalespa.net
- ANSI/BIFMA X5.1 / CE Medical & Salon Equipment Electrical Standards.
