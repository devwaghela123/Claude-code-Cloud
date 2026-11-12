# treatment_bed · v1 (12 Nov 2026)

Spa, facial, and massage motorized hydraulic treatment table and aesthetic couch. Asset #40 in the AVITOR Standard Kit (Tier 4: Salon / Spa / Gym pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/treatment_bed/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| luxury spa table envelope | Motorized multi-section wellness couch | 1000 x 2158 x 855 mm (with arm shelves & face cradle) | Gharieni MLW / MO1 Series Spa Tables |
| medical aesthetic couch | Clinical electric examination bed | 878 x 1937 x 907 mm (with foot pedal & paper dispenser) | Lemi 4 Medical Aesthetic / Examination Couch |
| traditional Thai bed | Low platform massage table | 865 x 2000 x 615 mm (with head bolster & side drape) | Traditional Royal Thai & Ayurvedic Standards |
| pedestal base | Dark walnut veneer cabinet with kickplate | 560 x 1360 x 360 mm (plinth: 520 x 1300 x 48 mm) | Commercial spa furniture architectural specs |
| motorized columns | Dual synchronized telescopic lift pillars | 160 x 200 mm sleeve, 130 x 170 mm piston (200 mm travel) | Linak / Dewert medical actuator specifications |
| 3-section mattress | Backrest / pelvic seat / legrest | 780 x 1860 x 135 mm (memory foam + double welting) | Gharieni / LEC Pro Salon mattress standards |
| face cradle | U-shaped crescent cushion & clamp | 260 x 280 x 70 mm cushion, Ø16 mm rods | Oakworks QuickLock Face Rest specifications |
| paper roll dispenser | Sanitary crepe examination roll | Ø110 x 500 mm roll on stainless spindle rod | Medical couch clinical sanitary standards |
| solid teak Thai platform | Handcrafted teak wood frame & shelf | 865 x 2000 x 364 mm platform, 85 x 85 mm posts | WatPo Traditional Thai Massage Table Standards |

## Bounds & Stats
- `STD_treatment_bed__luxury_spa`: 1000.0 x 2157.8 x 855.3 mm, **8,336 tris**
- `STD_treatment_bed__medical_aesthetic`: 878.0 x 1936.7 x 907.0 mm, **6,356 tris**
- `STD_treatment_bed__traditional_thai`: 865.0 x 2000.0 x 615.0 mm, **7,736 tris**
- Total combined triangles across all 3 variants: **22,428 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~8.9 s / frame** (Total 3-view contact sheet 26.68 s).

## Variants
1. `luxury_spa`:
   - Monolithic dark American walnut veneer pedestal base (`wood_walnut_spa`) with satin brushed bronze reveal shadow band.
   - Recessed kickplate plinth with continuous 2700K warm ambient LED underglow ribbon casting soft downward illumination onto the floor.
   - Dual heavy-duty motorized telescopic lifting columns in architectural brushed bronze (`bronze_satin`).
   - Bronze anodized sub-frame carriage chassis supporting 3 articulating mattress sections.
   - Plush multi-density memory foam cushions in cream water-resistant PU leather (`pu_leather_cream`) with double-welt perimeter piping:
     - Backrest section propped at relaxed 14° lounge incline.
     - Horizontal middle pelvic seat cushion.
     - Ergonomically contoured legrest cushion (-4° gentle decline).
   - Articulated U-shaped crescent face cradle headrest with quick-cam locking bracket and dual insertion rods.
   - Padded cream PU side arm shelves on cantilever bronze brackets.
   - Handheld multi-function remote control wand docked in magnetic holster with coiled spiral umbilical cord.
2. `medical_aesthetic`:
   - Heavy-gauge clinical white epoxy powder-coated tubular steel chassis (`steel_white_medical`) with 4 non-marking rubber leveling foot glides.
   - Dual synchronized lifting columns with polished stainless telescopic inner pistons and collar seals.
   - Stainless diagonal scissor cross-brace stabilizers.
   - 3-section cosmetic examination mattress in anti-microbial slate cyan medical vinyl (`vinyl_medical_cyan`).
   - Backrest angled at 24° cosmetic examination incline with removable facial breathing hole plug.
   - Sanitary paper roll dispenser rod at head end with Ø110 x 500 mm white crepe examination paper roll and stainless tear-off guide bar.
   - Aesthetician push-button hand controller clipped to chassis rail.
   - Dual-rocker foot control pedal box on floor with textured non-slip rubber pads and heavy floor umbilical cable run.
3. `traditional_thai`:
   - Low authentic solid golden teak wood platform frame (`teak_solid_thai`) with 4 massive 85 x 85 mm corner legs and mortise-and-tenon apron rails.
   - Lower slatted wooden shelf tier with 9 solid teak slats for spa linen and accessories.
   - Solid teak platform bedboard deck supporting a firm 115 mm thick kapok and high-density foam mattress in unbleached natural raw linen (`linen_natural_thai`).
   - Traditional cylindrical head bolster (Ø150 x 740 mm) with ruby silk pleated end caps.
   - Contoured knee and leg support elevation wedge cushion.
   - Royal Thai ruby silk runner scarf (`silk_thai_runner`) draped across the foot of the bed with gold embroidered trim borders (`silk_gold_embroidery`).
   - Lower shelf accessories: 3 rolled plush white cotton spa towels and a handcrafted teak tray holding two traditional herbal compress balls (Luk Pra Kob) wrapped in muslin with tied jute strings.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` (seated / lying client faces `-Y`, foot end is `-Y`, head end is `+Y`).
- **Ports:**
   - `PORT_power_1`: Electrical connection point located at the base pedestal/chassis for electric lift motors and integrated ambient LED underglow drivers.

## Materials
- Woods & Veneers: `wood_walnut_spa` (#382318, rough 0.40, subtle grain), `teak_solid_thai` (#804C29, rough 0.48)
- Upholstery & Fabrics: `pu_leather_cream` (#EDE7DC, rough 0.42), `vinyl_medical_cyan` (#5A6F7E, rough 0.35), `linen_natural_thai` (#D2C6B0, rough 0.72), `silk_thai_runner` (#7C1725, sheen 0.85, coat 0.30), `silk_gold_embroidery` (#D4A84B, metal 0.75, rough 0.28)
- Spa Linens & Compresses: `cotton_towel_white` (#F5F5F0, rough 0.85), `muslin_herbal_compress` (#E8E2D4, rough 0.70), `paper_roll_crepe` (#FBFBFA, rough 0.85), `jute_tied_string` (#9E835E, rough 0.80)
- Chassis & Metals: `bronze_satin` (#785B3C, metal 1.0, rough 0.25), `steel_white_medical` (#F2F4F4, rough 0.28), `stainless`, `chrome`, `aluminum_satin` (#B8BBBE, metal 0.9, rough 0.25)
- Lighting: `led_ambient_underglow` (2700K warm downlight, emis 12.0)
- Floor & Controls: `chassis_dark_graphite` (#1C1D1E, rough 0.45), `rubber_pedal_tread` (#18191B, rough 0.75), `plastic_dark_remote` (#18191A, rough 0.45), `btn_key_accent` (#2D72D2)

## Sources
- Gharieni MO1 / MLW / MLX Series High-End Spa Treatment Beds — https://www.gharieni.com
- Lemi Group (Lemi 4, Sosul, Portofino Treatment Tables) — https://www.lemigroup.com
- Living Earth Crafts (LEC) Pro Salon & Century Spa Tables — https://www.livingearthcrafts.com
- Oakworks Medical & Spa Treatment Tables — https://www.oakworksmed.com
- WatPo Traditional Thai Medical School Massage Table Standards — https://www.watpomassage.com
