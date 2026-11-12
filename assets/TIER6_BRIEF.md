# Brief: Tier 6, the general library: normal + premium (100 assets)

Dev, 12 Nov 2026. Premium where the story needs it, *Succession*-calm, but **not only premium**. Most films also need
ordinary, well-made buildings and rooms: how a real building's windows, balconies, corridors and lobbies look. Tier 6
is the **supporting cast of objects** that keeps films full and believable.

**Not in this tier:**
- no people;
- no animals;
- no gritty street clutter (rickshaws, shutters, stalls).

"Normal" means clean, real and mid-market, not shabby.

**Cap:** 100. Nothing tiny (no screws, dust or particles). Same conventions and QA as `assets/standard/README.md`.
At least 3 variants each.

**No duplicates:** Tier 3 already has `window_unit` / `door_set` / `service_door` / `roof_parapet`, and Tier 4 has
`apartment_block` / `shopfront` / `villa`. Tier 6 builds the **modular kit** those are assembled from, and reuses the
Tier 3–4 assets instead of remaking them.

## How to work
1. Build **one sample first: `facade_window_kit`** (part 1), show the .glb link + proof + SPEC, and **stop for Dev's
   "go"**.
2. After "go", work part by part in this order: 1 → 2 → 4 → 3. Show one contact sheet per part.
3. Plants come from free scans (Poly Haven, BlenderKit free, Sketchfab CC0/CC-BY), slimmed with
   `film/models05v2/slim_asset.py`. Licences go in `SPEC.md` and `film/CREDITS.md`. Everything else is modelled to
   real dimensions with sources. Unbranded.

## Part 1. Building kit: normal, modular (30)
Real Indian and modern buildings, the way they actually look.

| # | id | what (variants) |
|---|---|---|
| 1 | `facade_window_kit` | apartment and office windows: aluminium sliding, uPVC casement, ribbon, corner, French; with and without safety grilles; clear / tinted / reflective glass |
| 2 | `window_grille_set` | modern MS safety grilles and invisible grilles |
| 3 | `balcony_kit` | slab balconies with MS / glass / masonry railings |
| 4 | `sunshade_chajja` | concrete chajjas, fins, aluminium louvres over windows |
| 5 | `ac_ledge_facade` | clean AC ledges and louvred screens on facades |
| 6 | `facade_cladding_kit` | plaster + paint, ACP panels, stone, tile, brick |
| 7 | `curtain_wall_kit` | stick-system glazing, spandrels, mullions |
| 8 | `building_core_kit` | stair core, lift shaft, lift doors |
| 9 | `entrance_canopy` | building entrance canopy + steps + ramp |
| 10 | `lobby_normal` | apartment / office lobby (letterboxes, notice board, seating) |
| 11 | `corridor_module` | apartment / office corridor with doors and lights |
| 12 | `staircase_module` | RCC stair with MS / SS railing |
| 13 | `compound_wall_gate` | clean compound wall + sliding gate + security booth |
| 14 | `parking_bay_kit` | stilt parking: columns, bays, markings, ramps |
| 15 | `basement_ceiling_services` | basement soffit with ducts, trays, sprinklers |
| 16 | `podium_landscape` | podium deck with planters, paving, benches |
| 17 | `rooftop_misc` | lift machine room, stair headroom, solar panels |
| 18 | `solar_panel_array` | rooftop solar rows on frames |
| 19 | `rainwater_downpipes` | clean external downpipes and gutters |
| 20 | `floor_finish_kit` | vitrified tile, Kota, granite, wood laminate, epoxy |
| 21 | `wall_finish_kit` | paint, texture, wallpaper, tile dado |
| 22 | `ceiling_finish_kit` | POP cove, plain gypsum, wood strip |
| 23 | `skirting_and_trims` | skirting, door architraves, cornices |
| 24 | `switch_and_light_points` | modular switch rows, light points (reuses `power_socket`) |
| 25 | `standard_lights` | battens, panels, downlights, bulkheads |
| 26 | `streetlight_and_bollard` | clean campus street lights |
| 27 | `road_and_kerb` | asphalt, kerb, footpath tiles, markings (clean) |
| 28 | `generic_cars_normal` | hatch, sedan, SUV (mid-market, unbranded) |
| 29 | `signage_building` | building name signs, floor numbers, wayfinding |
| 30 | `skyline_backdrop` | low-poly-safe distant city blocks for backgrounds (real silhouettes, lit windows at night) |

## Part 2. Everyday interiors: normal, mid-market (20)
| # | id |
|---|---|
| 31 | `sofa_normal` |
| 32 | `bed_normal` |
| 33 | `dining_normal` |
| 34 | `wardrobe_normal` |
| 35 | `study_desk` |
| 36 | `tv_unit_normal` |
| 37 | `modular_kitchen_normal` (fridge, hob, chimney) |
| 38 | `bathroom_normal` (WC, basin, shower, mirror) |
| 39 | `ceiling_fan` |
| 40 | `curtains_and_blinds` |
| 41 | `rugs_and_cushions` |
| 42 | `office_workstations` |
| 43 | `office_chairs` |
| 44 | `meeting_room_normal` |
| 45 | `pantry_normal` |
| 46 | `reception_normal` |
| 47 | `shelving_and_storage` |
| 48 | `appliances_set` (washing machine, microwave, water purifier) |
| 49 | `wall_decor_normal` (frames, clock, mirror) |
| 50 | `indoor_plants_normal` (money plant, snake plant, areca in simple pots) |

## Part 3. Premium (32)
| # | id |
|---|---|
| 51 | `boardroom_table` + `executive_chairs` |
| 52 | `private_office` |
| 53 | `credenza_and_library_wall` |
| 54 | `lounge_chairs_pair` |
| 55 | `media_wall_display` |
| 56 | `glass_meeting_room` |
| 57 | `art_and_sculpture` |
| 58 | `lobby_atrium` |
| 59 | `marble_feature_wall` |
| 60 | `floating_staircase` |
| 61 | `glass_balustrade` |
| 62 | `penthouse_terrace` |
| 63 | `infinity_pool_edge` |
| 64 | `louvred_pergola` |
| 65 | `designer_sofa_set` |
| 66 | `marble_dining_set` |
| 67 | `stone_kitchen_island` |
| 68 | `luxury_bed_wall` |
| 69 | `freestanding_bathtub` |
| 70 | `stone_vanity_brass` |
| 71 | `wine_wall` |
| 72 | `home_cinema` |
| 73 | `lobby_lounge_set` |
| 74 | `concierge_desk` |
| 75 | `backlit_bar` |
| 76 | `fine_dining_setting` |
| 77 | `sculptural_plants` (olive, bird of paradise, bonsai, orchids) |
| 78 | `moss_wall_and_zen_garden` |
| 79 | `reflecting_pool` |
| 80 | `designer_lighting` (pendants, coves, wall-washers, chandelier) |
| 81 | `luxury_cars` (generic sedan + SUV) |
| 82 | `ev_wallbox_and_showroom_garage` |

## Part 4. Information design: the thinking layer in 3D (18)
| # | id |
|---|---|
| 83 | `numerals_3d` |
| 84 | `arrows_3d` |
| 85 | `callout_pins` |
| 86 | `thermometer_gauge` |
| 87 | `pressure_gauge` |
| 88 | `energy_meter_display` |
| 89 | `typographic_currency` (₹ figures in 3D type) |
| 90 | `clock_and_timer` |
| 91 | `calendar_page` |
| 92 | `map_india_relief` |
| 93 | `charts_3d` |
| 94 | `check_and_cross` |
| 95 | `warranty_badge` ("3-year warranty on the outdoor unit") |
| 96 | `app_screens_pack` |
| 97 | `glass_ui_cards` |
| 98 | `flow_ribbons` (cool / warm / water) |
| 99 | `product_plinths` |
| 100 | `logo_plaque` |

**Total: 100** (normal 50 · premium 32 · information design 18). Kit total with Tiers 1–5: 244.

## Speed and money
- The agent's thinking is the bottleneck. A proof takes about 37 s per asset on the M1 (measured).
- Modal (account `projetx` only) is worth it only for batch proof renders, about $0.02–0.05 per asset (estimate).
  Check credit first with `.github/workflows/modal-billing.yml`.
