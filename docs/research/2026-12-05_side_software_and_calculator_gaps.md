# Side software Jivo will need beyond the ERP, and open ends in the Jivo calculator (5 Dec 2026)

Source checked: `JIVO_HVAC_Calculator.xlsx` (Dev, 5 Dec), `docs/reference/AVITOR_TECH_SPEC_3-12TR.md`, `docs/MACHINE.md`.
The web calculator and the two TSX files are not in this repo; points below may already be fixed there.

## Needed (not add-ons to the calculator)
1. **Fleet data platform for installed units (IoT backend).** Each AVITOR reports temps, flows, power, run hours, faults,
   hot-water cycles. Already promised in print ("alerts on your phone, in the app") and in the patent (IoT remote
   monitoring, safe mode, self-diagnostics). Needed for: the 3-year outdoor-unit warranty (claims decided on data), early
   fault calls, Legionella cycles at 50 °C storage (logged proof), and the only real check of the calculator: predicted
   vs measured savings, fed back to recalibrate it.
2. **Unit record / traceability (serial number → BOM revision → factory run test → commissioning sheet → service history).**
   In-house manufacturing plus warranty needs it. Evidence it is missing: the refrigerant appears as R407C (sheet),
   R134a (rule) and "R134a, R407C or R290" (card); the sheet's COPs cannot be reproduced from its own capacity ÷
   compressor input. The factory run test is where the rated COP gets proven per unit. ERP holds stock and money, not
   test data or commissioning; if the ERP has a proper service/QC module, this shrinks to a configuration job.
Not needed now: CRM suites, BI dashboards, project tools, a dealer portal (revisit when dealers > a handful).

## Calculator open ends (xlsx version)
- Sizes in 5.5 TR modules at ₹4,00,000; the range is 3/5/8/10/12 TR. It should pick real models.
- AVITOR running cost uses 0.718 kW/TR (NPLV). The spec sheet's rated input is 1.44–1.58 kW/TR (incl. pump and fan);
  compressor alone ≈ 1.0–1.13. Needs Jivo part-load data, or the savings printout cannot be defended.
- Hot water costed at ₹0 ("free"): only while cooling runs. In heating-only months it costs power at heating COP (≈4.3
  from the sheet). Matters most in the North East and hill stations. Also conflicts with the no-heat-capture print rule.
- DHW target 55 °C; AVITOR is rated and sold at 50 °C.
- DHW is a daily kWh total only: no morning-peak check of recovery (L/h) against storage; tank fixed at 100 L / ₹1.05 lakh.
- No winter heating load (warm air, floors, pools) though the product sells it.
- No pump head / pressure-drop check (vertical lift is an input; sheet gives 70 kPa).
- No 3-phase check: every model needs 380/400 V 3-phase (3 TR 8.6 A … 12 TR 29.1 A). Many homes are single-phase; the
  sanction-load upgrade is a real cost and a sales blocker. Ask it up front.
- No water-hardness input (Gujarat, hard water): scaling of the hot-water coil; softener cost.
- Customer-facing output compares with VRF and DX: conflicts with the no-comparisons rule (Dev, 5 Dec). Show AVITOR's own
  running cost and what it covers; keep comparisons internal.
