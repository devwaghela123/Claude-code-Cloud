# Brief: Tier 6, the general library (100 assets): full insides, real buildings, a premium layer

Dev, 12 Nov 2026:
- premium where the story needs it, but not only premium;
- normal, real buildings too;
- **above all: the insides must never look empty.**

The weight of this tier is on **filling interiors**, so every room reads as used, owned and alive (the "human thing"
in `docs/QUALITY_STANDARD.md`) without people.

**Not in this tier:** no people, no animals, no gritty street clutter. "Normal" means clean, real and mid-market.

**Cap:** 100.
- No tiny loose items as separate assets. Small things (books, cups, bottles, towels, files) come **grouped into
  dressing packs and vignettes**: one pack = one asset, many pieces inside.
- Same conventions and QA as `assets/standard/README.md`.
- At least 3 variants each.
- No duplicates of Tier 3–4: reuse `window_unit`, `door_set`, `apartment_block`, the salon and hotel pieces and so
  on.

## How to work
1. Build **one sample first: `vignette_living_coffee_table`** (part 3: a styled coffee-table + side-table + shelf
   corner that instantly makes a room feel lived-in). Show the .glb link + proof + SPEC, and **stop for Dev's
   "go"**.
2. After "go", work in this order: part 3 → 2 → 1 → 5 → 4. Show one contact sheet per part.
3. **Packs are scatter-ready.** Each piece is its own object under the pack root, with sensible pivots, so a set
   dresser (or a script) can place them fast.
4. **Variants per pack:** at least 3 styles (normal / warm Indian / premium) and 3 densities (light, lived-in,
   busy).
5. Plants come from free scans (Poly Haven, BlenderKit free, Sketchfab CC0/CC-BY), slimmed with
   `film/models05v2/slim_asset.py`. Licences go in `SPEC.md` and `film/CREDITS.md`. Everything else is modelled to
   real dimensions with sources. Unbranded (product labels generic).

## Part 1. Building essentials (15)
| # | id | what (variants) |
|---|---|---|
| 1 | `facade_window_kit` | sliding / casement / ribbon / corner / French windows, with or without grilles, clear / tinted / reflective |
| 2 | `balcony_kit` | slab balconies with MS / glass / masonry railings |
| 3 | `sunshade_and_fins` | chajjas, fins, louvres |
| 4 | `ac_ledge_facade` | clean AC ledges and screens |
| 5 | `facade_cladding_kit` | plaster + paint, ACP, stone, tile, brick |
| 6 | `curtain_wall_kit` | stick glazing, spandrels |
| 7 | `building_core_kit` | stair core, lift doors, lift lobby |
| 8 | `corridor_module` | apartment / office corridor with doors, lights, signage |
| 9 | `entrance_and_lobby_normal` | canopy, steps, letterboxes, seating |
| 10 | `parking_and_basement` | stilt / basement bays, ramps, ceiling services |
| 11 | `rooftop_misc` | lift room, solar rows, stair headroom |
| 12 | `compound_and_landscape` | wall, gate, planters, paving |
| 13 | `finish_kit` | floor (vitrified, Kota, granite, laminate, epoxy), wall (paint, texture, dado), ceiling (POP cove, gypsum, wood strip), skirting and trims |
| 14 | `standard_lights` | battens, panels, downlights, bulkheads, street lights |
| 15 | `cars_and_road` | mid-market hatch / sedan / SUV (unbranded), clean road and kerb |

## Part 2. Interior furniture, normal (15)
| # | id |
|---|---|
| 16 | `sofa_normal` |
| 17 | `bed_normal` |
| 18 | `dining_normal` |
| 19 | `wardrobe_normal` (with doors-open variant showing clothes) |
| 20 | `study_desk` |
| 21 | `tv_unit_normal` |
| 22 | `modular_kitchen_normal` (fridge, hob, chimney) |
| 23 | `bathroom_normal` (WC, basin, shower, mirror) |
| 24 | `ceiling_fan` |
| 25 | `curtains_and_blinds` |
| 26 | `office_workstations` |
| 27 | `office_chairs` |
| 28 | `meeting_room_normal` |
| 29 | `reception_normal` |
| 30 | `shelving_and_storage` |

## Part 3. Fill: dressing packs and vignettes, so insides never look empty (25)
| # | id | what's inside |
|---|---|---|
| 31 | `vignette_living_coffee_table` | coffee-table books, tray, candle, bowl, remote, plant, throw |
| 32 | `vignette_console_entry` | console, mirror, keys bowl, lamp, vase, shoe bench |
| 33 | `vignette_bookshelf` | books in mixed sizes, boxes, frames, objects, small plants |
| 34 | `vignette_bedside` | lamp, books, glass, phone charger, alarm clock |
| 35 | `vignette_dining_set_table` | plates, glasses, runner, centrepiece, napkins |
| 36 | `pack_kitchen_counter` | kettle, toaster, jars, spice rack, fruit bowl, chopping board, utensils, dish rack |
| 37 | `pack_fridge_and_pantry` | open-fridge contents, pantry shelves, containers |
| 38 | `pack_bathroom` | towels, toiletries, soap dispenser, plants, bath mat, robe |
| 39 | `pack_wardrobe_contents` | hanging clothes, folded stacks, bags, shoes |
| 40 | `pack_soft_furnishings` | cushions, throws, rugs, bedspreads in palettes |
| 41 | `pack_wall_decor` | frames, art, mirrors, clocks, shelves, gallery walls |
| 42 | `pack_lamps` | floor, table and desk lamps (normal + premium) |
| 43 | `pack_indoor_plants` | money plant, snake plant, areca, ZZ, peace lily, in pots and planters |
| 44 | `pack_office_desk` | monitors, laptops, keyboards, files, mugs, notebooks, desk plants |
| 45 | `pack_meeting_room` | screen, conference phone, water bottles, notepads, whiteboard |
| 46 | `pack_reception_front` | brochures, visitor book, flowers, bell, tablet |
| 47 | `pack_pantry_cafe` | coffee machine, cups, water dispenser, snacks shelf, microwave |
| 48 | `pack_retail_shelf` | generic product boxes, bottles, displays (unbranded) |
| 49 | `pack_salon_station` | products, brushes, dryer, towels, trolley (reuses Tier 4 stations) |
| 50 | `pack_spa_room` | towels, oils, stones, candles, robes |
| 51 | `pack_hotel_room` | luggage, robe, slippers, tray, kettle, magazines |
| 52 | `pack_restaurant_table` | table settings, menus, condiments, glassware |
| 53 | `pack_kids_and_study` | study books, school bag, globe, desk lamp (no toys mess) |
| 54 | `pack_balcony_terrace` | planters, chairs, drying rack, lanterns |
| 55 | `pack_utility_laundry` | washing machine, baskets, iron board, detergent shelf |

## Part 4. Premium (27)
| # | id |
|---|---|
| 56 | `boardroom_table_chairs` |
| 57 | `private_office` |
| 58 | `credenza_library_wall` |
| 59 | `lounge_chairs_pair` |
| 60 | `media_wall_display` |
| 61 | `glass_meeting_room` |
| 62 | `art_and_sculpture` |
| 63 | `lobby_atrium` |
| 64 | `marble_feature_wall` |
| 65 | `floating_staircase` |
| 66 | `glass_balustrade` |
| 67 | `penthouse_terrace` |
| 68 | `infinity_pool_edge` |
| 69 | `designer_sofa_set` |
| 70 | `marble_dining_set` |
| 71 | `stone_kitchen_island` |
| 72 | `luxury_bed_wall` |
| 73 | `freestanding_bathtub` |
| 74 | `stone_vanity_brass` |
| 75 | `wine_wall` |
| 76 | `home_cinema` |
| 77 | `lobby_lounge_concierge` |
| 78 | `backlit_bar` |
| 79 | `sculptural_plants` |
| 80 | `designer_lighting` |
| 81 | `luxury_cars` |
| 82 | `reflecting_pool_zen_garden` |

## Part 5. Information design: the thinking layer in 3D (18)
| # | id |
|---|---|
| 83 | `numerals_3d` |
| 84 | `arrows_3d` |
| 85 | `callout_pins` |
| 86 | `thermometer_gauge` |
| 87 | `pressure_gauge` |
| 88 | `energy_meter_display` |
| 89 | `typographic_currency` |
| 90 | `clock_and_timer` |
| 91 | `calendar_page` |
| 92 | `map_india_relief` |
| 93 | `charts_3d` |
| 94 | `check_and_cross` |
| 95 | `warranty_badge` ("3-year warranty on the outdoor unit") |
| 96 | `app_screens_pack` |
| 97 | `glass_ui_cards` |
| 98 | `flow_ribbons` |
| 99 | `product_plinths` |
| 100 | `logo_plaque` |

**Total: 100** (building 15 · furniture 15 · **fill 25** · premium 27 · information design 18). Kit total with Tiers
1–5: 244.

## Speed and money
- The agent's thinking is the bottleneck. A proof takes about 37 s per asset on the M1 (measured).
- Modal (account `projetx` only) is worth it only for batch proof renders, about $0.02–0.05 per asset (estimate).
  Check credit first with `.github/workflows/modal-billing.yml`.
