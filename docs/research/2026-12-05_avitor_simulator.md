# AVITOR simulator: what exists, what data we have, what is missing (5 Dec 2026)

Idea (Dev, 5 Dec): simulate how AVITOR performs hour by hour in any Indian city, on real historical weather, and give a
number per site and year. Experience centres (cost sheet) come later.

## Does the current calculator already do this? No.
Both live files (`calculator` logic and constants .ts) were searched for ambient, derating, COP, curve, weather, month,
season, hourly, efficiency, EER: zero matches. Machine = 5.5 TR module, 0.718 kW/TR, hot water ₹0. ODU powerConsumption
values exist in the constants but the logic never reads them. No overlap; nothing to clash with.

## Data we have (pure math, no assumptions)
- Jivo sheet, one rating point per model (3–12 TR): cooling, heating, compressor input, rated input, flows, COPs, at
  chilled water 7 °C and hot water 50 °C. Operating range 0–45 °C outdoor. Scroll compressor, plate and shell-and-coil exchangers.
- Historical hourly weather for Indian cities: public (ISHRAE, NASA POWER, ERA5).
- Water physics (4.18 kJ/kg·K) and the building loads from the calculator.

## Correction (Dev, 5 Dec, same day): most of it IS in the repo
- Rated figures were proven by Jivo's own tests in Mumbai over the last 2–3 months (so the rating point is Mumbai's
  Sept–Nov outdoor conditions). Compressor: inverter. Refrigerant: R134a, R407C or R290, sealed in the outdoor unit.
- 5 TR parts in `materials/09_bom_and_loads/` (and `docs/MACHINE.md` §3): GMCC scroll inverter C-SBVN373L0B (R407C) or
  Mitsubishi scroll inverter ANB66FFRMT (R410A) (3 Apr); Copeland ZW-61 (30 Apr). Air coil 30"×30"×4R, 7 mm IG, 19 mm
  pitches, 10–12 FPI (3 Apr) or 35×40×3R (30 Apr). Fans Hicool 4D-450 ×2, 9,000 m³/h at 50 Pa. Danfoss ETS 6-25 EEV
  (034G5035). Penex shell-and-tube condenser and evaporator (STCO-1-005). Commissioning formats in `installation/`.

## Still open (short list)
1. The Mumbai test log itself (outdoor temp, water in/out temps, flows, power, over time): with it, the rating point is
   pinned to measured conditions. Not in the repo.
2. Which compressor runs with R134a and with R290: the inverter in the BOM (GMCC C-SBVN373L0B) is an R407C compressor, and
   a compressor's map is refrigerant-specific.
3. Compressor model numbers for 3, 8, 10 and 12 TR: the BOMs cover 5 TR only.
4. Defrost behaviour in heating-only mode at low outdoor temps (North East, hills only).

## Output rule
Show AVITOR's own numbers only (no comparisons, Dev 5 Dec). Label every figure "simulated on <city> weather, <years>",
never as measured experience until fleet data exists.
