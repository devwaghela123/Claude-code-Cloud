# ahu · v1 (12 Nov 2026)

Commercial and industrial Air Handling Units (AHU) meeting Eurovent / AHRI 430 standards. Asset #63 in the AVITOR Standard Kit (Factory Pack / Film 04).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/ahu/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| modular rooftop ahu | Weatherproof outdoor factory AHU with rain hood & plug fan | 4080 x 2202 x 2205 mm | Daikin Modular CA / Carrier 39M Series |
| hygienic cleanroom ahu | Stainless steel pharmaceutical cleanroom AHU | 3520 x 1665 x 1935 mm | FläktGroup Cleanpak / Trox Air Handling |
| compact ceiling ahu | Low-profile horizontal suspended AHU with DIDW blowers | 2530 x 1460 x 1356 mm (with rods) | Systemair Topvex / Trane Commercial Suspended |
| pentapost casing | RAL 7035 aluminium thermal break frame & 50mm PU panels | 3800 x 1800 x 1950 mm body | Eurovent Certified AHU Casing Standards |
| backward-curved plug fan | Direct-drive EC/VFD backward-curved centrifugal fan | Ø760 mm impeller, 11 kW VFD motor | Ziehl-Abegg / Rosenberg Commercial Plug Fans |
| chilled water coil | Copper tube / aluminium fin cooling coil with Belimo valve | DN65 headers, 3-way modulating valve | Belimo CCV Characterized Control Valves |
| bag filter bank | MERV 13 / F7 high-efficiency synthetic pocket bag filters | 6 pockets, 592 x 592 x 350 mm | Camfil Hi-Flo / AAF International |
| HEPA terminal frame | H14 HEPA micro-glass pleated filter cell | 1420 x 1520 x 90 mm pack, 99.995% @ 0.3µm | Camfil Absolute / Donaldson Cleanroom Filters |
| Magnehelic gauges | Dwyer Series 2000 differential pressure dial gauges | Ø114 mm round dial, 0-500 Pa range | Dwyer Instruments Magnehelic Specifications |
| UV-C lamp bank | Germicidal disinfection quartz lamps (254 nm peak) | 4 vertical tubes, 1250 mm arc length | Philips TUV / American Ultraviolet HVAC |

## Bounds & Stats
- `STD_ahu__modular_outdoor_rooftop_ahu`: 4080.0 x 2201.5 x 2205.0 mm, **15,360 tris**
- `STD_ahu__indoor_hygienic_cleanroom_ahu`: 3520.0 x 1665.0 x 1935.0 mm, **13,856 tris**
- `STD_ahu__compact_ceiling_suspended_ahu`: 2530.0 x 1460.0 x 1356.0 mm, **5,700 tris**
- Total combined triangles across all 3 variants: **34,916 tris** (Strictly within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~32 s / frame** (Total 3-view contact sheet 97.68 s).
- Blend file size: **183 KB** (Compressed, well below 25 MB limit).
- GLB file size: **734 KB** (Well below 20 MB limit).

## Variants
1. `modular_outdoor_rooftop_ahu`:
   - Heavy structural steel base channel frame (UNP 140) with 4 reinforced crane lifting lugs.
   - Double-skin 50 mm polyurethane insulated panels in powder-coated RAL 7035 light grey with pentapost anodized aluminium profile framework and thermal breaks.
   - Overhanging weather-resistant standing-seam sloped rain roof hood.
   - Left-side fresh air intake louvres with 14 aluminium blades and internal galvanized wire bird screen.
   - 3 front access doors with heavy-duty quarter-turn compression latch handles, perimeter rubber compression gaskets, and circular double-glazed inspection sight glasses.
   - Direct-drive backward-curved plug fan impeller with VFD variable-frequency drive inverter cabinet and LED telemetry display mounted on casing.
   - Chilled water coil header with DN65 insulated supply/return pipe drops and Belimo motorized 3-way modulating valve in signature safety orange.
   - Supply air discharge rectangular duct collar with heavy grey canvas flexible vibration isolation collar.

2. `indoor_hygienic_cleanroom_ahu`:
   - Designed for pharmaceutical and semiconductor cleanroom environments compliant with EN 1886 and DIN 1946-4 standards.
   - Seamless double-skin 316 polished stainless steel exterior and coved internal corners to prevent particulate accumulation.
   - Mounted on 6 stainless sanitary tubular legs with flanged plinth feet.
   - Flush inspection doors with recessed stainless twist latches.
   - 3 Dwyer Magnehelic differential pressure dial gauges (Ø114 mm with chrome bezels) mounted on the front fascia with copper sensing tubes to monitor pressure drops across Pre-filter, Bag filter, and HEPA filter stages.
   - Internal dual-stage filtration: 6-pocket MERV 13 synthetic bag filter array and H14 high-efficiency particulate air (HEPA) blue terminal holding frame.
   - UV-C germicidal disinfection lamp bank featuring 4 vertical quartz lamps emitting at 254 nm.
   - Multi-directional sloped 316 stainless condensate drain pan with drain connection.

3. `compact_ceiling_suspended_ahu`:
   - Low-profile horizontal air handling unit (2400 x 1200 x 650 mm) designed for false-ceiling or exposed overhead industrial installation.
   - Suspended by 4 galvanized M12 threaded ceiling rods equipped with neoprene anti-vibration spring isolator mounts.
   - Bottom-hinged dual filter access doors with quick-release chrome cam latches for rapid filter replacement from below.
   - Dual forward-curved double-inlet double-width (DIDW) centrifugal blowers with direct-drive motor.
   - Side direct expansion (DX) refrigerant cooling coil connections with copper liquid/suction lines, brass service valves, and condensate drain spigot.
   - Front supply air discharge plenum with heavy canvas flexible duct connector and rear return air intake flange.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre.
- **Orientation:** Front (access door side) faces `-Y`.
- **Utility & Hydronic Ports:**
  - `PORT_water_chilled_in`, `PORT_water_chilled_out`: Chilled water hydronic supply and return pipe connections.
  - `PORT_dx_liquid_in`, `PORT_dx_suction_out`: DX refrigerant lines with service valves.
  - `PORT_drain_condensate`: Condensate wastewater drain connections.
  - `PORT_power_3ph`, `PORT_power_1ph`, `PORT_power_cleanroom`: Electrical connections for fans and UV-C systems.

## Materials
- Metals: `pentapost_aluminium` (#A8ACB0, metal 0.9, rough 0.25), `stainless_cleanroom_316` (#D5D8DC, metal 1.0, rough 0.14), `structural_channel_steel` (#282C30), `galvanized`, `chrome`, `copper`, `brass`.
- Casings & Insulation: `casing_ral7035` (#C8CCCE, rough 0.38), `armaflex_insulation_black` (#1A1B1C), `canvas_flexible_collar` (#4A4E52), `rubber_black`.
- Components & Indicators: `belimo_actuator_orange` (#E65100), `hepa_filter_frame_blue` (#0D47A1), `filter_media_white` (#E0E2E5), `uvc_germicidal_lamp` (emissive 254nm purple/blue), `magnehelic_gauge_dial`, `vfd_display_matrix` (emissive green), `inspection_sight_glass`.

## Sources
- Eurovent Certified Performance for Air Handling Units (EN 1886 / EN 13053) — https://www.eurovent-certification.com
- AHRI Standard 430: Performance Rating of Central Station Air-Handling Unit Supply Fans — https://www.ahrinet.org
- Daikin Applied Modular Central Station Air Handling Units — https://www.daikinapplied.com
- Carrier 39M Custom and Semi-Custom Air Handlers — https://www.carrier.com
- Camfil Cleanroom & Hospital HVAC Filtration Standards (EN 1822 / ISO 29463) — https://www.camfil.com
- Dwyer Instruments Series 2000 Magnehelic Differential Pressure Gages — https://www.dwyer-inst.com
