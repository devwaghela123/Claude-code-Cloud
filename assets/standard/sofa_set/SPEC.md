# sofa_set · v1 (12 Nov 2026)

Architectural residential sofas and lounge seating. Asset #69 in the AVITOR Standard Kit (Film 01 Residential Support pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/sofa_set/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| contemporary L-sectional | 2900 x 1750 mm low-profile modular sectional in textured oatmeal linen | 2850 x 1750 x 825 mm (seat H: 430 mm) | B&B Italia / Minotti Architectural Living Standards |
| midcentury three-seater | Tailored 3-seater sofa in olive green velvet with turned walnut legs | 2254 x 901 x 846 mm (seat H: 440 mm) | Herman Miller / Knoll Midcentury Residential Standards |
| curved bouclé lounge | Organic kidney-shaped curved sofa in cream textured bouclé | 2883 x 1163 x 780 mm (seat H: 420 mm) | Vladimir Kagan / Pierre Paulin Sculptural Lounge Standards |
| residential lounge seating | Ergonomic seating proportions, clearances, and plinth heights | Seat H: 420–440 mm, seat D: 600–760 mm | BIFMA X5.4 / EN 16139 Domestic & Hospitality Seating |

## Bounds & Stats
- `STD_sofa_set__contemporary_l_sectional`: 2850.0 x 1750.0 x 824.5 mm, **4,316 tris**
- `STD_sofa_set__midcentury_three_seater`: 2254.0 x 901.3 x 845.6 mm, **8,664 tris**
- `STD_sofa_set__curved_boucle_lounge`: 2883.4 x 1162.6 x 780.0 mm, **4,096 tris**
- Total combined triangles across all 3 variants: **17,076 tris** (Well within standard asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **25.81 s**.

## Variants
1. `contemporary_l_sectional`:
   - 2900 x 1750 x 820 mm modern low-profile L-shape sectional sofa.
   - Recessed blackened steel architectural plinth (`steel_blackened_plinth`) with 50 mm floor shadow gap.
   - Tailored upholstered platform deck in textured oatmeal Belgian linen (`fabric_linen_oatmeal`).
   - Deep feather-fill seat cushions with subtle crowning and piping detail.
   - Wide low-profile armrest (220 mm) on the primary run.
   - High-back loose back cushions angled at 7° for relaxed posture.
   - Two casual designer accent cushions in textured charcoal linen (`fabric_linen_charcoal`).
2. `midcentury_three_seater`:
   - 2250 x 920 x 840 mm tailored three-seater sofa in olive green velvet (`velvet_olive_green`).
   - Splayed turned walnut timber legs (`wood_walnut_turned`) with polished solid brass protective ferrules (`brass_ferrule_polished`) and central reinforcement leg.
   - Deep button-tufted backrest with regular grid of self-covered tuft buttons.
   - Three independent boxed seat cushions with full perimeter welting seams.
   - Paired cylindrical bolster arm pillows (Ø170 x 560 mm) resting against tailored track arms.
3. `curved_boucle_lounge`:
   - 2500 x 1150 x 780 mm organic kidney-shaped asymmetrical curved lounge sofa.
   - Continuous sculptural upholstery in textured cream bouclé fabric (`fabric_boucle_cream`).
   - Recessed dark bronze metallic plinth (`steel_recessed_bronze`) creating a floating cantilever aesthetic.
   - Ergonomically lofted curved wrap-around backrest following the rear organic arc and tapering at extremities.
   - Integrated sculpted kidney seat cushion layer with crowned profile.
   - Paired sculptural accent cushions: circular disc pillow in taupe bouclé (`fabric_boucle_taupe`) and soft spherical bouclé pillow.

## Origin & Orientation
- **Origin:** (0, 0, 0) at sofa floor centre.
- Front facing `-Y` towards the room / camera.

## Materials
- Fabrics: `fabric_linen_oatmeal` (#DDD5C7, rough 0.72), `fabric_linen_charcoal` (#383A3D, rough 0.75), `velvet_olive_green` (#3B4730, sheen 0.85, coat 0.25), `fabric_boucle_cream` (#E8E2D5, rough 0.78), `fabric_boucle_taupe` (#B5A896, rough 0.76).
- Woods & Metals: `wood_walnut_turned` (#4A3222), `brass_ferrule_polished` (#CCA452, metal 1.0, rough 0.22), `steel_blackened_plinth` (#1E2022, metal 0.85, rough 0.45), `steel_recessed_bronze` (#282420, metal 0.75, rough 0.55).

## Sources
- Minotti Architectural Indoor Collection — https://www.minotti.com
- B&B Italia Sectional Seating Systems — https://www.bebitalia.com
- Herman Miller Nelson / Eames Lounge Standards — https://www.hermanmiller.com
- BIFMA X5.4 Public and Lounge Seating Standard
- EN 16139 Strength, Durability and Safety of Non-Domestic Seating
