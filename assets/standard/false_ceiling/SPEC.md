# Specification: `#20 false_ceiling`

Building fabric architectural suspended ceiling modules with plenum void and structural concrete slab soffit.

## Dimensions & Physical Characteristics

- **Module Dimensions**: 2,400 × 2,400 mm bay footprint.
- **Plenum Depth**: 450 mm clear void from soffit ($z = +0.450\text{ m}$) to finished ceiling line ($z = 0.000\text{ m}$).
- **Structural Slab**: 2,400 × 2,400 × 40 mm reinforced concrete slab ($z = +0.450$ to $+0.490\text{ m}$) with formwork expansion joints and tie-rod holes.
- **Conventions**:
  - Metres, Z-up, front facing $-Y$.
  - Origin: Ceiling plane centre ($z = 0 = \text{underside of finished ceiling / tile face}$).
  - Body: Above $+Z$ in ceiling void.
- **Total Triangles**: 28,412 tris across all 3 variants (well within the $\le 80,000$ tris budget).
- **Cycles 720p Frame Render Time**: ~3.9 s / frame on local CPU (Total 3-view proof 11.95 s).

## Variants (3 Variants)

1. `gypsum` (`STD_false_ceiling__gypsum`):
   - **Footprint**: 2,400 × 2,400 × 541 mm · 9,060 tris.
   - **Description**: Monolithic seamless plasterboard ceiling with authentic 45° X-ray cutaway.
   - **Framing**:
     - MF6 Perimeter Channel: 27 × 20 × 27 mm cold-rolled galvanized steel along perimeter with integrated 15 × 15 mm architectural shadowline reveal bead.
     - MF7 Intermediate Channel: 45 × 15 × 0.9 mm primary channels at 1,200 mm pitch with circular hanger holes.
     - MF5 Ceiling Section (Furring Hat Channels): 80 × 26 mm hat profile at 400 mm pitch, clamped via MF9 wire connecting clips.
     - Suspension Drops: 25 × 25 × 0.8 mm galvanized angle cleats anchored to soffit with hex bolts.
   - **Lining**: 12.5 mm Gyproc moisture/fire plasterboard with stepped X-ray reveal showing gypsum core and paper liners, countersunk phosphate drywall screws, recessed black magnetic track lighting channel with twin LED spotlights, and trimless circular downlight bezel.

2. `grid` (`STD_false_ceiling__grid`):
   - **Footprint**: 2,400 × 2,400 × 572 mm · 5,964 tris.
   - **Description**: Armstrong Prelude 24 exposed T-bar suspension grid with modular acoustic tiles.
   - **Framing**:
     - Perimeter Wall Angle: 24 × 24 × 0.6 mm white baked-polyester L-moulding.
     - T24 Main Runners: 24 mm face, 38 mm bulb-and-web height running along Y at 600 mm pitch.
     - T24 Cross Tees: 24 mm face, 28 mm web height interlocking with staked steel end clips.
     - Suspension Drops: 9 galvanized 12-gauge (2.0 mm) tie-wires with authentic 3-twist pigtail wraps and ceiling screw-eye anchors.
   - **Tiles & Fixtures**:
     - Tegular Mineral Fibre Tiles: 595 × 595 × 15 mm rebated acoustic tiles with 6 mm drop face.
     - Inspection Void: One tile completely removed for MEP inspection.
     - Displaced Service Tile: One tile tilted diagonally across the T-bar flange.
     - Integrated Luminaire: One 600 × 600 mm modular backlit LED troffer panel with frosted diffuser.

3. `open` (`STD_false_ceiling__open`):
   - **Footprint**: 2,400 × 2,400 × 490 mm · 13,388 tris.
   - **Description**: Industrial architectural open ceiling with exposed concrete slab soffit, Unistrut trapeze grid, and suspended acoustic timber baffles.
   - **Structural & Framing**:
     - Concrete Soffit: Board-formed concrete deck with V-groove joints and 4 conical tie-rod plugs.
     - Unistrut Grid: Continuous heavy-duty P1000 channels (41.3 × 41.3 × 2.5 mm, slotted back) running along X at 1,200 mm pitch.
     - Drops: M10 threaded suspension rods with P1068 square channel washers and dual hex locknuts.
   - **Baffles & MEP**:
     - 10 Scandinavian White Oak Acoustic Baffles: 150 mm height × 25 mm thick × 2,360 mm length at 220 mm pitch.
     - Suspension: 1.5 mm stainless aircraft cables with brass adjustable clutch barrels.
     - Electrical EMT Conduit: 25 mm galvanized steel conduit with stamped 2-hole saddle clips and octagonal junction box.

## Engineering Sources

1. **Saint-Gobain Gyproc**: Gyproc MF Suspended Ceiling Technical Manual (Gypframe MF5, MF7, MF6 dimensions and 400 mm furring pitch).
2. **Armstrong World Industries**: Prelude 24 XL Exposed Tee System Catalog (T24 runner 24 × 38 mm, cross tee 24 × 28 mm, tegular rebate profiles).
3. **Unistrut**: General Engineering Catalog (P1000 channel 41.3 × 41.3 × 2.5 mm, P1068 channel washer, M10 hardware).

## Materials Used

- `fc_concrete_soffit`: Architectural cast concrete ($R = 0.82$, noise bump).
- `fc_gypsum_face`: Gyproc plasterboard off-white matte paint ($R = 0.88$).
- `fc_gypsum_core`: Dense aerated gypsum core with cut cross-section ($R = 0.92$).
- `fc_paper_liner`: Stepped paper liner edges ($R = 0.85$).
- `fc_mineral_tile`: Micro-fissured acoustic tile surface ($R = 0.80$).
- `fc_oak_baffle`: Warm Scandinavian white oak timber ($R = 0.48$).
- `galvanized`: Standard kit galvanized zinc spangle sheet metal.
- `tbar_white`: Pre-painted polyester white grid capping.
- `steel_brushed`, `stainless`, `brass`, `black_plastic`.

