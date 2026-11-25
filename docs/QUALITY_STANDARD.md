# Quality standard: where we are landing (Dev, 12 Nov 2026)

Read with `00_LATEST_CONTEXT.md` and `docs/TASTE.md`. This file is the bar for every film from now on.
How to build, check and render to this bar: **`docs/TECHNICALS.md`** (mandatory; preflight before any Modal job).

## What Dev said (his words, kept)
- "Our videos have gone just 25% better than we had before. Even now nothing is really clear in the video, many objects
  are not placed properly, it still looks very amateur, there is loads of empty space, the AC indoor units are not clear,
  we are still looking at this in a 3D strategy game way… we don't want any FPS or any game-like thing, but a proper
  video."
- "The pipes are not clear, nothing is very clear, and one thing is constant: dullness. No vibrance, no colours."
- "We are treating this as a job to finish. It is not. It's a job to be taken very seriously."
- "The films look very amateur… slow and steady, no-fun videos, like airline safety guides."
- "**What** we display and say (the thought process) is perfect. **How** it is displayed, how the voice is, how the other
  visuals and audio are, is not great. They look outlandish and very basic."
- "They don't have on-ground realism." Enrich v2 shows a salon with 5 hairdressing chairs, 3 hair-wash stations "and a
  heck ton of empty space". The hair area is blocked by a wall carrying the Enrich board. The pipes above aren't
  highlighted. The AC indoor units face the other way: "like sitting in a movie theatre facing the projector."
- "Realism is not only about resolution, it's about the human thing. The design is not thought through before, and we
  drag the video to look the best possible… the best possible basic version of something pro. We don't want that. We
  want the **best possible version of PRO**."
- "Every AVITOR shown in videos is different" → one accurate AVITOR and one standard kit (VRF, AC units, indoor units…)
  "like a quality standard", reused in every future film.

## The real goal
A film a CEO watches and believes, because every frame looks like a real place, shot by a real crew. Not a 3D demo.
The message is already right. The craft has to rise to it.

## Rules (each one comes from a failure above)

### 1. Design before building (pre-production)
- Every set starts from a **real floor plan** at real density, taken from researched references (a real salon's
  station count per sq ft, real circulation, a real reception position), never from "enough to fill the shot".
- Every shot gets a **reference frame** (a photo or still from pro work) before it is built. No reference, no shot.
- Every shot is written as: **subject, what the viewer must understand, lens, camera height and position, what is
  dimmed or hidden**.

### 2. On-ground realism (the human thing)
- Lived-in: products on shelves, towels, tools, cables, a used cup, signage at the right size, people's traces. No
  showroom emptiness, no floating objects, no clipping.
- Correct physics and installation: every unit is mounted the way a technician would mount it, faces where it blows,
  and has its pipes, drain and cable. Cassettes are flush in the false ceiling with the louvres towards the room.
- Real-world scale, bevelled edges (nothing razor-sharp), real material maps, wear and dirt where hands and water go.
- Daylight and practical lights motivated by the place (window, signage, downlights), never a flat studio fill indoors.

### 3. Cinematography, not a game camera
- No god-view or strategy-game overviews except one short establishing beat, and then from a real vantage point
  (across the street, from a mezzanine).
- Eye level (1.2–1.7 m) for people places. 35/50/85 mm lenses, shallow depth of field on details, foreground layers.
- Every camera move is motivated (reveal, follow, push in on the point). Vary the shot sizes: wide → medium → detail.
- **The subject is never blocked.** If a wall hides it, the shot is wrong, not the wall.
- **Indoor units are shot from the room, facing their outlet**: the viewer sits where the customer sits.

### 3b. Camera discipline (Dev, 13 Nov, after Enrich v3: "awkward zooms", "barely visible", "shaky")
- **No macro crops:**
  - the subject is shown whole and fills 25–60% of the frame (a geyser, a tank, a basin, never its knob or badge);
  - equipment is shot from about 2 m or more;
  - lenses 24–50 mm (85 mm only for one product hero).
- **Moves:** slow, constant-speed dolly / slide / crane with eased ends. No focal-length changes, no handheld.
- **Depth of field ON, physical and gentle** (revised 14 Nov after the external review: a pinhole camera with
  everything sharp from 1 m to 30 m is a video-game signature):
  - f/5.6 for wide and medium shots, f/4 for equipment and product shots, never wider than f/4;
  - focus locked to the subject (`dof.focus_object` = an empty on the subject's front face).

  What v3 got wrong was f/1.4–2 on 1 m close-ups, not depth of field itself.
- **Verticals vertical:** the camera stays level (pitch 0, i.e. X-rotation 90°); frame up / down with lens shift
  (`shift_y`), never by tilting a wide lens.
- **No noise boiling:** final settings (64 spp adaptive, denoiser with albedo + normal, 1080p) and a measured
  frame-to-frame change of < 0.3 grey levels on a static shot before any full render.
- **One machine on screen** for a single site, sized by `docs/CALCULATIONS.md` (pick the floor area so one model is
  correct).
- **Pipes near the machine:**
  - four in one neat, parallel bundle;
  - orthogonal, long-radius bends;
  - one wall sleeve;
  - never crossing or looping.
- **Branding:** the AVITOR shows its full-colour wordmark (asset v3) and is readable whenever the machine is the
  subject.

### 4. Make the point visible
- When the voice talks about pipes, the pipes are the brightest, most saturated thing in frame (ceiling cut away or
  ghosted, the rest dimmed), and thick enough to read on a phone.
- One idea per shot. The thing being talked about fills at least a quarter of the frame height.

### 4b. Information on screen: no floating grey boxes (Dev, 13 Nov)
The frosted panels used for all information in Enrich v3 made the film harder to understand. **No boxes or panels
behind type.** Each kind of information has one style (menu with mock-ups and references in
`docs/research/info_styles/`):

| Information | Style |
|---|---|
| Place, time, context | lower third, no box: kicker + thin rule + title, a soft shadow at the bottom of the frame |
| One number per scene | one big number beside the subject, footnote small at the bottom |
| Facts on objects (cassette, pipe, tank) | small tags pinned to the object, tracked from Blender as the camera moves |
| Explaining the machine | thin leader-line callouts (2–3 at most), or a cutaway with coloured labels |
| A statement (hook, safe mode) | big type in the shot's planned empty space, or one centred line over a dimmed shot |
| A comparison | one image split down the middle, two short labels (never split-screen cards) |
| Chapter break (at most 2 per film) | a chapter card with a gradient or a blurred frame, never a flat fill |
| The summary at the end | a strip of three facts |

- **Graphics move with the picture:** anything tracked to the scene (tags, leaders, effects) is evaluated **every frame
  at sub-pixel positions**. v3 stepped its labels every 2nd frame on whole pixels, which read as "shaky".

**Type rules:**
- one layout grid and safe margins;
- one idea on screen at a time, placed on the spoken word;
- never over the subject or a logo;
- minimum 24 px at 1080p (16 px at 720p);
- footnotes with an asterisk where `CLAUDE.md` requires them.

### 5. Colour and vibrance
- A colour script per film: a key palette per sequence (warm salon gold, cool blue for cooling, red for hot water) and
  saturated accents on a calm base. Not grey-on-beige.
- Exposure and grade checked on a phone screen. Contrast with real blacks, highlights that roll off. Never dull and
  never blown out.

### 5b. Light and colour realism (Dev, 12 Nov): never "bright all the time, everywhere"
Real places have **light and shadow**: bright where the light comes from, falling off into darker corners. Our
renders are lit evenly everywhere, which reads as CG. Every set and shot uses a **lightweight, physically based
lighting model**: one shared preset, nothing heavy.
- **Motivated first, cinematic on top.**
  - The base light comes from what's in the scene: sun through windows (with portals), the sky (a CC0 HDRI from
    Poly Haven), and the practicals you can see (downlights, coves, mirror lights, signage).
  - **Hidden film lights are allowed and expected,** as a real crew would use them. Shaped area lights for a soft
    fill on faces of objects, rim / kicker lights to separate the subject (the AVITOR, a cassette, the pipes) from
    the background, bounce cards, and light linking so a hero object gets its own light without brightening the
    room.
  - The rule: every added light must look like it **could** come from a real source (direction, colour, softness),
    must have falloff, and must never flatten the frame.
  - Never a big uniform fill. Never emission panels used to light a room.
- **Contrast ratio:** key to fill about 3:1–4:1 indoors. Shadow lives under counters, behind furniture and in the
  corners, with pools of light under downlights and gradients across walls. **Never a "cave":** ceilings and upper
  walls keep bounce light (luma ≥ ~0.08 on a lit interior). Real rooms are lit by bounce off the floor.
- **Physically correct light (14 Nov):**
  - diffuse bounces ≥ 4, total ≥ 8 (glossy and transmission included);
  - Cycles light tree on;
  - **IES photometric profiles on every downlight / spot** (no perfect circles on walls);
  - a soft **gobo** (leaf / window-frame shadow) on sun and window light, warm sun 3800–4300 K at 20–30° for day
    exteriors;
  - a camera-invisible, floor-tinted bounce fill is allowed where the real bounce is too weak.
- **Colour temperature as story:** warm practicals (2700–3000 K) against cooler daylight (5000–6500 K) in the same
  frame. Cool blue for cooling beats, warm for hot water. Colour comes from the light, not only the paint.
- **Depth and air:** a very light world volume or mist pass (cheap) so distance falls off; depth of field on details.
- **One grade for the whole film:** AgX view + a shared look (per-film colour-script LUT in the compositor); contrast
  with real blacks and soft highlight roll-off.
- **Lightweight:** reuse the Tier 5 rig presets (each ships motivated sources + a small set of named film lights: fill, rim, hero kicker) (`rig_light_interior_day` / `_evening` / `_exterior` / `_studio`),
  HDRIs at 2–4k, ≤ ~30 lights per set, light linking where needed, adaptive sampling + denoise. No extra render
  passes.
- **Checks before a proof is shown** (measured on the frame; recalibrated 14 Nov, because the old median / shadow
  gate pushed rooms into caves and the colour gate pushed neon paint):
  - 2nd-percentile luminance under ~10/255 (real blacks somewhere);
  - under 1% of pixels clipped;
  - at least one clear light pool and one shadow area in every interior shot;
  - ceilings and upper walls not crushed (luma ≥ ~0.08 on lit interiors);
  - colourfulness ≥ 25, from light, grade and materials, **never from paint saturated above 0.35** (rule 5c).

  A frame that fails is relit, not shipped.

### 5c. No solid colours (Dev, 13 Nov)
- **No large area of one flat colour.** Every surface carries real texture and variation:
  - painted walls with roller texture, tone shifts and soft dirt;
  - floors with grain or veining and varied reflections;
  - metal with micro-roughness and edge wear.
- **Brand colours appear as materials** that react to light, never as flat fills. Light makes gradients across every
  wall.
- **Graphics:** no flat colour panels behind type; chapter cards use a gradient or a blurred frame.
- **Physically plausible albedo (14 Nov):**
  - base colour (linear) between ~0.03 and ~0.80: real white paint, ceramic and powder coat are 0.70–0.80, never
    0.9–1.0, which washes out bevels and self-shadowing;
  - painted walls: HSV saturation ≤ 0.35, value ≤ 0.65;
  - accent and brand walls (Enrich green) get depth from a satin coat (coat weight ~0.2, coat roughness ~0.25), not
    from saturation;
  - `std.M()` clamps base colour to this range.
- **No naked 90° junctions (14 Nov):**
  - walls meet floors with a skirting board (~100 × 12 mm);
  - false ceilings get a ~25 mm recessed shadow gap;
  - exterior plinths sit in a gravel strip or a paving joint;
  - parapets carry a coping overhang.

  The room builder does this automatically.
- **Check:** no area > ~5% of the frame with a pixel spread under ~2 grey levels.

### 5d. Optical finish (14 Nov): a lens and a sensor, not raw CG pixels
- Compositor:
  - AgX with the "Medium High Contrast" look (a gentle S-curve allowed);
  - **Glare / Fog Glow** at a low mix (~0.05) so practicals and bright speculars bloom softly.
- **Light film grain** in the encode (`ffmpeg -vf noise=alls=2:allf=t+u`, tune 2–3). It hides banding and denoiser
  wax.
- Don't mix the raw noisy pass back in (that reintroduces the boiling we removed).

### 6. Pace, voice and sound (not an airline safety video)
- Rhythm: cut on the beat of the voice. Hold a shot only as long as the idea needs (≈ 2–4 s). Energy rises into the
  reveal.
- Voice: directed, warm, confident, with emotion and pauses where a human would put them (ElevenLabs v3 emotion tags /
  per-line takes), never a flat read.
- Sound: a music bed (licence-cleared or generated), plus room tone, and Foley for doors, water, fans and the click of
  the app. Mix and master to −14/−16 LUFS.

### 7. Standard assets (one source of truth)
- Every recurring object comes from `assets/standard/`, never rebuilt per film. The AVITOR, tank, indoor units,
  regular-way kit, pipes and phone are each built once, checked, approved by Dev, then frozen. Changes bump the
  version.
- Each asset has a spec sheet (real dimensions, source, triangle count, materials) and a studio proof render.

### 7b. The AVITOR source of truth (Dev, 13 Nov)
- **Every AVITOR in every future render comes from `assets/standard/avitor` v4**, and only from there:
  - `avitor.blend` (all variants), built by `assets/standard/avitor/build.py`;
  - `avitor_5tr_closed.glb` / `avitor_5tr_open.glb` for Remotion / three.js.
- **What v4 is:** built to Jivo's deck renders (`materials/03_deck_images/image-11-1.jpg`, `image-4-1.jpg`):
  - black domed wire fan guard with spokes, the fan visible behind it;
  - colour delta logo top right;
  - full-colour wordmark on the lower door;
  - intake vents, electrical box + conduit, threaded pipe connections on the side.
- **Never:**
  - model, rebuild, scale or restyle the AVITOR inside a film or set script;
  - use the old builds (`film/lib/avitor.py`, `film/models05/build_avitor.py`, the Film 05 v2 / v3 builders, the AI
    scan `materials/05_3d_model/*.glb`, Remotion `gear*.ts` units) for any new render;
  - fake other sizes by scaling a body.

  **One body, 1:1 (Dev, 25 Nov):** every shot uses the original `avitor_5tr_closed` body at its true shape and size,
  whatever tonnage the story is about. Never swap in the 3 / 8 TR variants, never resize for tonnage; sizes are
  named in type only ("Seven models, 3 to 20 TR").
- **Changes go into the asset only** (`build.py` → rebuild → proof → Dev's OK), then every film picks them up. Record
  the version in its `SPEC.md`.
- **Inspection fails any shot** whose AVITOR isn't the v4 asset.

### 8. Process
Research → floor plan and shot list with references → inspection (`docs/INSPECTION.md`, now including §1–6) → proof
frames at final quality → Dev greenlight → render → watch end to end on a phone → fix → deliver.
"Best possible version of pro", not "best possible basic version".

## AVITOR design corrections (Dev, 12 Nov, on the CAD renders / AI model)
- "That is a shit AVITOR, it's not supposed to look like this." The real unit's **fan opening sits in the left half of
  the front face**. The grille is **a simple circle: no wire guard, no fan visible from outside**.
- Pipes get **realistic bends** (real bend radii, proper elbows), never sharp polyline corners.
- "You are again leaning on the same old patterns": don't carry over earlier builds. Model from the real product.
- Open: a photo of the real production unit, to lock the exact fan position and grille.

## Don'ts: found in the Film 05 v2 review (12 Nov; measured on the delivered film)
Each line is a mistake the film made. Inspection fails a shot that repeats one.

**Set and realism**
- Don't under-fill a set: Film 05 had 5 chairs + 3 basins in ~1,500 sq ft. Take station counts from a real floor plan.
- Don't put a wall, sign or partition between the camera and the subject (the Enrich board wall hid the styling floor).
- Don't place outdoor kit on a bare slab or dirt against a blank wall: show the building, the yard and the real mounting.
- Don't show AVITOR or its tank unconnected. If the machine is on screen in a set, its pipes, valves and cable are too.
- Don't leave a room showroom-empty: towels, products, trolleys, dryers, cables, signage. Realism even across the frame.

**Picture vs words** (the picture is a claim)
- Don't say what the picture doesn't show: "every chair taken, every dryer on" ran over empty chairs and no dryers.
- Don't reuse a shot for a different idea: the winter line ran on the same salon shot as the rush. Change light and
  season (window light, colour, warm air visibly from the units).
- Don't hold a number over a static frame: "570 liters an hour" ran over 13 s of still basins. Show the water and the
  heat moving.

**Camera and pace**
- Don't hold a shot longer than its idea: Film 05 averaged 11 s a shot (20 shots in 3:43), and one shot lasted 41 s.
  Target 2–4 s per idea; anything over 6 s needs a reason in the shot script.
- Don't use a high overhead view to explain plumbing (the x-ray and per-1,000 sq ft shots). Use eye level, the ceiling
  cut away and the pipes lit.
- Don't park products in a grey studio void for long stretches (6 shots, ~50 s). Studio = one beat, and it needs real
  blacks and a coloured key.
- Don't let a line-up lose items at the frame edges (3 TR and 20 TR were cut off). Every counted item stays fully in frame.

**Make the point visible**
- Don't draw pipes thin and pastel. The pipes being talked about are thick, saturated (blue #2F7BFF-like, red), and the
  brightest thing in frame.
- Don't let pipes cross, float or skip supports, even in an x-ray view. `mep.py` check before render.
- Don't show an indoor unit that reads as a ceiling light (safe mode's glowing disc). Show the cassette's grille and
  louvres, from the room, facing its outlet.

**Colour and grade** (measured: median colourfulness 25, Hasler–Süsstrunk; studio shots 11–14)
- Don't ship a shot under colourfulness ~30 unless it is deliberately calm, and none under 20.
- Don't lift the blacks: the 2nd-percentile luminance must sit under ~10/255 (Film 05 had 39–55 in some shots).

**Type**
- Don't set footnotes, label pills or phone-screen text under ~16 px at 720p (Film 05: 7–9 px, unreadable on a phone).

**Voice and sound**
- Don't leave a third of the film without voice and without music (33% was silent apart from room tone). A music bed
  under everything, Foley on actions.
- Don't master hot: Film 05 was −13.3 LUFS. Target −14 to −16 LUFS, true peak ≤ −1 dBTP.
- Don't approve a take until "AVITOR" is checked by ear: the timing transcript heard "Avatar" in 4 of 6 uses.
- Don't run flat pace: 102 words a minute overall. Tighten pauses; cut picture on the voice.

**Facts and assets**
- Don't use an AVITOR other than `assets/standard/avitor` (Film 05's had the fan top-right behind a wire guard).
- Don't leave "comprehensive" anywhere: on-screen text, end cards, VO, facts register.

## Rendering in 30-second blocks (Dev, 12 Nov)
- **Every film renders in 30 s blocks** (1,800 frames at 60 fps), one block per job and one segment per block (about
  55 MB, under GitHub's 100 MB). Never one render for the whole film.
- **Block by block:** block N+1 starts only when block N passes its checks (frame count, `film/tools/light_check.py`,
  a look at every shot in it). A fix re-renders only the blocks it touches.
- Cost per frame is the same. Each block adds one GPU container start (about $0.01) and a free runner rebuild.
- Dev reviews the first block of a film; later blocks go on automatically while their checks pass.

## Layout check before any set renders (Dev, 12 Nov: assets inverted, the wash bay merged into the wall)
- Every set build runs `layout_check` (`assets/standard/set_salon/salon_v2.py`). The build **fails** on any issue:
  - **facing:** each placed asset's front (−Y) points at what it serves (chair → mirror, station → chair, backwash
    away from its wall, shelves and reception → the room, AVITOR fan → open air);
  - **clipping:** no asset inside a wall (> 3 cm) or another asset (> 8 cm).
- Props are dropped onto real surfaces by raycast, never placed at a guessed height.
- **Pivots:** an instance pivots on its variant root's real placement (`root.matrix_basis`). Never trust
  `matrix_world` on library objects in an excluded collection: Blender never evaluates them, so it reads (0, 0, 0).
  That bug put the sofa 7.3 m and the backwash units 1.3 m from where they were placed.
- A top-down plan render is checked by eye with every set proof.

## Never again: reversed or merged assets (Dev, 12 Nov). Root cause and the fix that prevents it
**Cause:** the assets were right. The set's loader trusted `matrix_world` on library objects, which Blender never
evaluates, so it reads (0, 0, 0). Instances landed up to 7.3 m from where they were placed and rotated about the
wrong point: chairs facing away, the wash bay merged into the wall.
**Prevention (all mandatory):**
1. **One loader.** Sets and films load standard assets only through `assets/standard/_lib/std.py`:
   `load_variant()`, `place()` and `world_of()`. No hand-rolled loaders, and never `matrix_world` on library objects.
2. **Asset pivot check.** `std.finish()` runs `check_pivots()`: every variant root sits under its own object, with no
   parent. Variants are laid out by moving their roots, never their parts. A failing asset doesn't build.
3. **Set layout check** (`layout_check`): every placed asset's front (−Y) faces what it serves; no asset more than
   3 cm inside a wall or more than 8 cm inside another asset. A failing set doesn't build.
4. **Plan view:** a top-down render of every set goes with its proof, checked by eye.
5. **Props:** dropped onto real surfaces by raycast, never at a guessed height.

## Don'ts: found in the Enrich v3 concept D proof (13 Nov)
- Don't draw air as lines, tubes or streamlines (the neon `fx_airflow` arcs, even visible from the street).
- Don't let the camera see an unfinished back (wall-only stations used as an island read as tombstones).
- Don't place wall-mounted equipment by guesswork: AC units sank 0.43 m into a "table" because their origin is the
  bracket. Mount on a wall at real heights.
- Don't leave a shot with nothing sharp for more than 1 s (the rack focus opened on 2 s of blur).
- Don't let a pipe run off the edge of frame to nowhere: frame what it connects to (the tank beside the AVITORs).
- Don't patch a scene globally to fix one shot (hidden objects still block rays; material loops by name hit
  everything). Per-shot state is keyed; replaced objects are removed.
- Don't send a job to Modal without the preflight (layout + semantic + shot checks + previs sheet), `docs/TECHNICALS.md`.

## Don'ts: found in the Enrich v3 long film (13 Nov; measured; Dev: "totally garbage")
Inspection fails a shot that repeats one of these. Evidence: `docs/films/img/v3_review/`; plan: `docs/films/05_enrich_v4_PLAN.md`.
- **Opening:**
  - Don't open on details. The first 10 s must say what the film is about (v3: a basin close-up, AVITOR only at 0:45).
- **Camera:**
  - Don't crop a subject into a macro (geyser knob, tank badge, pipe joint, basin). Show it whole, at 24–50 mm, from
    about 2 m or more.
  - Don't hold a close-up: the basin ran 12 s.
- **Render:**
  - Don't render at 16–18 samples: per-frame denoising boils (0.7–1.6 grey levels/frame on static shots) and reads as
    shaking.
  - Final settings are 64 spp adaptive + denoiser with albedo / normal, 1080p.
- **Branding:**
  - Don't show the machine without its brand: the AVITOR's full-colour wordmark must be readable when the machine is
    the subject.
- **One site:**
  - Don't show two machines for one site, or pipes that cross and loop. One machine, four pipes in one bundle.
- **Sets:**
  - Don't let station frames, mirrors or chairs sit between the camera and the subject.
  - Don't say "busiest hour" over empty chairs.
- **Look:**
  - Don't use flat single-colour materials or large solid colour areas (rule 5c).
- **Type and comparisons:**
  - Don't tell comparisons with split-screen cards, or put numbers over a blurred background.
  - Don't use floating boxes (rule 4b).
- **Line-up:**
  - Don't fake model sizes by scaling a body. Show only measured bodies (3, 5, 8 TR) and name the rest.
