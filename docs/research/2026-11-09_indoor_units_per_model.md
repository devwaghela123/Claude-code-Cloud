# 2026-11-09 · Indoor units per AVITOR model (our documents only)

Report: `deliver/reports/AVITOR_indoor_units_report.xlsx` (generator `build_indoor_units_report.py`, formulas live).

- Only real sizing in our files: HVAC layout, chiller option, 22 Jul 2026 (`docs/reference/hvac_layouts/`):
  two 8 TR AVITORs. Lower level 5 indoor units = 13.5 TR (1.69x); upper 3 units = 8.0 TR (1.00x). Whole home 8 units on 16 TR.
- Rule it gives: ~1 indoor unit per 2 TR (range 0.375–0.625 per TR). Typical: 3 TR→2, 5→3, 8→4, 10→5, 12→6, 16→8, 20→10.
- Ceiling with 1.0 TR cassettes at 1.69x: 3 TR→5, 5→8, 8→13, 10→16, 12→20, 16→27, 20→33. Only 8 TR is observed; the rest is scaled.
- Gaps: no spec for 10/20 TR; 12 TR rated 50 kW vs 16 TR 55 kW; slides show 60 °C water out at 55 °C condensing; 8 TR height 1270 vs 1600;
  R410A vs R407C; 4-way valve missing from BOMs; L/hr only for 5 TR.

## v2 (same day): industry figures added, tinted yellow (Dev: our data plain, outsourced yellow)
- Industry max rule (Daikin/LG/Mitsubishi): outdoor kW x 1.30 ÷ 2.2 kW. Reproduces published counts (Daikin VRV IV-S 3-6 HP: 5/6/8/9;
  LG Multi V 5 8-16 HP: 13/16/20/23/26, 12 HP off by 1). Applied to AVITOR: 3 TR 7, 5 TR 11, 8 TR 17, 10 TR 20, 12 TR 29, 16 TR 32, 20 TR 41.
- Industry typical: TR ÷ 1.5 TR per room (Voltas: 1.5 TR for 130-150 sq ft; Haier: 151-250 sq ft): 2/3/5/7/8/11/13.
- 10 & 20 TR specs: 35.2 / 70.3 kW nominal; power ÷ Daikin UAL COP 3.30 (66 kW/20 kW) = 10.7 / 21.3 kW; hot water = cooling + power
  (our tech sheet follows this exactly) = 45.8 / 91.7 kW; flow at Daikin's 0.172 m³/h per kW = 101 / 202 LPM (this basis matches our own
  sheet's flows to the litre). Size and compressor: not published for an equivalent unit.
- Sources: daikin.com.au/node/1766; daikin.com.hk VRV IV-S brochure; daikin.it VRV 5 brochure; LG Multi V 5 spec (Unitherm PDF, lg.com/fr fiche);
  Mitsubishi PUHY-P service handbook; general-hvac.com/in; daikinindia.com (VRV-X, VRV Home, MCW C FCUs, air-cooled scroll);
  daikinapplied.co.id UAL-D data; carrier.com/in 30RB; haier.com/in; thenewsminute.com (Voltas); hareda.gov.in (ECBC).
- Network note: this session can search but not open brand PDFs directly; figures are from search-result extracts of those pages.
