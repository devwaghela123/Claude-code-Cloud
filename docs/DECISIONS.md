# Decisions log

One line per decision, newest first. Who decided in brackets. Details live in the linked file.

## 2026-11-03
- Film 01 has **two headline claims, each a big moment, not an aside: "Up to 40% less power" and "No geysers"** (Dev). The 40% still waits on B1 (valid vs VRF + geysers?).
- The RTX 4060 PC is a company PC: nothing installed system-wide; everything lives in one folder (`C:\AVITOR`), driven from GitHub (proposed: a GitHub Actions self-hosted runner, started by hand, with portable Blender and ffmpeg) (Dev, Claude).
- Film 01 shows **one 4BHK Mumbai flat** (~2,200 sq ft, 4 bathrooms), not whole towers: the same flat on both sides; the building appears only as context, each flat with its own unit on its own ledge (Dev). → `docs/research/2026-11-03_mumbai_4bhk.md`
- The VRF side is kept to a minority of the film, factual, never mocking; most of the time goes to AVITOR (Dev).
- AVITOR rendered exactly: real proportions, front fan guard, rear coil, water ports on the left, logo on the front, correct piping; the VRF unit is generic (Dev's site photo as reference, not copied) (Dev).
- First draft renders on the RTX 4060 PC (i5-13400, 16 GB) at 720p30, no voice-over; final render and voice after (Dev). Access via Remote Control from the chat.
- **One AVITOR can't carry a whole residential building**, even at 20 TR: one per home (in the shaft); offices and shops get their own bank side by side. Never picture one machine or one riser feeding a tower (Dev).
- Shot script + ruthless inspection before every render, in `docs/INSPECTION.md`; rule in `CLAUDE.md` (Dev).
- Film 01 shot script v5: shaft descents past 30 VRF outdoor units + 90 geysers vs 30 AVITORs + none, then inside, morning rush, shaft heat, install, bad day, the same-power day test, close (~2:36). → `docs/films/01_shot_script.md` (Claude, on Dev's camera-move idea).
- Compare like-for-like with **VRF + geysers** (not splits); noise isn't a difference (both have 30 outdoor units); the existing-geyser-line reuse leaves Film 01 (implies VRF retrofit) (Claude, inspection).
- Teaser v1 (`film/out/film01_twin_test_teaser_720p60.mp4`) is a reference only, not for sharing: unreadable left side, too fast, single-riser error (Dev).
- Modal bridge through GitHub Actions proposed; creating the workflow with the Modal secrets needs Dev's explicit OK (Claude).
- Modal can't run from a cloud session even when allowlisted: its client needs gRPC/HTTP-2, the session proxy carries only HTTPS. Launch Modal from the laptop; small jobs render on the session's CPU (Claude).
- Film 01 teaser rendered as plates + compositing (one Cycles still per time of day, motion in the composite); the same method can carry the time-lapse tests in the full film (Claude). → `docs/films/01_residential_commercial.md`
- Film 01 is **residential & commercial** again (flats + offices/shops, villas as a short tile), not flats only (Dev).
- Concept v4 "The Twin Test": two identical towers, fair side-by-side tests (power for a day, morning rush, install, a bad day) ≈ 40%, plus the v3 photoreal x-ray inside story (Dev's battery-ad idea, Claude's structure). → `docs/films/01_residential_commercial.md`
- Length up to 2:40 allowed; target ~2:25 (Dev). Full-render cost approved (Dev).
- Never claim "silent"; Test 1 uses the 40% claim as a same-budget illustration with a footnote; ASCI-safe (Claude). → `docs/research/2026-11-03_comparative_ads.md`
- ~~Film 01 flats only~~ (superseded the same day by v4).
- Concept: photoreal flat + a thermal **x-ray** layer, "See the heat move"; adds install, repair and safety beats (Claude, autonomous per Dev).
- Render: Blender EEVEE Next plates + Remotion x-ray/graphics layer; Cycles only for two hero shots; no AI video or Unreal for main shots (Claude).
- Master 720p60 (Dev). Ease of repair may be shown in niche films (Dev). Flats: outdoor unit in the shaft (Dev).

## 2026-11-02
- Laptop renders run through a local Claude Code session on the laptop; this cloud session plans and writes; GitHub is the hand-off. → `docs/RENDERS.md`
- No notifications or proactive alerts, ever; Dev is always in the chat (Dev). → `CLAUDE.md`
- Film 01 keeps "You pay twice" (the keynote's problem beat); the no-negatives rule is for print (Dev).
- Render device reviewed: Ryzen 5 5500U laptop, integrated graphics, 16 GB. Use it to run the work (Modal, voice, AI video, editing, Remotion previews); heavy renders stay on Modal or the RTX 4060 PC. → `docs/RENDERS.md` "Devices"
- Refrigerant is handled on site at the machine, not fully preloaded; the film says only "AVITOR keeps its gas outside, in the machine" (Dev).
- Niche films stay at the keynote's technical depth: what it does, not how; no pipe materials or install steps on screen (Dev).
- Film 01 script v2: mixed-use building, home and work beats, install as "gas through every floor vs gas kept outside", existing geyser lines reused, the calculator, seven models. → `docs/films/01_residential_commercial.md`
- Install facts from Dev: gas in the machine, concealed UPVC pipes, copper-coil indoor units, several units possible (big models preferred), storage sized by Jivo's calculator, no VRF retrofit yet. → `docs/MACHINE.md` §7
- Install comparison is "gas pipes vs water pipes", never "plumbing only" (installation pack: water side also needs a 24-hour test, flushing, insulation). → `docs/research/2026-11-02_installation_pack.md`
- Everything we discuss, decide, research or make is stored in GitHub first (Dev). → `CLAUDE.md` "Memory: GitHub first"
- Niche films: ~100 s each, 6–9 films, one per buyer; show how AVITOR fits the niche, the install vs VRF, the benefits vs
  VRF + geysers; Apple-clear, not a manual (Dev). → `docs/NICHE_FILMS.md`
- Rendering happens on another device; this session plans, scripts and builds (Dev).
- First film: **Residential and commercial spaces** (Dev, over the proposal to start with hotels/spas/villas). → `docs/films/01_residential_commercial.md`
- Compare against **standard VRF + geysers**, never claim "the only" or "the first": heat-recovery hot water and
  water-to-room VRF already exist abroad (research). → `docs/research/2026-11-02_niche_films.md`
- Seven models, 3–20 TR (3, 5, 8, 10, 12, 16, 20) (Dev). Brochure cover: "Compact Hydronic System" (Dev).
- 2026-11-02 · Never describe AVITOR as taking heat out of rooms in marketing copy. Lead with the need instead: a property
  wants cooling and heating in many places at once, usually done with two or more machines; AVITOR does both (Dev).
  Sales brochure doors: "Every property needs both, at once." | "One machine does both."
- 2026-11-02 · Sales brochure cover line "Compact Hydronic System" set in wide engraved caps (Archivo, 125% width),
  Succession-style, not italic serif; "defence" added to Made for (Dev).
- 2026-11-02 · Brochure photos graded (not regenerated): kitchen, living room, bath with the standard grade; warm floors with `--warm` (keeps the heat story). Raw originals in `print/brochure/assets/sales/raw/`; script `print/brochure/grade_photos.py` (Dev approved).
- 2026-11-02 · Sales brochure: "Compact Hydronic System" moved off the cover to under the TR grid on the back; far-left pointer now "No gas, only water inside your home"; heated-floor photo regraded with `--warm --pipes` so the pipes read (Dev).
- 2026-11-02 · Sales brochure: "Patent applied for the design and the control method." removed completely (Dev).
- 2026-11-04 · Business card: Jayesh's card name is "Jayessh Dharamshi"; email and QR stay jayesh@ / contacts-page …/jayesh (Dev).
- 2026-11-05 · Film 01 engineering answers (Dev + closest logical reading of the docs):
  1. Factory-charged and sealed: treat as yes. The refrigerant circuit is sealed inside the outdoor unit (patent; BOM charge
     5 kg R407C; the install pack's packaged chiller has no gas steps on site). On screen only: "The gas stays inside the machine."
  2. Pipes: copper and UPVC (Dev). No sizes on screen.
  3. Hot-water return loop: the consultant drawing has a hot-water supply + return, so show both lines; don't claim "instant hot water".
  4. Fitting onto existing VRF pipe routes: NOT claimed (team still working on it) (Dev).
  5. Several units side by side: yes, but bigger loads use the higher-TR models first (Dev).
- 2026-11-05 · Film 01 v9 proof rendered: 2 shots, 9 s, 1080p30, Modal L40S (~$1.2–1.4 incl. container start-up). → `film/out/drafts/film01_v9_proof_1080p30.mp4`, `docs/films/01_v9_proof.md`.
- 2026-11-05 · AVITOR never sits on a balcony or terrace in our films: in premium high-rise flats it lives in the flat's dedicated, louvred HVAC shaft, fan to the louvres, service door, pipes rising inside (Dev). Research: `docs/research/2026-11-05_hvac_service_shafts.md`.
- 2026-11-05 · Film 01 v9 proof take 2: four shots, 16 s (room → shaft → ceiling → floor heating), fresh 4BHK set, Modal L40S (~$2.5 for today's proof renders incl. the rejected balcony pass, estimate). → `film/out/drafts/film01_v9_proof_1080p30.mp4`.
- 2026-11-05 · Film 01 full film = v10 script (`docs/films/01_v10_script.md`): our own words (not v8.1 verbatim, not an Apple copy; industrial tone), residential + commercial, VRF compared gently and factually, no explaining by pointing (one headline per shot, colour carries meaning) (Dev). Awaiting greenlight + spend.
- 2026-11-05 · Per-flat VRF and AVITOR units are VRF-class boxes on a louvred ledge or in a shaft at their own floor (not 1–2 TR split boxes, not refuge floors); commercial banks on the roof/plant deck. → `docs/research/2026-11-05_jobs_and_odu_placement.md`
- 2026-11-05 · Film 01 v10 cut v1: 2:03, 1080p30, 12 shots + end card, Lily (ElevenLabs Starter), −16.3 LUFS, 48 kHz. Modal $5.62 (batch $5.48 + speed tests $0.14), inside the ~$6 / 1 h Dev set; 64 spp (56 on the resume) + JPEG frames. → `film/out/drafts/film01_v10_1080p30.mp4`.
- 2026-11-05 · Film 01 v11 "At home with AVITOR" (Dev: v10 had no spine): 3:45, a keynote × render mix, residential first + commercial. The spine is the homeowner's questions; the flat is a dollhouse whose rooms lift out; x-ray plumbing; one team / app / warranty; safe mode; house types; power as EV charges (illustration, footnoted). New graphite/brass palette, nothing over-bright; tank drawn just smaller than the unit. Modal $4.29. → `film/out/drafts/film01_v11_1080p30.mp4`, `docs/films/01_v11_script.md`.
