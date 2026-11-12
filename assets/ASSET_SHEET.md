# Asset sheet: everything the films need, by priority (cap: 100 assets)

Updated 12 Nov 2026. One row = one asset id. Variants (sizes, finishes, configurations) live inside an asset and don't
count separately.
**Out of scope:** tiny things (screws, dust, particles, cables as props). Those are details inside assets, or effects.
Rules and conventions: `assets/standard/README.md`. The bar: `docs/QUALITY_STANDARD.md`.

**Status key:** ✅ done (model + proof + SPEC) · 🟡 done but needs fixes or a SPEC · ⬜ pending.

**Why tiers:** Tier 1–2 objects appear in every film and must be identical across films, so they're frozen.
Tier 3–4 objects carry each film's world. They're built with **variants** (finish, size, layout), so a salon film, a
factory film and a hotel film never look like the same set in different colours. Generic decor (plants, books,
props) comes from curated CC0/CC-BY libraries (Poly Haven, BlenderKit free, Sketchfab) and isn't counted here.

## Tier 1: the AVITOR system (in every film; frozen after Dev approves)
| # | id | what | variants | status |
|---|---|---|---|---|
| 1 | `avitor` | AVITOR outdoor unit (hero) | 3 / 5 / 8 TR · closed / open | ✅ reworked to Dev's corrections (fan left, circular grille, no fan visible, real bends, SPEC.md, proof.jpg, proof_open.jpg) |
| 2 | `hw_tank` | hot-water storage tank | 300 / 500 L | ✅ (SPEC.md, proof.jpg) |
| 3 | `cassette_4way` | ceiling cassette 4-way | — | ✅ |
| 4 | `cassette_compact` | 4-way compact (600 grid) | — | ✅ |
| 5 | `cassette_1way` | 1-way slim cassette | — | ✅ |
| 6 | `fcu_ducted` | concealed ducted fan-coil + linear grille (premium homes, hotels) | slim / high-static | ✅ (SPEC.md, proof.jpg) |
| 7 | `pipe_kit` | insulated chilled (blue) / hot (red) pipes, real bends, valves, hangers, hoses, drains | modules + `style.py` | ✅ (SPEC.md, proof.jpg, proof_runs.jpg) |
| 8 | `controller_panel` | AVITOR wall controller / thermostat | white / black | ✅ (SPEC.md, proof.jpg) |
| 9 | `phone` | generic iPhone-style phone, screen slot | titanium_dark / titanium_light | ✅ (SPEC.md, proof.jpg) |

## Tier 2: the regular way (comparison kit; unbranded; frozen)
| # | id | what | variants | status |
|---|---|---|---|---|
| 10 | `vrf_outdoor` | VRF outdoor unit, top discharge | single / twin fan | ✅ |
| 11 | `split_outdoor` | split AC outdoor unit + wall bracket | 1.5 TR | ✅ |
| 12 | `wall_split_indoor` | wall split AC indoor unit | — | ✅ |
| 13 | `copper_lineset` | refrigerant copper pair in insulation | modules | ✅ (plain black insulation, SPEC.md, proof.jpg) |
| 14 | `geyser` | electric storage water heater | vertical / horizontal 25 L | ✅ (SPEC.md, proof.jpg) |
| 15 | `power_socket` | Indian modular switch + socket | 6 / 16 A | ✅ (SPEC.md, proof.jpg) |
| 16 | `db_meter` | distribution board + energy meter (bill beats) | home / HT industrial | ✅ (SPEC.md, proof.jpg) |
| 17 | `boiler` | industrial / hotel boiler with flue | gas / diesel | ✅ (SPEC.md, proof.jpg) |
| 18 | `chiller_air` | air-cooled chiller (factories, big buildings) | — | ✅ (SPEC.md, proof.jpg) |
| 19 | `instant_heater` | small instant water heater (3 L, under-basin) | active / standby | ✅ (SPEC.md, proof.jpg) |

## Tier 3: installation and building fabric (shared across films; variants per building)
| # | id | what | variants | status |
|---|---|---|---|---|
| 20 | `false_ceiling` | gypsum / grid ceiling module, cut-able for x-ray | gypsum / grid / open | ✅ (SPEC.md, proof.jpg) |
| 21 | `access_panel` | ceiling access panel | beaded_frame / picture_frame / fire_rated | ✅ (SPEC.md, proof.jpg) |
| 22 | `hvac_shaft` | louvred HVAC shaft / ledge for flats | precast_concrete / aluminium_louvre / steel_grating | ✅ (SPEC.md, proof.jpg) |
| 23 | `equipment_pad` | concrete plinth + anti-vibration mounts (roof / yard) | roof_plinth / yard_pad / steel_dunnage | ✅ (SPEC.md, proof.jpg) |
| 24 | `cable_tray` | cable tray / strut support run | perforated_tray / cable_ladder / wire_basket | ✅ (SPEC.md, proof.jpg) |
| 25 | `riser_shaft` | service riser with pipes (cutaway) | commercial_chilled_hot / industrial_heavy / residential_compact | ✅ (SPEC.md, proof.jpg) |
| 26 | `roof_parapet` | roof edge, parapet, waterproofing (Indian roofs) | brick_coping_mosaic / concrete_membrane / commercial_railed | ✅ (SPEC.md, proof.jpg) |
| 27 | `overhead_tank` | rooftop plastic water tank (generic) | tank_500L_black / tank_1000L_white / tank_2000L_black | ✅ (SPEC.md, proof.jpg) |
| 28 | `ladder_railing` | cat ladder + guard rail | caged_ladder / perimeter_railing / plant_deck_combo | ✅ (SPEC.md, proof.jpg) |
| 29 | `window_unit` | aluminium / uPVC window | sliding_2track / casement_transom / fixed_picture | ✅ (SPEC.md, proof.jpg) |
| 30 | `door_set` | door + frame | flush_wood_veneer / frameless_glass / fire_rated_steel | ✅ (SPEC.md, proof.jpg) |
| 31 | `service_door` | louvred service door | single_louvred / double_acoustic / weathered_panel | ✅ (SPEC.md, proof.jpg) |

## Tier 4: setting packs (supporting assets that give each film its own world; ≥ 3 variants each)
### Salon / spa / gym (Films 02, 05)
| # | id | status |
|---|---|---|
| 32 | `styling_station` (mirror + counter + light) | minimalist / industrial / luxury | ✅ (SPEC.md, proof.jpg) |
| 33 | `styling_chair` | classic / modern / premium | ✅ (SPEC.md, proof.jpg) |
| 34 | `backwash_unit` | professional / scandinavian / motorized_spa | ✅ (SPEC.md, proof.jpg) |
| 35 | `pedicure_chair` | luxury_whirlpool / minimalist_plinth / modern_bench | ✅ (SPEC.md, proof.jpg) |
| 36 | `manicure_table` | professional_vented / nordic_wood / double_station | ✅ (SPEC.md, proof.jpg) |
| 37 | `reception_desk` | fluted_timber / calacatta_monolith / minimal_concrete | ✅ (SPEC.md, proof.jpg) |
| 38 | `retail_shelf` | minimalist_brass / industrial_steel / luxury_backlit | ✅ (SPEC.md, proof.jpg) |
| 39 | `hood_dryer` | classic_bonnet / modern_infrared / wall_mounted | ✅ (SPEC.md, proof.jpg) |
| 40 | `treatment_bed` | luxury_spa / medical_aesthetic / traditional_thai | ✅ (SPEC.md, proof.jpg) |
| 41 | `shower_set` | luxury_ceiling_rain / modern_matte_black / communal_locker | ✅ (SPEC.md, proof.jpg) |
| 42 | `vanity_basin` | monolithic_travertine / dual_wash_terrazzo / industrial_concrete | ✅ (SPEC.md, proof.jpg) |
| 43 | `jacuzzi` | sunken_timber / freestanding_slate / round_plunge | ✅ (SPEC.md, proof.jpg) |
| 44 | `locker_bench` | luxury_spa_wood / modern_industrial / communal_island | ✅ (SPEC.md, proof.jpg) |
| 45 | `treadmill` | performance_curve / luxury_club / compact_boutique | ✅ (SPEC.md, proof.jpg) |
| 46 | `gym_rack` | power_half_rack / dumbbell_tier / modular_storage | ✅ (SPEC.md, proof.jpg) |

### Hotel / restaurant (Film 03)
| # | id | status |
|---|---|---|
| 47 | `hotel_bed` | luxury_hospitality / scandinavian_nordic / urban_industrial | ✅ (SPEC.md, proof.jpg) |
| 48 | `hotel_desk_tv` | executive_walnut / nordic_minimal / modern_monolith | ✅ (SPEC.md, proof.jpg) |
| 49 | `rain_shower_enclosure` | luxury_frameless_gold / industrial_black_grid / curved_walkin_minimal | ✅ (SPEC.md, proof.jpg) |
| 50 | `kitchen_line` (range + hood) | french_suite_luxury / commercial_stainless_line / asian_wok_induction_suite | ✅ (SPEC.md, proof.jpg) |
| 51 | `commercial_dishwasher` (pre-heat only, never sanitising rinse) | pass_through_hood / flight_type_conveyor / undercounter_bar | ✅ (SPEC.md, proof.jpg) |
| 52 | `sink_station` | triple_pot_wash / prep_wash_station / mobile_soak_tank | ✅ (SPEC.md, proof.jpg) |
| 53 | `laundry_washer` | freestanding_rigid_mount / high_spin_soft_mount / stacked_commercial_pair | ✅ (SPEC.md, proof.jpg) |
| 54 | `pool_module` | resort_lap_pool / spa_hydrotherapy_plant / commercial_hotel_indoor | ✅ (SPEC.md, proof.jpg) |
| 55 | `restaurant_dining_set` | bistro_marble_brass / scandinavian_oak / industrial_leather_steel | ✅ (SPEC.md, proof.jpg) |
| 56 | `bar_counter` | luxury_speakeasy / modern_monolithic / industrial_zinc | ✅ (SPEC.md, proof.jpg) |

### Factory (Film 04)
| # | id | status |
|---|---|---|
| 57 | `process_vessel` (SS jacketed) | jacketed_mix_tank / fermentation_cone / horizontal_holding_tank | ✅ (SPEC.md, proof.jpg) |
| 58 | `cip_skid` | automated_3tank / compact_dual_tank / central_pharma_skid | ✅ (SPEC.md, proof.jpg) |
| 59 | `pallet_rack` | standard_heavy_duty / drive_in_rack / cantilever_rack | ✅ (SPEC.md, proof.jpg) |
| 60 | `forklift` | standard_warehouse_3t / compact_3wheel_electric / reach_truck_pantograph | ✅ (SPEC.md, proof.jpg) |
| 61 | `conveyor` | motorized_belt_conveyor / gravity_roller_bed / modular_plastic_chain | ✅ (SPEC.md, proof.jpg) |
| 62 | `wash_bay` (hose station) | retractable_hose_reel_wall / stainless_trench_grating_bay / oil_water_separator_sump | ✅ (SPEC.md, proof.jpg) |
| 63 | `ahu` | modular_outdoor_rooftop_ahu / indoor_hygienic_cleanroom_ahu / compact_ceiling_suspended_ahu | ✅ (SPEC.md, proof.jpg) |
| 64 | `shed_bay` (portal frame + cladding module) | standard_peb_tapered_portal / heavy_truss_lattice_girder / sawtooth_northlight_bay | ✅ (SPEC.md, proof.jpg) |
| 65 | `industrial_panel` | form_4b_floor_mcc / scada_plc_automation_rack / wall_mount_distribution_board | ✅ (SPEC.md, proof.jpg) |
| 66 | `canteen_fridge` | double_glass_door_reach_in / triple_door_supermarket_cooler / undercounter_pass_through | ✅ (SPEC.md, proof.jpg) |
| 67 | `worker_showers` | quad_cubicle_phenolic_row / communal_stainless_shower_column / individual_privacy_pod | ✅ (SPEC.md, proof.jpg) |
| 68 | `packing_bench` | anti_static_esd_electronics_bench / heavy_duty_kraft_shipping_table / dual_operator_conveyor_packing_station | ✅ (SPEC.md, proof.jpg) |

### Homes (residential support; Film 01)
| # | id | status |
|---|---|---|
| 69 | `sofa_set` | ⬜ |
| 70 | `bed_set` | ⬜ |
| 71 | `dining_set` | ⬜ |
| 72 | `kitchen_counter` (sink + tap) | ⬜ |
| 73 | `bath_vanity` | ⬜ |
| 74 | `bathroom_set` (shower + WC) | ⬜ |
| 75 | `wardrobe` | ⬜ |
| 76 | `tv_unit` | ⬜ |
| 77 | `balcony_set` | ⬜ |
| 78 | `floor_heating` (cutaway section) | ⬜ |

### Hospital / office
| # | id | status |
|---|---|---|
| 79 | `hospital_bed` | ⬜ |
| 80 | `ward_curtain` | ⬜ |
| 81 | `nurse_station` | ⬜ |
| 82 | `office_workstation` | ⬜ |
| 83 | `meeting_table` | ⬜ |
| 84 | `pantry_counter` | ⬜ |
| 85 | `washroom_row` | ⬜ |
| 86 | `lobby_desk` | ⬜ |

### Exterior / context
| # | id | status |
|---|---|---|
| 87 | `apartment_block` (Indian mid-rise module) | ⬜ |
| 88 | `shopfront` (ground-floor retail module) | ⬜ |
| 89 | `villa` | ⬜ |
| 90 | `street_kit` (lamps, bollards, benches) | ⬜ |
| 91 | `car_hatch` (generic) | ⬜ |
| 92 | `car_sedan` (generic) | ⬜ |
| 93 | `tree_pack` (curated) | ⬜ |
| 94 | `signage_kit` (sign boxes with a brand slot) | ⬜ |

**Total: 94 of 100.** Done ✅ 68 · needs fixes or a SPEC 🟡 0 · pending ⬜ 26. (Homes 10, Hospital/Office 8, Exterior 8). Spare: 6.
Tier 5 expands cap to 150 assets (#95–#144 production accelerators).
No humans (`docs/TASTE.md`), so no people assets.

## Order of work
1. Tier 1 fixes (AVITOR v2 first)
2. Tier 1 pending
3. Tier 2 fixes and pending
4. Tier 3
5. Tier 4, pack by pack, in the order of the next film Dev picks
