# pool_module · v1 (12 Nov 2026)

Commercial pool heating & filtration plant module. Asset #54 in the AVITOR Standard Kit (Film 03: Hotel Amenities & Commercial Plant pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/pool_module/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| resort lap pool plant | Dual Ø800 mm sand filters + duty/standby pumps + SWEP PHE | 2760 x 1200 x 1345 mm | Pentair Commercial / Hayward Commercial Pool Skids |
| spa hydrotherapy plant | 3-canister micro-filter bank + jet pumps + chemical panel | 2500 x 1100 x 1175 mm | AstralPool / Fluidra Commercial Spa Skids |
| commercial hotel indoor | Large deep-bed multi-cell filter + VFD pump bank + PHE | 2800 x 1250 x 1495 mm | DIN 19643 Commercial Hotel Pool Treatment Standards |
| titanium plate heat exchanger | Titanium plate pack (chlorine/salt resistant) | 240 x 360–400 x 560–850 mm | SWEP Titanium Brazed PHE / Alfa Laval Industrial PHE |
| commercial pool pump | Finned TEFC motor + clear strainer basket | 340 x 620 x 420 mm | Pentair WhisperFloXF / Hayward Commercial EcoStar |
| sand / media filter tank | Wound fiberglass reinforced polyester (FRP) | Ø800–1000 mm x 850–1050 mm | AstralPool Bobbin-Wound Commercial Filters |
| Schedule 80 PVC piping | Heavy-wall industrial dark grey PVC with flanges | DN65–DN80 (Ø75–90 mm outer) | ASTM D1785 Schedule 80 Industrial PVC |
| AVITOR heat pump interface | 45–55°C heat pump heating circuit feed & return | DN50–DN65 flanged/threaded ports | AVITOR Central Multi-Pipe Heat Pump Integration |

## Bounds & Stats
- `STD_pool_module__resort_lap_pool`: 2760.0 x 1200.0 x 1345.0 mm, **23,956 tris**
- `STD_pool_module__spa_hydrotherapy_plant`: 2500.0 x 1100.0 x 1175.0 mm, **19,904 tris**
- `STD_pool_module__commercial_hotel_indoor`: 2800.0 x 1250.0 x 1495.0 mm, **18,364 tris**
- Total combined triangles across all 3 variants: **62,224 tris** (Well within standard secondary asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **59.95 s**.

## AVITOR Core Heat Pump Application
In hospitality resorts, the AVITOR central multi-pipe heat pump provides simultaneous guestroom cooling while recovering condensation heat to produce 45–55°C hot water. This thermal energy is delivered directly to the skid-mounted titanium plate heat exchanger (PHE), heating pool and spa water at system COP > 7.0 with $0 auxiliary boiler energy.

## Variants
1. `resort_lap_pool`:
   - Dual Ø800 mm teal bobbin-wound fiberglass sand filter vessels (`fiberglass_wound_teal`) with top domes, air bleeder valves, and pressure gauges.
   - Dual side-mounted multiport selector valves with yellow control levers and backwash sight glass cylinders.
   - Twin commercial circulation pumps (duty and standby configuration) with pre-filter strainer pots and transparent acrylic inspection lids (`strainer_acrylic_lid`).
   - SWEP titanium brazed plate heat exchanger (`titanium_phe_plates`) with insulated red/orange AVITOR 55°C primary loop connections.
   - Schedule 80 flanged PVC piping with bright yellow gear-handwheel butterfly valves.
   - Digital ultrasonic flow meter with blue transmitter casing and backlit LCD screen.
   - Skid-mounted NEMA 4X electrical control enclosure with main yellow rotary disconnect.
2. `spa_hydrotherapy_plant`:
   - High-rate filtration and jet booster plant on compact galvanized steel channel skid.
   - Cluster of 3 polished 316 stainless steel cartridge micro-filter vessels with heavy V-band clamp rings and top pressure dials.
   - High-head commercial hydrotherapy jet pump array with anti-vibration neoprene isolator foot pads.
   - Gasketed plate-and-frame titanium heat exchanger with epoxy blue fixed and moveable end frames and galvanized tie bolts.
   - Automated chemical dosing backboard with dual peristaltic dosing pumps (pH and chlorine) and inline clear acrylic flow cell with pH/ORP electrodes.
3. `commercial_hotel_indoor`:
   - Deep-bed Ø1000 mm blue wound fiberglass filter tank with top domed access manhole, bolted clamping flange, and vertical bed sight glass.
   - 5-valve automated pneumatic butterfly valve battery with extruded aluminium actuator heads for automatic automated backwashing.
   - Variable Frequency Drive (VFD) smart commercial pump bank with inverter electronic pods mounted directly to motor frames.
   - Heavy-duty Alfa Laval style plate-and-frame titanium PHE with top carry beam and bottom guide track.
   - Motorized 3-way modulating bypass valve (Belimo style actuator) modulating heat delivery to maintain exact 29°C indoor pool temperature.

## Origin & Orientation
- **Origin:** (0, 0, 0) at skid floor centre. Front faces `-Y` (pumps, multiport handles, valves, and gauges face `-Y`).
- **Ports:**
   - `PORT_avitor_hot_water_supply`: 45–55°C pre-heated hot water from AVITOR commercial heat pump.
   - `PORT_avitor_hot_water_return`: Thermal return line back to AVITOR heat pump evaporator/condenser loop.
   - `PORT_pool_water_return_to_pool`: Heated and sanitized pool water discharge line returning to pool inlet nozzles.

## Materials
- Metals: `galvanized` (metal 1.0, rough 0.38), `stainless` (metal 1.0, rough 0.22), `chrome` (metal 1.0, rough 0.06), `brass`, `titanium_phe_plates` (metal 0.95, rough 0.28)
- Polymers & Composites: `pvc_sch80_dark` (#2C3035, rough 0.35), `fiberglass_wound_teal` (#166870, coat 0.6), `fiberglass_wound_blue` (#1B4570, coat 0.6)
- Machinery & Equipment: `phe_frame_epoxy_blue` (#103868, rough 0.35), `pump_volute_blue` (#1E5088), `pump_tefc_motor` (#1D1F21)
- Glazing & Clear: `strainer_acrylic_lid` (trans 0.92, ior 1.49), `norprene_tube_trans` (trans 0.65)
- Controls & Indicators: `valve_handle_yellow` (#D4A010), `pressure_gauge_dial`, `pressure_gauge_needle`, `screen_vfd_active` (emis 6.0)
- Thermal Circuits: `avitor_phe_supply_hot` (#C0281E), `avitor_phe_return` (#D05020), `pool_water_pipe_blue` (#2060B0)

## Sources
- Pentair Commercial Aquatics Engineering Manuals — https://www.pentair.com/commercialaquatics
- SWEP Titanium Brazed Plate Heat Exchangers for Swimming Pool Heating — https://www.swep.net
- Alfa Laval Plate Heat Exchangers in HVAC & Aquatics — https://www.alfalaval.com
- Hayward Commercial Pool Filtration & VFD Pumps — https://www.haywardcommercialpool.com
- DIN 19643 Treatment of Swimming and Bathing Pool Water
