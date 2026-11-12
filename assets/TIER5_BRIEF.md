# Brief for the asset agent: Tier 1–2 fixes + Tier 5 "production accelerators" (Dev, 12 Nov 2026)

Read with `assets/ASSET_SHEET.md`, `assets/standard/README.md` and `docs/QUALITY_STANDARD.md`. Branch
`claude/gallant-mccarthy-u715j8`.

## Part A. Review of Tier 1–2 (quick; fix only these, don't redo anything else)
Overall: good. Real dimensions, clean bevels, consistent studio, specs written. Dev is happy with the asset quality.
Fix list, in priority order:
1. **`chiller_air`: rebuild.** It reads as an open box with fans lying in a cavity (the top panel is missing). A real
   air-cooled scroll chiller is a long, low unit:
   - V-shaped (or slanted) finned coils along both long sides;
   - 2–6 top-discharge fans in guards on a closed top deck;
   - a compressor and control section at one end, behind louvred panels;
   - chilled-water flanges at the end.

   Research real 30–70 kW and 100+ kW units for dimensions (unbranded).
2. **`power_socket`:** one plate has a C-shaped notch, which looks like a boolean error or a broken plate. It must be
   a clean rectangular plate with module cut-outs.
3. **`avitor`:** the coil side (back) shows vertical bars. The CAD (`render_coil_side_closed`) shows a **square wire
   grid** over the finned coil. Change it to a square grid. Keep everything else as Dev approved it (height +14%, fan
   position per Dev).
4. **`fcu_ducted`:** the proof is too far away. The units read as small grey boxes. Re-frame the proof so the unit
   fills the frame, and add one view **from the room, looking up at the linear grille** in a ceiling (what the
   viewer actually sees).
5. **`copper_lineset`:** the proof is too small to judge. Re-frame (thin, long objects need a close camera) and
   confirm the insulation is plain black.
6. **Proof-only fixes:**
   - geyser and instant heater: give them a wall plane behind, so wall-mounted units don't look like they float;
   - the VRF contact sheet is tiny: re-frame.
7. **Phone and controller:** keep the screen a swappable slot (UI as a separate image texture). No text on screens
   that breaks facts (warranty is "3-year warranty on the outdoor unit", never "comprehensive").

## Part B. New Tier 5: production accelerators (about 50 assets)
**Goal (Dev):** "we only need to bear major time in rendering, not actually working." Tier 1–4 are single objects.
Tier 5 is **ready-made, assembled, lit, camera-ready building blocks**, so a new film is mostly picking sets, choosing
cameras and pressing render. They aren't small or cheap items. They are bigger, assembled assets that remove hours
of set-building from every film. Variety matters as much as speed: every set has variants, so films don't look
alike.

**Cap:** Dev's earlier cap was 100. Tier 1–4 hold 94. This tier adds about 50, so **the cap is now 150** (raised for
this tier at Dev's request). Nothing tiny: no screws, dust or particles.

### Rules every Tier 5 asset follows
- **Built from the standard kit by linking, never copying** (Blender library link or collection instances), so a fix
  to the AVITOR fixes every set.
- **Real floor plan at real density** (researched references, cited in `SPEC.md`), lived-in, even realism across the
  frame (`docs/QUALITY_STANDARD.md` §1–2).
- **Variants:** at least 3 per set. Each changes **finish palette, layout and dressing**, plus a **day/evening**
  lighting state. The AVITOR system stays identical.
- **Camera-ready:** each set ships with 4–6 named cameras that follow the quality standard (eye level, 35–85 mm,
  subject never blocked, indoor units shot from the room), plus one x-ray/cutaway camera.
- **Render-efficient:**
  - instancing for repeats;
  - textures ≤ 2k;
  - lights ≤ ~30 per set, with light linking where needed;
  - portals on windows;
  - persistent data;
  - adaptive sampling;
  - denoise;
  - target ≤ ~3 s per 720p frame on an L40S at 64 spp.

  **Measure it** on a few frames locally and write it in `SPEC.md`.
- **Deliverables:** `<id>.blend`, plus `<id>.glb` where it makes sense for Remotion; `SPEC.md` (plan source, variants,
  cameras, measured s/frame); one proof contact sheet (a hero camera per variant).

### The list (ids, in build order)
**B1. Ready sets (pre-dressed interiors and exteriors, AVITOR system installed, pipes routed through
`film/lib/mep.py` with the pipe_kit style)**

| # | id | what |
|---|---|---|
| 95 | `set_salon` | full-service salon about 1,500–2,000 sq ft: real station count, wash zone, nail and pedicure, reception, retail |
| 96 | `set_spa` | treatment rooms, couple suite, showers, relaxation lounge |
| 97 | `set_gym` | gym floor, cardio row, free weights, locker and shower block |
| 98 | `set_hotel_room` | hotel room + bathroom (rain shower) |
| 99 | `set_hotel_lobby` | lobby + reception + lounge |
| 100 | `set_restaurant` | dining room + open kitchen pass |
| 101 | `set_commercial_kitchen` | kitchen line, dish area (pre-heat only), stores |
| 102 | `set_home_living` | Indian premium living + dining |
| 103 | `set_home_bedroom` | master bedroom + walk-in + ensuite |
| 104 | `set_home_kitchen` | modular Indian kitchen |
| 105 | `set_home_bathroom` | bathroom with shower and vanity (old way: geyser on the wall) |
| 106 | `set_office_floor` | open office + meeting room + pantry |
| 107 | `set_hospital_ward` | ward, nurse station, corridor |
| 108 | `set_factory_bay` | process bay with vessels, CIP, AHU, racking |
| 109 | `set_factory_support` | wash bay, canteen, worker showers |
| 110 | `set_plant_room` | basement / plant room |
| 111 | `set_rooftop` | Indian rooftop plant deck (parapet, overhead tanks, equipment pads) |
| 112 | `set_hvac_shaft` | apartment louvred HVAC shaft (AVITOR in its home position) |
| 113 | `set_street_shopfront` | street + ground-floor shopfront + building above (brand-slot signage) |
| 114 | `set_villa` | villa exterior with service yard |
| 115 | `set_studio` | product studio stage (sweep, softboxes) for hero machine shots |

**B2. System assemblies (drop-in, pre-connected)**

| # | id | what |
|---|---|---|
| 116 | `asm_avitor_yard` | AVITOR + tank on a pad, pipes to the wall entry |
| 117 | `asm_avitor_shaft` | AVITOR + tank in the shaft, risers |
| 118 | `asm_avitor_bank` | 2–4 AVITORs side by side on a roof (bigger buildings) |
| 119 | `asm_ceiling_xray` | false ceiling + cassettes + routed blue/red runs, ghost-ready (the "show the pipes" module) |
| 120 | `asm_bathroom_hot` | AVITOR hot-water side: tank to shower and basin |
| 121 | `asm_regular_vrf` | VRF on the roof + copper risers + branch kits to indoor units |
| 122 | `asm_regular_split_facade` | facade with a cluster of split outdoor units on brackets |
| 123 | `asm_regular_geyser_wall` | bathroom wall with geyser, socket, cabling |
| 124 | `asm_boiler_room` | boiler + flue + pumps |
| 125 | `asm_chiller_yard` | chiller + pumps + headers |

**B3. Look, light and camera presets (reusable, so no film starts from zero)**

| # | id | what |
|---|---|---|
| 126 | `rig_light_interior_day` | sun + sky + window portals + bounce cards |
| 127 | `rig_light_interior_evening` | practicals + warm downlights + exterior blue hour |
| 128 | `rig_light_exterior` | day / golden hour / dusk worlds (CC0 HDRIs) with matched suns |
| 129 | `rig_light_studio` | product key/fill/rim, sweep |
| 130 | `fx_xray` | x-ray / ghost / cutaway material and override set (pipes saturated, the rest dimmed) |
| 131 | `fx_airflow` | cool air (16 °C) and warm air (30 °C) visual volumes / curtains, never particle noise |
| 132 | `fx_waterflow` | flow pulses along pipes (UV-driven, works with mep.py AOVs) |
| 133 | `fx_thermal` | thermal-camera look (Film 04 style) |
| 134 | `cam_library` | camera moves as presets (push-in, reveal, orbit, crane, dolly), each with lens and timing |
| 135 | `grade_presets` | colour-script looks per film palette (OCIO/AgX looks + compositor nodes) |

**B4. Dressing packs (scatter-ready groups that make sets lived-in)**

| # | id | what |
|---|---|---|
| 136 | `dress_salon` | product shelves, bottles, towels, tools, trolleys |
| 137 | `dress_spa` | linens, candles, stones, robes |
| 138 | `dress_kitchen` | counter clutter, utensils, appliances |
| 139 | `dress_office` | desk clutter, screens, files |
| 140 | `dress_bathroom` | toiletries, towels, mats |
| 141 | `dress_factory` | pallets, drums, crates, floor markings, hoses |
| 142 | `dress_outdoor` | planters, bikes, AC drain pipes, cable runs, water tanks |
| 143 | `dress_plants` | curated plant pack (CC0/CC-BY) in Indian-plausible species |
| 144 | `dress_signage` | wayfinding and sign boxes with a brand slot |

**Total Tier 5: 50 (#95–#144). Kit total: 144 of 150.**

### How to work
1. **Fix list (Part A) first.** Then show Dev one updated contact sheet of the fixed assets.
2. **Tier 5 sample:** build ONE set first, **`set_salon`**: Dev knows it best and has the most notes on it from
   Enrich v2. Deliver the variants, cameras, measured render time and proof sheet, then **stop for Dev's "go"**.
3. After "go": B2 assemblies → B3 rigs and fx → the rest of B1 (in the order of the next film Dev picks) → B4. Build
   the Tier 4 objects each set needs as you go (they come from the existing Tier 4 list; don't duplicate them).
4. Add the Tier 5 rows to `assets/ASSET_SHEET.md` (with status), update the cap line, commit and push after each
   asset. $0, local CPU only, no Modal without asking Dev. Short replies: link, numbers, "ready for review".
