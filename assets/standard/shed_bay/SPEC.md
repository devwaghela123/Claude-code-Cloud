# shed_bay · v1 (12 Nov 2026)

Industrial factory portal frame, truss girder, and sawtooth roof bay modules. Asset #64 in the AVITOR Standard Kit (Factory Pack / Film 04).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/shed_bay/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| standard PEB portal bay | Built-up tapered portal frame with purlins & crane bracket | 6500 x 6400 x 7045 mm (6.0m clear bay) | MBMA / Kirby / Butler PEB Systems |
| heavy lattice truss bay | Laced twin-channel column bay with Pratt roof truss | 6550 x 6450 x 7676 mm (6.0m clear bay) | AISC 360 / British Steel Industrial Framing |
| sawtooth northlight bay | Textile sawtooth clerestory roof bay on CHS tubular columns | 6480 x 6480 x 6348 mm (6.0m clear bay) | Historic & Modern Northlight Factory Specs |
| built-up tapered column | Built-up welded plate I-section (taper 350 to 700 mm) | 700 x 240 x 4750 mm | PEB Structural Engineering Standards |
| bolted haunch connection | Moment-resisting bolted haunch with flange stiffeners | 300 x 260 x 400 mm plate, M24 bolts | SCI P398: Joints in Steel Construction |
| cold-formed Z-purlins | Galvanized cold-formed Z200 profile roof purlins | 200 x 65 x 6000 mm run | Lysaght Z-Purlins / Metsec Structural |
| overhead crane runway | HEB 260 runway girder with hardened steel crane rail | 220 x 6000 x 340 mm assembly | CMAA 70 / Industrial Overhead Crane Rails |
| Pratt roof truss | Back-to-back angle top/bottom chords with web struts | 6000 x 120 x 1500 mm depth | Traditional Industrial Pratt Truss Standards |
| northlight clerestory | Steep 75° glazed window wall with wired industrial glass | 6000 x 50 x 1450 mm window band | Pilkington Wired Safety Glass / Factory Glazing |
| valley box gutter | Galvanized continuous box gutter with rainwater hopper | 350 x 6000 x 240 mm gutter, 380 mm hopper | Industrial Rainwater Drainage Standards |

## Bounds & Stats
- `STD_shed_bay__standard_peb_tapered_portal`: 6500.0 x 6400.0 x 7045.3 mm, **16,348 tris**
- `STD_shed_bay__heavy_truss_lattice_girder`: 6550.0 x 6450.0 x 7675.6 mm, **20,020 tris**
- `STD_shed_bay__sawtooth_northlight_bay`: 6480.0 x 6480.0 x 6348.4 mm, **9,656 tris**
- Total combined triangles across all 3 variants: **46,024 tris** (Strictly within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~11 s / frame** (Total 3-view contact sheet 33.99 s).
- Blend file size: **183 KB** (Compressed, well below 25 MB limit).
- GLB file size: **885 KB** (Well below 20 MB limit).

## Variants
1. `standard_peb_tapered_portal`:
   - Complete 6.0 m x 6.0 m pre-engineered building (PEB) portal frame bay with two structural frames (front and rear at Y = ±3.0 m).
   - Built-up tapered I-beam steel columns (tapering from 350 mm at base to 700 mm at haunch) in architectural structural blue (`structural_peb_blue`, #203E5F) mounted on heavy baseplates with 4 anchor bolts and triangular stiffener plates.
   - Heavy bolted haunch moment connections joining columns to tapered roof rafters.
   - Interior column corbels supporting a continuous yellow crane runway beam (HEB 260) with hardened steel crane rail at Z = 3.55 m.
   - 5 runs of cold-formed galvanized Z-purlins (Z200 profile) per roof slope and 3 wall girts per side wall.
   - Insulated trapezoidal sandwich roof panels (RAL 9002 off-white) featuring a continuous 1.2 m wide translucent polycarbonate skylight strip allowing daylight into the factory bay.
   - Galvanized eave box gutter and vertical downpipe.

2. `heavy_truss_lattice_girder`:
   - Heavy structural steel framing in industrial red oxide primer (`structural_red_oxide`, #853229).
   - Laced twin-channel columns: Two UPN 240 steel channels laced together with 10 diagonal steel flat batten bars.
   - Parallel-chord Pratt roof truss spanning the 6.0 m clear width (bottom tie chord at Z = 4.80 m, ridge at Z = 6.30 m) with vertical struts, diagonal web tension bars, and welded gusset plates at all panel joints.
   - Longitudinal truss tie beams connecting front and rear frames.
   - Roof horizontal X-bracing tension rods with central chrome turnbuckles to resist longitudinal wind and crane braking loads.
   - Sinusoidal corrugated metal roof panels, corrugated side wall sheeting, and half-round galvanized eave gutter with downpipe.

3. `sawtooth_northlight_bay`:
   - Historic and modern precision manufacturing / textile sawtooth roof design engineered to harvest glare-free northern daylight.
   - Tubular circular hollow section (CHS Ø219 mm) structural steel columns in dark anthracite with circular baseplates, welded top caps, and diagonal tubular knee-brace struts.
   - Continuous horizontal valley girder supporting the asymmetric sawtooth profile.
   - North-facing steep clerestory window wall (75° pitch) with steel mullions and wired industrial safety glass panels.
   - South-facing 30° sloped insulated sandwich panel roof deck shedding rainwater into deep galvanized valley box gutters (400 x 300 mm) equipped with external rainwater hopper collector boxes and vertical downpipes.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre.
- **Orientation:** Front faces `-Y`.
- **Modularity:** Seamlessly tileable along Y (bay-to-bay) and expandable along X (multi-span portal frames).

## Materials
- Structural Steels: `structural_peb_blue` (#203E5F, rough 0.38), `structural_red_oxide` (#853229, rough 0.55), `structural_charcoal` (#26292D, rough 0.45).
- Cold-Formed & Hardware: `galvanized_cold_formed` (#A8ADB2, metal 0.85, rough 0.30), `galvanized`, `chrome_turnbuckle` (metal 1.0, rough 0.05).
- Cladding & Glass: `sandwich_panel_ral9002` (#D2D5D8, rough 0.35), `corrugated_metal_grey` (#7A8086, metal 0.8, rough 0.40), `skylight_polycarbonate` (translucent blue-white), `clerestory_wired_glass` (translucent wired safety glass).
- Machinery & Accents: `crane_safety_yellow` (#F5B000), `crane_rail_hardened` (#3C4044).

## Sources
- MBMA: Metal Building Systems Manual (Portal Frame Design & Purlin Specifications) — https://www.mbma.com
- AISC 360: Specification for Structural Steel Buildings — https://www.aisc.org
- SCI P398: Joints in Steel Construction — Moment-Resisting Joints to Eurocode 3.
- Butler Manufacturing / Kirby Building Systems Pre-Engineered Structural Standards.
- British Steel / Corus Construction Industrial Building Modules.
