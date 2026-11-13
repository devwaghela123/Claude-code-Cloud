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
| 69 | `sofa_set` | contemporary_l_sectional / midcentury_three_seater / curved_boucle_lounge | ✅ (SPEC.md, proof.jpg) |
| 70 | `bed_set` | luxury_fluted_headboard / minimalist_platform_bed / canopy_four_poster | ✅ (SPEC.md, proof.jpg) |
| 71 | `dining_set` | calacatta_marble_oval / solid_walnut_live_edge / minimalist_glass_terrazzo | ✅ (SPEC.md, proof.jpg) |
| 72 | `kitchen_counter` (sink + tap) | indian_l_modular_counter / galley_prep_counter / island_breakfast_counter | ✅ (SPEC.md, proof.jpg) |
| 73 | `bath_vanity` | floating_double_basin / monolithic_terrazzo_single / powder_room_compact | ✅ (SPEC.md, proof.jpg) |
| 74 | `bathroom_set` (shower + WC) | luxury_walkin_wetroom / scandinavian_spa_bath / compact_apartment_suite | ✅ (SPEC.md, proof.jpg) |
| 75 | `wardrobe` | walk_in_glass_illuminated / sliding_fluted_oak_doors / hinged_minimalist_matte_lacquer | ✅ (SPEC.md, proof.jpg) |
| 76 | `tv_unit` | floating_slatted_media_wall / midcentury_credenza_tv_stand / modern_modular_bookcase_media | ✅ (SPEC.md, proof.jpg) |
| 77 | `balcony_set` | compact_bistro_acacia_set / outdoor_rattan_lounge_pair / hanging_swing_egg_chair_nook | ✅ (SPEC.md, proof.jpg) |
| 78 | `floor_heating` (cutaway section) | serpentine_pex_screed_cutaway / counterflow_spiral_tile_manifold / dry_system_aluminium_diffuser_plates | ✅ (SPEC.md, proof.jpg) |

### Hospital / office
| # | id | status |
|---|---|---|
| 79 | `hospital_bed` | electric_icu_multisection / manual_general_ward / pediatric_crib_bed | ✅ (SPEC.md, proof.jpg) |
| 80 | `ward_curtain` | ceiling_track_antimicrobial / mobile_folding_screen / u_shaped_privacy_cubicle | ✅ (SPEC.md, proof.jpg) |
| 81 | `nurse_station` | curved_modular_reception / linear_service_counter / compact_mobile_workstation | ✅ (SPEC.md, proof.jpg) |
| 82 | `office_workstation` | benching_4person_acoustic / executive_l_desk_veneer / height_adjustable_sit_stand | ✅ (SPEC.md, proof.jpg) |
| 83 | `meeting_table` | boardroom_boat_table_12p / round_huddle_table_4p / modular_flip_training_table | ✅ (SPEC.md, proof.jpg) |
| 84 | `pantry_counter` | modular_kitchenette_breakroom / high_bar_coffee_counter / compact_vending_counter | ✅ (SPEC.md, proof.jpg) |
| 85 | `washroom_row` | commercial_3cubicle_phenolic / sensor_faucet_corian_trough / wall_hung_urinal_bank | ✅ (SPEC.md, proof.jpg) |
| 86 | `lobby_desk` | fluted_terrazzo_concierge / monolithic_marble_curved / corporate_angular_metal | ✅ (SPEC.md, proof.jpg) |

### Exterior / context
| # | id | status |
|---|---|---|
| 87 | `apartment_block` (Indian mid-rise module) | indian_midrise_4floor_balconies / gated_community_tower_podium / suburban_stilt_plus_4 | ✅ (SPEC.md, proof.jpg) |
| 88 | `shopfront` (ground-floor retail module) | ground_floor_glass_retail_awning / shutter_front_commercial_row / contemporary_boutique_facade | ✅ (SPEC.md, proof.jpg) |
| 89 | `villa` | contemporary_concrete_villa / traditional_sloped_roof_kerala / minimalist_glass_pavilion | ✅ (SPEC.md, proof.jpg) |
| 90 | `street_kit` (lamps, bollards, benches) | modern_led_streetlamp_bench_bollards / classic_ornamental_lamp_castiron / urban_smart_pole_planter | ✅ (SPEC.md, proof.jpg) |
| 91 | `car_hatch` (generic) | modern_compact_electric_hatch / budget_city_hatchback / subcompact_crossover | ✅ (SPEC.md, proof.jpg) |
| 92 | `car_sedan` (generic) | executive_luxury_sedan / modern_family_sedan / midsize_compact_sedan | ✅ (SPEC.md, proof.jpg) |
| 93 | `tree_pack` (curated) | tropical_gulmohar_plumeria_cluster / royal_palm_avenue_pair / potted_ficus_monstera_set | ✅ (SPEC.md, proof.jpg) |
| 94 | `signage_kit` (sign boxes with a brand slot) | back_lit_shop_fascia_brand_slot / totem_pylon_wayfinding_blade / projecting_blade_sign_bracket | ✅ (SPEC.md, proof.jpg) |

**Total: 94 of 100 (Tier 1–4).** Done ✅ 94 · pending ⬜ 0. Spare: 6.
Tier 5 expands cap to 150 assets (#95–#144 production accelerators).
No humans (`docs/TASTE.md`), so no people assets.

## Order of work
1. Tier 1 fixes (AVITOR v2 first)
2. Tier 1 pending
3. Tier 2 fixes and pending
4. Tier 3
5. Tier 4, pack by pack, in the order of the next film Dev picks

## Tier 5: production accelerators (#95–#144, cap 150) — see `assets/TIER5_BRIEF.md`
| # | id | status |
|---|---|---|
| 95 | `set_salon` | ✅ (SPEC.md, proof.jpg) — sample set, awaiting Dev's "go" |
| 96 | `set_spa` | ✅ (SPEC.md, proof.jpg) |
| 97 | `set_gym` | ✅ (SPEC.md, proof.jpg) |
| 98 | `set_hotel_room` | ✅ (SPEC.md, proof.jpg) |
| 99 | `set_hotel_lobby` | ✅ (SPEC.md, proof.jpg) |
| 100 | `set_restaurant` | ✅ (SPEC.md, proof.jpg) |
| 101 | `set_commercial_kitchen` | ✅ (SPEC.md, proof.jpg) |
| 102 | `set_home_living` | ✅ (SPEC.md, proof.jpg) |
| 103 | `set_home_bedroom` | ✅ (SPEC.md, proof.jpg) |
| 104 | `set_home_kitchen` | ✅ (SPEC.md, proof.jpg) |
| 105 | `set_home_bathroom` | ✅ (SPEC.md, proof.jpg) |
| 106 | `set_office_floor` | ✅ (SPEC.md, proof.jpg) |
| 107 | `set_hospital_ward` | ✅ (SPEC.md, proof.jpg) |
| 108 | `set_factory_bay` | ✅ (SPEC.md, proof.jpg) |
| 109 | `set_factory_support` | ✅ (SPEC.md, proof.jpg) |
| 110 | `set_plant_room` | ✅ (SPEC.md, proof.jpg) |
| 111 | `set_rooftop` | ✅ (SPEC.md, proof.jpg) |
| 112 | `set_hvac_shaft` | ✅ (SPEC.md, proof.jpg) |
| 113 | `set_street_shopfront` | ✅ (SPEC.md, proof.jpg) |
| 114 | `set_villa` | ✅ (SPEC.md, proof.jpg) |
| 115 | `set_studio` | ✅ (SPEC.md, proof.jpg) |
| 116 | `asm_avitor_yard` | ✅ (SPEC.md, proof.jpg) |
| 117 | `asm_avitor_shaft` | ✅ (SPEC.md, proof.jpg) |
| 118 | `asm_avitor_bank` | ✅ (SPEC.md, proof.jpg) |
| 119 | `asm_ceiling_xray` | ✅ (SPEC.md, proof.jpg) |
| 120 | `asm_bathroom_hot` | ✅ (SPEC.md, proof.jpg) |
| 121 | `asm_regular_vrf` | ✅ (SPEC.md, proof.jpg) |
| 122 | `asm_regular_split_facade` | ✅ (SPEC.md, proof.jpg) |
| 123 | `asm_regular_geyser_wall` | ✅ (SPEC.md, proof.jpg) |
| 124 | `asm_boiler_room` | ✅ (SPEC.md, proof.jpg) |
| 125 | `asm_chiller_yard` | ✅ (SPEC.md, proof.jpg) |
| 126 | `rig_light_interior_day` | ✅ (SPEC.md, proof.jpg) |
| 127 | `rig_light_interior_evening` | ✅ (SPEC.md, proof.jpg) |
| 128 | `rig_light_exterior` | ✅ (SPEC.md, proof.jpg) |
| 129 | `rig_light_studio` | ✅ (SPEC.md, proof.jpg) |
| 130 | `fx_xray` | ✅ (SPEC.md, proof.jpg) |
| 131 | `fx_airflow` | ✅ (SPEC.md, proof.jpg) |
| 132 | `fx_waterflow` | ✅ (SPEC.md, proof.jpg) |
| 133 | `fx_thermal` | ✅ (SPEC.md, proof.jpg) |
| 134 | `cam_library` | ✅ (SPEC.md, proof.jpg) |
| 135 | `grade_presets` | ✅ (SPEC.md, proof.jpg) |
| 136 | `dress_salon` | ✅ (SPEC.md, proof.jpg) |
| 137 | `dress_spa` | ✅ (SPEC.md, proof.jpg) |
| 138 | `dress_kitchen` | ✅ (SPEC.md, proof.jpg) |
| 139 | `dress_office` | ✅ (SPEC.md, proof.jpg) |
| 140 | `dress_bathroom` | ✅ (SPEC.md, proof.jpg) |
| 141 | `dress_factory` | ✅ (SPEC.md, proof.jpg) |
| 142 | `dress_outdoor` | ✅ (SPEC.md, proof.jpg) |
| 143 | `dress_plants` | ✅ (SPEC.md, proof.jpg) |
| 144 | `dress_signage` | ✅ (SPEC.md, proof.jpg) |
**Total Tier 5 (#95–#144): 50 of 50.** Done ✅ 50 · pending ⬜ 0. (Kit total Tiers 1–5: 144 of 150.)


---

## Tier 6 — Part 3: Fill & Vignettes (25/25 Done ✅)

| # | Asset ID | Variant Styles | Status |
|---|---|---|---|
| 31 | `vignette_living_coffee_table` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 32 | `vignette_console_entry` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 33 | `vignette_bookshelf` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 34 | `vignette_bedside` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 35 | `vignette_dining_set_table` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 36 | `pack_kitchen_counter` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 37 | `pack_fridge_and_pantry` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 38 | `pack_bathroom` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 39 | `pack_wardrobe_contents` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 40 | `pack_soft_furnishings` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 41 | `pack_wall_decor` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 42 | `pack_lamps` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 43 | `pack_indoor_plants` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 44 | `pack_office_desk` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 45 | `pack_meeting_room` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 46 | `pack_reception_front` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 47 | `pack_pantry_cafe` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 48 | `pack_retail_shelf` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 49 | `pack_salon_station` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 50 | `pack_spa_room` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 51 | `pack_hotel_room` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 52 | `pack_restaurant_table` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 53 | `pack_kids_and_study` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 54 | `pack_balcony_terrace` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 55 | `pack_utility_laundry` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |

## Tier 6 — Part 2: Interior Furniture, Normal (15/15 Done ✅)

| # | Asset ID | Variant Styles | Status |
|---|---|---|---|
| 16 | `sofa_normal` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 17 | `bed_normal` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 18 | `dining_normal` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 19 | `wardrobe_normal` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 20 | `study_desk` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 21 | `tv_unit_normal` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 22 | `modular_kitchen_normal` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 23 | `bathroom_normal` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 24 | `ceiling_fan` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 25 | `curtains_and_blinds` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 26 | `office_workstations` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 27 | `office_chairs` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 28 | `meeting_room_normal` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 29 | `reception_normal` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 30 | `shelving_and_storage` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |

**Tier 6 Progress: 40 of 100 Done ✅ (Part 3: 25/25, Part 2: 15/15). Overall Kit: 184/244.**


## Tier 6 — Part 1: Building Essentials (15/15 Done ✅)

| # | Asset ID | Variant Styles | Status |
|---|---|---|---|
| 1 | `facade_window_kit` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 2 | `balcony_kit` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 3 | `sunshade_and_fins` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 4 | `ac_ledge_facade` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 5 | `facade_cladding_kit` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 6 | `curtain_wall_kit` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 7 | `building_core_kit` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 8 | `corridor_module` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 9 | `entrance_and_lobby_normal` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 10 | `parking_and_basement` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 11 | `rooftop_misc` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 12 | `compound_and_landscape` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 13 | `finish_kit` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 14 | `standard_lights` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 15 | `cars_and_road` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |

## Tier 6 — Part 5: Information Design 3D (18/18 Done ✅)

| # | Asset ID | Variant Styles | Status |
|---|---|---|---|
| 83 | `numerals_3d` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 84 | `arrows_3d` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 85 | `callout_pins` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 86 | `thermometer_gauge` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 87 | `pressure_gauge` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 88 | `energy_meter_display` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 89 | `typographic_currency` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 90 | `clock_and_timer` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 91 | `calendar_page` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 92 | `map_india_relief` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 93 | `charts_3d` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 94 | `check_and_cross` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 95 | `warranty_badge` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 96 | `app_screens_pack` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 97 | `glass_ui_cards` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 98 | `flow_ribbons` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 99 | `product_plinths` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 100 | `logo_plaque` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |

## Tier 6 — Part 4: Premium Showcase (27/27 Done ✅)

| # | Asset ID | Variant Styles | Status |
|---|---|---|---|
| 56 | `boardroom_table_chairs` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 57 | `private_office` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 58 | `credenza_library_wall` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 59 | `lounge_chairs_pair` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 60 | `media_wall_display` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 61 | `glass_meeting_room` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 62 | `art_and_sculpture` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 63 | `lobby_atrium` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 64 | `marble_feature_wall` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 65 | `floating_staircase` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 66 | `glass_balustrade` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 67 | `penthouse_terrace` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 68 | `infinity_pool_edge` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 69 | `designer_sofa_set` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 70 | `marble_dining_set` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 71 | `stone_kitchen_island` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 72 | `luxury_bed_wall` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 73 | `freestanding_bathtub` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 74 | `stone_vanity_brass` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 75 | `wine_wall` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 76 | `home_cinema` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 77 | `lobby_lounge_concierge` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 78 | `backlit_bar` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 79 | `sculptural_plants` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 80 | `designer_lighting` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 81 | `luxury_cars` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |
| 82 | `reflecting_pool_zen_garden` | `normal_light` / `warm_indian_lived_in` / `premium_busy` | ✅ |

**Tier 6 Progress: 100 of 100 Done ✅ (Part 1: 15/15, Part 2: 15/15, Part 3: 25/25, Part 4: 27/27, Part 5: 18/18). Overall Kit: 244/244.**
