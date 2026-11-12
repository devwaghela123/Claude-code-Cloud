# signage_kit: Commercial Fascia Cabinet, Wayfinding Totem Pylon & Projecting Blade Sign (Standard Kit asset #94) · v1

Architectural exterior and retail signage kit engineered for commercial storefronts, corporate tech parks, hospitality entrances, and pedestrian streetscapes. All illuminated brand surfaces include clean normalized `[0, 1]` UV brand slots (`BRAND_SLOT_*`) for instant drop-in texture customization without remapping.

Build command:
```bash
cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/signage_kit/build.py"
```

---

## 1. Variants (roots in `signage_kit.glb` / `signage_kit.blend`)

| Root | Variant | Nominal Cabinet W × D × H (mm) | Outer Envelope W × D × H (mm) | Tris | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `STD_signage_kit__back_lit_shop_fascia_brand_slot` | Back-Lit Shop Fascia | 3,000 × 150 × 800 | 3,008 × 162 × 809 | 11,172 | Commercial shopfront LED fascia sign with UV brand slot |
| `STD_signage_kit__totem_pylon_wayfinding_blade` | Totem Pylon Wayfinding | 1,500 × 400 × 4,200 | 1,500 × 400 × 4,200 | 30,084 | Roadside corporate multi-tenant directory totem pylon |
| `STD_signage_kit__projecting_blade_sign_bracket` | Projecting Blade Sign | 800 × 100 × 800 | 801 × 140 × 800 | 14,984 | Double-sided cantilevered halo-lit circular blade sign |

*All 3 variants are co-located in `signage_kit.blend` and `signage_kit.glb` with clear X offsets (-2.80 m, 0.00 m, +1.90 m). Total combined triangles: **56,240 tris** (≤ 80,000 tris budget).*

---

## 2. Real Dimensions & Engineering Sources
- **SEGD (Society for Experiential Graphic Design) & Modulex / Spandex Commercial Sign Standards:**
  - **Shopfront Fascia Cabinet:** 3,000 mm W × 800 mm H × 150 mm D extruded aluminium sign box with 45 mm perimeter hinged retainer bezel, EPDM weather-seal gasket, internal white reflector pan, 5 horizontal high-output LED rigid lightbars, and rear French-cleat / Z-channel wall mounts.
  - **Roadside Totem Pylon:** 4,200 mm total height × 1,500 mm footing width × 400 mm footing depth. Superstructure comprises a 1,320 × 300 mm brushed anodised aluminium & dark architectural bronze pylon core with twin 150 mm side columns, vertical recessed LED edge-illumination slots, upper illuminated street-number header cassette, 6 modular extruded multi-tenant wayfinding blades, and lower transformer ventilation louvres.
  - **Projecting Blade Sign:** 800 mm cantilever span × 800 mm wall-plate height × 100 mm drum depth. Features a Ø640 × 100 mm spun-aluminium double-sided circular drum cabinet with 360° recessed warm halo-lit LED rim, suspended from a 50 × 50 mm RHS welded tubular steel cantilever arm with diagonal compression strut, laser-cut 3-hole gusset web, and 8× M12 masonry anchor bolts.
- **BS EN 12899 / UL 48 Outdoor Electrical Sign & Structural Footing Standards:**
  - Chamfered reinforced concrete base footing (1,500 × 400 × 280 mm) with dual hot-dip galvanized steel anchor baseplates and 8× M20 stainless leveling anchor studs.
  - Rear IP67 weatherproof aluminum LED driver housing with rubber cable gland.

---

## 3. What is Modelled
- **Variant 1 (`back_lit_shop_fascia_brand_slot`):**
  - Powder-coated charcoal extruded aluminium cabinet (3,000 × 150 × 800 mm) with top piano-hinge knuckles, side security Allen screws, and EPDM weatherproofing gasket.
  - Internal white reflector pan and 5 horizontal LED rigid backlight strip arrays with emitter lenses.
  - Swappable translucent opal acrylic diffuser face (`BRAND_SLOT_fascia_face`) with standardized `[0, 1]` UV mapping and warm backlit emission.
  - Raised 3D dimensional brushed-brass and dark channel lettering (`MERIDIAN PLAZA` / `COMMERCIAL · RETAIL · GALLERY`) plus geometric diamond-ring emblem.
  - Rear galvanized Z-cleat wall mounting rails, M10 anchor bolts, and IP67 LED driver box.
- **Variant 2 (`totem_pylon_wayfinding_blade`):**
  - Reinforced concrete footing (1,500 × 400 × 280 mm) with chamfered plinth collar, galvanized baseplates, and 8× M20 anchor bolts.
  - Twin brushed anodised aluminium side columns with full-height recessed warm LED vertical edge slots and dark bronze crown architrave.
  - Double-sided upper illuminated header module (`108 · ONE HORIZON · TECH PARK`) with `[0, 1]` UV brand slots (`BRAND_SLOT_totem_header_*`).
  - 6 double-sided modular extruded aluminium tenant directory blades with directional arrow badges (`↑`, `←`, `→`), LED reveal strips, and lower ventilation louvres.
- **Variant 3 (`projecting_blade_sign_bracket`):**
  - Heavy welded steel wall flange plate (140 × 800 × 16 mm) with 8× M12 stainless masonry bolts.
  - 50 × 50 mm tubular steel cantilever arm with brass pyramid finial, diagonal tubular strut, laser-cut decorative gusset plate with 3 brass-bushed lightening holes, and lower horizontal stabilizer bar.
  - Dual forged brass clevis & stainless rod suspension hangers.
  - Double-sided Ø640 × 100 mm spun-aluminium drum housing with perimeter warm halo-lit LED rim, brushed brass retainer bezels, opal acrylic circular brand faces (`BRAND_SLOT_blade_medallion_*`), concentric brass pinstripe ring, and raised monogram emblem.

---

## 4. Materials
- **Architectural Metals:** `sk_frame_charcoal` (#242629), `sk_dark_bronze` (#382E28), `sk_alu_anodised` (#C4C7CA), `sk_steel_bracket` (#1E2022), `sk_channel_brass` (#C89D54), `std.M("stainless")`, `std.M("galvanized")`.
- **Illuminated Acrylic & LEDs:** `sk_brand_face_slot` (#F6F5F0 backlit opal), `sk_medallion_face_slot`, `sk_led_strip_cool`, `sk_led_halo_warm`, `sk_accent_teal` (#1B7A7E).
- **Concrete & Seals:** `sk_concrete_footing` (#86847E), `std.M("rubber")`.

---

## 5. Origin & Conventions
- Origin `(0, 0, 0)` is at bottom-centre per variant (`z = 0`).
- Front faces `-Y`, Z is up, metres scale.
- All brand slots (`BRAND_SLOT_*`) carry clean `[0, 1]` UV coordinates on their front/back faces.
