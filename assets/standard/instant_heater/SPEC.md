# instant_heater · v1 (12 Nov 2026)

Compact point-of-use electric instantaneous water heater (3 Litre capacity, 3.0 kW heating element).
Comparison "regular way" appliance for kitchen sinks, hand basins, executive washrooms, and salon backwash stations. Represents point-of-use electrical resistance heating with high instantaneous power draw (3 kW).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python assets/standard/instant_heater/build.py`

## Dimensions (metres in the file)
| component | specification | dimensions | source |
|---|---|---|---|
| main body | High-gloss curved ABS casing | 205 x 165 x 340 mm (W x D x H) | Racold Pronto Neo 3L (200 x 165 x 335 mm); Havells Instanio 3L |
| total envelope | Complete unit with hoses and stopcocks | 0.280 x 0.180 x 0.490 m | Typical wall / under-basin installation envelope |
| cold water inlet | 1/2" BSP male brass nipple + blue collar | 1/2" BSP male thread | IS 8978 plumbing connections |
| hot water outlet | 1/2" BSP male brass nipple + red collar | 1/2" BSP male thread | IS 8978 plumbing connections |
| safety valve (PRV) | Compact brass pressure release valve | Set to 6.5 bar + Ø6 mm silicone drain tube | IS 8978 safety relief valve |
| connector hoses | 2x braided stainless steel flexible hoses | Ø13 mm outer diameter, 250 mm length | Sanitary flexible connection lines |
| angle stopcocks | 2x chrome wall angle stopcocks | 1/2" BSP wall-mount with quarter-turn levers | Concealed plumbing stopcocks |
| electrical supply | 1.0 m 3-core white flex cord + 16A plug | 16A 3-pin plug (IS 1293 Type M) | 3 kW electrical supply requirement |

Bounds: 0.585 x 0.175 x 0.490 m (across dual variant layout). Single unit: 0.280 x 0.175 x 0.490 m.

## Variants
- `STD_instant_heater__active`: Red halo ring indicating active high-draw electric resistance heating (3000 W draw).
- `STD_instant_heater__standby`: Blue halo ring indicating powered standby mode.

## Origin, orientation, ports
- **Origin:** Wall mounting surface centre `(0, 0, 0)` per variant.
- **Front:** Faces `-Y` into the room.
- **Ports:**
  - `PORT_cold_in`: Cold water mains wall entry at angle stopcock `(-0.040, -0.015, -0.320)`, local -Z pointing `+Y` (into wall).
  - `PORT_hw_supply`: Hot water departure into faucet plumbing at hot stopcock `(0.040, -0.015, -0.320)`, local -Z pointing `+Y` (into wall).

## Materials
- Outer casing: `white_gloss` (polycarbonate/ABS `#F2F2EF`, rough 0.18, coat 0.3)
- Fascia accent: `heater_accent_grey` (`#282A2D`, rough 0.35)
- Illuminated halo: `led_halo_red` (emissive 18.0) / `led_halo_blue` (emissive 14.0)
- Fittings: `brass`, `chrome`, `silicone_clear`, `braided_hose`

## Stats
- Triangles: ~14,200 per variant (~28,400 total across both variants). Budget: 20k per prop.

## Sources
- Racold Pronto Neo 3L Instant Water Heater technical specifications (3 L capacity, 3000 W element, 6.5 bar pressure rating) — https://www.racold.com
- Havells Instanio 3-Litre Instant Geyser Product Manual — https://www.havells.com
- Bureau of Indian Standards IS 8978: Electric Instantaneous Water Heaters.
- IS 1293: Three-Pin Plugs and Sockets (16A Type M).

