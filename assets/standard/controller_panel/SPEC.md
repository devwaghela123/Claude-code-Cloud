# controller_panel · v1 (12 Nov 2026)

Premium architectural wall controller / thermostat for AVITOR climate and hot water control. Flush/surface mount form factor with circular OLED graphic user interface and capacitive touch controls.

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python assets/standard/controller_panel/build.py`

## Dimensions (metres in the file)
| part | size | source |
|---|---|---|
| bezel | 85.0 x 85.0 x 22.0 mm, R4.0 corner fillet | Daikin Madoka BRC1H (85 x 85 x 25 mm); standard European / British 86-type electrical wall box mounting footprint |
| glass face | 82.0 x 82.0 x 2.0 mm, chamfered edge | Flush laminated glass front panel |
| display | Ø46.0 mm circular OLED, 1.0 mm recess | Active circular colour OLED panel with soft-lit UI |
| sub-base | 70.0 x 70.0 x 5.9 mm (wall pocket embed) | Rear mounting plate seating into standard 60–70 mm conduit backbox |
| terminal block | 22.0 x 14.0 x 10.0 mm, 2-wire / 4-wire bus | RS-485 / Modbus shielded twisted pair climate bus interface |

Bounds per variant: 0.085 x 0.0279 x 0.085 m.

## Variants
- `STD_controller_panel__white`: Matte white ABS chamfered enclosure, smoked glass face, white/cyan UI.
- `STD_controller_panel__black`: Matte black anodized aluminium enclosure, smoked dark glass face, cyan UI.

## Origin, orientation, ports
- **Origin:** Wall surface centre at `(0, 0, 0)`. The controller face projects forward towards `-Y` by 22 mm. The sub-base plate projects into the wall along `+Y` by 5.9 mm.
- **Front:** Faces `-Y` into the room.
- **Port:** `PORT_comm_1` at `(0, 0.006, -0.015)`, local -Z pointing `+Y` (into the wall cavity towards field wiring).

## Materials
- Bezel: `white_abs` (roughness 0.25) / `black_anodized`
- Face: `ind_smoked_window` (deep glossy glass, roughness 0.05, transmission 0.15)
- UI graphics: `ind_led_cyan` (emissive 22.0), `ind_led_amber_off`, `ind_led_green`
- Sub-base & terminal: `black_plastic`, `copper` screws

## Stats
- Triangles: 11,140 per variant (22,280 total across 2 variants). Budget: 20k.

## Sources
- Daikin Madoka BRC1H Technical Data: 85 x 85 x 25 mm, circular display — https://www.daikin.co.uk/en_GB/products/BRC1H.html
- Schneider Electric SpaceLogic 86-type wall thermostat dimensions: 86 x 86 x 14 mm exposed depth — https://www.se.com

