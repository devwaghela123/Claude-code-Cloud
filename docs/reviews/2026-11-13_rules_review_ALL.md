# Prompt for the reviewer (paste this, attach the zip)

You are reviewing the production rules of a small team that makes 3–4 minute 3D product films with AI agents
(Claude Code builds Blender Cycles scenes from Python, renders on cloud GPUs, and adds type and sound in Remotion
and ffmpeg). Be the toughest, most experienced reviewer you can be: a creative director from a top product-film
studio (Apple / Dyson / Tesla level), a senior CG supervisor, and a process engineer. No flattery. We want to know
what's wrong.

## Context
- **Product:** AVITOR (Jivo Smart Climtech, India). One outdoor hydronic machine that cools a building (chilled water
  to ceiling cassettes) and heats its water at the same time. Locked facts are in `rules/FACTS_locked.md`.
- **Current film:** "A day at Enrich", for the CEO of Enrich, a salon chain in India (107 salons). Three versions so
  far, all rejected by the client for craft, not message.
  - v3's problems are shown in `evidence/sheet_0–3.jpg` (a frame every 2.5 s) and listed in
    `plan/05_enrich_v4_PLAN.md`: macro zooms, shimmer from low samples, two machines, pipe mess, blocked salon, matte
    solid colours, grey boxes for text.
- **What we did in response:** wrote rules.
  - `rules/QUALITY_STANDARD.md` is the main regulation: rules 1–8 plus 3b, 4b, 5b, 5c and 7b, and "don'ts" measured
    on past films.
  - `rules/CLAUDE.md` holds the agent's hard rules.
  - `rules/TASTE.md` is the client's taste.
  - `rules/INSPECTION.md`, `rules/TECHNICALS.md` and `rules/CALCULATIONS.md` are the checks and maths.
  - `assets/` is a 244-asset library standard.
  - `plan/05_enrich_v4_PLAN.md` is the next film's plan.
  - `research/` covers why CG reads fake, and 11 ways to show information without boxes (boards with mock-ups).
  - `evidence/` has the AVITOR source-of-truth model (`avitor_v4_proof*.jpg`), Jivo's own deck render of the machine
    (`jivo_deck_render_avitor.jpg`) and the current salon set proof.

## What to do (in this order)
1. **Load test.** Run 8 concrete scenarios through the rules as if you were the agent, and report where the rules
   break, conflict, or leave the agent guessing:
   - (a) the Enrich v4 film as planned;
   - (b) a 9:16, 30-second Instagram cut of it;
   - (c) a factory film (process cooling + wash-down hot water);
   - (d) a luxury villa film at night;
   - (e) a hotel film with several machines on a roof;
   - (f) a product-only studio hero film of the AVITOR;
   - (g) a re-cut where the client changes one line of voice-over;
   - (h) a render that must cost under $10.
2. **Critique.** For every rule file:
   - contradictions (quote both lines);
   - vague or unmeasurable rules;
   - rules that are wrong by industry practice;
   - missing rules a top studio would have;
   - rules that will make films worse (over-constraint, homogenised look);
   - duplication or rule sprawl that an agent will miss.
3. **Elite test.** Compare our standard to how Apple, Dyson, Tesla and top CG product studios actually make films:
   pre-production, look development, lighting, camera language, type and motion design, sound, review gates, asset
   management. Where are we below elite, and what single change would close each gap most?
4. **The machine and the set.** Look at `evidence/avitor_v4_proof*.jpg` vs `evidence/jivo_deck_render_avitor.jpg` and
   at `evidence/set_salon_proof.jpg`. Is the AVITOR model credible as the source of truth? Is the salon set at the
   level the rules demand? Be specific (what you see, where).
5. **The plan.** Will `plan/05_enrich_v4_PLAN.md` produce a film a CEO respects? What's missing, what's risky, what
   would you cut?
6. **Information design.** Of the 11 styles in `research/info_styles_*.jpg`, which system would you pick and why? What
   would you change?
7. **Priorities.** A ranked list of the top 15 fixes (rule changes or additions), each with:
   - the exact replacement wording;
   - which file and section it goes in;
   - impact (H / M / L);
   - effort (H / M / L).
8. **Scorecard.** Rate (0–10, with one-line reasons) each of:
   - clarity of rules;
   - completeness;
   - measurability;
   - consistency;
   - fitness for AI agents;
   - creative ambition;
   - risk of homogenised output;
   - likely quality of the next film.

## Rules for your answer
- Cite file and section for every point.
- Quote our text when you criticise it.
- Separate facts from opinion.
- Don't invent facts about the product. Where the rules depend on product facts, say what you'd need to know.
- Be concrete. "Improve lighting" is useless; "add a key:fill ratio check measured on a grey-ball render per set" is
  useful.
- Length: as long as needed. Lead with the 15 priorities and the scorecard, then the detail.

> All files of the pack are below, one after another. The images come as 2 separate JPG boards: review_images_1.jpg (AVITOR v4 proofs vs Jivo deck render + salon set proof) and review_images_2.jpg (v3 frames). The info-style boards are review_images_3.jpg and review_images_4.jpg.


========================================
FILE: README.md
========================================

# AVITOR film production rules: review pack (13 Nov 2026)
- `00_PROMPT_for_reviewer.md`: what to review and how.
- `rules/`: QUALITY_STANDARD (the main regulation), CLAUDE (agent hard rules), TASTE, INSPECTION, TECHNICALS,
  CALCULATIONS, FACTS_locked.
- `assets/`: the asset library standard (README) and the 244-asset sheet.
- `plan/`: the next film's plan (Enrich v4), with the analysis of the rejected v3.
- `research/`: why CG reads fake (sources), and 11 information styles (boards).
- `evidence/`: v3 frames (sheet_0–3), the AVITOR v4 model proofs, Jivo's deck render of the machine, the salon set
  proof.

Not included: the machine's internal engineering file and BOM (`docs/MACHINE.md`, confidential), the decisions log,
and account / billing details.


========================================
FILE: rules/FACTS_locked.md
========================================

## Locked facts (use exactly)
16 °C cool air · 30 °C warm air · 7 °C chilled water · 55 °C hot water · up to 40% less power (vs a separate AC + geyser)
· 570 liters/hr hot water from a 5 TR unit · patent applied · seven models 3–20 TR (3, 5, 8, 10, 12, 16, 20) · 3-year warranty
on the outdoor unit · only water inside the home (no gas). The machine's own lines: `film/edit/vo_lines.py`,
`film/mg/src/Keynote.tsx` ("Cools your home. Heats your water." · "AVITOR stops you paying twice." · "Weather changes. AVITOR doesn't.").
Don't name the parent (Zenith Universal) or holding company (JIVO) on marketing pieces; the product is AVITOR.

## What's in this repo


========================================
FILE: rules/CLAUDE.md
========================================

# Working rules for this repo (AVITOR / Jivo Smart Climtech)

**Start with `00_LATEST_CONTEXT.md`** (newest context; keep it updated at the end of every major job).

## Rendering and compute
- **GPU rule:** if a render on Modal GPUs is estimated to cost **US$2.50 or less**, use GPUs (no need to ask).
  Above $2.50, ask first with the estimate and the cheaper CPU option.
- **Ask before slow renders:** if a render will take longer than ~15 minutes on the available hardware,
  ask first: wait, spend Modal credits, or use the friend's RTX 4060 PC.
- **Modal token expired → stop and ask** for a fresh token; do not silently fall back to slow local rendering.
- Modal credits are a monthly free allowance (billed above it). Keep a spend limit set; report spend after each job.
- Keynote (Remotion, headless Chrome WebGL): GPU path on Modal still needs a one-time test; CPU fan-out
  (`film/tools/modal_remotion.py`) is the proven fallback (~20 min, ~$2 per full video).
- Never commit or publish credentials (Modal token lives only in `~/.modal.toml`; ElevenLabs key via `XI_KEY` env).

## Scripts and inspection (before any render)
- Every film gets a **shot script** (camera, picture, on-screen info, voice-over, fact tags per shot) in `docs/films/`,
  then the **ruthless inspection** in `docs/INSPECTION.md`: facts, what the picture implies, fair comparison, cascades,
  readability, taste, make-ability. Fix, log, then ask Dev for the greenlight. Repeat the visual passes on the first
  proof frames. Fast: one line per finding.

## Pipes and connections (Dev, 4 Nov)
- Pipes must be exact: every pipe starts and ends on a real port, is supported at least every 1.5 m, never crosses or
  floats, drains fall. Build pipework only through `film/lib/mep.py`; its check must pass before anything renders.

## Product facts (Dev, 12 Nov)
- Warranty: **"3-year warranty on the outdoor unit."** We do NOT give a comprehensive warranty: never write or say "comprehensive".
  On screen it always carries an asterisk: "3-year warranty on the outdoor unit*" with "*Terms and conditions apply." (Dev, 13 Nov)
- Words (Dev, 13 Nov): never "close", "closing", "shut" or other negative words about a client's business, and no shutter-down
  pictures. Openings start with a hook, not "every morning the doors open".
- Savings (Dev, 13 Nov): say "up to 40% less power" and show the comparison; no per-1,000 sq ft plates and no rupee maths.
- Configurations and after-sales may be shown: yard / terrace / shaft, several units side by side, one large tank or several
  smaller (Jivo's sizing software), safe mode, the app, our team always ready. Repairs: "built from standard, proven parts, so
  any trained technician can work on it" (never "anyone can fix it").
- Model line-up: only bodies we have measured (3, 5, 8 TR); name the other sizes, never fake them by scaling; every unit stays
  fully inside the frame for the whole shot (checked in the build).
- Range: seven models, **3, 5, 8, 10, 12, 16 and 20 TR** ("3 to 20 TR").
- Building, checking and rendering: **`docs/TECHNICALS.md`** (preflight before any Modal job).
- Sizing, piping and hot-water maths: **`docs/CALCULATIONS.md`** (8.75 TR per 1,000 sq ft, 120–140% diversity, block load).

## Regulations (Dev, 13 Nov): read `docs/QUALITY_STANDARD.md` before any film work
- Hook in the first 10 s.
- Camera discipline (3b): no macro crops or zooms, subject whole, 24–50 mm, depth of field off, no shimmer
  (64 spp, 1080p60).
- Information without boxes (4b).
- Light (5b): motivated light + shaped film lights, real shadow.
- No solid colours (5c).
- One AVITOR per site, sized by `docs/CALCULATIONS.md`; four pipes in one clean bundle.
- **AVITOR source of truth:** only `assets/standard/avitor` v4 (`avitor.blend`, `avitor_5tr_closed.glb`,
  `avitor_5tr_open.glb`). Never rebuild or restyle the machine in a film script, and never use old builds (rule 7b).
- Current plan: `docs/films/05_enrich_v4_PLAN.md`.

## Memory: GitHub first
- Everything that matters goes into the repo, then gets pushed: decisions, rules Dev sets, research findings, plans,
  scripts, and every finished file. Concise, no fluff, no raw jargon dumps.
- Where it goes: rules → this file or `docs/TASTE.md`; decisions → `docs/DECISIONS.md` (dated, one line each);
  research → `docs/research/<date>_<topic>.md` with sources; film plans → `docs/films/`; status → `HANDOFF.md`.

## Notifications
- Never send push notifications or "needs your review / done" alerts. Dev is always in the chat. Files go in the reply
  only, never as proactive notifications.


========================================
FILE: rules/QUALITY_STANDARD.md
========================================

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
- **Depth of field off** by default. Only f/4+ on a deliberate detail, never on the subject.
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
- **Contrast ratio:** key to fill about 3:1–4:1 indoors. About 30–40% of the frame sits in real shadow (under
  counters, corners, ceiling edges, behind furniture). Pools of light under downlights, gradients across walls.
- **Colour temperature as story:** warm practicals (2700–3000 K) against cooler daylight (5000–6500 K) in the same
  frame. Cool blue for cooling beats, warm for hot water. Colour comes from the light, not only the paint.
- **Depth and air:** a very light world volume or mist pass (cheap) so distance falls off; depth of field on details.
- **One grade for the whole film:** AgX view + a shared look (per-film colour-script LUT in the compositor); contrast
  with real blacks and soft highlight roll-off.
- **Lightweight:** reuse the Tier 5 rig presets (each ships motivated sources + a small set of named film lights: fill, rim, hero kicker) (`rig_light_interior_day` / `_evening` / `_exterior` / `_studio`),
  HDRIs at 2–4k, ≤ ~30 lights per set, light linking where needed, adaptive sampling + denoise. No extra render
  passes.
- **Checks before a proof is shown** (measured on the frame):
  - median luminance under ~0.45;
  - 2nd-percentile luminance under ~10/255;
  - under 1% of pixels clipped;
  - colourfulness ≥ 30;
  - at least one clear light pool and one shadow area in every interior shot.

  A frame that fails is relit, not shipped.

### 5c. No solid colours (Dev, 13 Nov)
- **No large area of one flat colour.** Every surface carries real texture and variation:
  - painted walls with roller texture, tone shifts and soft dirt;
  - floors with grain or veining and varied reflections;
  - metal with micro-roughness and edge wear.
- **Brand colours appear as materials** that react to light, never as flat fills. Light makes gradients across every
  wall.
- **Graphics:** no flat colour panels behind type; chapter cards use a gradient or a blurred frame.
- **Check:** no area > ~5% of the frame with a pixel spread under ~2 grey levels.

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

  Only the measured bodies (3, 5, 8 TR) are shown; 10–20 TR are named, not shown.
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


========================================
FILE: rules/TASTE.md
========================================

# Dev's taste: what good looks like for AVITOR

Distilled from every brief and reaction across the October 2026 sessions (films, keynote, machine film, stickers,
cards, contact site, brochures). Read this before proposing anything creative. For print pieces also read
`print/brochure/BRIEF.md`.

## The north star
- **Apple, about 70%.** Apple's smoothness, restraint and camera language, but a *product/experience* film, not a launch
  keynote and not an Apple copy. We still have to say what the product does; Apple doesn't need to.
- **The drunk-grandma test.** Would she understand it? Simple, direct, no information overload, but not so minimal that
  it feels empty ("too much minimalism creates a void with no meaning").
- **Never a video version of the deck,** and never a user manual or a documentary in labelled parts.
  The deck and patent are the source of truth for facts, not the structure.
- **Production quality, not a draft.** The recurring insult is "looks like a 2016 Android game / a newbie in Blender /
  a kid in PowerPoint." Aim past that every time.

## Visuals (3D)
- Realistic, lived-in Indian homes: plants, furniture, warmth. Not grey/white boxy rooms, not empty roofs.
- The machine must be **accurate** (proportions, grille) and **big** in frame — it was asked to be 25–30% bigger. Four
  insulated pipes. Hot-water tank with a red stripe. Indoor units are **ceiling cassettes**, not wall splits.
- No humans; hands only if they're convincing (never blocky "GTA Vice City" hands). No stock/pre-existing images inside renders.
- Shots: Apple-style eased push-ins/pull-outs, long glides, a breath of handheld drift. Smooth, never jerky.
  Not too slow, not so fast the viewer can't tell what they're looking at.
- Mix real 3D with motion graphics, Apple-like — not 100% Blender, not 2D shapes-and-lines "jugaad".
- Lighting: not over-bright; everything readable without squinting.
- Frame rate at least 30 fps. 720p is fine for drafts and the 3D film; the keynote final went to 1080p60.
- Grade: modern, "tech-savvy" — never an 80s-film look.
- Machine film (30 s): lab/test-bench setting, the machine exactly as the model (nothing moves except what works:
  fans, flows). Small part-name tags only; explanatory text outside the picture or in SF Pro Text, readable on a phone,
  never covering the visuals. Only a hot-water tank (no chilled-water tank).

## The keynote (motion graphics) — the one Dev rates highest
- Structure from **early Steve Jobs keynotes** (problem → villain → "Introducing three things… are you getting it?" →
  one machine → numbers with meaning → comparison → recap → one more thing); visual style from **current Apple**.
- No black void. Background chosen with colour theory: the blue-hour palette (deep navy, warm horizon, warm interiors).
- Visuals land on the spoken word (word timestamps). Every frame needs real visuals, not text on nothing.
- **"Both at the same time"** is the core message: highlight it. Show many things running at once in one home
  (chilled bedroom, heated room, heated floors, hot shower, hot kitchen tap while the kitchen cools, warm pool) —
  never one by one, which suggests it can't do them together.
- Show it fits everywhere: Indian building types (bungalows, penthouses, row houses, flats, hotels, hospitals).
- Many short countdown timers, one per topic, small circle top-right, subtle — to hold attention.
- End card: "Patent applied", the two office numbers, the 7th-floor address. Seven models, 3–20 TR (3, 5, 8, 10, 12, 16, 20).

## Readability (Dev on the Film 01 teaser, 3 Nov)
- **If the point is the machines, the camera goes to the machines.** The teaser's AC units were ~10 px with orange haze
  and read as noise. A compared subject fills ≥ ~8% of frame height, better a quarter.
- **One new idea at a time, held long enough to read** (≥ 3 s; text ≥ 1.5 s + 0.3 s per word). Seven ideas in 11 s
  lost Dev completely. Counters and clocks tick slowly enough to follow.
- **Motion is a claim.** Animation implies physics: hot water rising up one riser said "one central machine", which is
  wrong. Every flow on screen must match the real plumbing (one AVITOR per home in a block of flats).
- Like-for-like comparisons: same shaft, same unit count where that's the truth; show the real difference big.

## Words: what we say and don't say
- Don't explain the technology publicly (no "how it converts heat"); don't mention servicing schedules or maintenance.
  Niche films may show **ease of repair** (Dev, 3 Nov): one machine in one place, safe mode, phone alerts, warranty.
  Film 01 shows replacement (valves, swap the machine) and **one-tap service from the app** (Dev, 4 Nov); still no
  servicing schedules.
- Grade: never let a frame go white and flat; darker surfaces, contrast, highlight roll-off, and dim everything
  around the thing the frame is about (Dev, 4 Nov).
- Never say it pulls indoor air outside / captures and reuses room air. Say: a normal AC cools your room while it heats
  the air outside; AVITOR keeps that heat and heats your water — effortlessly and simultaneously.
- "3-year warranty on the outdoor unit." (never "comprehensive": Dev, 12 Nov) "Up to 40% less power." "liters". "warm air".
- No cheap literal visual puns (e.g. "free hot water" over a shower).
- Geyser is said "gee-zer" (VO uses the spelling "geezer").
- Marketing copy for WhatsApp etc.: short, human, slightly imperfect — not polished corporate.

## Sound
- Voice: soft, natural female; European/British (ElevenLabs "Lily"), normal speed. Never robotic, never slow-mo AI,
  never "cheap". Hindi lines: proper Devanagari punctuation (।, commas), natural pauses.
- Keynote: no music (Heat Waves was removed); generated sound design only. Film 1 used Heat Waves (licence not cleared).

## Type and brand
- SF Pro (Display/Text) for films; Archivo + Inter for print; Fraunces for warm serif moments. No default/"drag-a-textbox" fonts.
- AVITOR wordmark only — **no delta symbol** anywhere.
- Print: premium through restraint and materials (soft-touch, foil, cotton stock), never retail-brochure.

## How Dev wants the work done
- Understand and assess first; research briefly (minutes, not a course) — X, GitHub, Reddit over verbose official blogs.
- Report the plan before rendering. Prove it with short test renders (e.g. two 3-second clips) before the full piece.
- On changes, **re-cut only what changed**; never re-render the whole film to fix a part.
- Budget: GPU if a render costs ≤ US$2.50, ask above; ask before renders over ~15 minutes; report spend.
- "Connect the dots I missed and close open ends without asking." "Make no mistakes." Stay dynamic: improve the plan
  mid-way if a better idea comes, but don't tweak endlessly.
- The recurring brief: *"Don't stop at what's possible — find the edge of possible and work from there… go deeper into
  what actually matters until the output couldn't be better without being different."*


========================================
FILE: rules/INSPECTION.md
========================================

# Inspection: the ruthless pass before anything renders (Dev, 3 Nov 2026)

Every film goes **shot script → inspection → fixes → Dev's greenlight → render**, and the first proof frames get the
visual passes again. The inspector is paid per real finding, so they hunt; but they work fast: one line per finding,
no essays, no re-checking what's already sourced.

## What gets checked, in this order
1. **Facts.** Every claim gets a source tag from the facts register (below): voice-over, on-screen text, numbers,
   **counts in the picture** (machines, geysers, floors), sizes, temperatures. No tag → it's an `ASSUMPTION` (fine if
   logged and plausible) or a `BLOCKER` (must be confirmed before render).
2. **What the picture implies.** Motion and metaphors are claims too. Ask: what would an engineer think the system does,
   from this shot alone? A riser glowing up from the ground says "one central machine". A machine with no haze says
   "throws no heat". A gauge at zero says "uses no power". Trace each implication to a fact.
3. **Fair comparison** (ASCI Chapter IV, `docs/research/2026-11-03_comparative_ads.md`): same building, same comfort,
   generic competitor (no brands), a claim's baseline matches the competitor shown, nothing mocking.
4. **Cascades.** When one fact changes, list every shot, count, line, footnote and end card that leans on it, and fix
   them all in the same pass.
5. **Readability** (lessons in `docs/TASTE.md`): one new idea at a time, held ≥ 3 s; on-screen text held ≥ 1.5 s
   + 0.3 s per word; the subject of a comparison fills ≥ ~8% of frame height (a 10-pixel AC unit doesn't exist); type
   on calm background; counters and clocks slow enough to read.
6. **Taste** (`docs/TASTE.md`): no humans, Apple-calm, realistic Indian buildings, machine accurate and big, no
   explaining the technology, no servicing schedules (ease of repair is allowed).
7. **Make-ability and cost:** buildable with our pipeline (`docs/RENDERS.md`); GPU estimate against the US$2.50 rule.

## Output
An inspection log in the film's shot script: `# · shot · finding · type · severity · fix`.
Severity: **BLOCKER** (wrong or unproven; can't render), **FIX** (fixed in this pass), **NOTE** (accepted, with reason).

## Facts register (tags used in shot scripts)
| Tag | Fact | Source |
|---|---|---|
| F1 | Cool air 16 °C · warm air 30 °C · chilled water 7 °C · hot water up to 55 °C | HANDOFF, MACHINE §1–6 |
| F2 | Up to 40% less power vs separate AC + geyser (depends on simultaneous use) | HANDOFF |
| F3 | 570 L/hr hot water from a 5 TR unit (~20 → 55 °C) | HANDOFF, MACHINE §2 |
| F4 | Seven models 3, 5, 8, 10, 12, 16, 20 TR | MACHINE §6 (Dev, 2 Nov) |
| F5 | 3-year warranty on the outdoor unit (never "comprehensive") | Dev, 12 Nov |
| F6 | Only water goes into the building; refrigerant is handled on site **at the machine** and never leaves it | MACHINE §7 |
| F7 | Flats: the outdoor unit sits in the building's shaft area | MACHINE §7 (Dev, 3 Nov) |
| F8 | **One AVITOR can't carry a whole residential building**, even at 20 TR: one per home; bigger buildings run several side by side (16/20 TR so fewer are needed) | Dev, 3 Nov · MACHINE §7 |
| F9 | Existing homes can feed the old geyser lines; **VRF retrofit not possible yet** | MACHINE §7 |
| F10 | Heat goes into the hot water when it's needed; when the tank is full, the air coil and fans throw the spare heat out like a normal AC | MACHINE §4 |
| F11 | Safe mode, self-diagnostics, alarms, remote (IoT) monitoring | MACHINE §4 (patent) |
| F12 | Indoor units are ceiling cassettes; copper coil carrying water, not gas | MACHINE §7 |
| F13 | VRF install: copper refrigerant lines to every indoor unit, brazed under nitrogen, ~40 bar nitrogen test held ~24 h, vacuum, gas charged on site | research 2026-11-02_niche_films §2 |
| F14 | Water side: pipes tested with water at ~7–10 bar for 24 h, flushed, insulated | research 2026-11-02_installation_pack |
| F15 | A home geyser is typically 2 kW (4BHK sheet: 4 geysers = 8 kW) | MACHINE §5, research §3 |
| F16 | Outdoor units stacked in a shaft heat the air for the floors above (hot plume rises, upper units run hotter, less efficient) | research 2026-11-03_vrf_shafts |
| F17 | Mini-VRF lines are height-limited (~30–50 m outdoor-to-indoor), so per-flat VRF outdoor units sit on each floor's ledge or shaft, not all on the roof of a tall tower | research 2026-11-03_vrf_shafts |
| F18 | Consultant layouts run hot water out **and back** (supply + return loop) to every bathroom; show it, but don't claim "instant hot water" until Jivo confirms | drawings 4 Nov |
| F19 | Both systems need a condensate drain from every indoor unit | drawings 4 Nov |
| F20 | The AVITOR app: alerts on your phone; service booked in one tap | deck slide 5, Dev 4 Nov |
| F21 | Replacing the machine: close the isolation valves, swap it; the home's pipes stay (valves at the machine on every home-side pipe) | Dev 4 Nov; confirm on Jivo's install drawings |
| F22 | 5 TR: 20.0 kW chilled water, 26.4 kW hot water, 6.4 kW in, TER 7.3 ("each kW returns over 7 kW"); 990 × 460 × 1270 mm; twin built-in pumps; anti-corrosive coil; homes 1,500 sq ft and up | deck 12 Oct, slides 5, 8, 10 |


========================================
FILE: rules/TECHNICALS.md
========================================

# TECHNICALS: how we build, check and render (the engineering bar)

Mandatory for every set, shot and film. Read with `docs/QUALITY_STANDARD.md` (what good looks like) and
`docs/CALCULATIONS.md` (sizing). This file is how we get there without repeating mistakes. Written 13 Nov 2026
after the Enrich v3 concept D proof (chairs and stations wrong, neon "air", sunk AC units, missing file on the runner).

## 0. The rule above all rules
**Nothing goes to Modal that hasn't passed preflight on this machine.** Preflight is code, not eyeballing:
`layout_check` + `semantic_check` + `shot_check` + dependency check + a previs contact sheet looked at shot by shot
against the shot spec. A failed check is fixed, never waived "for a proof".

## 1. Pipeline and gates
| Stage | Output | Gate (must pass to move on) |
|---|---|---|
| 1 Brief and script | `docs/films/<film>_*.md`: one row per shot (subject · what the viewer must understand · lens · height · move · dimmed) | Inspection (`docs/INSPECTION.md`) |
| 2 Set build | the set builder, deterministic | `layout_check` + `semantic_check`: 0 issues |
| 3 Shot build | shot table in the film builder (data, not code) | `shot_check`: subject visible, unobstructed, framed per spec |
| 4 Previs | contact sheet, every shot at start / mid / end, 384 px, 8 spp, local CPU, $0 | Looked at against the spec; every defect fixed |
| 5 Lookdev | 1 still per shot, 1280 px, final samples | `film/tools/light_check.py` (rule 5b) |
| 6 Proof block | the first 30 s block on Modal | Dev's go |
| 7 Blocks | 30 s blocks, one at a time | frame count + light check + a look at every shot |
| 8 Edit and mix | the cut | LUFS −14/−16, type ≥ 16 px, phone-size watch |

## 2. Scene assembly (code)
- **One loader:** `std.load_variant()` / `std.place()` / `std.world_of()` (or the set's `load_component_collection`,
  which follows the same rules). Never `matrix_world` on library objects. Pivot = the root's `matrix_basis`.
- **Know the origin before placing.** Read SPEC.md: floor centre, wall plane (stations, splits, geysers: origin at the
  bracket/back plane) or ceiling plane (cassettes). A wall-mounted asset placed "on the floor" sinks or floats.
- **Data, not code:** positions, cameras, exposures and visibility live in tables at the top of the builder. Logic
  below them never hard-codes a coordinate.
- **Per-shot state is keyed, never patched globally:** visibility, light energy and exposure are keyframed at both ends
  of every shot (so they are constant inside it). No "hide this object for the whole film" to fix one shot.
- **Material overrides only by asset and slot** (`asset_id/material_name`), logged in the builder header. Never a
  global loop over every material by a name fragment.
- **Dependencies:** every builder declares `REQUIRES = [...]` (all repo paths it reads). It checks them at start and
  fails with the list; the Modal workflow adds them to its sparse checkout. A missing file is a local failure, never a
  runner failure.
- **Determinism:** same inputs, same scene. No random without a fixed seed. Builders print one summary line and exit
  non-zero on any failed check.

## 3. Semantic layout rules (`semantic_check`, enforced)
- **Pairs:** every styling chair has a station within 1.4 m in front of it; every station has a chair in front.
  Backwash: basin side towards its wall, ≥ 0.10 m clearance. Pedicure: basin in front.
- **Finished backs:** an asset whose back is not finished (wall-mounted stations, splits, geysers, shelves) must have a
  wall within 0.15 m behind it. Freestanding islands use double-sided variants only.
- **Mounting:** no asset below the floor (z_min ≥ −0.02 m) unless it is a ceiling unit in its void. Wall-mounted
  equipment hangs on its own bracket against a wall; never on a table or a guessed height.
- **Clearances (real salon practice):** 0.9–1.2 m between a chair and the next row; ≥ 0.9 m walkways; cassettes
  ≥ 0.5 m from walls, flush, louvres to the room.
- **Density:** stations per sq ft from the floor plan (Enrich v2 research: ~8–9 stations, 3 basins, 2 pedicure,
  1 manicure for ~1,650 sq ft).

## 4. Camera (`shot_check`, enforced)
- Lens 35–85 mm; eye level 1.2–1.7 m indoors; moves eased, ≤ 0.6 m/s indoors; no camera inside geometry
  (≥ 0.3 m clearance).
- **Subject:** each shot names its subject objects. At start, mid and end: the subject is unobstructed (ray from the
  lens hits the subject first) and its height in frame sits in the spec range (hero 0.35–0.60, establishing
  0.15–0.35; a push may run from establishing to hero, 0.25–0.60). Foreground parallax objects ≤ 25% of the frame.
- **Depth of field:** f/2–2.8 only with a named focus target; never more than 1.0 s with nothing sharp; rack focus
  ≤ 1.0 s.
- **Backs and sides:** never frame the unfinished back of anything.

## 5. Light and colour
- Rig presets from Tier 5 (`rig_light_interior_day/evening`, `rig_light_studio`) or the set rig, motivated sources +
  named film lights (fill, rim, kicker) with light linking.
- Exposure per shot, keyed; checks per rule 5b on a lookdev still of every shot before Modal.
- **Emissive surfaces are practicals at their real size** (LED halos, downlight lenses, signage). A large panel that
  reads as a white slab is a bug: give it a dark face + a small emissive edge.
- Mirrors metallic 1, roughness ≤ 0.03; glass with IOR 1.45–1.52; water IOR 1.33.

## 6. Effects: show the physics, never decorate
- **Air:** not drawn at proof quality. Two volumetric attempts at 16 spp failed (invisible, then dark blotches), so air
  is shown by what it does (louvres open, the room's calm) and by the voice. A volumetric curtain may come back only
  at final samples, approved on a lookdev still first. **Never line, tube or streamline geometry** (`fx_airflow` v1
  is banned in films until its v2 is approved).
- **Water:** real geometry, IOR 1.33, from the real tap position (`world_of` the spout), landing in the real bowl.
- **Steam:** low-density volume, ≤ 0.3 m tall, only over hot water.
- **Heat haze:** post-only refraction ≤ 3 px, and only where a machine really throws heat.
- FX appear only when the voice or type refers to them (motion is a claim, `docs/TASTE.md`).

## 7. Pipes
`docs/QUALITY_STANDARD.md` rule 8 plus: routes in parallel pairs, real bend radii, no crossings in plan; supports every
≤ 1.4 m as a hanger rod + clamp ring (plenum), wall bracket (along a wall) or post + clamp ring (ground). Yard pipes
enter the building low through sleeves, not across the air. **Open piping** (ceiling cut away, pipes lit by a
light-linked kicker, room at 50%) is the standard way to show where water goes indoors.

## 8. Render settings
| Tier | Resolution | Samples | Use |
|---|---|---|---|
| Previs | 384 × 216 | 8, no motion blur | local, every shot |
| Lookdev | 1280 × 720 | 32 | local or Modal, 1 still per shot |
| Proof | 1280 × 720 | 16–32 adaptive 0.05 + OIDN | Modal, 30 fps |
| Final | 1920 × 1080 | 64 adaptive 0.02 + OIDN | Modal, 60 fps |
- Cycles GPU (OptiX), persistent data, motion blur 0.5 shutter, AgX + the film's look and black point.
- **Blocks of 30 s**, one segment each, artifact backup before push. Spend guard on every job; read billing after.
- Measured: $0.00042 a frame (720p, 16 spp, 6 × L40S, 13 Nov). Estimate = frames × that × 1.3 for volumes.

## 9. Edit and sound
- Cut on the voice and the beat map; speed ramps only on reveals (≤ 1 per 10 s); whips only on motion.
- Type: SF Pro, ≥ 16 px at 720p, inside 5% safe area, ≤ 2 lines, on calm picture.
- Voice: new takes per film, names spelled phonetically for the model ("Ah-vee-tor"); check by ear before the edit.
- Mix: VO −16 LUFS per line, music ducked under VO, master −14/−16 LUFS, true peak ≤ −1 dBTP.

## 10. Asset acceptance (before an asset enters a film)
A Tier 5/6 asset is film-ready only after its proof is checked at film distance and in close-up by the lead. Known:
| Asset | Status | Note |
|---|---|---|
| `fx_airflow` v1 | **banned in films** | neon tube streamlines |
| `dress_plants` fiddle-leaf | **avoid in close-ups** | flat card leaves; use Poly Haven plants |
| `styling_station` minimalist | wall only | origin at the back plane, blank back |
| `styling_station` industrial | island | double-sided |
| `split_outdoor` | wall-mounted | origin at the bracket centre; z ≥ 0.45 m |
| `asm_avitor_bank` | **banned in films** | carries an old, non-standard AVITOR (fan right); roots lack the `STD_<id>__` prefix |
| `asm_regular_vrf`, VRF modules | lift 5 cm | feet sit 5 cm below the origin |
| metaphor vignettes | shoot tight | catalogue objects on a void read cheap: macro crops (50–85 mm) + the film's grade |

## 11. Review checklist before any Modal job (copy into the job's commit message)
1. Builder `REQUIRES` complete; preflight passed locally. 2. layout / semantic / shot checks: 0 issues.
3. Previs sheet looked at, shot by shot, against the spec. 4. Lookdev light check passed. 5. Branches checked, no
duplicate work. 6. Spend guard set; estimate from the measured rate.


========================================
FILE: rules/CALCULATIONS.md
========================================

# Calculation rules (Dev, 12 Nov 2026)

Adopted from Jivo's own sizing calculator after review: only the parts that check out against our numbers.
Every film, deck, report or estimate that sizes AVITOR uses these. Units: sq ft, ft, TR, litres, kWh.

## Sizing
- **Rule of thumb:** cooling TR = area (sq ft) × 3.5 ÷ 400 for ceilings under 15 ft (= **8.75 TR per 1,000 sq ft**);
  × 5 ÷ 400 for 15 ft and higher (= 12.5 TR per 1,000 sq ft).
- **Diversity:** the indoor units' total TR is **120–140%** of the outdoor TR. Default 125% (outdoor TR = indoor TR ÷ 1.25).
- **Block load (homes):** size the outdoor unit on the bigger of the day rooms (living, occasional, 24/7) and the
  night rooms (bedrooms, 24/7). 24/7 rooms count in both. All-day commercial spaces: every room counts.
- **Passages without AC** add their area to the first living room's load.
- Indoor units: never undersize a room; the selected unit's TR is at least the room's rule-of-thumb TR.

## Piping
- **Chilled-water pipe length (m)** = distance from the room to the shaft (ft) × 2 (out and back) × 1.1 (fittings) ÷ 3.28.
- **One valve station per indoor unit.**
- **Pipe size by flow** (US GPM, max): ½" 2 · ¾" 4 · 1" 7 · 1¼" 15 · 1½" 23 · 2" 45 · 2½" 73 · 3" 130 · 4" 268 ·
  5" 499 · 6" 721 · 8" 1,248.
- Materials stay as in `docs/MACHINE.md` §7 (chilled water UPVC; hot water CPVC/PPR; never named in films).

## Hot water
- **Energy (kWh)** = litres × 4.18 × (target °C − cold-water °C) ÷ 3,600. Target 55 °C; cold water 25 °C.
- **Heated floors:** 10 BTU/h per sq ft for 8 h a day (kWh = sq ft × 10 × 8 ÷ 3,412).
- Hot water a machine can make stays capped by our facts: **570 L/hr per 5 TR** (`docs/MACHINE.md`).


========================================
FILE: plan/05_enrich_v4_PLAN.md
========================================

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


========================================
FILE: assets/ASSET_STANDARD_README.md
========================================

# AVITOR Standard Kit

> **AVITOR SOURCE OF TRUTH (Dev, 13 Nov):** `avitor/` v4 is the only AVITOR for any render (rule 7b in `docs/QUALITY_STANDARD.md`).
 (v1, started 12 Nov 2026)

One source of truth for every object that recurs across the AVITOR films. **Films load these. They never rebuild them.**
Why: every film had its own AVITOR, indoor units and kit, so nothing matched and everything looked improvised
(Dev, 12 Nov; see `docs/QUALITY_STANDARD.md`).

## Layout
```
assets/standard/
  _lib/std.py          shared helpers: bevelled primitives, the material library, export, studio proof render
  <asset_id>/
    build.py           builds the asset from scratch (bpy 5.2.2), deterministic; variants as parameters
    <asset_id>.glb     for Remotion / three.js (modifiers applied, Y-up export)
    <asset_id>.blend   for Cycles (compressed; only if < 25 MB, else rebuild with build.py)
    proof.jpg          studio contact sheet: 3/4 front · front · 3/4 back (same studio for every asset)
    SPEC.md            real dimensions + sources, variants, triangle count, materials, origin, known gaps
```
Build: `cd /tmp && /home/user/bpyenv/bin/python /home/user/Claude-code-Cloud/assets/standard/<id>/build.py`
(run from /tmp: never name a script after a Python module, e.g. `inspect.py`; that crashes bpy).

## Conventions (all assets)
- **Metres, Z up, real-world scale.** Every dimension comes from a source (a datasheet, our deck or CAD, a measured
  product), written in SPEC.md. Never eyeballed.
- **The front faces −Y**: the fan or grille face, the outlet louvres, the screen, the side the viewer should see.
- **Origin:**
  - floor units: bottom centre;
  - wall units: wall plane, body towards −Y;
  - ceiling units: ceiling plane (z = 0), body above (+Z, inside the ceiling void), visible panel flush at z = 0
    facing down.
- **Hierarchy:** one root empty `STD_<asset_id>` per variant (`STD_<id>__<variant>`). Child names are readable
  (`fan_guard`, `port_chw_supply`).
- **Ports** (pipe connection points) are empties named `PORT_<kind>_<n>` (kinds: `chw_supply`, `chw_return`,
  `hw_supply`, `hw_return`, `gas`, `liquid`, `drain`, `power`). Their local −Z points along the pipe direction, so
  `film/lib/mep.py` can connect to them.
- **Realism floor:**
  - bevels on every hard edge (no razor-sharp edges);
  - weighted normals;
  - micro-roughness variation (from `std.M`);
  - real details at the scale they'll be seen: screws, seams, vents, labels, gaskets, drain pans;
  - no floating parts, no clipping;
  - wear only where real units get it.
- **Brand:** only the AVITOR has a brand (wordmark, no delta). Regular-way kit is **unbranded** (generic, believable,
  no logos of real makers).
- **Budget:** hero ≤ 250k triangles; secondary units ≤ 80k; small parts ≤ 20k. Detail goes into real geometry where it
  shows in silhouette, and into materials where it doesn't.
- **Materials:** from `std.M(key)` (one palette across the kit). Add a key to `_lib/std.py` LIB when one is
  missing.

- **Pivot rule (12 Nov):** each variant root sits under its own object, unparented. Lay variants out by moving roots,
  never parts. `std.finish()` enforces it (`check_pivots`). Sets load assets only via `std.load_variant()` +
  `std.place()`; `docs/QUALITY_STANDARD.md` explains why (reversed / merged furniture).

## QA before an asset is "approved"
1. Dimensions match SPEC.md sources (±5 mm).
2. Proof render checked at 100%: edges catch light, no black or blown-out areas, nothing floating, logos crisp.
3. Reads clearly at film distance (a third of the frame) and in a close-up.
4. Ports in the right places and directions.
5. Triangle budget met.
6. Dev approves → freeze (record the version in SPEC.md; any later change bumps the version).

## Assets (v1 list)
| id | what | variants |
|---|---|---|
| `avitor` | AVITOR outdoor unit, the hero | 3 / 5 / 8 TR · closed / open |
| `hw_tank` | AVITOR hot-water storage tank | 300 / 500 L |
| `geyser` | electric storage water heater (regular way) | vertical 25 L / horizontal 25 L |
| `power_socket` | Indian modular switch + socket plate | 6 A / 16 A |
| `cassette_4way` | ceiling cassette, 4-way, standard 840 body / 950 panel | — |
| `cassette_compact` | ceiling cassette, 4-way compact (600 grid) | — |
| `cassette_1way` | ceiling cassette, 1-way slim | — |
| `wall_split_indoor` | wall-mounted split AC indoor unit (regular way) | — |
| `vrf_outdoor` | VRF outdoor unit, top discharge (regular way) | single fan / twin fan |
| `split_outdoor` | split AC outdoor unit, side discharge (regular way) | 1.5 TR |
| `copper_lineset` | refrigerant gas + liquid copper pair, black insulation, flare / brazed joints | modules |
| `pipe_kit` | insulated chilled (blue) / hot (red) pipe modules, elbow, tee, valve, hanger, flexible hose, UPVC drain | modules |
| `phone` | generic iPhone-style phone, screen material slot | — |

## Status (12 Nov, 10:30 UTC; agents stopped by Dev, work in progress)
| id | state |
|---|---|
| avitor | reworked to Dev's corrections (fan left half, circular grille, no fan visible, real pipe bends); closed + open variants; SPEC.md + proofs built |
| hw_tank, power_socket, pipe_kit, copper_lineset | modelled + proofs; SPEC.md missing |
| cassette_4way, cassette_compact, cassette_1way, wall_split_indoor, vrf_outdoor, split_outdoor | modelled + proofs + SPEC.md |
| geyser, phone | not built |
Known fixes: copper_lineset insulation renders black/white striped (must be plain black); AVITOR pipes and grille per Dev (docs/QUALITY_STANDARD.md).
Review sheet: `KIT_v1_contact_sheet.jpg`. How it was made: 5 parallel agents on the shared `_lib/std.py`, local CPU only ($0).


========================================
FILE: assets/ASSET_SHEET.md
========================================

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


========================================
FILE: research/2026-11-12_pro_craft.md
========================================

# 2026-11-12 · Pro craft: what research says makes CG read as real and as professional (short pass)

Feeds `docs/QUALITY_STANDARD.md` and `assets/standard/README.md`. Most sources are practitioner guides, so they are
labelled as heuristics. Where a study exists it is named.

## Why CG reads as fake (perception research)
- **Rademacher et al. 2001, "Measuring the Perception of Visual Realism in Images"** (Eurographics Rendering
  Workshop): controlled tests of shadow softness, surface smoothness, number of lights, number of objects and shape
  variety. **Soft shadows and rougher, varied surfaces raise perceived realism.** Perfectly smooth and uniform surfaces
  lower it. → Our films: uniform materials, hard light, few objects.
- **Architectural-rendering review (J. Imaging, MDPI 2025):** micro-imperfections and view-dependent specular
  reflections add substantially to realism. **Detail that is inconsistent across a scene doesn't help.** Realism must
  be even across the frame (one hero model in an empty, flat room still reads as fake).
- **Ambient-occlusion thesis (Aalborg):** the more complex the scene, the more physically accurate the light has to be.
  → Busy, real sets need path tracing (Cycles), not cheap shading.
- **Wear and dirt** (Aalborg thesis; SOLIDWORKS Visualize guide): small scratches and dirt move a render from
  "clinical" to real.

## Models and materials (heuristics)
- **Bevels on every edge.** Sharp edges can't catch a highlight. Keep bevel widths consistent per edge family, often
  about 1–2 mm at 2–3 segments on products, and test them under a strong key light (Novedge; garagefarm; product-viz
  course notes).
- **Roughness varies across a surface,** never one flat value. Use bump and micro-texture on painted and plastic parts
  (Will Gibbons; blender-agentic course).
- **Large, soft lights** for products. Small lights give small hard highlights. More lights is not better
  (Novedge; CadCrowd).
- **Put the product in a believable environment** that reacts to it: contact shadows, reflections (Siemens).

## Camera and composition (archviz practice)
- **Eye-level cameras:** about 1.4–1.6 m indoors, about 1.7 m outdoors. Raising the camera "to see more" is the most
  common mistake (D5 Render; Architizer). → Our god-view / strategy-game feel.
- **Lenses:** practitioners use 35–55 mm and avoid going below about 28–30 mm. Wider bends walls and stretches
  furniture (Maverickframe; Architizer; D5).
- **Show two walls for depth, keep verticals vertical,** and don't split the frame in half (Architizer; VDCI).

## Product film language (studio practice)
- **One row of the shot list per idea.** Two actions are two shots. Check every finished frame against its row
  (Maverickframe).
- **Contrast keeps attention:** macro details against wide shots, fast energy against a slow reveal, silence against
  a beat. Slow motion on one named hero shot only (product-video practice notes; Manfrotto, "Apple-style").
- **Hero moves:** smooth, motion-controlled, a long lens (around 85 mm) for product hero shots, with the product
  filling about the middle 60% of the frame (prompt template: an example, not a standard).
- **Use 3D to show what a camera can't** (insides, hidden pipes, exact behaviour). The film around it still needs
  real-world grounding (XO3D).
- **Client review on the near-final cut covers pacing, on-screen text and sound.** Sound is part of the product, not
  an afterthought (Maverickframe).

## What this changes for us
1. The standard kit: real dimensions, consistent bevels, varied roughness, ports and details at film scale.
2. Sets: real floor plans at real density with even realism across the frame. Path tracing with soft, motivated light.
3. Camera: eye level, 35–85 mm, two-wall depth, no god view.
4. Edit: a shot list, one idea per row, contrast in scale and pace, sound designed with the picture.

## Sources
- [Measuring the Perception of Visual Realism in Images (Eurographics DL)](https://diglib.eg.org/handle/10.2312/EGWR.EGWR01.235-248) · [Microsoft Research page](https://www.microsoft.com/en-us/research/?p=154198) · [Cornell PDF (2003 follow-up)](https://en-cg-web.coecis.cornell.edu/pubs/2003/FP03.pdf)
- [J. Imaging (MDPI) review](https://mdpi.com/2313-433X/12/3/113)
- [Aalborg thesis: ambient occlusion](https://projekter.aau.dk/projekter/files/31975696/Christian%20Jakobsen%20-%20Master%20Thesis.pdf) · [Aalborg thesis](https://projekter.aau.dk/projekter/files/198207335/AndersLumbyeMasterThesis.pdf)
- [Mantiuk et al. 2026, realism vs resolution/contrast](https://www.cl.cam.ac.uk/~rkm38/pdfs/march2026_vtt2.pdf)
- [Novedge: bevel best practices](https://novedge.com/blogs/design-news/cinema-4d-tip-beveling-best-practices-for-realistic-hard-surface-modeling) · [garagefarm: hard surface in Blender](https://garagefarm.net/blog/hard-surface-modeling-in-blender) · [Will Gibbons: realistic rendering](https://www.willgibbons.com/realistic-rendering/) · [Greyscalegorilla: imperfections](https://greyscalegorilla.com/render-with-surface-imperfections-light-map-textures/) · [SOLIDWORKS Visualize realism](https://images.solidsolutions.co.uk/Blog/2024/07/3-Easy-Ways-to-Make-Your-Renders-More-Realistic-with-SOLIDWORKS-Visualize) · [Siemens: seven tips](https://blogs.sw.siemens.com/solidedge/seven-tips-for-better-3d-rendering/) · [CadCrowd: photoreal CGI](https://www.cadcrowd.com/blog/?p=50566) · [blender-agentic: product materials](https://blender-agentic.pages.dev/modules/product_materials_and_detail/)
- [D5: camera tips for archviz](https://d5render.com/posts/camera-setting-tips-must-known-for-archviz) · [Architizer: photographic approach](https://architizer.com/blog/?p=9961) · [Architizer: 7 rules for perspectives](https://architizer.com/blog/practice/tools/the-art-of-rendering-perspectives/amp/) · [Maverickframe: field of view](https://maverickframe.com/blog/field-of-view-interior-rendering/) · [VDCI: eye-level interiors](https://vdci.edu/learn/interior-design/interior-camera-settings-eye-level)
- [Maverickframe: product how-to video](https://maverickframe.com/blog/product-how-to-video/) · [Manfrotto: cinematic tech videos like Apple](https://www.manfrotto.com/global-en/stories/how-to-shoot-cinematic-tech-videos-like-apple/) · [XO3D: product film production](https://xo3d.co.uk/blog/product-film-production-7-elements-for-success/) · [Product showcase camera director template](https://one-seven-seven-seven-studio.pages.dev/prompts/product-showcase-camera-director)


========================================
FILE: research/2026-11-13_info_styles.md
========================================

# 2026-11-13 · How to present information without the floating grey box (research only, nothing built)

Dev: the frosted-glass panels in Enrich v3 make the film harder to understand, so drop them, and show examples
before anything is committed.

Boards (our own v3 frames and the branded AVITOR, mocked up, beside a pro reference):
`info_styles/info_styles_1.jpg` (0–5), `info_styles/info_styles_2.jpg` (6–11).

| # | Style | Use it for |
|---|---|---|
| 0 | (now) a frosted box on every shot | dropped |
| 1 | big type in the shot's empty space | statements, the opening |
| 2 | lower third, no box (kicker + rule + title) | place / time / context |
| 3 | one big number beside the subject | 570 L, 55 °C, 16 °C |
| 4 | leader-line callouts on the product | explaining the machine |
| 5 | small tags pinned to objects in 3D | in-scene facts (cassettes, pipes) |
| 6 | type on the architecture | a brand moment, once |
| 7 | comparison in one split image | the regular way vs AVITOR (replaces card slides) |
| 8 | chapter card in the client's colour | 2–3 chapter breaks |
| 9 | cutaway with coloured labels | hot side / cold side / the gas stays inside |
| 10 | spec strip | the end summary |
| 11 | centred statement over a dimmed shot | emotional beats, safe mode |

References, captured 13 Nov from apple.com (AirPods Pro, Vision Pro, MacBook Air, Environment) and sonos.com
(Arc Ultra), used as style references only.

Mock-ups use v3 plates, so the v3 set problems still show (two machines, pipes). They show type placement only.
