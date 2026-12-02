# AVITOR technical reference, 3 to 12 TR (internal, 2 Dec 2026)

**For our reference only. Not for films or clients as a table.**

**Source:** Jivo's `JIVO_TECHINICAL_SPECIFICATION.xlsx` (Dev, 2 Dec). Every conversion in a film must come from this page.

**What the sheet covers:**
- **3 to 12 TR:** full data, dimensions included.
- **16 TR:** performance data only, no dimensions.
- **24, 32 and 40 TR:** present, but outside our seven-model range.
- **20 TR:** not in the sheet.

In films we still show the full range, "seven models, 3 to 20 TR". We say nothing above 12 TR except in that range
showcase.

## Spec (from the sheet)
| | 3 TR | 5 TR | 8 TR | 10 TR | 12 TR |
|---|---|---|---|---|---|
| Model | AVI36THCS | AVI60THCS | AVI96THCS | AVI120THCS | AVI144THCS |
| Cooling capacity | 10.5 kW | 17.5 kW | 28 kW | 36.92 kW | 42 kW |
| Chilled water (rated) | 7 °C | 7 °C | 7 °C | 7 °C | 7 °C |
| Cooling COP | 3.8 | 3.2 | 3.8 | 3.8 | 3.8 |
| Chilled-water flow | 30 LPM | 50 LPM | 80 LPM | 100 LPM | 120 LPM |
| Heating capacity | 15 kW | 23.4 kW | 35.26 kW | 46.25 kW | 53.2 kW |
| Hot water (rated) | 50 °C | 50 °C | 50 °C | 50 °C | 50 °C |
| Heating COP | 4.8 | 4.2 | 4.8 | 4.8 | 4.8 |
| Hot-water flow | 40 LPM | 65 LPM | 100 LPM | 130 LPM | 150 LPM |
| Compressor input | 3.4 kW | 5.4 kW | 8.1 kW | 10.6 kW | 12.32 kW |
| Rated input (compressor + pump + fan) | 4.73 kW | 8.07 kW | 11.5 kW | 14.3 kW | 17.16 kW |
| Rated current | 8.6 A | 14 A | 20 A | 24.1 A | 29.1 A |
| Supply | 380 V, 50 Hz, 3-phase | ← | ← | ← | ← |
| Noise | < 66 dB(A) | < 68 dB(A) | < 68 dB(A) | < 74 dB(A) | < 74 dB(A) |
| Water connections | G 1" | G 1" | G 1¼" | G 1½" | G 1½" |
| L × W × H (mm) | 915 × 508 × 1270 | 915 × 508 × 1524 | 915 × 508 × 1524 | 915 × 560 × 1830 | 915 × 560 × 1830 |

**The rest of the sheet:**
- Heat exchangers: plate type on the chilled-water side, shell-and-coil on the hot-water side.
- Compressor: one scroll compressor per unit.
- Ambient range: 0 to 45 °C. IPX4. Water pressure drop: 70 kPa.
- Controls: 7" HMI and a microcontroller.
- Protections: high and low pressure, over-current, over-temperature, flow, phase, anti-freeze, low coolant and exhaust overheat.

**Conflicts with our rules (the rules win in films):**
- **Refrigerant:** the sheet says R407C; Dev's rule (14 Nov) says **R134a**.
- **Hot water:** the sheet is rated at **50 °C**; the register says "up to 55 °C". Films say "up to 55 °C", and conversions are
  worked at the rated 50 °C.
- **Body size:** the sheet's dimensions differ about 5% from our 3D body (5 TR: 990 × 460 × 1450). Films keep the one 1:1 body
  (rule 7b).

**Heat while cooling:**
- Heat out ≈ cooling + compressor work. For 12 TR, 42 + 12.3 = 54.3 kW, close to the rated 53.2 kW, so the sheet's heating
  figure matches full heat recovery.
- **Open:** Jivo to confirm the ratings when cooling and heating run at the same time.

## Conversions
**Method** (`docs/CALCULATIONS.md`): kWh = litres × 4.18 × ΔT ÷ 3,600, with cold water at 25 °C.

| | 3 TR | 5 TR | 8 TR | 10 TR | 12 TR |
|---|---|---|---|---|---|
| Hot water at 50 °C, litres an hour | ≈ 517 | ≈ 806 | ≈ 1,215 | ≈ 1,593 | ≈ 1,833 |
| (same heat, to 55 °C) | ≈ 431 | ≈ 672 | ≈ 1,012 | ≈ 1,328 | ≈ 1,527 |
| 10-minute showers an hour | ≈ 8 | ≈ 13 | ≈ 20 | ≈ 26 | ≈ 30 |
| LPG a burner would use for the same heat, kg an hour | ≈ 1.3 | ≈ 2.0 | ≈ 3.1 | ≈ 4.0 | ≈ 4.6 |
| Diesel, litres an hour | ≈ 1.7 | ≈ 2.6 | ≈ 3.9 | ≈ 5.1 | ≈ 5.9 |

**Assumptions:**
- **Shower:** 10 minutes at 10 L/min, mixed to 40 °C. That takes 60 L of 50 °C water (60% hot from 25 °C cold).
- **LPG:** 46 MJ/kg (≈ 12.8 kWh/kg); a commercial cylinder is 19 kg.
- **Diesel:** ≈ 10 kWh/L.
- **Burner efficiency:** 90% for both LPG and diesel.
- This supersedes the older estimate "570 L/hr per 5 TR" in `docs/MACHINE.md`, which came from a guessed compressor input.
  The sheet gives about 806 L/hr at 50 °C.

## Spa conversions (two 12 TR AVITORs, the spa film)
- **Hot water:**
  - ≈ 3,670 L of 50 °C water an hour for the pair (2 × 1,833);
  - ≈ 60 ten-minute showers an hour;
  - the heat of ≈ 9.2 kg of LPG an hour, about one 19 kg commercial cylinder every two hours of full output.
- **Cold plunge, 2,000 L from 25 to 12 °C:**
  - 2,000 × 4.18 × 13 ÷ 3,600 = **≈ 30 kWh** pulled out;
  - one 12 TR (42 kW) does it in ≈ 45 min;
  - that heat alone heats ≈ **1,000 L** from 25 to 50 °C (more with the compressor's work, not counted).
- **Vitality pool, 25,000 L from 25 to 35 °C:**
  - 25,000 × 4.18 × 10 ÷ 3,600 = **≈ 290 kWh**;
  - ≈ 2.7 hours with both 12 TR units (106.4 kW), ≈ 5.5 hours with one;
  - this is a heat-up from cold; holding the temperature needs far less.
- **Cooling:** 2 × 42 kW = 84 kW (24 TR). No area per 1,000 sq ft on screen (Dev's rule).
- **Inputs:** 2 × 17.16 kW rated. The only savings line in films is "up to 40% less power\*".

## What AVITOR does not do (never imply it)
- It does not run a sauna (70–90 °C) or a steam room (steam at 100 °C). They keep their own heaters.
- Hot water above 55 °C is outside its range. Hotels and spas store hot water at 60 °C or more for Legionella (HSE), so a site needs
  a disinfection plan, such as a periodic boost. Open for Jivo.
