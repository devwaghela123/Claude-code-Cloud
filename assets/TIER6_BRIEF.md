# Brief: Tier 6, the general library ("so our films don't feel empty"), up to 100 assets

Dev, 12 Nov 2026. Tiers 1–5 are targeted (the AVITOR system, the regular way, building fabric, setting packs, ready
sets). Tier 6 is the **broad library** that makes any film feel alive and different: plants, life, street India,
everyday objects, information-design objects. **Cap: 100 for this tier** (Dev). Nothing tiny (no screws, dust or
particles). Same conventions and QA as `assets/standard/README.md`. Every asset gets at least 3 variants.

## How to work (same rule as before)
1. Build **one sample** first (`plant_monstera`), show the .glb link + proof + SPEC, and **stop for Dev's "go"**.
2. After "go", work group by group in the order below. Show one contact sheet per group.
3. **Free sources first for organic things:** Poly Haven (CC0 plants, trees, rocks), BlenderKit free, Sketchfab
   CC0/CC-BY.
   - Plants, trees and animals are better scanned or sourced than modelled from primitives.
   - Slim them with `film/models05v2/slim_asset.py` (≤ 150k triangles, textures ≤ 1k–2k).
   - Record licence and author in `SPEC.md` and in `film/CREDITS.md`.
   - Model it ourselves only when no good free source exists.
4. Unbranded everything. No real makers' logos.

## About people ("supporting characters")
`docs/TASTE.md` says **no humans** (only convincing hands), because earlier blocky people looked cheap. If Dev wants
life on screen, the safe ways are, in order:
- **traces of people** (a half-drunk cup, a towel on a chair, a scooter parked outside, shoes at a door);
- **animals and vehicles**;
- **distant, out-of-focus background people** from free scanned packs (only if they look photoreal at that
  distance).

Group F holds the people assets. They are **optional and need Dev's explicit OK** before any is used in a film.

## The list (#145–#244)
**A. Plants and landscape (16)**
1. plant_monstera
2. plant_snake
3. plant_areca_palm
4. plant_fiddle_leaf
5. plant_pothos_hanging
6. plant_zz
7. plant_peace_lily
8. planter_set (ceramic / concrete / brass)
9. green_wall
10. tree_neem
11. tree_ashoka
12. tree_coconut_palm
13. shrub_bougainvillea
14. hedge_and_lawn
15. terrace_garden
16. rock_and_pebble_set

**B. Everyday interior (20)**
17. ceiling_fan (an Indian staple)
18. pendant_lights
19. downlights_and_linear
20. wall_sconces
21. curtains_and_blinds
22. rug_set
23. wall_art_frames
24. bookshelf_with_books
25. fridge
26. microwave_and_small_appliances
27. tv_wall
28. laptop_and_desk_setup
29. office_chair_set
30. wall_clock
31. mirror_set
32. shoe_rack_and_doormat
33. water_dispenser
34. coffee_machine
35. sofa_cushions_throws
36. dining_crockery_set

**C. Commercial everyday (10)**
37. pos_counter
38. display_fridge
39. waiting_sofa
40. queue_barrier
41. menu_and_price_boards
42. glass_partition
43. reception_kiosk
44. trolley_set
45. trash_and_recycle_bins
46. fire_extinguisher_and_signs

**D. Street India (20)**
47. auto_rickshaw
48. scooter
49. motorbike
50. delivery_bike
51. car_suv
52. car_hatch_city
53. water_tanker
54. electric_pole_with_wires
55. dth_dishes_and_antennas
56. street_vendor_cart
57. chai_stall
58. boundary_wall_and_gate
59. watchman_cabin
60. shop_shutters_row
61. hoardings_and_signboards
62. footpath_and_kerb
63. manhole_and_drain
64. bus_stop
65. street_tree_guard
66. parked_cycles

**E. Animals (6)**
67. dog_indie
68. cat
69. pigeons_flock
70. crows
71. sparrows
72. cow (street)

**F. People, optional (Dev's OK needed) (8)**
73. background_people_walking
74. background_people_seated
75. staff_salon
76. staff_hotel
77. staff_factory
78. family_home
79. technician_installer
80. hands_set (app tap, tap/shower, switch)

**G. Information-design objects, the "thinking layer" in 3D (20)**
81. numerals_3d (SF-style extruded numbers and units)
82. arrows_3d
83. callout_pins
84. thermometer_gauge
85. pressure_gauge
86. energy_meter_display
87. rupee_coin_stack
88. currency_notes
89. bill_paper
90. clock_and_timer
91. water_drop_and_flow_icons
92. air_flow_ribbons (static meshes)
93. sun_and_weather_icons
94. calendar_page
95. map_tiles_india
96. bar_and_ring_charts_3d
97. checkmark_and_cross
98. shield_warranty_badge (text: "3-year warranty on the outdoor unit")
99. app_screens_pack (UI textures)
100. quote_and_caption_frames

**Total: 100.** Kit total with Tiers 1–5: 244.

## Speed and money
- The agent's thinking and writing time is the bottleneck, not rendering. A proof render takes about 37 s per asset
  on the M1 (measured).
- Modal helps only for **batch proof renders** (all of a group's proofs in one run) and **AI image-to-3D** for an
  organic gap with no free scan. It never models assets itself.
- Use account `projetx` from Dev's Mac (`modal run film/tools/modal_batch.py ...`); never devwaghela44. Check
  credit first with `.github/workflows/modal-billing.yml`.
