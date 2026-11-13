# Enrich v4: review of v3 + the plan (13 Nov 2026)

Source reviewed: `film/out/drafts/f05v3_enrich_long_720p60.mp4` (3:23, 720p60). A frame every 2.5 s (81 frames), plus
motion and sharpness measured on 4 shots. Dev's verdict: "totally garbage".

## What's wrong (measured or seen), and the cause
| # | Problem (time) | Cause |
|---|---|---|
| 1 | **The opening doesn't get to the point.** 0:00–0:08 is a macro of a basin on a green wall, then a cassette from below; AVITOR only appears at 0:45 | the script opens on details, not on the story |
| 2 | **Awkward zooms.** Macro crops: basin 0:00, 1:57–2:07 (12 s); geyser knob 0:32–0:37; pipe junction 1:00, 2:50–2:57; tank badge 0:57, 1:40–1:45; cassette from below 0:05, 0:55, 1:02 | 50–60 mm lenses at 1–1.5 m from the subject. A detail becomes an unreadable crop |
| 3 | **"Shaky" and blurry.** No camera shake measured (0 px/frame), but static shots change 0.7–1.6 grey levels per frame (noise boiling). The basin shot has sharpness 43 vs 270–330 elsewhere | **16–18 samples** with per-frame denoising (flicker reads as shake), shallow depth of field on macros, motion blur, 720p |
| 4 | **The machine has no visible branding** | the asset's wordmark was dark grey at 15% of the width. **Fixed 13 Nov** (full-colour wordmark, large on the front door) |
| 5 | **Piping mess near the machines** (0:45–1:12, 1:35) | two machines + tank with red and blue pipes zig-zagging at different heights, crossing, looping |
| 6 | **Two machines.** Dev: show one | my sizing note (2 × 8 TR for 1,650 sq ft) was carried into the film. **My mistake** |
| 7 | **Salon not planned; the subject is hidden** by black station frames, mirrors and chairs (0:17–0:22, 1:47–1:55, 2:10). "The busiest hour" runs over an empty salon | stations on a central island and frames in the camera path; no camera paths drawn on the floor plan |
| 8 | **Matte, "solid blocks", not realistic** | flat colour materials (no texture maps, little reflection), low samples, light without shaped falloff |
| 9 | **Slides.** Split-screen cards 0:40, 2:17–2:32, "Up to 40%" over a blur | comparison told with cards, not pictures |
| 10 | **Graphics misaligned.** The end card overlaps the Enrich sign at 3:17; panels sit at different positions shot to shot | no layout grid; type placed per shot |
| 11 | Odd shots: exposed vertical pipes on a wall in the winter shot (2:10); the "regular way" alley with an unclear beige box (0:25) | set dressing and pipe routing not checked against the story |

## The plan (v4)
### 1. Story: get to the point in 10 seconds
- **0–10 s:** Enrich storefront → step inside a **busy-looking, fully dressed** salon → one line: "Cool air and hot water.
  One machine." → cut to AVITOR (branded, hero light).
- **Then:**
  1. their day;
  2. the old way, shown as pictures, not cards (the AC outside throwing heat, geysers on the wall, two bills);
  3. AVITOR fitted (one machine + tank, clean pipes);
  4. numbers on real pictures;
  5. safe mode and the app;
  6. sizes;
  7. close.

  About 3:00.
- The thinking and the facts from v1–v3 stay. The structure is rebuilt around pictures.

### 2. One machine, sized right, pipes clean
- **Sizing:** **one 8 TR AVITOR for a ~1,100 sq ft salon** (`docs/CALCULATIONS.md`: 1,100 × 8.75 / 1,000 = 9.6 TR of
  indoor units; ÷ 1.25 diversity = 7.7 TR outdoor, so 8 TR).
- **Indoor units:** 4–5 cassettes.
- **Pipes:**
  - one tank beside it;
  - **four pipes in one neat bundle:** 2 blue, 2 red, same plane, fixed spacing, orthogonal runs with long-radius
    bends, insulated, supported every 1.5 m;
  - one wall sleeve;
  - **no crossings, no loops**;
  - `mep.py` check passes.

### 3. Salon: a real floor plan before any camera
- **Floor plan:** about 1,100 sq ft; reception at the door; 6–8 stations **along the walls facing their mirrors**
  (no island blocking the view); a wash zone at the back, visible from the floor; nails / pedicure by the window.
- **Camera paths drawn on the plan:** nothing between the camera and the subject.
- **Fully dressed** (`set_salon` + Tier 5/6 dressing packs). "Busy" means every station in use: towels, capes,
  products, trolleys, dryers.

### 4. Cinematography rules (added to `docs/QUALITY_STANDARD.md`)
- **No macro crops.** The subject is shown **whole** and fills 25–60% of the frame. Minimum subject distance for
  equipment about 2 m. Lenses 24–50 mm (85 mm only for one product hero).
- **Moves:** slow, motivated, constant-speed dolly / slide / crane with eased starts. No zoom changes, no handheld.
- **Depth of field off** by default, f/4+ only on a deliberate detail, never on the subject.
- **Shot size and length:**
  - wide → medium → detail (where a detail is the whole tank, not its knob);
  - 2–4 s per idea; no static hold over 6 s.

### 5. Look: realistic light and materials, lightweight
- **Materials:** real PBR texture maps (Poly Haven CC0 2k: marble, terrazzo, wood, plaster, fabric, brushed metal),
  with roughness variation and reflections (glossy floor, glass, chrome, mirror).
- **Light:**
  - rule 5b: motivated base light (sun + CC0 HDRI + visible practicals);
  - plus shaped film lights: fill, rim, hero kicker on the AVITOR;
  - real shadow, warm / cool contrast;
  - a light haze for depth.
- **Render:** Cycles **1080p60**, 64 samples adaptive (threshold 0.02), denoiser with albedo + normal, motion blur 0.25
  shutter, encode CRF 14.
- **No noise boiling:** measured frame-to-frame change on static shots < 0.3 before the full render.

### 6. Type
- **One layout grid:** safe margins, one position, one card at a time; nothing over a logo or subject.
- **Comparisons and numbers on pictures, not split-screen cards.**
- The end card is on a clean plate.

### 7. Process
Script + floor plan + shot list with reference frames → inspection → **Dev greenlight** → **calibration render** (exact
cost) → proof shots at final quality → **Dev approval** → full render.

## Cost: measured, not guessed
- **Why earlier quotes were wrong:** they were extrapolated from different scenes and settings, and they left out
  container start-up and scene loading.
- **Actuals on record (Modal billing):**

  | Render | Frames | Resolution | Samples | Cost | Per 1,000 frames |
  |---|---|---|---|---|---|
  | v2 | 2,000 | 720p | 64 | $2.34 | $1.17 |
  | v3 | 8,773 | 720p | 18 | $4.42 | $0.50 |

- **1080p60, about 3:00 = 10,800 frames, 64 samples:**
  - v2 rate × 2.25 (pixels) gives about $2.6 per 1,000, so **about $28**;
  - v3 rate scaled for samples and pixels gives up to about $45;
  - **range $28–45.**
- **To make it exact:** a **calibration render** of ~300 frames from 3 representative shots at final settings costs
  about **$1**. Rate × frames × 1.1 then gives the quote, accurate to about ±10%.
- **Budget:** `projetx` has $27.58 of its $30 November credit used, so **about $2.40 is left**. Everything above that
  bills Dev's card. Claude can't add money or change billing. Dev sets the spend limit in Modal → Settings → Usage
  & Billing.
