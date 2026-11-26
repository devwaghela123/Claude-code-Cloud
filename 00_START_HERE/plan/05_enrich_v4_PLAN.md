# Enrich v4: the plan (revised 13 Nov 2026)

For whoever builds Enrich v4. It replaces the earlier draft of this file. Read it with `CLAUDE.md` (product facts and
words), `docs/QUALITY_STANDARD.md` (rules 3b and 5b), `docs/CALCULATIONS.md` and `docs/TECHNICALS.md`.
Branch `claude/gallant-mccarthy-u715j8`.

## 0. Evidence: look at these first
| What | Where |
|---|---|
| The v3 film Dev rejected | `film/out/drafts/f05v3_enrich_long_720p60.mp4` (3:23, 720p60) |
| v3, a frame every 2.5 s with timecodes | `docs/films/img/v3_review/sheet_0.jpg` (0:00–0:47), `sheet_1.jpg` (0:50–1:37), `sheet_2.jpg` (1:40–2:27), `sheet_3.jpg` (2:30–3:17) |
| Clean v3 plates per shot (no type) | `render/results/f05v3/f05v3_long_a/*.mp4` |
| The AVITOR, rebranded (13 Nov) | `assets/standard/avitor/proof.jpg`, `proof_open.jpg` |
| 11 ways to show information instead of grey boxes (our frames mocked up + pro references) | `docs/research/info_styles/info_styles_1.jpg` (0–5), `info_styles_2.jpg` (6–11); single mock-ups `docs/research/info_styles/mockups/m00_now.jpg … m11.jpg`; references `docs/research/info_styles/refs/*.jpg`; notes `docs/research/2026-11-13_info_styles.md` |
| Asset library (244) | `assets/ASSET_SHEET.md`, `assets/standard/` |
| Salon set (fixed 12 Nov, open items listed) | `assets/standard/set_salon/` (`SPEC.md`, `proof.jpg`) |

## 1. What went wrong in v3 (measured or seen) and the cause
| # | Problem (time in v3) | Cause |
|---|---|---|
| 1 | **The opening doesn't get to the point.** A basin close-up on a green wall, then a cassette from below; AVITOR first appears at 0:45 | it opens on details, not on the story |
| 2 | **Awkward zooms, "barely visible".** Basin 0:00 and 1:57–2:07 (12 s); geyser knob 0:32–0:37; pipe joint 1:00 and 2:50–2:57; tank badge 0:57 and 1:40–1:45; cassette from below 0:05, 0:55, 1:02 | 50–60 mm lenses 1–1.5 m from the subject |
| 3 | **"Shaky" and blurry.** Camera shake measured at 0 px/frame, but static shots change 0.7–1.6 grey levels per frame (noise boiling). The basin shot measures sharpness 43 vs 270–330 elsewhere | 16–18 samples with per-frame denoising, shallow focus on close-ups, motion blur, 720p |
| 4 | **No AVITOR branding on the machine** | wordmark dark grey at 15% of the width. **Fixed 13 Nov:** full-colour wordmark, large on the front door + small top right |
| 5 | **Pipe mess around the machines** (0:45–1:12, 1:35) | two machines + tank with red and blue pipes crossing and looping at different heights |
| 6 | **Two machines on screen** | a sizing note (2 × 8 TR for 1,650 sq ft) carried into the film |
| 7 | **The salon hides itself** (0:17–0:22, 1:47–1:55, 2:10): black station frames, mirrors and chairs in front of the camera. "The busiest hour" plays over an empty salon | stations on a central island; no camera paths on a floor plan; no dressing |
| 8 | **Matte, "solid blocks"; solid colours** (flat green wall, flat beige walls, flat grey yard) | single-colour materials with no texture, variation or reflection; light without shaped falloff |
| 9 | **Slides.** Split-screen cards 0:40 and 2:17–2:32; "Up to 40%" over a blur | comparisons told with cards, not pictures |
| 10 | **Floating grey boxes** on almost every shot; misaligned (the end card overlaps the Enrich sign at 3:17) | one frosted panel used for all information; no layout grid |
| 11 | **Line-up scaled to fake seven sizes** (3:00) | breaks `CLAUDE.md`: only measured bodies (3, 5, 8 TR); name the other sizes, never fake them by scaling |

## 2. Fixed decisions (Dev)
- **One AVITOR on screen** (plus its tank).
- **1080p at 60 fps.**
- **No floating grey boxes.**
- **No solid colours** (section 7).
- **Camera:** rule 3b (no macro crops, no zooms, no shake).
- **Light:** rule 5b (motivated light + shaped film lights, real shadow).
- **Words** (`CLAUDE.md`):
  - open on a hook;
  - never "close", "shut" or other negative words about Enrich's business, and no shutter-down pictures;
  - savings as "up to 40% less power*" with the comparison shown, and no per-1,000 sq ft plates or rupee maths;
  - "3-year warranty on the outdoor unit*" with "*Terms and conditions apply.";
  - repairs as "built from standard, proven parts, so any trained technician can work on it".

## 3. Story: hook first, about 3:00
1. **Hook (0–10 s):** Enrich storefront, then straight into a busy, fully dressed salon at eye level, then one line,
   "Cool air. Hot water. One machine.", then AVITOR in its hero light (branded).
2. **Their day (10–35 s):** stations in use, basins running, guests comfortable. Shown, not said.
3. **The regular way (35–65 s), in pictures:**
   - the AC outside throwing heat into the alley;
   - a geyser on the wall at each basin, each on its own power point.

   One split image (style 7), not cards.
4. **AVITOR (65–120 s):**
   - one machine + tank in the yard, its four pipes in one clean bundle into the building;
   - inside: cut-away ceiling, blue pipes to every cassette, red to every basin;
   - the outputs 16 °C / 55 °C / 7 °C / 30 °C winter warm air, each on its own picture.
5. **The busiest hour (120–150 s):** all stations working, hot water at the basins. "The more it cools, the more hot
   water it makes."
6. **Savings (150–165 s):** "Up to 40% less power*" over the regular-way vs AVITOR picture (no rupee maths).
7. **Peace of mind (165–185 s):**
   - safe mode: one unit pauses, the rest keep running;
   - the app tap;
   - our team;
   - standard, proven parts;
   - "3-year warranty on the outdoor unit*".
8. **Sizes (185–195 s):**
   - the 3, 5 and 8 TR bodies in a line-up, all fully in frame;
   - then "Seven models, 3 to 20 TR", named, not faked.
9. **Close (195–200 s):** the storefront, "Weather changes. AVITOR doesn't.", end card on a clean plate.

Keep v1–v3's thinking and facts. Every line is checked against the picture: never say what the picture doesn't show.

## 4. The set: a real salon, one machine, clean pipes
- **Size and sizing:**
  - about 1,100 sq ft;
  - **one 8 TR AVITOR** (`CALCULATIONS.md`: 1,100 × 8.75 / 1,000 = 9.6 TR of indoor units; ÷ 1.25 = 7.7 TR outdoor,
    so 8 TR);
  - 4–5 cassettes.
- **Floor plan first** (`docs/films/05_enrich_v4_plan.png` or similar):
  - reception at the door;
  - 6–8 stations **along the walls, facing their mirrors** (no island);
  - wash zone at the back, visible from the floor;
  - nails / pedicure by the window;
  - service yard behind the building for the AVITOR + tank.
- **Camera paths on the plan:** each camera drawn on the floor plan, and nothing between the camera and the subject.
- **Fully dressed** (Tier 5 `dress_salon`, Tier 6 fill packs):
  - every station in use (capes, towels, products, tools, trolley, dryer);
  - retail shelves stocked;
  - plants, art, lamps.

  Unbranded products; Enrich's identity on signs only.
- **Pipes:**
  - one tank beside the AVITOR;
  - **four pipes in one parallel bundle** (2 blue chilled supply/return, 2 red hot flow/return), same plane, fixed
    spacing, orthogonal runs, long-radius bends, insulated, supported at least every 1.5 m;
  - one wall sleeve;
  - **no crossings or loops**;
  - routed with `film/lib/mep.py`; its check passes.
- **Start from `assets/standard/set_salon`.** Apply its open items: tank visible beside the AVITOR, one machine, relit,
  dressed. Rebuild the layout to the plan above (stations along the walls).

## 5. Cinematography (rule 3b)
- **Show the subject whole:** it fills 25–60% of the frame. Equipment shot from about 2 m or more. Lenses 24–50 mm;
  one 85 mm product hero at most.
- **Moves:** slow, constant-speed dolly / slide / crane with eased ends. **No zooms, no handheld, no shake.**
- **Depth of field off.** f/4+ only on a deliberate detail, never on the subject.
- **Eye level** (1.4–1.6 m indoors); verticals vertical; two walls for depth.
- **Shot sizes:** wide → medium → detail (where a detail is a whole object). 2–4 s per idea; nothing static over 6 s.
- **The subject is never blocked.**
- **Indoor units shot from the room, facing their outlet.**
- **Line-up:** every unit fully inside the frame for the whole shot (checked in the build).

## 6. Light (rule 5b)
- **Base light:** a CC0 HDRI sky + sun through windows (portals) + the practicals you can see (downlights, coves,
  mirror lights, signage).
- **Film lights on top, shaped and plausible:** soft fill, rim to separate the subject, a hero kicker on the AVITOR,
  light linking so the hero gets light without flattening the room.
- **Shadow and contrast:**
  - 30–40% of every interior frame in real shadow;
  - key-to-fill ratio about 3–4:1;
  - pools of light and gradients on the walls;
  - warm practicals vs cool daylight;
  - a light haze for depth.
- **One grade for the film:** AgX + a shared look; real blacks, soft highlights.

## 7. No solid colours (Dev, 13 Nov: "colours which look solid are bad")
Large areas of one flat colour (the v3 green wall, beige walls, grey yard) read as CG and as "blocks". Every surface
shows the variation a real surface has:
- **Materials** (Poly Haven / ambientCG CC0 PBR at 2k, or procedural):
  - real texture maps, never a flat RGB value on a large area;
  - **painted walls:** fine roller texture, slight tone variation, soft dirt near the floor and corners, light
    gradients;
  - **floors:** stone / terrazzo / wood with grain and veining, reflections with roughness variation;
  - **metal and plastic:** micro-roughness, edge wear on touched edges;
  - **fabric:** weave and sheen.
- **Brand and accent colours** (Enrich green, AVITOR red and blue) appear **as materials that react to light**
  (lacquer, tile, fabric, printed vinyl), not as flat fills.
- **Light does the colour:** gradients from the windows and lamps across every wall. No evenly lit surface.
- **Graphics:** no solid colour panels behind type (see section 8). Chapter cards (style 8) use a subtle gradient or a
  blurred frame of the scene, never a flat fill.
- **Check before a proof is shown:** no area larger than ~5% of the frame with a pixel spread under ~2 grey levels.
  Measure it and relight or retexture what fails.

## 8. Information without the grey boxes
The full menu, with mock-ups and references, is in `docs/research/info_styles/`. The system:
| Use | Style (board #) |
|---|---|
| Place / time / context ("Saturday, 4 PM") | **2: lower third, no box** (small kicker, thin rule, title; a soft shadow at the bottom of the frame) |
| One number per scene (16 °C, 55 °C, 570 L) | **3: one big number beside the subject**, footnote small at the bottom |
| Facts on objects in the scene (each cassette, the pipes, the tank) | **5: small tags pinned to the objects**, tracked from Blender (the build already exports 3D pins) |
| Explaining the machine | **4: thin leader-line callouts** (2–3 labels at most) and **9: cutaway with coloured labels** (hot side / cold side / the gas stays inside) |
| Statements: the hook, the safe-mode beat | **1: big type in the shot's empty space** (planned into the framing) or **11: centred line over a dimmed shot** |
| The regular way vs AVITOR | **7: one image split down the middle**, two short labels |
| Chapter breaks (at most 2) | **8: chapter card**, subtle gradient, not a flat fill |
| The summary at the end | **10: a strip of three facts** (3–20 TR · up to 40% less power* · 3-year warranty on the outdoor unit*) |

**Type rules:**
- one layout grid and safe margins;
- one idea on screen at a time;
- nothing over the subject or a logo;
- minimum 24 px at 1080p for footnotes;
- titles placed on the spoken word;
- fonts as Dev picked (Grotesk + General Sans), or SF Pro.

## 9. Render and quality gates
- **Settings:** Cycles 1080p, 60 fps, 64 samples adaptive (threshold 0.02), denoiser with albedo + normal, motion
  blur 0.25 shutter, encode CRF 14.
- **Gates on proof frames:**
  - noise boiling < 0.3 grey levels/frame on a static shot;
  - sharpness in line with other shots (no soft subject);
  - colourfulness ≥ 30;
  - 2nd-percentile luminance under ~10/255;
  - under 1% clipped;
  - one light pool + one shadow area per interior;
  - the solid-colour check in section 7.
- **Preflight** (`docs/TECHNICALS.md`) before any Modal job.

## 10. Cost: measured
- **Actual cost per 1,000 frames** (Modal billing, start-up included):

  | Render | Frames | Resolution | Samples | Cost | Per 1,000 frames |
  |---|---|---|---|---|---|
  | v2 | 2,000 | 720p | 64 | $2.34 | $1.17 |
  | v3 | 8,773 | 720p | 18 | $4.42 | $0.50 |

- **v4 estimate:** 1080p60, about 3:20 = about 12,000 frames at 64 samples: **about $30–50**. 1080p is 2.25× the
  pixels; 64 samples is 3.6× v3's samples (less with adaptive sampling); the richer set adds more.
- **To make it exact:** a **calibration render** of about 300 frames from 3 representative shots at final settings
  costs about $1. The quote is then rate × frames × 1.1, accurate to about ±10%. Report the actual cost after the
  job.
- **Budget:**
  - `projetx` had about $2.40 of free credit left on 13 Nov; above that it bills Dev's card;
  - Dev sets the spend limit in Modal → Settings → Usage & Billing (an agent can't add money or change billing);
  - never devwaghela44.

## 11. Process and gates
1. Floor plan + camera paths + shot script (picture, words, information style per shot, light plan, reference per
   shot) → inspection (`docs/INSPECTION.md` + sections 5–9) → **Dev greenlight**.
2. Set rebuilt and dressed → 5 proof frames at final quality + gate numbers → **Dev OK**.
3. Calibration render → exact quote → **Dev OK on the spend**.
4. Full render → watch end to end on a phone-sized screen → fix only what changed → deliver.

## 12. Second assessment (13 Nov, evening): tested, not guessed
**The real goal:** Enrich's decision-maker understands in the first 10 s that **one machine cools the salon and
heats its water**, and **believes the picture**. Every frame that reads as CG ("matte blocks") makes the 40% claim
less credible, so the order of work is: real-looking set → camera → words. Not the other way round.

**What the plan gets right:** sections 1–11 stand. One machine, hook first, rules 3b/5b/5c, no boxes, a floor plan
with cameras, look-dev and calibration before any full render.

**What it misses (added):**
| # | Gap | Evidence | Fix |
|---|---|---|---|
| A | **Light and textures alone don't make it real.** | Look test (`img/05_enrich_v4_lookdev_reception.jpg`, same camera, same set): CC0 PBR walls/floor + HDRI sky + shaped spots + bevelled edges took the flat area from **29.5% → 1.2%**, real shadow **1% → 27%**, clipping **4.4% → 0%**. The frame still reads CG because of the **furniture** (box chairs, stick tables, white mirror slabs). | Rebuild the 4 hero pieces (styling chair, station + mirror, backwash, reception desk) with real forms and rounded edges; dress with **Poly Haven CC0 scanned models** (522 on file: plants, vases, frames, lamps, stools, books). Mirrors reflect the room, never glow white. |
| B | **"Busiest hour" with nobody in it.** The story asks for a busy salon; the set rule says no people. | v3 played "the busiest hour" over empty chairs. | Dev decides: (1) **no people**, and the words never claim a crowd (the busy beat is shown by every cassette and basin running), or (2) a few **posed scanned people** (Renderpeople's free posed figures allow commercial use; Dev downloads them, account needed) at stations, only in slow moves. Recommended: (1). |
| C | **Old AVITOR copies.** `asm_avitor_yard` builds its own unbranded AVITOR; that's why v3's yard had no logo. | `assets/standard/asm_avitor_yard/build.py` (own `wordmark` plate). | Rule 7b (13 Nov): v4 loads only `assets/standard/avitor` (8 TR, branded); the tank and pipes come from `hw_tank` + `mep.py`. |
| D | **Shimmer was measured, not just seen.** | v3 frames boil **0.58–1.64 grey levels/frame** (gate 0.3). | Final settings measured on the same frames (below). |
| E | **Cost was quoted from the final render only.** v3's day on 13 Nov billed **$5.56** (render $4.42 + three test runs $1.14), and the month is at **$27.76** of $30 free. | Modal billing report, 13 Nov. | Every quote and report from now on = all Modal lines for the job, tests included, read from `modal billing report`. |

**Floor plan + cameras (step 1 of section 11):** `img/05_enrich_v4_plan.png`, source `film/f05v4/floorplan.py`.
8.0 × 12.8 m (1,102 sq ft) → 9.6 TR indoor → 5 cassettes × 2 TR → one **8 TR** AVITOR + **500 L** tank in the yard
behind. 8 stations along the two long walls, chairs facing their mirrors; 4 m clear aisle; 3 basins face the room
at the back; nails by the window. Eight cameras, each a straight, slow move with nothing between lens and subject.

**Shake and blur: measured on the same 180 frames (v3 at 720p/18 spp vs final settings at 1080p/64 spp adaptive
0.02, albedo+normal denoise, 1/4 shutter):**
| Measure | v3 | Final settings | Verdict |
|---|---|---|---|
| Camera jitter (frame-to-frame change in image motion) | 0.006–0.015 px | 0.005–0.009 px | the camera never shook |
| Render noise in flat areas (grey levels/frame) | 0.36–0.58 | 0.27–0.46 | −25%; part of what's left is JPEG frames, not the render |
| Sharpness (Laplacian variance, compared at 720p) | 125–235 | 186–340 | about 1.5× crisper |

**The real cause of "shaky":** v3's labels, chips and heat-haze were drawn from pins stored **every 2nd frame**
and snapped to **whole pixels** (`film/f05v3/edit_long.py` lines 117, 165, 184), over plates moving smoothly at 60 fps,
so the graphics stepped at 30 Hz against the picture. The frosted panels also re-blurred a moving background every
frame. Fix: pins exported every frame, drawn at sub-pixel positions; no blur panels (rule 4b). Render frames as PNG,
not JPEG.

**Cost, measured** (Modal billing, start-up included): the calibration job, 180 frames at 1080p/64 spp on 3 L40S,
cost **$0.36 = $2.01 per 1,000 frames** (v3's world).
| v4 item | Frames | Cost |
|---|---|---|
| Full film, ~3:20 at 60 fps | ~12,000 | $24 at v3's scene weight; **$31–39** with the v4 set (textures, bevels, more lights: ×1.3–1.6, to be measured) |
| Proof frames + 2 look rounds + v4 calibration | — | ~$3–5 |
| **Total to a finished v4** | | **about $35–45** |
Before the full render: one v4 calibration (~$0.40) → quote within ±10%. projetx has **$2.02** of this month's free
credit left; everything above it bills Dev's card. Modal sells no prepaid credit that we can find, and budgets/spend
limits are set only in the dashboard (Usage & Billing), so an agent can't add the $10.

**Budget cut (Dev, 13 Nov): 720p, about $10 in total, nothing reused from earlier renders.**
Test: the 180 calibration frames scaled to 720p, every second frame dropped, rebuilt with motion interpolation
(ffmpeg `minterpolate`, MCI) and compared with the real frames: PSNR 38–45 dB; at the worst spots the difference
is hard to see at 2× (`img/05_enrich_v4_interp_test.png`). So: **render at 30 fps, interpolate to 60**; render
natively at 60 only the shots interpolation can't handle (running water, fast moves).
| Option (720p, 64 spp) | Rendered frames | Est. cost incl. ~$1 tests |
|---|---|---|
| Native 60 fps, ~3:20 | 12,000 | $16–20 |
| **30 → 60 interpolated, ~3:00, water shots native** | **~6,000** | **$8.5–10.5** |
| same, ~2:30 | ~5,000 | $7.5–9 |
720p rate estimated at ~$1.0/1,000 frames (pixels ×0.44 of the measured 1080p $2.01, plus fixed start-up), ×1.3–1.6
for the v4 set. The v4 calibration (~$0.20) makes it exact before the full render; the job's spend guard stops at
Dev's cap.

**30 s sample (13 Nov, rendered): `film/out/drafts/f05v4_sample_720p60.mp4`.** Fresh v4 salon (`film/f05v4/salon_build.py`,
checks: MEP 0 problems, layout 0, semantic 0, subject in frame), 900 frames at 720p/30 fps, 48 spp, 5 L40S on projetx:
**$0.53 = $0.59 per 1,000 frames** (Modal billing). Edit (`film/f05v4/edit_sample.py`): 30 → 60 fps per shot, type
without boxes, tracked tag every frame at sub-pixel, glare + grain. At this rate a ~3:00 film is about **$3.5**
(30 → 60) or **$6.5** (native 60): my earlier $8.5–10.5 overestimated the v4 scene weight.
