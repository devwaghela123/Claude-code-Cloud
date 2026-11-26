# db_meter · v1 (12 Nov 2026)

Electrical distribution board (DB) and energy meter for power comparison and utility bill narrative beats in the AVITOR films.
Shows the "before / regular way" of high electricity consumption (VRF compressor surge, geyser heating elements) contrasted with AVITOR's combined efficiency.

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python assets/standard/db_meter/build.py`

## Dimensions (metres in the file)
| component | home variant | ht_industrial variant | source |
|---|---|---|---|
| enclosure envelope | 540 x 105 x 420 mm (meter + DB + conduits) | 600 x 250 x 800 mm (W x D x H) | Schneider Acti9 DB + Genus smart meter; Rittal / Schneider Spacial CRN industrial enclosures |
| energy meter | 145 x 82 x 210 mm single-phase digital meter | 96 x 96 mm DIN flush-mount 3-phase meter | IS 13779 (Genus / Secure Meters); Schneider PM5350 PowerLogic meter |
| active display | Backlit LCD reading "04821.6 kWh", CAL LED | High-contrast LCD: "78.6 kW", "415.2 V", "184,290 kWh" | Standard meter display formats |
| circuit protection | 8-way double door DB, 40A DP isolator + 6x SP MCBs | Padlockable door-interlocked rotary isolator | IEC 61439-3 distribution boards |
| indicators | Flashing red pulse LED (3200 imp/kWh), optical port | 3x Ø22 mm phase pilot lamps (R, Y, B) | IS 13779 / IEC 60947 |
| connections | Rigid white UPVC conduits (Ø25 mm / Ø32 mm) | 3x heavy brass SWA armored cable glands | IS 9537 / BS 6121 |

Bounds:
- `STD_db_meter__home`: 0.540 x 0.105 x 0.440 m
- `STD_db_meter__ht_industrial`: 0.600 x 0.285 x 0.880 m

## Variants
- `STD_db_meter__home`: Residential setup featuring a digital static watt-hour meter (Genus class) with tamper-evident seal and active backlit LCD readout, coupled via surface conduit to a dual-tier MCB distribution board with smoked acrylic viewing door.
- `STD_db_meter__ht_industrial`: Industrial/commercial HT metering cubicle featuring RAL 7035 pebble grey powder-coated steel casing, 3-phase multifunction power meter, rotary safety isolator, R-Y-B phase pilot lamps, and statutory "DANGER 415 VOLTS" warning plate.

## Origin, orientation, ports
- **Origin:** Wall surface centre `(0, 0, 0)` per variant.
- **Front:** Faces `-Y` into the room.

## Materials
- Enclosures: `db_enclosure_grey` (`#D8DAD8`, rough 0.38) / `panel_ral7035` (`#C5C8C6`, rough 0.36)
- Smoked window: `db_smoked_acrylic` (transmission 0.65, rough 0.10)
- Displays: `lcd_backlight` (green emissive 8.0), `lcd_digits` (`#141E14`)
- Pilot lamps: `lamp_phase_r` (red emissive 15.0), `lamp_phase_y` (yellow emissive 15.0), `lamp_phase_b` (blue emissive 15.0)
- Hardware: `brass` cable glands, `rotary_red` switch, `danger_yellow` warning plate

## Stats
- Triangles: ~16,400 (home) and ~12,800 (ht_industrial). Budget: 80k.

## Sources
- IS 13779 / IEC 62053-21: AC Static Watt-hour Meters, Class 1 and 2 — Specification.
- IEC 61439-3: Low-voltage switchgear and controlgear assemblies - Part 3: Distribution boards intended to be operated by ordinary persons (DBO).
- Schneider Electric Acti9 Distribution Boards Catalog (8-way / 12-way double door dimensional drawings).
- Schneider Electric PowerLogic PM5000 Series Power and Energy Meters Datasheet (96 x 96 mm DIN cut-out).

