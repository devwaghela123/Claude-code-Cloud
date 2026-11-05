# For Antigravity: how to make Film 03 (hotels and restaurants) in this repo

You're joining a team making short product films for **AVITOR®** (Jivo Smart Climtech Solutions), a machine that cools a
building and heats its water at the same time, from one outdoor unit. Dev Waghela is the client and the director.
Claude Code is making Film 01 (homes) in parallel. Another agent made Film 02 (spas, salons, gyms), which Dev liked. Film 03
is yours: **hotels and restaurants**. This page teaches you how the work is done here and what "good" means to Dev. It
does not give you a script. Think the film through yourself, the way a top product-film director would.

## 1. Read first (in this order, ~30 minutes)
1. `HANDOFF.md`: who Dev is, locked facts, how he wants answers.
2. `docs/TASTE.md`: Dev's taste, distilled from every reaction so far. **The most important file.**
3. `docs/films/02_spa_v3_keynote.md` and the film itself, `render/results/film02v3/f02_v3_002/f02_v3_002.mp4`: the bar
   to beat. Its v3.1 section lists Dev's notes on the version before it. Each one is a rule now.
4. `docs/research/2026-11-05_ai_slop.md` and `docs/research/2026-11-05_elite_motion_vs_slop.md`: what to avoid.
5. `docs/MACHINE.md`: what the machine is, its numbers, and what you must never claim.
6. `docs/DECISIONS.md`: dated decisions. If something there contradicts you, it wins.
7. `docs/films/01_v8_003_review.md`: a rejected film and why ("a narrated slide deck").

## 2. What Dev has said about films (the short version)
- **Rejected:**
  - Slides with renders pasted in. Text cards on gradients, bar charts, icon grids ("PowerPoint shit").
  - Toy-like or low-poly 3D, or flat empty backgrounds. Anything too bright to read.
  - Text that overlaps other text or the subject, sits off-centre, or arrives out of sync with the picture.
  - Numbers from nowhere (say where 570 L comes from before you use it). Vague claims ("a busy hour").
  - A machine that's wrong: no logos, wrong proportions, a tiny unit, a tiny tank. Pipes in the wrong colours.
  - Merged scenes that should be separate. Videos that are too long or have no spine. Rushed, illogical renders.
- **Liked:** Film 02 v3.1's approach:
  - one consistent 3D world, with the camera always moving;
  - one title line at the top centre, on the spoken word, with one accent colour;
  - numbers explained, then made concrete ("about 50 hot hair washes every hour, for free"; "up to N km on a treadmill
    every hour"), with footnoted maths;
  - rooms that lift out and turn so you can see what happens inside;
  - pipes: two blue (chilled, out and back), two red (hot);
  - the paused room greyed out in safe mode.
- **The story he wants told in every film:**
  1. Introduce the machine.
  2. Explain the basics (cools and heats water at the same time; 16 °C air, 55 °C water, 30 °C warm air).
  3. Benefits for this buyer, in their terms.
  4. The plumbing, made clear.
  5. "The hard way": almost everyone runs twin systems. A VRF cools while it heats the air outside (energy they paid
     for), then a second system (heat pumps / geysers / boilers) makes heat again. They pay twice: two machines, two
     bills, separate warranties.
  6. One team, one app tap to book service, one 3-year comprehensive warranty on the outdoor unit.
  7. Safe mode: one indoor unit is fixed, only that room pauses, the rest keep running.
  8. Where it fits.
  9. Close with "Weather changes. AVITOR doesn't."
- **Length:** about 3–4 minutes, no more. Voice: ElevenLabs "Lily". Write `Avitor` and `geezer` in TTS text; keep the brand
  out of mid-sentence spots, where Whisper hears "Avatar".

## 3. Film 03, the brief in one paragraph (fill the gaps yourself)
Hotels (rooms, lobby, restaurant, kitchen, laundry, pool, spa floor) and stand-alone restaurants (dining room and
kitchen). Every one needs cool air and hot water at the same time, all day. Think about what a hotel GM or a restaurant
owner actually cares about:
- guest comfort in every room at once;
- hot showers in the morning rush;
- the kitchen's hot water for washing up while the dining room stays cool;
- the power bill;
- downtime;
- who to call.

Make the numbers concrete in their world, the way Film 02 used hair washes and treadmill km. Derive every number from
`docs/MACHINE.md` facts and show the maths in your script's inspection section. Bigger buildings use bigger models first,
then several side by side (DECISIONS).

**Honest limits:**
- Hot water is up to **55 °C**, so never claim dishwasher sanitising rinse (82 °C), steam or a sauna.
- Never say VRFs shut whole buildings down.
- Never say "no gas work on site" (the refrigerant work happens at the machine, outside; only water goes inside).
- "Up to 40% less power" is against a separate AC plus water heaters. Always footnote it.

## 4. How a film is built here (Film 02's engine, reuse it)
- **Engine:** Remotion + three.js under `film/mg`. Film 02 lives in `film/mg/src/f02/`:
  - `spa.ts`: the venue (rooms, walls, furniture, pipes);
  - `gear.ts`: AVITOR with real brand marks, tank, cassette, VRF, heaters, phone, treadmill, buildings;
  - `dir.ts`: the director (camera state per scene, room lifts);
  - `Stage02.tsx`: the 3D stage;
  - `Film02.tsx`: the type layer, cues and footnotes;
  - `timeline02.json`: the timeline.
- **Your copy:** make `film/mg/src/f03/` and register `Film03` in `film/mg/src/Root.tsx`. Reuse `gear.ts` objects; build
  your own world (a hotel cutaway, a restaurant) and your own palette. Don't edit `f02/` or Film 01's files.
- **Voice:** `film/tools/film02_vo.py <job.json> <out_dir>` (lines in a JSON job; needs `XI_KEY`). Then word timestamps
  with `film/mg/tools_words.py <vo_dir> words.json` (faster-whisper), then the timeline with `film/mg/f02_timeline.py`
  (copy it for f03). Every title cue is placed on a spoken word through `at(scene, "word")` in `dir.ts`.
- **Preview locally:** `cd film/mg && npm ci && npx remotion studio`, or `npx remotion still Film03 out.png --frame=N`
  for single frames.
- **Full render:** `npx remotion bundle src/index.ts --out-dir build`, then
  `modal run ../tools/modal_remotion.py --comp Film03 --frames N --out /tmp/f03.mp4` (CPU fan-out on Modal), then mix the
  sound with `film/mg/f02_mix.py` (copy it for f03).
- **Fonts and logos:** copy `print/brochure/fonts/sf/*.OTF` to `film/mg/public/fonts/` and `materials/08_brand/logos_*/*.svg`
  to `film/mg/public/` (the workflow `.github/workflows/film02v3.yml` shows the exact steps).
- **Pipes:** every pipe starts and ends on a real port, is supported at least every 1.5 m, and never crosses or floats
  (`CLAUDE.md`). In Blender, build pipework through `film/lib/mep.py`; in three.js, follow Film 02's `spa.ts` routing.
- **Heavier photoreal shots:** Blender/bpy 5.2 with `film/tools/modal_batch.py`. One Modal run renders many shots; 64 spp
  looks the same as 160 here. Film 01 v10/v11 used it; see `film/scenes/film01_v10_*.py`.

## 5. Working rules
- **Process:**
  1. Assess and research briefly.
  2. Write the shot script (picture, voice, on-screen type, fact source per beat) in `docs/films/03_*.md`.
  3. Ruthless inspection (facts, what the picture implies, fairness, readability, taste).
  4. Proof frames.
  5. Full render.
  6. Watch it end to end and fix before you hand it over.

  Log decisions in `docs/DECISIONS.md` (dated, one line). Everything goes to Git.
- **Self-check before delivering:**
  - every title is on its spoken word, centred, one at a time, never over the subject;
  - every number says where it comes from;
  - the machine has its logos;
  - pipes are blue and red;
  - nothing is over-bright;
  - no scene is a slide.
- **Spend:** Modal is a monthly allowance. A full Remotion render is about $2. Ask Dev before anything over ~$6 or over
  an hour. Report spend with `modal billing report --for today`.
- **Git:**
  - Create branch `antigravity/film03-hotels` from `claude/epic-gates-sf5b58`, and commit and push only there.
  - Never commit keys: before each commit, grep the diff for `sk_`, `ak-`, `as-`, `dff0fa09`, `a12f43f4`.
  - Large binaries (.blend, raw frames) stay out of Git; finished MP4s under ~100 MB are fine.
- **Talking to Dev:** short answers with bold labels, at most one question per reply. Show him the result, not the
  process, plus one line on assumptions and the biggest weakness.

## 6. Keys (Dev gives you the values; they are never stored in this repo)
| What | How to set it |
|---|---|
| Modal (renders) | `modal token set --token-id <id> --token-secret <secret> --profile=forbiddenelon && modal profile activate forbiddenelon` (secondary account, current; the first is near its limit)  |
| ElevenLabs (Lily voice) | `export XI_KEY=<key>` |
| BlenderKit (3D assets, free account) | `export BLENDERKIT_API_KEY=<key>` |
| Sketchfab (3D assets, free account) | `export SKETCHFAB_TOKEN=<token>` |

Poly Haven needs no key (`film/tools/fetch_assets.py ph_model <id> 1k`).
