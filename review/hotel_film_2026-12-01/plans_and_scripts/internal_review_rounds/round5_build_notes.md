# Round 5 (internal): research + build notes behind SCRIPT.md v3

## Dev's asks (30 Nov) → where they are in the script
| Ask | Where |
|---|---|
| Cool air shown everywhere | §1 continuous glide |
| Hot water beyond showers | §1 and §4 laundry, kitchen, salon, spa, gym, staff |
| Fear first, a tough standpoint | §2 |
| Fan spin fixed | see below; DONT.md #24 |
| "Energy saving" in the One-system line | §3 |
| More hotel areas | from HRACC + listings |
| Transparency effect | §2 and §4 |
| Winter: floors + 30 °C + 55 °C | §5 |
| One room stops, others fine, greyed | §7 |
| Light palette from Indian top hotels, render-safe | the palette in SCRIPT.md |

## Fan spin (the bug in earlier cuts: the fan "rolled" instead of spinning)
- `assets/standard/avitor/build.py` `fan_assembly()`: the empty `fan` has `rotation_euler = (π/2, 0, 0)` (local +Z →
  world −Y); the blades are built around **local Z**.
- Animating `fan.rotation_euler.z` (XYZ order) rotates about the parent's Z axis, so the fan tumbles.
- **Fix:** animate a child empty `fan_spin` (parent `fan`, identity transform) about its own local Z, with the blades
  parented to it. Or set `fan.rotation_mode = 'ZXY'` and animate Z.
- **Check:** across 30 frames the hub centre stays fixed (< 0.5 mm) and the blade tips stay in one plane parallel to
  the grille.

## Research used (sources in docs/research/2026-11-30_hotel_spa_commercials.md, section "Round 5")
- **Hotel areas:** Ministry of Tourism / HRACC classification (5-star in Grade A cities: 24 h multi-cuisine restaurant,
  speciality restaurant, 24 h room service, bar). Listings (Taj City Centre Gurugram, Hyatt Regency Gurgaon, Oberoi
  Bengaluru): spa with treatment rooms, steam and shower, 24 h gym, ballroom, conference, 24 h business centre, pool,
  kids' pool.
- **Hot-water users:** guest rooms, laundry and kitchen are the largest (BNP / Watts hospitality guide, EPA
  WaterSense). Hotels often run a hotter loop for kitchen and laundry (~150 °F) → we only claim "up to 55 °C".
- **On the ground:** guest reviews of AC not cooling and showers swinging hot/cold (Trip.com, Expedia, hotele.pl).
  ITC Grand Chola's chief engineer uses heat pumps for guest-room hot water (BW Hotelier).
  - Reddit is blocked for our search tool, so no Reddit quotes.
- **Floor heating in India** makes sense in the cold belt → the hotel is set in Delhi NCR (Studio Matrx guide;
  hoteldesigns.net).
- **Palette:**
  - Oberoi: ivory-on-ivory, brass;
  - a Jaipur luxury hotel: white / cream / caramel, saffron accents, Jaisalmer sandstone, Ambaji marble, red Mandana
    stone;
  - Taj Taal Kutir: monochrome + terracotta;
  - Leela: brass inlay, lapis, mirrorwork.
  - CG guides: avoid pure white / black, metals garish without roughness, keep albedo 0.05–0.8.

## Palette → materials (std.pbr_mat target albedo, linear)
| Material | Target |
|---|---|
| Ivory plaster | ~0.70, saturation ≤ 0.15 |
| Jaisalmer sandstone | ~0.50, warm |
| Ambaji-type white marble | ~0.72, roughness 0.15–0.3 |
| Light teak / caramel | ~0.35 |
| Brushed antique brass | metal, roughness 0.30–0.45, never polished |
| Linen / oatmeal | ~0.55, with sheen |
| Accents: marigold (flowers / cushions) | small areas only |
| Accents: terracotta tile | small areas only |
| Accents: plants | small areas only |

Excluded:
- ivory-on-ivory monochrome;
- mirrorwork;
- polished gilt;
- lapis;
- red stone floors;
- black granite;
- wenge;
- high-gloss lacquer.

## Regulations (unchanged verdicts from round 2, plus)
- **Transparency:** a physical glass / ghost material on walls, with the pipes solid. No emission or neon (DONT 6).
- **Greyed room (§7):** a desaturation in the compositor on one room's region, the rest untouched. It's a graphic
  device, allowed like the 4b split image.
- **Delhi winter fog:** volume / mist outside the glass. Interiors stay bright (`light_check`, interior mode).
