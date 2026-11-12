# window_unit · v1 (12 Nov 2026)

Architectural window units with frame, weatherseals, and architectural glazing. Asset #29 in the AVITOR Standard Kit (Tier 3: Installation and Building Fabric).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/window_unit/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| 2-track sliding window frame | Extruded powder-coated aluminium 2-track frame | 1200 x 80 x 1200 mm (40 mm face sightline) | AAMA/WDMA/CSA 101/I.S.2/A440-17, IS 1948 |
| sliding sash panels (twin) | 2 interlocking sliding sashes with nylon roller carriages | 610 x 32 x 1108 mm each (60 mm interlock overlap) | Schüco / Alumil Sliding Window System Catalogs |
| 6 mm toughened safety glass | Monolithic toughened float glass with EPDM gaskets | 536 x 6 x 1034 mm daylight panel | ASTM C1048 / IS 2553 Specification for Safety Glass |
| drainage weep slots & caps | CNC-milled sill weep slots with hooded baffle caps | 36 x 8 x 14 mm baffle caps @ 700 mm pitch | AAMA 501.1 Water Penetration Resistance Standards |
| casement with transom frame | Thermally broken aluminium frame (65 mm depth) | 900 x 65 x 1500 mm (45 mm face sightline) | Reynaers MasterLine 8 / Kawneer AA 720 Windows |
| operable casement sash | Side-hung sash with concealed 4-bar friction stays | 798 x 45 x 1010 mm (lower bay to 1100 mm transom) | BS 6375-1 / BS 6375-2 Weather Tightness of Windows |
| top awning transom vent | Top-hung awning sash vent with cam latch | 798 x 45 x 310 mm (transom vent bay) | Architectural Awning & Casement Fenestration Specs |
| 24 mm Double Glazing (DGU) | 6 mm Low-E + 12 mm argon spacer + 6 mm clear toughened | 704 x 24 x 916 mm (casement), 704 x 24 x 216 mm (transom) | EN 1279 Insulating Glass Units, Saint-Gobain Planitherm |
| multi-point espagnolette | Champagne bronze architectural espagnolette handle | 26 x 34 x 140 mm escutcheon, Ø18 mm lever grip | Roto Frank / Siegenia Aubi Espagnolette Standards |
| fixed picture window frame | Heavy structural curtain wall / storefront framing | 1800 x 150 x 2400 mm (50 mm sightline) | Kawneer 1600 Curtain Wall System / Wausau 8000 |
| central structural mullion | Deep structural aluminium mullion (150 x 50 mm) | 50 x 150 x 2300 mm with polyamide thermal strut | AAMA TIR-A8 Structural Performance of Mullions |
| 13.52 mm laminated glass | 6 mm clear + 1.52 mm PVB + 6 mm solar-control glass | 845 x 13.52 x 2320 mm each (twin lites) | Kuraray SentryGlas / Guardian SunGuard Solar Laminated |
| sub-sill drainage flashing | Extruded aluminium sub-sill flashing with drip lip | 1840 x 190 x 10 mm | SMACNA Architectural Sheet Metal Window Sills |

## Bounds & Stats
- `STD_window_unit__sliding_2track`: 1200.0 x 115.5 x 1200.0 mm, **5,640 tris**
- `STD_window_unit__casement_transom`: 900.0 x 107.0 x 1500.0 mm, **4,512 tris**
- `STD_window_unit__fixed_picture`: 1840.0 x 190.0 x 2410.0 mm, **3,760 tris**
- Total combined triangles across all 3 variants: **13,912 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~19.5 s / frame** (Total 3-view contact sheet 58.97 s).

## Variants
1. `sliding_2track`:
   - 2-track 2-panel powder-coated aluminium sliding window (1200 x 1200 mm, RAL 7016 anthracite grey `powder_coat_anthracite`).
   - Dual raised guide tracks on sill with bottom-mounted concealed nylon roller carriages on stainless axles.
   - Central interlocking meeting stiles with extruded interlocking hook fins and wool pile brush seals to eliminate draughts.
   - 6 mm clear toughened safety glass bedded in wrap-around EPDM glazing gaskets.
   - Recessed stainless steel crescent sash lock and cam latch on inner meeting stile.
   - Exterior sill drainage weep holes with hooded snap-on plastic baffle caps preventing wind-driven water ingress.
2. `casement_transom`:
   - Architectural casement window with upper awning transom vent (900 x 1500 mm, matte black `powder_coat_matte_black`).
   - Thermally broken 65 mm deep extruded aluminium outer frame with horizontal transom mullion bar at Z = 1.100 m.
   - Lower bay (900 x 1100 mm): side-hung operable casement sash supported on concealed heavy-duty stainless steel 4-bar friction stay hinges with dual EPDM compression bubble seals.
   - Ergonomic architectural multi-point espagnolette locking handle in champagne bronze (`bronze_architectural`) on active stile with internal shoot bolts.
   - Upper bay (900 x 400 mm): top-hung operable awning transom vent sash with lower cam latch.
   - 24 mm Double Glazed Units (DGU) comprising 6 mm solar-control tinted glass (`glass_dgu_tinted`), 12 mm warm-edge black desiccant spacer, and 6 mm inner clear glass.
3. `fixed_picture`:
   - Commercial floor-to-ceiling fixed picture window (1800 x 2400 mm, dark architectural bronze `alum_comm_bronze`).
   - Heavy 150 x 50 mm commercial structural mullion and frame profiles with continuous 14.8 mm polyamide thermal break struts.
   - Central vertical mullion dividing the frame into two grand picture lites with daylight openings of 825 x 2300 mm.
   - 13.52 mm high-performance solar-control laminated glass (`glass_laminated_solar`) secured by exterior structural pressure plates with snap-on face caps and heavy EPDM wedge gaskets.
   - Heavy extruded sub-sill flashing channel with 15 mm projected drip edge for facade water runoff.

## Origin & Orientation
- **Origin:** (0, 0, 0) at the bottom centre of the window frame sill. Front faces `-Y` (exterior facade view with glass face caps and weep baffles).

## Materials
- Aluminium Profiles: `powder_coat_anthracite` (#323538, rough 0.45), `powder_coat_matte_black` (#1C1D1E, rough 0.48), `alum_comm_bronze` (#3B342E, metal 0.7, rough 0.38), `alum_track_mill` (#B0B4B7, metal 0.85, rough 0.32)
- Architectural Glazing: `glass_toughened_clear` (rough 0.015, trans 1.0, ior 1.52), `glass_dgu_tinted` (#547078, trans 0.88, ior 1.54), `glass_laminated_solar` (#425862, trans 0.85, ior 1.53)
- Gaskets & Weatherstripping: `epdm_gasket_black` (#18191B, rough 0.68), `wool_pile_grey` (#4A4C4E, rough 0.90), `polyamide_thermal_break` (#1F2022, rough 0.75), `plastic_weep_cap` (#282A2C, rough 0.40), `nylon_roller_white` (#EEEEEC, rough 0.35)
- Hardware: `stainless`, `bronze_architectural` (#856846, metal 0.95, rough 0.25)

## Sources
- AAMA / WDMA / CSA 101/I.S.2/A440-17 North American Fenestration Standard (NAFS)
- BS 6375 Parts 1 & 2 (Classification for weathertightness and operation of doors and windows)
- IS 1081 / IS 1948 (Code of Practice for Fixing & Finishing of Metal Doors, Windows and Ventilators)
- EN 1279 Parts 1–6 (Glass in building - Insulating glass units)
- Kawneer Architectural Aluminum Storefront & Curtain Wall Framing Systems Technical Data
- Reynaers Aluminium MasterLine 8 High Performance Windows & Doors Specification Catalog
