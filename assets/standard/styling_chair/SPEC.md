# styling_chair · v1 (12 Nov 2026)

Professional hydraulic salon styling chair with 150 mm vertical travel adjustment stroke. Asset #33 in the AVITOR Standard Kit (Tier 4: Salon / Spa / Gym pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/styling_chair/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| overall chair envelope | Salon styling armchair with footrest | 605–635 x 780–917 x 880–950 mm | Takara Belmont Salon Chair Standards (Minx / Cadilla / Dainty) |
| hydraulic base | Round disc or square base plate | Ø580–600 mm disc / 520 x 520 mm square | Commercial hydraulic salon base specifications |
| hydraulic lift stroke | Sealed oil-bath hydraulic cylinder | 150 mm travel (seat height 450 to 600 mm) | ANSI/BIFMA X5.1 / ISO 7173 Salon Chair Standards |
| seat cushion | Contoured high-density foam seat pad | 510–520 x 470–490 x 90–100 mm | Salon seating ergonomic guidelines |
| backrest | Ergonomic lumbar support backrest | 480–500 x 75–80 x 380–420 mm (100–102° angle) | Commercial styling chair ergonomics |
| footrest assembly | Forward cantilevered client footrest | 320–340 mm W x 440–480 mm projection at Z = 80–100 mm | Takara Belmont / REM UK footrest geometry |

## Bounds & Stats
- `STD_styling_chair__classic`: 635.0 x 817.2 x 932.5 mm, **11,456 tris**
- `STD_styling_chair__modern`: 605.0 x 778.3 x 932.0 mm, **6,404 tris**
- `STD_styling_chair__premium`: 635.2 x 917.3 x 880.6 mm, **9,236 tris**
- Total combined triangles across all 3 variants: **27,096 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~8.5 s / frame** (Total 3-view contact sheet 25.21 s).

## Variants
1. `classic`:
   - Heavy round chrome disc hydraulic base (Ø580 mm) with perimeter rubber gasket and central dome.
   - Polished mirror-chrome hydraulic column with 150 mm stroke travel.
   - Forward chrome foot pump pedal lever with ribbed black rubber tread pad.
   - Deep-tufted black diamond-quilted leather upholstery (`leather_black_diamond`) with perimeter seam piping welt and chrome tuft button studs.
   - Curved chrome tubular armrests (Ø28 mm) with padded black leather arm pads.
   - Classic chrome T-bar footrest with textured rubber footpads.
2. `modern`:
   - Low-profile matte black square hydraulic base (520 x 520 mm) with radiused corners.
   - Matte black hydraulic pump shroud, piston column, and flat bar pedal lever.
   - Tan/cognac ribbed leatherette upholstery (`leather_cognac_ribbed`) featuring horizontal channel-stitched cushion segments (4 on seat, 5 on backrest).
   - Integrated padded armrests flowing seamlessly with the chair silhouette.
   - Suspended minimalist matte black U-shaped tubular footrest with rubber step plate.
3. `premium`:
   - Brushed champagne brass circular hydraulic base (Ø600 mm) with stepped convex profile.
   - Brushed champagne brass hydraulic cylinder and ergonomic cast brass foot pedal with engraved grip ridges.
   - Sculptural curved charcoal bucket / barrel tub seat shell (`leather_charcoal`) with tailored champagne contrast perimeter stitching.
   - Removable-look plump loose seat cushion pad with contrast welt cord.
   - Sculpted cast brass footrest platform with embossed linear non-slip relief ridges and tapered brass support arms.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` (seat cushion and footrest project towards `-Y`).

## Materials
- Upholstery: `leather_black_diamond` (#161617, rough 0.42), `leather_cognac_ribbed` (#8C4E26, rough 0.38), `leather_charcoal` (#28292B, rough 0.40)
- Accents & Stitching: `stitch_champagne` (#E6DAC0, rough 0.35)
- Metals: `chrome` (specular mirror finish), `steel_black_matte` (#1C1D1F), `brass_champagne` (#C8A563, metal 1.0, rough 0.24), `stainless`, `cast_iron_bracket`
- Rubber: `rubber_tread_black` (#121213, rough 0.82)

## Sources
- Takara Belmont Salon Seating Product Catalog (Minx, Cadilla, Dainty dimensions and pump specifications) — https://www.takarabelmont.com
- Belvedere USA Salon Styling Chairs Technical Data — https://www.belvedere.com
- Collins Manufacturing Salon Equipment Specifications — https://www.collisco.com
- ANSI/BIFMA X5.1 General Purpose Office & Salon Chairs - Tests.
