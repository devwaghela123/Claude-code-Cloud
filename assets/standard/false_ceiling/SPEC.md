# Specification: `#20 false_ceiling`

Building fabric architectural suspended ceiling modules with plenum void and structural concrete slab soffit.

## Dimensions & Physical Characteristics

- **Module Dimensions**: 2,400 × 2,400 mm bay footprint per module (8,800 × 2,400.8 × 572.0 mm total assembly bounding box across all 3 variants with 800 mm separation buffers).
- **Plenum Depth**: 450 mm clear void from soffit ($z = +0.450\text{ m}$) to finished ceiling line ($z = 0.000\text{ m}$).
- **Structural Slab**: 2,400 × 2,400 × 40 mm reinforced concrete slab ($z = +0.450$ to $+0.490\text{ m}$) with formwork expansion joints and tie-rod holes.
- **Conventions**:
  - Metres ($1.0\text{ unit} = 1.0\text{ m}$), Z-up, front facing $-Y$.
  - Origin: Ceiling plane centre ($z = 0.000\text{ m} = \text{underside of finished ceiling / tile face}$).
  - Body: Above $+Z$ in ceiling void up to slab soffit at $z = +0.450\text{ m}$.
  - Drops: Drop fixtures (bezels, track spots, baffle fins) extend below datum down to $z \approx -0.050\text{ m}$.
- **Total Triangles**: **35,708 evaluated triangles** across all 3 variants combined (well within the $\le 80,000$ secondary/modular unit budget; 55.4% safety headroom).
- **Cycles 720p 48 spp Frame Render Time**: ~8.5 s / frame on local Apple Silicon CPU (~25.5 s total for 3-view 2160×720 contact sheet).

## Variants Table (3 Distinct Variants)

| Variant Key | Root Empty | Bounding Envelope (W × D × H) | Structural Soffit | Primary Framing & Pitch | Acoustic Lining & Finish | MEP & Lighting Fixtures | Triangle Count |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `gypsum` | `STD_false_ceiling__gypsum` | 2,400 × 2,400 × 541 mm | Smooth concrete deck at $z=+0.450\text{ m}$ | Gypframe MF7 channels @ 1,200 mm pitch, MF5 furring hats @ 450 mm pitch, MF8 angle hangers | 12.5 mm Gyproc board with 45° X-ray reveal (gypsum core + paper liners), phosphate drywall screws | Recessed circular Ø80 mm downlight + recessed magnetic micro-track with 2 spots | 8,444 tris |
| `grid` | `STD_false_ceiling__grid` | 2,400 × 2,400.8 × 572 mm | Smooth concrete deck at $z=+0.450\text{ m}$ | Armstrong Prelude 24 XL Peakform runners & cross tees @ 600 mm pitch, 12-ga tie-wire pigtails | 595×595×15 mm Dune/Cortega tegular tiles (6 mm drop), tilted inspection tile, open void | 600×600 mm backlit LED troffer panel + 2-slot linear supply diffuser with plenum boot & Ø150 mm collar | 7,040 tris |
| `open` | `STD_false_ceiling__open` | 2,400 × 2,400 × 490 mm | Board-formed concrete deck with V-groove & tie-rod plugs | Unistrut P1000 slotted trapeze @ 1,200 mm, M10 threaded rods, P1068 channel washers & dual locknuts | 15 Scandinavian white oak acoustic baffles (150×25 mm) @ 150 mm pitch, aircraft cables, brass clutches | Continuous suspended linear LED extrusion luminaire, overhead Ø200 mm spiral duct with lockseams, EMT conduit & J-box | 20,224 tris |
| **Combined** | **Asset #20 Library** | **8,800 × 2,400.8 × 572 mm** | **Uniform $z=+0.450\text{ m}$ Soffit** | **TDS Catalog Compliant (±5 mm)** | **Plasterboard, Mineral Fiber, White Oak** | **Downlight, Track, Troffer, Diffuser, LED, Duct** | **35,708 tris** |

---

## Detailed Engineering Component Breakdown

### 1. `gypsum` (`STD_false_ceiling__gypsum`)
- **System**: Saint-Gobain Gyproc MF Concealed Suspended Ceiling System (BS EN 13964:2014 & EN 14195).
- **Gypframe MF6A Perimeter Channel**: Cold-rolled galvanized steel perimeter channel ($27\text{ mm}$ upper leg, $20\text{ mm}$ base, $27\text{ mm}$ lower leg, $0.50\text{ mm}$ gauge) fixed along all 4 perimeter boundaries at $z = +0.014\text{ m}$, paired with an architectural $15 \times 15\text{ mm}$ black shadowline reveal bead at $z = -0.0075\text{ m}$.
- **Gypframe MF7 Primary Channels**: Cold-rolled galvanized C-sections ($45\text{ mm}$ web height, $15\text{ mm}$ flanges, $0.90\text{ mm}$ steel thickness) running parallel to Y at $x = -0.60\text{ m}$ and $x = +0.60\text{ m}$ ($1,200\text{ mm}$ on-center pitch, level $z = +0.055\text{ m}$). Stamped $\varnothing 12\text{ mm}$ circular hanger web holes at $300\text{ mm}$ centers.
- **Gypframe MF8 Suspension Cleats & Drops**: 4 drop points at $(x=\pm 0.60\text{ m}, y=\pm 0.60\text{ m})$ with $40 \times 40 \times 3\text{ mm}$ galvanized soffit cleats anchored with M8 expansion bolts, $25 \times 25 \times 0.8\text{ mm}$ angle drops spanning $z = +0.448\text{ m}$ to $+0.055\text{ m}$, and bolted connecting brackets clamping to MF7 webs.
- **Gypframe MF5 Ceiling Sections (Furring Hat Channels)**: Omega hat profile ($80\text{ mm}$ total width, $50\text{ mm}$ crown width, $26\text{ mm}$ overall depth, $15\text{ mm}$ fixing flanges each side, $0.50\text{ mm}$ gauge) running parallel to X at **450 mm centers** ($y = -0.90, -0.45, 0.00, +0.45, +0.90\text{ m}$). Clamped to MF7 channels via Gypframe MF9 spring-steel wire clips.
- **12.5 mm Gyproc Plasterboard Lining & Stepped 45° X-Ray Cutaway**: Saint-Gobain Gyproc $12.5\text{ mm}$ Wallboard lining at $z = -0.0125$ to $0.000\text{ m}$. Back half ($y \in [0.05, 1.17\text{ m}]$) and front-left quadrant ($x \in [-1.17, 0.0\text{ m}], y \in [-1.17, 0.05\text{ m}]$) are solid finished plasterboard. The front-right sector ($x > 0.05\text{ m}, y < 0.10\text{ m}$) features a 45° stepped X-ray reveal showcasing the internal galvanized framing. Cut cross-sections feature an authentic $11.7\text{ mm}$ aerated gypsum core (`fc_gypsum_core`) and $0.4\text{ mm}$ top/bottom kraft paper liners (`fc_paper_liner`).
- **Drywall Fasteners**: Bugle-head drywall screws ($\varnothing 3.5\text{ mm}$, $\varnothing 8\text{ mm}$ head, phosphate coated `fc_screw_phosphate`) countersunk along MF5 furring lines.
- **Architectural Lighting**: Recessed black magnetic micro-track channel ($35 \times 35 \times 800\text{ mm}$) at $x = -0.50\text{ m}$ with twin articulated cylindrical LED track spots, plus an architectural circular trimless downlight ($\varnothing 80\text{ mm}$ ceiling cutout, deep anti-glare stepped baffle, and warm white COB LED emitter).

### 2. `grid` (`STD_false_ceiling__grid`)
- **System**: Armstrong World Industries Prelude 24 XL Exposed Tee Suspension System (ASTM C635/C636 & EN 13964).
- **Wall Perimeter L-Angle**: $24 \times 24 \times 0.6\text{ mm}$ pre-painted Global White polyester finished L-angle trim around all 4 perimeter boundaries.
- **Armstrong Prelude 24 XL Main Runners**: Inverted T-bar with Peakform bulb top ($\varnothing 7\text{ mm}$ bulb, $38\text{ mm}$ total web height, $24\text{ mm}$ face capped in Global White steel) running parallel to Y at $x = -0.60, 0.00, +0.60\text{ m}$ ($600\text{ mm}$ pitch). Stamped hanger holes at $150\text{ mm}$ intervals.
- **Armstrong Prelude 24 XL Cross Tees**: $24\text{ mm}$ exposed face, $28\text{ mm}$ web height with staked stainless-steel override end clips interlocking at $y = -0.60, 0.00, +0.60\text{ m}$ ($600\text{ mm}$ pitch).
- **12-Gauge Tie-Wire Hangers**: 9 drop locations in a $3 \times 3$ grid anchored to the concrete soffit via forged steel screw eyebolts, featuring continuous 12-gauge ($2.05\text{ mm}$) galvanized tie-wire with authentic 3-twist tight spiral pigtail wraps at both top (eyebolt) and bottom (runner bulb).
- **Tegular Acoustic Mineral Fiber Tiles**: Nominal $600 \times 600\text{ mm}$ (exact $595 \times 595 \times 15\text{ mm}$) Armstrong Dune/Cortega tegular edge tiles with $6\text{ mm}$ shoulder drop face below T24 grid.
  - Open Inspection Void: Tile at $(x=+0.90\text{ m}, y=-0.90\text{ m})$ is completely removed to reveal the plenum void space and tie-wires.
  - Displaced Service Tile: Tile at $(x=+0.30\text{ m}, y=-0.90\text{ m})$ is tilted diagonally ($14^\circ$ pitch) across the T-bar grid.
  - Backlit LED Troffer Panel: Modular $600 \times 600\text{ mm}$ ($595 \times 595 \times 35\text{ mm}$) panel at $(x=+0.30\text{ m}, y=-0.30\text{ m})$ with white aluminium border, micro-prismatic frosted PMMA diffuser lens (`fc_troffer_diff`, emission strength 3.8), and plenum driver backbox.
- **Integrated Linear Slot Supply Air Diffuser Fixture**: Architectural 2-slot supply air diffuser ($595\text{ mm}$ length $\times 150\text{ mm}$ width) at $(x=-0.30\text{ m}, y=+0.30\text{ m})$.
  - Extruded white aluminium face frame with two $25\text{ mm}$ longitudinal supply air slots and aerodynamic black pattern controller blades.
  - Flanked by matching tegular mineral fiber acoustic tile filler panels on both sides.
  - Insulated galvanized sheet metal plenum boot box ($580 \times 180 \times 180\text{ mm}$) mounted directly above diffuser in void ($z = +0.012$ to $+0.192\text{ m}$).
  - Circular side spigot duct collar ($\varnothing 150\text{ mm}$ / 6" diameter, $45\text{ mm}$ length) with raised retention bead for flexible ductwork connection.

### 3. `open` (`STD_false_ceiling__open`)
- **System**: Unistrut Heavy-Duty Metal Framing Trapeze Grid & Architectural Linear Acoustic Baffle System (BS 6946:1988, ASTM A1011).
- **Concrete Soffit Deck**: $2,400 \times 2,400 \times 40\text{ mm}$ board-formed concrete slab soffit ($z = +0.450$ to $+0.490\text{ m}$) with horizontal formwork V-groove joints and 4 conical tie-rod plugs ($\varnothing 32\text{ mm}$ taper with $\varnothing 12\text{ mm}$ tie hole).
- **Unistrut P1000 Trapeze Framing**: Genuine cold-formed slotted steel channels ($41.3\text{ mm}$ width $\times 41.3\text{ mm}$ depth $\times 2.5\text{ mm}$ wall thickness, $7.5\text{ mm}$ inward return lips, hot-dip galvanized finish). Elongated $14.3 \times 28.6\text{ mm}$ back slots at $50.8\text{ mm}$ centers along spine. 2 continuous trapeze runs parallel to X at $y = -0.60\text{ m}$ and $y = +0.60\text{ m}$, level $z = +0.350\text{ m}$ ($1,200\text{ mm}$ pitch).
- **Suspension Rods & Hardware**: Continuous M10 Grade 4.6 threaded steel drop rods, galvanized ceiling baseplates ($60 \times 60 \times 4\text{ mm}$) with concrete anchor bolts, Unistrut P1068 square channel washers ($40 \times 40 \times 4.5\text{ mm}$), and dual M10 heavy hex locknuts ($17\text{ mm}$ across-flats) at 4 drop points ($(x=\pm 0.75\text{ m}, y=\pm 0.60\text{ m})$).
- **15 Vertical Scandinavian White Oak Acoustic Baffles**: 15 vertical linear fins ($150\text{ mm}$ height $\times 25\text{ mm}$ thick $\times 2,360\text{ mm}$ length) spaced at **150 mm on-center pitch** across the $2.4\text{ m}$ bay ($y = -1.05, -0.90, -0.75, -0.60, -0.45, -0.30, -0.15, 0.00, +0.15, +0.30, +0.45, +0.60, +0.75, +0.90, +1.05\text{ m}$). Finished bottom edge flush at $z = 0.000\text{ m}$, top at $z = +0.150\text{ m}$. Finished in Scandinavian white oak natural timber grain (`fc_oak_baffle`).
- **Aircraft Suspension Cables**: 30 suspension cable drops (2 per baffle at $x = \pm 0.60\text{ m}$) with $1.5\text{ mm}$ diameter 7×7 stainless steel aircraft wire, adjustable satin brass push-button clutch barrels ($\varnothing 8 \times 18\text{ mm}$, `brass`) mounted on top edge of baffles, and galvanized strut attachment clips.
- **Continuous Suspended Linear LED Luminaire**: Architectural extruded aluminium linear pendant fixture ($50\text{ mm}$ width $\times 75\text{ mm}$ height $\times 2,360\text{ mm}$ length) running parallel to X at $y = +0.075\text{ m}$ (mid-gap between baffles at $y=0.00$ and $y=+0.15$). Continuous flush opal satin PMMA diffuser lens (`fc_linear_led`, emission strength 5.0), endcaps, twin aircraft cable drops, and coiled white power lead rising to junction box.
- **Overhead Spiral HVAC Duct**: Circular spiral-wound galvanized steel duct ($\varnothing 200\text{ mm}$ / 8" outer diameter, $2,360\text{ mm}$ length) running along X at $y = -0.25\text{ m}, z = +0.330\text{ m}$ (top at $z = +0.430\text{ m}$, providing $20\text{ mm}$ clearance below concrete soffit; bottom at $z = +0.230\text{ m}$, providing $80\text{ mm}$ clearance above baffles). 5 continuous 4-ply lockseam spiral ribs, center coupling sleeve, and two galvanized split-ring hanger bands with M8 drop rods to slab.
- **Electrical EMT Conduit**: $25\text{ mm}$ outer diameter galvanized steel EMT conduit running along Y at $x = -0.85\text{ m}, z = +0.350\text{ m}$, supported by stamped 2-hole saddle clamps and connected to a $100 \times 100 \times 50\text{ mm}$ octagonal stamped galvanized junction box with cover plate and screws.

---

## Engineering Sources & Standards Cited (within ±5 mm)

1. **Saint-Gobain Gyproc**: Gyproc MF Suspended Ceiling Technical Manual & TDS (Gypframe MF5 furring hats 80×26 mm @ 450 mm pitch, MF7 primary channels 45×15×0.9 mm @ 1,200 mm pitch, MF6A perimeter channels 27×20×27 mm with 15 mm shadowline reveal, MF8 suspension cleats, Gyproc 12.5 mm plasterboard).
2. **Armstrong World Industries**: Prelude 24 XL Exposed Tee System Catalog (Peakform T24 main runners 24×38 mm, cross tees 24×28 mm with staked stainless clips, Dune/Cortega tegular acoustic tiles 595×595×15 mm with 6 mm rebate drop).
3. **Unistrut Metal Framing**: General Engineering Catalog No. 18 (P1000 slotted cold-formed channels 41.3×41.3×2.5 mm, P1068 square channel washers 40×40×4.5 mm, M10 hardware).
4. **ASTM International / European Standards**: ASTM C635/C636 (metal suspension systems), ASTM A641 (12-gauge galvanized tie-wire), BS EN 13964:2014 (suspended ceiling requirements), BS 6946:1988 (metal channel framing).

---

## Materials Used

- `fc_concrete_soffit`: Architectural cast concrete ($R = 0.82$, procedural noise bump).
- `fc_gypsum_face`: Gyproc plasterboard off-white matte paint finish ($R = 0.88$, subtle procedural noise).
- `fc_gypsum_core`: Dense aerated cut gypsum core ($R = 0.92$, procedural porosity bump).
- `fc_paper_liner`: Stepped kraft paper liner edge ($R = 0.85$).
- `fc_mineral_tile`: Micro-fissured acoustic mineral fiber tile surface ($R = 0.80$, procedural fissure bump).
- `fc_oak_baffle`: Warm Scandinavian white oak natural timber grain ($R = 0.48$, procedural wood grain).
- `fc_troffer_diff`: Micro-prismatic frosted PMMA optical diffuser ($R = 0.25$, emission strength 3.8).
- `fc_linear_led`: Opal satin PMMA linear luminaire diffuser lens ($R = 0.20$, emission strength 5.0).
- `fc_track_led`: High-output COB LED emitter lens ($R = 0.20$, emission strength 6.0).
- `fc_screw_phosphate`: Black phosphate anti-corrosion coated steel ($R = 0.60$, metallic 0.70).
- `galvanized`: Standard kit galvanized zinc spangle sheet metal (`std.M("galvanized")`).
- `tbar_white`: Baked polyester Global White capping (`std.M("white_abs", rough=0.32)`).
- `steel_brushed`, `stainless`, `brass`, `chrome`, `black_plastic`, `rubber`.

---

## Deliverables & File Size Verification

- `build.py`: 37,468 bytes — Deterministic build script, runs with exit code 0 from `/tmp`.
- `false_ceiling.glb`: 1,111,972 bytes (~1.06 MB) — Clean Y-up glTF export with modifiers applied. Total evaluated triangles: 35,708.
- `false_ceiling.blend`: 261,198 bytes (~255 KB) — Compressed Blender project file (strictly $< 25\text{ MB}$).
- `SPEC.md`: Complete engineering specification citing datasheets within $\pm 5\text{ mm}$.
- `proof.jpg`: 66,151 bytes — 2160 × 720 (3:1 aspect ratio) Cycles CPU 48 spp Strategy A hero row contact sheet.
