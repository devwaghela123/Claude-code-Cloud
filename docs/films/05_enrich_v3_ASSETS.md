# Enrich v3: asset readiness (12 Nov 2026, night)

## What the library has (98 assets, `assets/standard/`)
| Segment | Status | Relevant to Enrich |
|---|---|---|
| Tier 1, AVITOR system (unit 3/5/8 TR closed/open, tank, 3 cassettes, ducted FCU, pipe kit with bends, controller, phone) | ✅ 9/9 | all |
| Tier 2, regular way (VRF, split outdoor and indoor, copper lines, geyser, socket, DB/meter, boiler, chiller, instant heater) | ✅ 10/10 | split AC + geysers + sockets for the "old way" |
| Tier 3, building fabric (false ceiling, access panel, HVAC shaft, equipment pad, cable tray, riser, parapet, overhead tank, ladder, window, door, service door) | ✅ 12/12 | ceiling x-ray, yard pad, doors, windows |
| Tier 4, setting packs: salon/spa/gym 15, hotel/restaurant 10, factory 12, homes 10, hospital/office 8, exterior 8 (apartment block, shopfront, villa, street kit, cars, trees, signage) | ✅ 63/63 | the whole salon floor + shopfront + street |
| Tier 5, accelerators: `set_salon` (**broken**: empty white render), `asm_avitor_yard`, `fx_waterflow`, `dress_salon` (trolley, backbar cluster, station tray) | 4/50 | set_salon (fix), yard, water flow, dressing |
| Tier 6, general library (fill packs, building essentials, premium, information design) | 0/100 | fill packs |

Also already in the repo: `film/models05v2/lib/` (22 sourced, slimmed CC-BY / free models from Film 05 v2):
- plants: monstera, plant kit, vertical garden;
- pendants: esphera, rattan, waveform;
- track lights, vanity mirror, leather sofa, side table, brass lamp, shampoo, hair dryer.

## What Enrich v3 still needs, and where it comes from
| Need | Build ourselves | Source with our keys (free) | Notes |
|---|---|---|---|
| `set_salon` fix (instancing, exposure, pipes connected, AVITOR on its pad, named cameras) | ✅ | — | blocking |
| Product dressing (bottles, jars, tubes, boxes on retail and backbar) | partly done (`dress_salon`) | BlenderKit free (cosmetics and bottle packs), Sketchfab CC0/CC-BY | unbranded labels only |
| Towels, robes, linens | — | BlenderKit free (folded towels, used in Video 1) | |
| Plants (floor, shelf, hanging, green wall) | — | **Poly Haven CC0** (potted plants, ferns, calathea, pachira…), existing lib (monstera, vertical garden) | best quality and fastest |
| Decor (vases, bowls, books, frames, art) | — | **Poly Haven CC0** (ceramic vases, book sets, picture frames, bowls), BlenderKit free | |
| Lamps and pendants | existing lib | Poly Haven (lamps), BlenderKit free | |
| Rugs, cushions, throws | — | BlenderKit free | |
| Waiting area (sofa, coffee table, magazines) | Tier 4 / lib sofa | Poly Haven (coffee tables, sofas) | |
| Wall and floor finishes (marble, terrazzo, wood, tile, plaster) | — | **Poly Haven / ambientCG CC0 PBR** | 2k |
| Light rigs (interior day + evening) | ✅ quick | Poly Haven CC0 HDRIs | Tier 5 #126–127 |
| x-ray / ghost (pipes the brightest thing in frame) | ✅ | — | Tier 5 #130 |
| Air flow (16 °C / 30 °C visible, never particle noise) | ✅ | — | Tier 5 #131 |
| Enrich logo + signage | ✅ (`signage_kit` + PNG logo plate) | — | identity cleared for this film |
| Street / exterior | ✅ Tier 4 (shopfront, apartment block, street kit, cars, trees) | Poly Haven HDRI | clean, no clutter |
| People | — | — | none (TASTE); traces of use instead |

## Verdict
**Yes: every new regulation can be met for a full Enrich remake.**
- **Structure:** done.
- **Fix:** `set_salon` (ours).
- **Fill:** sourced free in hours (Poly Haven CC0 first, then BlenderKit free, then Sketchfab CC0/CC-BY), slimmed with
  `film/models05v2/slim_asset.py`, credited in `film/CREDITS.md`.
- **Build ourselves:** three small presets (light rigs, x-ray, air flow).

No people. Unbranded products. Keys come from Dev's environment only, never written to the repo.
