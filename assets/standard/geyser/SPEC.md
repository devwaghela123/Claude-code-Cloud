# geyser · v1 (12 Nov 2026)

Domestic electric storage water heater (25 Litre capacity, comparison "regular way" hot water appliance).
Typical Indian residential water heater (Racold Eterno / AO Smith HSE-VAS / Havells Monza class) shown in authentic installation context: wall mounting bracket, flexible braided stainless steel supply hoses, multi-function safety valve (MFV), chrome wall angle stopcocks, temperature control dial, dual pilot LEDs, BEE 5-Star Energy Rating decal, and 16A heavy power cord plugged into an adjacent wall-mounted 16A modular switch-socket plate.

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python assets/standard/geyser/build.py`

## Dimensions (metres in the file)
| component | vertical 25 L variant | horizontal 25 L variant | source |
|---|---|---|---|
| outer casing | Ø380 mm diameter x 520 mm height (R = 0.190 m) | Ø380 mm diameter x 520 mm length (R = 0.190 m) | Racold Eterno Pro 25L (Ø386 x 527 mm); AO Smith HSE-VAS-025 (383 x 383 x 515 mm) |
| wall stand-off | 20 mm rear clearance off wall | 20 mm rear clearance off wall | Fabricated heavy-gauge steel wall bracket profile |
| total envelope | 0.440 x 0.420 x 0.700 m (with hoses & stopcocks) | 0.520 x 0.420 x 0.420 m | Complete realistic installation envelope |
| cold water inlet | 1/2" BSP male brass nipple + blue collar | 1/2" BSP male brass nipple + blue collar | IS 2082 domestic connection size |
| hot water outlet | 1/2" BSP male brass nipple + red collar | 1/2" BSP male brass nipple + red collar | IS 2082 domestic connection size |
| safety valve (MFV) | 1/2" brass multi-function valve + drain lever | 1/2" brass multi-function valve + drain lever | Combined pressure-relief, non-return, vacuum breaker valve (rated 8 bar) |
| connector hoses | 2x Ø15 mm braided stainless hoses (300 mm) | 2x Ø15 mm braided stainless hoses (300 mm) | Flexible sanitary connection hoses with 1/2" chrome nuts |
| angle stopcocks | 2x Ø26 mm chrome wall stopcocks (1/2" BSP) | 2x Ø26 mm chrome wall stopcocks (1/2" BSP) | Standard bathroom concealed plumbing wall outlets |
| power supply | 1.0 m 3-core white flex cord + 16A Type M plug | 1.0 m 3-core white flex cord + 16A Type M plug | IS 1293 16A 3-pin plug with earth pin |
| power socket plate | 155 x 92 mm 4-module plate on wall | 155 x 92 mm 4-module plate on wall | Wall-mounted switched socket with red neon indicator |

Bounds:
- `STD_geyser__vertical_25L`: 0.400 x 0.410 x 0.700 m
- `STD_geyser__horizontal_25L`: 0.520 x 0.410 x 0.420 m

## Variants
- `STD_geyser__vertical_25L`: Standard vertical wall-mounted cylinder with bottom water entries, front vertical fascia, central temperature dial, dual pilot LEDs, braided hoses, wall stopcocks, and 16A wall socket.
- `STD_geyser__horizontal_25L`: Horizontal cylinder configuration for compact bathrooms with false ceilings, mounted on twin steel saddle brackets.

## Origin, orientation, ports
- **Origin:** Wall surface centre `(0, 0, 0)` per variant. Geyser body projects towards `-Y` (into the room).
- **Front:** Faces `-Y` towards the viewer.
- **Ports:**
  - `PORT_cold_in`: Cold water mains wall entry at angle stopcock `(inlet_x, -0.030, bot_z - 0.180)`, local -Z pointing `+Y` (into wall).
  - `PORT_hw_supply`: Hot water departure into bathroom wall plumbing at hot stopcock `(outlet_x, -0.030, bot_z - 0.180)`, local -Z pointing `+Y` (into wall).

## Materials
- Outer body: `white_gloss` (high-gloss white ABS `#F2F2EF`, rough 0.18, coat 0.3)
- Accents: `geyser_accent` (graphite grey `#2C2D30`, rough 0.35)
- Dial knob: `geyser_dial` (matte black `#1E1F21`, rough 0.25, coat 0.3)
- Pilot LEDs: `led_power` (red emissive `#FF2E00`, 12.0), `led_heating` (green emissive `#00E676`, 14.0)
- BEE Label: `bee_star_blue`, `bee_star_yellow`, `bee_star_red`
- Hoses & stopcocks: `braided_hose` (metallic 0.9, procedural cellular normal), `chrome`, `brass`, `stainless`
- Wall bracket: `galvanized`

## Stats
- Triangles: ~21,500 (vertical) and ~15,800 (horizontal). Budget: 80k.

## Sources
- Racold Eterno Pro / Eterno 2 technical specifications: 25 L capacity, Ø386 x 527 mm dimensions, 8 bar pressure rating — https://www.racold.com
- AO Smith HSE-VAS-025 Product Manual: 25 L storage, dimensions 383 x 383 x 515 mm — https://www.aosmithindia.com
- Bureau of Indian Standards IS 2082: Stationary Storage Type Electric Water Heaters for Domestic Use.
- Bureau of Energy Efficiency (BEE) Schedule 1: Star Rating Table for Electric Storage Water Heaters.
- IS 1293: Three-Pin Plugs and Sockets (16A Type M).

