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

## Missing (without these the simulator is assumptions dressed as maths)
1. The outdoor temperature the sheet was rated at: not stated anywhere.
2. Compressor make and model per AVITOR model: unlocks the maker's published performance map (free selection software).
3. The refrigerant actually built: sheet R407C, rule R134a, card "R134a, R407C or R290". The map depends on it.
4. Fixed-speed or inverter compressor: decides part-load behaviour (most of the year is part load).
5. Outdoor coil and fan data, and defrost behaviour in heating-only winter mode.
6. Test-bench runs of one unit per body size at about 25, 35 and 45 °C outdoor, with 7 and 12 °C chilled water and
   45 and 50 °C hot water: the calibration that makes the numbers ours, not the textbook's.
Items 1–5 are a request to Jivo engineering; item 6 is a few days on the bench.

## Output rule
Show AVITOR's own numbers only (no comparisons, Dev 5 Dec). Label every figure "simulated on <city> weather, <years>",
never as measured experience until fleet data exists.
