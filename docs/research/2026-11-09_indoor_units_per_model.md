# 2026-11-09 · Indoor units per AVITOR model (our documents only)

Report: `deliver/reports/AVITOR_indoor_units_report.xlsx` (generator `build_indoor_units_report.py`, formulas live).

- Only real sizing in our files: HVAC layout, chiller option, 22 Jul 2026 (`docs/reference/hvac_layouts/`):
  two 8 TR AVITORs. Lower level 5 indoor units = 13.5 TR (1.69x); upper 3 units = 8.0 TR (1.00x). Whole home 8 units on 16 TR.
- Rule it gives: ~1 indoor unit per 2 TR (range 0.375–0.625 per TR). Typical: 3 TR→2, 5→3, 8→4, 10→5, 12→6, 16→8, 20→10.
- Ceiling with 1.0 TR cassettes at 1.69x: 3 TR→5, 5→8, 8→13, 10→16, 12→20, 16→27, 20→33. Only 8 TR is observed; the rest is scaled.
- Gaps: no spec for 10/20 TR; 12 TR rated 50 kW vs 16 TR 55 kW; slides show 60 °C water out at 55 °C condensing; 8 TR height 1270 vs 1600;
  R410A vs R407C; 4-way valve missing from BOMs; L/hr only for 5 TR.
