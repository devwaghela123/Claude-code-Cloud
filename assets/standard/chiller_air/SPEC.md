# chiller_air · v1 (12 Nov 2026)

Commercial air-cooled liquid chiller (comparison "regular way" large-building chilled water plant for factories, hospitals, commercial hotels, and IT campuses).
Represents the legacy centralized chilled-water alternative to AVITOR: large rooftop/yard machinery with twin V-bank condenser coils, top vertical discharge axial fans, semi-hermetic screw compressors, insulated shell-and-tube evaporator, 3" flanged hydronic headers, and microprocessor touchscreen controller.

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python assets/standard/chiller_air/build.py`

## Dimensions (metres in the file)
| component | specification | dimensions | source |
|---|---|---|---|
| overall package | Complete air-cooled package footprint | 2.200 x 1.150 x 1.850 m (L x W x H) | Carrier 30XA AquaForce (100 kW / 30 TR); Trane Sintesis RTAF; Daikin EWAD-TZ |
| condenser coils | Twin V-bank microchannel aluminium coils | 2x V-banks, 460 mm slab width x 1,850 mm length | AHRI 550/590 microchannel V-bank geometry |
| condenser fans | 2x top axial discharge fans with cowls | Ø800 mm impeller, 5 sickle blades, wire mesh dome | EBM-Papst / Ziehl-Abegg Ø800 mm industrial fans |
| compressor section | Acoustic enclosure with perforated louvres | 1.110 x 1.850 x 0.700 m (housing 2 screw compressors) | Low-noise compressor acoustic jacket |
| evaporator | Insulated shell-and-tube heat exchanger | Ø280 mm diameter x 1,700 mm length | Direct expansion / flooded shell-and-tube evaporator |
| hydronic headers | 3" (DN80) flanged supply and return | Ø90 mm pipe with Class 150 ANSI flanges | EN 1092-1 / ANSI B16.5 DN80 connections |
| control cabinet | Front double-door enclosure + touchscreen | 1.070 x 0.280 x 0.850 m | Industrial NEMA 4X / IP55 control cubicle |
| base frame | Structural C-channel steel skid with lifting lugs | 1.150 x 2.200 x 0.120 m + rubber footings | Machinery base framing |

Bounds: 1.150 x 2.200 x 1.850 m.

## Origin, orientation, ports
- **Origin:** Floor centre `(0, 0, 0)`.
- **Front:** Faces `-Y` into the service yard (front electrical control cabinet facing camera).
- **Ports (departure local -Z):**
  - `PORT_chw_supply_1`: 3" flanged chilled water departure `(0.595, 0.350, 0.720)`, local -Z pointing `+X` (out right side).
  - `PORT_chw_return_1`: 3" flanged chilled water return `(0.595, -0.150, 0.720)`, local -Z pointing `+X` (out right side).

## Materials
- Casing: `chiller_panel_grey` (`#D2D5D4`, rough 0.38, noise 0.06)
- Frame: `chiller_frame_dark` (`#2E3134`, metallic 0.7, rough 0.42)
- Coils: `aluminium_fin` (metallic 1.0, rough 0.28, noise 0.1)
- Fan cowls: `fan_cowl_dark` (`#35383B`, rough 0.35)
- Fan blades: `fan_blade` (`#1C1D1F`, rough 0.35)
- Copper loops & valves: `copper`, `brass`
- Guards: `guard_wire` (galvanized/chrome wire mesh)
- Evaporator: `insulation_black` (closed-cell nitrile foam, rough 0.85, bump 0.25)
- Piping: `label_blue` (supply/return headers), `pipe_cast_iron`
- Control: `chiller_touch_lcd` (touchscreen UI), `run_lamp_green`, `alarm_lamp_amber`, `iso_handle_red`

## Stats
- Triangles: 144,244 triangles (hero commercial plantroom equipment). Budget: 250k hero budget.
- Render time: ~11s per 720p 48-sample Cycles frame.

## Sources
- AHRI Standard 550/590 (I-P): Performance Rating of Water-Chilling and Heat Pump Water-Heating Packages Using the Vapor Compression Cycle.
- Carrier 30XA AquaForce Air-Cooled Liquid Chiller Product Data Manual (dimensions, fan configurations, hydraulic headers) — https://www.carrier.com
- Trane Sintesis Air-Cooled Chiller Model RTAF Technical Specifications — https://www.trane.com
- Daikin Applied EWAD-TZ Series Air-Cooled Screw Chiller Engineering Data — https://www.daikinapplied.eu

