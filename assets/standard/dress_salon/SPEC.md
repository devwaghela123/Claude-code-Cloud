# dress_salon · v1 (12 Nov 2026)

Curated scatter-ready professional hair salon & colourist dressing groups. Asset #136 in the AVITOR Standard Kit (Tier 5 B4 Interior Dressing Packs).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/dress_salon/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| rolling colourist trolley kit | 4-tier rolling salon service trolley on hair-free castors with side tool holster, tint bowls, brushes & foil dispenser | 500 x 402 x 900 mm | Takara Belmont / REM Salon Colorist Service Trolleys |
| backbar shampoo & towel cluster | Trio of 1000 ml amber apothecary pump bottles on drip tray, ceramic mask jars & rattan wicker towel caddy | 618 x 331 x 309 mm | Davines / Aesop 1000 ml Backbar Apothecary Standard |
| station appliance tray set | Ribbed silicone heat-mat with AC hair dryer, titanium flat iron, curling wand & stainless radial brush cylinder | 460 x 311 x 260 mm | Dyson / Parlux Pro Salon Dryer & BaBylissPRO Styling Tools |

## Bounds & Stats
- `STD_dress_salon__rolling_colourist_trolley_kit`: 500.0 x 402.0 x 899.5 mm, **15,436 tris**
- `STD_dress_salon__backbar_shampoo_towel_cluster`: 618.0 x 331.0 x 309.0 mm, **10,164 tris**
- `STD_dress_salon__station_appliance_tray_set`: 460.0 x 311.4 x 259.5 mm, **8,104 tris**
- Total combined triangles across all 3 variants: **33,704 tris** (Well within standard asset budget ≤ 80,000 tris).

## Variants
1. `rolling_colourist_trolley_kit`:
   - 4-tier tubular powder-coated steel frame (`salon_frame_powder_black`) on four 360° twin-wheel salon castors with top push handles.
   - Four molded matte charcoal ABS storage and work trays (`salon_abs_matte_charcoal`) plus a side tool holster wing with chrome dryer ring and twin stainless brush cups.
   - Top colourist work deck stocked with two rubber-base tint mixing bowls filled with lilac and honey-amber hair colour cream, two angled colourist tint brushes with boar bristles, and a rear aluminum foil roll dispenser with protruding silver foil sheet.
   - Middle drawers stocked with two frosted 1000 ml developer bottles, an amber continuous-mist water sprayer, and a folded stack of charcoal and white cotton salon towels.
2. `backbar_shampoo_towel_cluster`:
   - Stainless backbar drip tray holding three 1000 ml amber glass apothecary liter bottles (`salon_amber_apothecary`) with wrap-around cream minimalist labels and matte black lotion pumps.
   - Pair of sage and cream glazed ceramic hair mask treatment jars (`salon_ceramic_jar_sage`, `salon_ceramic_jar_cream`) with natural bamboo lids.
   - Woven rattan wicker caddy (`salon_wicker_basket`) holding six pyramid-stacked rolled white cotton salon towels (`salon_cotton_towel_white`).
3. `station_appliance_tray_set`:
   - Ribbed heat-resistant charcoal silicone station mat (`salon_silicone_heat_mat`) with raised perimeter lip.
   - Professional AC salon hair dryer (`salon_dryer_satin_anthracite`) with rose-gold rear intake ring, cold-shot button, and wide flat concentrator nozzle.
   - 1-inch titanium-plate flat iron straightener (`salon_titanium_gold_rose`) with V-hinge jaws, plus a rose-gold ceramic curling wand resting on its wire safety kickstand.
   - Brushed stainless steel countertop cylinder cup holding three splayed ceramic thermal round blowout brushes.

## Origin & Orientation
- **Origin:** `(0, 0, 0)` at bottom center of each group (floor level for rolling trolley, countertop surface `Z = 0` for backbar and station clusters).
- **Front:** Faces `-Y` towards the viewer.

## Materials
- Metals & Finishes: `salon_frame_powder_black` (#1B1C1E, rough 0.38, metal 0.85), `std_chrome`, `std_stainless`, `salon_titanium_gold_rose` (#D4A383, metal 1.0, rough 0.18), `salon_aluminum_foil` (#DCE0E3, metal 1.0, rough 0.14).
- Glass & Ceramics: `salon_amber_apothecary` (#7A380E, trans 0.35, coat 0.8), `salon_frosted_spray` (#DDE3E6, trans 0.25), `salon_ceramic_jar_sage` (#8FA08E), `salon_ceramic_jar_cream` (#EAE5DC).
- Textiles & Organics: `salon_cotton_towel_white` (#F5F4F0, rough 0.78, sheen 0.35), `salon_cotton_towel_slate` (#3B3E42), `salon_wicker_basket` (#AD8352, rough 0.62, bump 0.08), `salon_bamboo_lid` (#C49E6C).
- Polymers & Pastes: `salon_abs_matte_charcoal` (#232528), `salon_silicone_heat_mat` (#2A2B2E, rough 0.72), `salon_tint_cream_lilac` (#B79AC8), `salon_tint_cream_honey` (#D89E52).

## Sources
- Takara Belmont Salon Equipment & Trolleys — https://www.takarabelmont.co.uk
- REM UK Salon Furniture & Colorist Trolleys — https://www.rem.co.uk
- Davines / Aesop Backbar 1000 ml Apothecary Packaging Specifications
- Parlux / Dyson Professional Salon Styling Tool Dimensions
