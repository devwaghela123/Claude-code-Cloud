# Brief: Tier 6, the premium general library (100 assets)

Dev, 12 Nov 2026: "Think only about us. Think premium. Think *Succession*." Tier 6 is the broad library that gives
every film a quiet, expensive, considered world: corporate towers, boardrooms, private homes, five-star hospitality,
sculptural plants, architectural light, and premium information-design objects.

**Not in this tier (Dev):**
- no people;
- no animals;
- no street clutter (no rickshaws, shutters or stalls);
- nothing gritty or cheap.

**Cap:** 100. Nothing tiny (no screws, dust or particles). Same conventions and QA as `assets/standard/README.md`.
Every asset has at least 3 variants (finish palettes: stone / walnut / brass / black steel / travertine…).

## Look
- **Restraint and materials:** stone, marble, travertine, walnut, oak, brushed brass, bronze, black steel, smoked
  glass, bouclé, leather.
- **Generous scale and negative space,** but never empty: every surface finished, every edge considered.
- **Light as architecture:** coves, wall-washers, warm practicals.
- **Unbranded everything.** Generic designs in the spirit of high-end design, never copies of real products or
  logos.

## How to work
1. Build **one sample first** (`boardroom_table` with its chairs), show the .glb link + proof + SPEC, and **stop for
   Dev's "go"**.
2. After "go", go group by group in the order below. Show one contact sheet per group.
3. Sculptural plants: free scans (Poly Haven, BlenderKit free, Sketchfab CC0/CC-BY), slimmed with
   `film/models05v2/slim_asset.py`. Licence and author go in `SPEC.md` and `film/CREDITS.md`. Everything else is
   modelled to real dimensions with sources.

## The list (#145–#244)
**A. Executive and boardroom (14)**
1. boardroom_table (stone / walnut)
2. executive_chairs
3. private_office_desk
4. credenza
5. lounge_chairs_pair
6. executive_sofa
7. bar_cart_decanters
8. media_wall_display
9. glass_meeting_room
10. library_wall
11. abstract_sculpture
12. large_canvas_art
13. premium_rug
14. desk_objects_premium

**B. Architecture and building (16)**
15. glass_tower_module
16. lobby_atrium
17. villa_facade_double_height
18. penthouse_terrace
19. infinity_pool_edge
20. glass_balustrade
21. stone_cladding_panels
22. timber_slat_ceiling
23. floating_staircase
24. elevator_lobby
25. marble_feature_wall
26. glass_sliding_doors_large
27. skylight
28. louvred_pergola
29. landscaped_driveway
30. porte_cochere

**C. Luxury home (14)**
31. designer_sofa_set
32. marble_dining_set
33. stone_kitchen_island
34. luxury_bed_and_bench
35. walk_in_wardrobe_island
36. freestanding_bathtub
37. stone_vanity_brass_fixtures
38. frameless_glass_shower
39. wine_wall
40. home_cinema
41. media_console
42. outdoor_lounge_set
43. pool_deck_loungers
44. dressing_table

**D. Five-star hospitality and retail (12)**
45. lobby_lounge_set
46. concierge_desk
47. suite_bed_headboard_wall
48. spa_relaxation_loungers
49. fine_dining_table_setting
50. backlit_bar
51. glass_vitrines
52. fine_glassware_set
53. floral_arrangements
54. room_service_trolley
55. brass_luggage_trolley
56. lobby_water_feature

**E. Sculptural plants and landscape (12)**
57. olive_tree_planter
58. fiddle_leaf
59. bird_of_paradise
60. sculptural_euphorbia
61. bonsai
62. orchid_arrangement
63. moss_wall
64. bamboo_screen
65. manicured_hedge
66. zen_gravel_garden
67. date_palm_courtyard
68. reflecting_pool

**F. Arrival (6)**
69. luxury_sedan (generic)
70. luxury_suv (generic)
71. ev_wallbox_charger
72. valet_podium
73. glass_showroom_garage
74. stone_driveway_gate

**G. Architectural lighting (8)**
75. designer_pendants
76. linear_architectural_lights
77. cove_profiles
78. floor_lamps
79. table_lamps
80. wall_washers
81. chandelier_modern
82. landscape_uplights_bollards

**H. Premium information design: the thinking layer in 3D (18)**
83. numerals_3d (SF-style extruded figures and units)
84. arrows_3d
85. callout_pins
86. thermometer_gauge
87. pressure_gauge
88. energy_meter_display
89. typographic_currency (₹ figures in 3D type, no coins)
90. clock_and_timer
91. calendar_page
92. map_india_relief
93. charts_3d (bar / ring / line)
94. check_and_cross
95. warranty_badge ("3-year warranty on the outdoor unit")
96. app_screens_pack (UI textures)
97. glass_ui_cards (floating frosted panels for type)
98. flow_ribbons (cool / warm / water, static meshes)
99. product_plinths (stone / glass / light-box pedestals for the AVITOR)
100. logo_plaque (brand slot)

**Total: 100.** Kit total with Tiers 1–5: 244.

## Speed and money
- The agent's thinking and writing is the bottleneck, not rendering. A proof takes about 37 s per asset on the M1
  (measured).
- Modal (account `projetx` only, never devwaghela44) is worth it only for **batch proof renders**, about $0.02–0.05
  per asset (estimate). Check credit first with `.github/workflows/modal-billing.yml`.
