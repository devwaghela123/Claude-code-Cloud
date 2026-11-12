# Calculation rules (Dev, 12 Nov 2026)

Adopted from Jivo's own sizing calculator after review: only the parts that check out against our numbers.
Every film, deck, report or estimate that sizes AVITOR uses these. Units: sq ft, ft, TR, litres, kWh.

## Sizing
- **Rule of thumb:** cooling TR = area (sq ft) × 3.5 ÷ 400 for ceilings under 15 ft (= **8.75 TR per 1,000 sq ft**);
  × 5 ÷ 400 for 15 ft and higher (= 12.5 TR per 1,000 sq ft).
- **Diversity:** the indoor units' total TR is **120–140%** of the outdoor TR. Default 125% (outdoor TR = indoor TR ÷ 1.25).
- **Block load (homes):** size the outdoor unit on the bigger of the day rooms (living, occasional, 24/7) and the
  night rooms (bedrooms, 24/7). 24/7 rooms count in both. All-day commercial spaces: every room counts.
- **Passages without AC** add their area to the first living room's load.
- Indoor units: never undersize a room; the selected unit's TR is at least the room's rule-of-thumb TR.

## Piping
- **Chilled-water pipe length (m)** = distance from the room to the shaft (ft) × 2 (out and back) × 1.1 (fittings) ÷ 3.28.
- **One valve station per indoor unit.**
- **Pipe size by flow** (US GPM, max): ½" 2 · ¾" 4 · 1" 7 · 1¼" 15 · 1½" 23 · 2" 45 · 2½" 73 · 3" 130 · 4" 268 ·
  5" 499 · 6" 721 · 8" 1,248.
- Materials stay as in `docs/MACHINE.md` §7 (chilled water UPVC; hot water CPVC/PPR; never named in films).

## Hot water
- **Energy (kWh)** = litres × 4.18 × (target °C − cold-water °C) ÷ 3,600. Target 55 °C; cold water 25 °C.
- **Heated floors:** 10 BTU/h per sq ft for 8 h a day (kWh = sq ft × 10 × 8 ÷ 3,412).
- Hot water a machine can make stays capped by our facts: **570 L/hr per 5 TR** (`docs/MACHINE.md`).
