# lobby_desk: Corporate Lobby Reception Counters & Concierge Monoliths (Standard Kit asset #86) · v1

Sculptural fluted oak and terrazzo concierge desks, luxury Nero Marquina black marble reception monoliths, and faceted blackened-steel corporate lobby counters.

Build command:
```bash
cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/lobby_desk/build.py"
```

---

## 1. Variants (roots in `lobby_desk.glb` / `lobby_desk.blend`)

| Root | Variant | Outer Envelope W × D × H (mm) | Tris | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `STD_lobby_desk__fluted_terrazzo_concierge` | Fluted Oak & Terrazzo Concierge | 3250.0 × 1375.0 × 1197.0 | 11,852 | Pill-curved hospitality/office concierge desk with half-round fluted oak cladding, white terrazzo tops, and LED toe-kick |
| `STD_lobby_desk__monolithic_marble_curved` | Nero Marquina Marble Monolith | 3600.0 × 1330.0 × 1187.0 | 8,760 | Bowed Nero Marquina black marble lobby desk with waterfall ends, brass shadow-gap reveal, and walnut staff desk |
| `STD_lobby_desk__corporate_angular_metal` | Faceted Steel & Stainless Counter | 3146.3 × 1274.2 × 1187.0 | 4,884 | Origami folded blackened steel and bead-blasted stainless monolith with backlit signage band and dual operator bays |

*All 3 variants are co-located in `lobby_desk.blend` and `lobby_desk.glb` at X offsets (0.0 m, 4.2 m, 8.2 m).*

---

## 2. Real Dimensions & Engineering Sources
- **Architectural Woodwork Standards (AWS / AWI) & Corporate Lobby Guidelines:**
  - Standing visitor transaction deck: 1080–1150 mm AFF (380–420 mm depth).
  - Internal receptionist seated work surface: 750 mm AFF (720–740 mm depth) equipped with dual 27" All-in-One reception terminals, leather blotters, and 3-drawer under-desk pedestals.
  - Recessed architectural toe-kick plinth: 80–90 mm H × 60 mm setback with continuous 3000K indirect LED wash strip.

---

## 3. What is Modelled
- **Variant 1 (`fluted_terrazzo_concierge`):**
  - Pill-shaped curved drum carcass with two semicircular R = 650 mm end drums, recessed brushed brass plinth, and warm 3000K LED toe-kick strip.
  - 84 individual Ø32 mm half-round solid white oak vertical flutes wrapping the front apron and both curved end drums.
  - Honed white Carrara mineral-chip terrazzo work surface (Z = 760 mm) and upper pill-shaped terrazzo transaction counter (Z = 1105 mm) with under-lip LED illumination and 2 receptionist AIO computer stations.
- **Variant 2 (`monolithic_marble_curved`):**
  - 120 mm thick mitered Nero Marquina black marble waterfall side gables and 12-segment parabolic bowed marble front facade with procedural white calcite veining.
  - Continuous recessed brushed brass horizontal shadow-gap reveal channel (Z = 720 mm) with warm LED strip and cantilevered brass visitor bag ledge.
  - Internal American walnut staff desk with three 3-drawer walnut pedestals (9 drawers with brass pulls) and 2 receptionist AIO computer stations.
- **Variant 3 (`corporate_angular_metal`):**
  - Canted blackened hot-rolled steel origami side wings and pitched lower front apron over a recessed blackened steel plinth.
  - 3 geometric faceted bead-blasted stainless steel front cladding plates and a folded stainless upper transaction hood capped in blackened steel.
  - Integrated recessed horizontal architectural signage band (Z = 845 mm) with cool-white backlit LED diffuser and 7 dimensional metal brand bars, plus 2 stainless/blackened-steel 3-drawer operator pedestals and 2 AIO terminals.

---

## 4. Materials
- **Stone & Terrazzo:** `terrazzo_alabaster_chip` (3D Voronoi multi-color aggregate in honed #F2EFE9 matrix, rough 0.22, coat 0.45), `marble_nero_marquina` (#111215 with diagonal saw-wave white calcite veins, rough 0.08, coat 0.90).
- **Timber:** `white_oak_solid_fluted` (#C9A87C, rough 0.38), `staff_walnut_millwork` (#3B281B, rough 0.34).
- **Architectural Metals:** `brushed_brass_architectural` (#C8A253, metal 1.0), `blackened_folded_steel` (#1C1E22, metal 0.88), `stainless_bead_blasted` (#C4C9CE, metal 1.0), `aluminium_anodized`.
- **Lighting & Tech:** `led_cove_warm_3000k` (emissive #FFD984), `led_signage_backlit` (emissive #B3DCFF), `concierge_display_screen`, `desk_blotter_leather`.

---

## 5. Origin & Conventions
- Origin `(0, 0, 0)` at floor centre per variant.
- Visitor/lobby approach faces `-Y`; receptionist staff work area at `+Y`.
- Metres scale, Z-up.

---

## 6. Performance & Render Benchmarks
- Total triangle count (all 3 variants): **25,496 tris** (Budget: ≤ 80,000 tris).
  - `fluted_terrazzo_concierge`: 11,852 tris
  - `monolithic_marble_curved`: 8,760 tris
  - `corporate_angular_metal`: 4,884 tris
- File sizes well within `< 25 MB` `.blend` and `< 20 MB` `.glb` budgets.
