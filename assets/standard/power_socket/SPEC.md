# power_socket · v1 (12 Nov 2026)

Indian modular electrical switch and switched socket-outlet plates (Standard Kit, power_socket v1).
Unbranded, contemporary architectural profile with crisp chamfered gloss white cover plate, flush modules, child safety shutters, and red neon pilot indicator.

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python assets/standard/power_socket/build.py`

## Dimensions (metres in the file)
| part | 6A variant (3-module plate) | 16A variant (4-module plate) | source |
|---|---|---|---|
| plate dimensions | 123.0 x 92.0 x 9.5 mm (W x H x D) | 155.0 x 92.0 x 9.5 mm (W x H x D) | Standard Indian modular switch plates (Anchor Roma, Legrand Arteor, Schneider Opale) |
| module grid | 22.5 x 45.0 mm per module (1M) | 22.5 x 45.0 mm per module (1M) | Indian / European 22.5 mm modular standard |
| switch module | 1M (22.5 x 45.0 mm), 6A rated, red ON mark | 1M (22.5 x 45.0 mm), 16A rated, red ON mark | IS 3854 (Domestic electrical switches) |
| socket module | 2M (45.0 x 45.0 mm), IS 1293 Type D 3-pin | 2M (45.0 x 45.0 mm), IS 1293 Type M + D combo | IS 1293 (Plugs and socket-outlets for 250 V) |
| neon indicator | — | 1M (22.5 x 45.0 mm) with red prismatic lens | Power ON pilot indicator for high-draw heating / AC loads |
| 16A heavy plug | — | 3-pin Type M plug with Ø7.06 mm earth pin, white cable | IS 1293 Type M plug (imported by `geyser` and heavy appliances) |

Bounds:
- 6A: 0.123 x 0.0145 x 0.092 m
- 16A: 0.155 x 0.0145 x 0.092 m

## Variants
- `STD_power_socket__6A`: 3-module wall plate with 6A rocker switch and 6A 3-pin socket with internal shutters.
- `STD_power_socket__16A`: 4-module wall plate with 16A rocker switch, red neon indicator lamp, and combined 6/16A universal 3-pin socket.

## Origin, orientation, ports
- **Origin:** Wall surface centre `(0, 0, 0)` per variant. Plate stands proud of the wall towards `-Y` (into the room).
- **Front:** Faces `-Y` into the room.
- **Port:** `PORT_power_1` at socket face centre, local -Z pointing out of the wall towards `-Y`.

## Materials
- Cover plate: `white_gloss` (polycarbonate `#F2F2EF`, rough 0.18, coat 0.3)
- Modules & rockers: `module_white` (`#F1F1EC`, rough 0.22, coat 0.2)
- Socket holes & shutters: `socket_hole` (`#2A2B2C`), `socket_shutter` (`#B9BCBE`)
- Indicator lens: `neon_red` (emissive `#FF3A1A`, 8.0)
- Plug pins: `brass` (`#C9A55A`)
- Appliance cord: `cable_white` (`#ECECE6`, rough 0.35)

## Stats
- Triangles: 5,458 (6A) and 8,053 (16A), combined 13,511. Budget: 20k.
- Render time: ~11s per 720p 48-sample Cycles frame.

## Sources
- Bureau of Indian Standards IS 1293: Plugs and Socket-Outlets for Household and Similar Purposes of Rated Voltage up to and Including 250 V and Rated Current up to and Including 16 A.
- IS 3854: Switches for Domestic and Similar Purposes.
- Legrand Arteor / Anchor Roma modular accessory catalogs (plate and grid dimensions).

