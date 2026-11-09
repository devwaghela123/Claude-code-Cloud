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

## v3 (same day): verified on daikinindia.com, cut to 3 pages
- Daikin India VRV-X catalogue (combination table): max indoor units 6 HP 9 · 8 HP 13 · 10 HP 16 · 12 HP 19 · 14 HP 22 · 16 HP 26 ·
  18 HP 29 · 20 HP 32 · 24 HP 39 · 26 HP 42; cooling 16.0/22.4/28.0/33.5/40.0/45.0/50.0/56.0/67.0/73.5 kW; indoor capacity 50-130%.
  Corrections vs v2: 12 HP is 19 (LG said 20), 14 HP is 22 (not 23). VRV Home (4-6 HP, 11.2-16 kW): up to 8 indoor units.
- Daikin India MCW-C chilled-water FCUs: 0.63/0.91/1.25/1.75/2.22/2.51/3.0 TR; 229/312/447/612/835/953/1200 CFM.
- Daikin UAL engineering data (ED-UAL-D-201401A): UAL210D5 60 kW/18.8 kW, UAL230D5 65/19.2, UAL230DR5 68/21.0 (COP 3.24),
  rated at 0.172 m³/h per kW. v2's "66 kW / 20 kW, COP 3.30" was wrong (mixed heating figures); 10/20 TR now use 3.24.
- Dropped as unverified/weak: Voltas/Haier room charts (blogs), LG and Mitsubishi counts (not Indian docs), ECBC row.
- Report now 3 pages: Report, Model Data, Workings (our layout + Daikin tables + sources).

## v4 (same day): compare as a chiller, not VRF (Dev)
- AVITOR is a chiller feeding fan-coils; VRF "max indoor units" tables don't apply. No brand publishes a max FCU count per chiller:
  the count = chiller cooling ÷ fan-coil size. Report now uses Daikin India MCW-C sizes (3.0 / 1.25 / 0.63 TR), rounded down, no diversity.
- AVITOR actual TR (kW ÷ 3.517): 3.5 / 5.7 / 8.5 / 10.0* / 14.2 / 15.6 / 20.0* (*industry nominal).
  Fan-coils carried, 3.0 TR: 1/1/2/3/4/5/6 · 1.25 TR: 2/4/6/8/11/12/16 · 0.63 TR: 5/9/13/15/22/24/31.
- VRF table removed from the workbook.

## v5 (same day): one answer per model, no comparison (Dev)
- Goal: for each AVITOR outdoor unit, how many indoor units it needs. Industry knowledge only feeds the method.
- Units = AVITOR cooling TR (tech sheet kW ÷ 3.517) × 1.25 ÷ average indoor unit TR.
  1.25 = industry chiller diversity (chiller ≈ 80% of summed fan-coil peaks; ACHR News, eng-tips); our duplex layout averaged 1.34.
  Average unit: 1.7 TR typical home (our 4BHK load sheet, 5 units / 8.5 TR); 2.69 TR large rooms (our duplex); 1.0 TR smallest.
- Needed (typical home): 3 TR 3 · 5 TR 4 · 8 TR 6 · 10 TR 7 · 12 TR 10 · 16 TR 11 · 20 TR 15.
  Range (large rooms – small rooms max): 2–4 · 3–7 · 4–10 · 5–12 · 7–17 · 7–19 · 9–25.
