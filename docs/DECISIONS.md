# Decisions log

One line per decision, newest first. Who decided in brackets. Details live in the linked file.

## 2026-11-12
- Standard Kit: Tier 4 Salon Pack Batch 4 completed with 3 production assets (`#41 shower_set`, `#42 vanity_basin`, `#43 jacuzzi`), each with >= 3 distinct variants, real dimensions, and Cycles proofs under zero-collision isolation (Claude).
- Standard Kit: Tier 4 Salon Pack Batch 3 completed with 3 production assets (`#38 retail_shelf`, `#39 hood_dryer`, `#40 treatment_bed`), each with >= 3 distinct variants, real dimensions, and Cycles proofs under zero-collision isolation (Claude).
- Standard Kit: Tier 4 Salon Pack Phase 1 & 2 completed with 6 production assets (`#32 styling_station`, `#33 styling_chair`, `#34 backwash_unit`, `#35 pedicure_chair`, `#36 manicure_table`, `#37 reception_desk`), each with >= 3 distinct variants, real dimensions, and Cycles proofs under zero-collision isolation (Claude).
- Standard Kit: `#20 false_ceiling` sample gate completed with 3 variants (gypsum with x-ray framing reveal, Armstrong 600x600 T-bar grid with open service tile, industrial open concrete soffit with Unistrut P1000 and oak baffles) (Claude + Teamwork).
- Standard Kit: Part A fix list verified and passed by 5-agent QA swarm (`chiller_air` rebuilt with non-intersecting V-coils and top deck, `power_socket` rectangular module notches, `avitor` rear square wire grid, re-framed proofs for `fcu_ducted`, `copper_lineset`, `geyser`, `instant_heater`, `vrf_outdoor`). Updated `TIER1_contact_sheet.jpg` and `TIER2_contact_sheet.jpg` (Claude + Teamwork).
- Standard Kit: AVITOR unit height increased by +14% (3 TR: 1,100 mm, 5 TR: 1,450 mm, 8 TR: 1,820 mm), fan opening shifted rightwards towards center (FX = -0.115 on 5 TR). Elevated manufacturing detail across Tier 1 & 2 assets (geyser knurling/MFV, boiler tension bands/bolts, chiller hail guards/spokes, db_meter screws/hinges, instant_heater trim/pins) (Dev + Claude).
- Standard Kit: Tier 2 fully completed (10 of 10 assets done with .glb, blend, SPEC.md, and proofs). Tier 2 contact sheet generated at `assets/standard/TIER2_contact_sheet.jpg` (Claude).
- Standard Kit: `#19 instant_heater` built (3 L 3.0 kW instant water heater, active & standby halo LED variants, braided hoses) (Claude).
- Standard Kit: `#18 chiller_air` built (100 kW air-cooled liquid chiller, twin V-coils, Ø800 mm axial fans, screw compressors, 3" CHW headers) (Claude).
- Standard Kit: `#17 boiler` built (commercial hot-water boiler, gas & diesel burner variants, 2.5" HW header, ASME safety valve, flue chimney) (Claude).
- Standard Kit: `#16 db_meter` built (home MCB DB + Genus digital smart meter, industrial 3-phase metering panel with Schneider PM5350) (Claude).
- Standard Kit: `#15 power_socket` SPEC.md documented for Indian 6A and 16A modular switch-socket plates (Claude).
- Standard Kit: `#14 geyser` built (25 L vertical & horizontal electric storage water heaters with MFV, BEE 5-star label, hoses, 16A socket) (Claude).
- Standard Kit: `#13 copper_lineset` striped insulation bug resolved to solid plain black nitrile foam, SPEC.md and stacked proof rendered (Claude).
- Standard Kit: Tier 1 fully completed (9 of 9 assets done with .glb, blend, SPEC.md, and proofs). Tier 1 contact sheet generated at `assets/standard/TIER1_contact_sheet.jpg` (Claude).
- Standard Kit: `#9 phone` built with 6.1" titanium rail chassis, active AVITOR control UI, triple camera system, dark and light titanium variants (Claude).
- Standard Kit: `#8 controller_panel` built with 85x85x22 mm form factor (Daikin Madoka class), circular OLED UI, white and black variants (Claude).
- Standard Kit: `#7 pipe_kit` font fallback updated for cross-platform compatibility, SPEC.md completed for CHW/HW/drain piping and supports (Claude).
- Standard Kit: `#2 hw_tank` full SPEC.md completed for 300 L and 500 L insulated storage tanks with ports and relief valves (Claude).
- Standard Kit: `#6 fcu_ducted` built with slim (200 mm H) and high-static (260 mm H) concealed FCU variants, plenum boots, and linear diffusers (Claude).
- Standard Kit: `avitor` rebuilt to Dev's corrections (fan opening in left half, simple circular grille with no fan visible from outside, real pipe bend radii $1.5\times\text{OD}$, closed + open variants, full SPEC.md added) (Claude).

## 2026-11-05
- Film 02 v2 (AI stills + 2.5D camera moves) rejected: "you were supposed to render things, not show images" (Dev). Never present stills as footage again.
- **Film 02 v3** = keynote style on the Remotion/three.js engine (rendered 3D + motion graphics), all-new assets; one ~2,000 sq ft spa shown whole, then room by room (lifted out, turned, put back), plumbing x-ray, AVITOR + tank in a back service yard, VRF + water heaters comparison, safe mode, one-tap app, seven models (Dev brief, Claude's structure). → `docs/films/02_spa_v3_keynote.md`
- Equivalences: "at least 50 hair washes an hour" (570 L), "up to 5 hair dryers in a busy hour" (40% of ~25 kW); EV/phone-charge examples not used at spa scale (they read as fake) (Claude, maths in the script doc).
- Hot-water tank drawn at 0.9 x AVITOR's height, never much smaller (Dev).
- First full cut rendered at 720p30 to stay inside the $2.50 GPU/compute rule; 60 fps master on Dev's call (Claude).

## 2026-11-04
- First full render `film01_final_001` (2:14, all 1,061 frames, ~$1.11 on L40S). Voice via the repo secret `XI_KEY` (added by Dev, verified 15:04 UTC: ElevenLabs **free tier**, ~3.9k of 10k characters left; one full voicing = ~1.5k). Free tier is non-commercial: upgrade before the film goes public (Dev to decide).
- **Film 01 final script v7** (`docs/films/01_final_script.md`), from Dev's notes on test 001 + the 12 Oct deck: "you pay twice" opening, factual VRF negatives (gas in every ceiling, brazed joints, unseen leaks, repair inside the ceiling), the leak doubt answered, replacement (close the valves, swap the machine, keep the pipes), phone app with one-tap service, deck specifics (Dev + Claude).
- **B1 closed by Dev:** "up to 40% less power" is a claim against any separate cooling + hot-water setup, any size ("5 or 500 BHK"); footnote keeps "savings depend on use" (Dev).
- Grade: darker paint and tiles, evening interiors, AgX High Contrast, highlight roll-off, the house dimmed around the pipes; nothing should blend into white (Dev).
- AVITOR model depth corrected to the deck's 5 TR spec, 990 × 460 × 1270 mm (Claude, from the deck).
- Voice: Lily via a repo secret `XI_KEY` read only by the GitHub runner; never stored (Claude).
- Test 001 on Modal: all scenes rendered for ~$0.30 of $0.50; **L40S is the GPU for production** (1.2 s, $0.00075 per 720p frame); the remaining ~$0.20 is kept for round 2 after Dev's notes (Claude).
- **Production script v6.1 final** (`docs/films/01_production_script.md`): single 4BHK, plumbing story at the core, VRF ~17%, two headline cards, Apple pacing; 14 critique fixes logged (Claude, on Dev's brief).
- Every render is gated by the pipe check (`film/lib/mep.py`): ports at both ends, supports ≤ 1.6 m apart, no crossings, drains fall ≥ 1:100; a failed check renders nothing (Claude).
- Flow, draw-in, heater glow and tank fill are composited from render passes (distance along the pipe network, pipe kind, direction), not re-rendered: cheaper, and the flow always runs the right way (Claude).
- Public type is Figtree (OFL); SF Pro stays out of public films (licence covers Apple-platform mock-ups only) (Claude).
- Modal runs through a GitHub-hosted runner (`.github/workflows/modal-render.yml`), per-job dollar budget, containers stop themselves; first test capped at $0.50 (Dev: "50 cents worth", "without needing my permission").
- **First production film: 720p, 30 fps, production quality (Cycles, not draft), rendered on Modal**; budget target ~$3–4 per film, ~9 more films to follow (Dev). Real cost measured by a ~$0.30 test before the full job.
- The two HVAC layout PDFs are kept in `docs/reference/hvac_layouts/` (private repo, Dev).
- Film 01 moves to the **first production output** (residential & commercial), not another draft; 30 fps, 45 max, 1080p (Dev).
- The film's core is **how easy AVITOR's plumbing is** (water pipes, hot water to every bathroom from the same machine); VRF stays a small, clear part (Dev).
- Pipes and connections must be exact: every pipe ends on a real port, no floating, no overlaps; a pipe check script gates every render (Dev, Claude). → `docs/research/2026-11-04_hvac_drawings_and_render.md`
- Indoor units follow real layouts: 1-way linear cassettes + ducted fan-coils with slot grilles, drains on both systems, hot-water return loop (Claude, from Dev's drawings).
- Apple approach: understood in one viewing, without dropping the knowledge (Dev).
- Wording: never say the machine "pulls heat out of rooms"; say what an AC does with heat: "Every AC throws its heat outside. AVITOR keeps it for your hot water." (Dev's rule, Claude's line).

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
- 2026-11-05 · Film 01 v12 (Dev: v11 "really bad… rushed"; follow Film 02 v3): rebuilt from scratch in the Film 02 Remotion + three.js engine, residential + commercial only (spa/gym stay in Film 02), 4:05, own golden-hour palette, one idea per scene, 570 L explained before use, "you pay twice", EV equivalence, paused room greyed. Modal CPU fan-out $3.29 (incl. a $0.23 failed first try: 12 tabs/container timed out; now 6 tabs, 32 GB). → `film/out/drafts/film01_v12_720p30.mp4`, `docs/films/01_v12_keynote.md`.
- 2026-11-05 · Modal: renders now on the secondary profile `forbiddenelon` (the first account is near its monthly limit) (Dev). Token only in ~/.modal.toml.
- 2026-11-05 · Film 01 v13: comparison split in four, heat-capture scene added, Tesla (Dev model, 50k tris) drive, one big machine + one tank (no parallel bank), building types as a tracking shot, fewer Film 02 devices (bars, line-up, "One more thing" gone). Only changed frames re-rendered (forbiddenelon profile).
- 2026-11-06 · Film 04 factories ("See the heat"): new thermal-camera concept; 12 best-fit industries from ASI/Udyam data (dairy and heavy-heat plants excluded); bill science in kVAh + kVA with MSEDCL HT ₹7.11/kVAh; static Tesla + Mumbai⇄Delhi map card; 4:02. → `docs/films/04_factories.md`.
- 2026-11-09 Indoor units per model: planning rule = 1 indoor unit per ~2 TR (from the only real layout, 2 x 8 TR); ceiling 1.69x with 1.0 TR units. → docs/research/2026-11-09_indoor_units_per_model.md
- 2026-11-10 Stickers v2: 8 families × 27 stickers; text sized by cap height ≥ reading distance ÷ 150 (min 3 mm), enforced by the build; safety labels ANSI/ISO hazard colours + Hindi; pipe markers IS 2379 colours on the insulation; warranty separate, outdoor unit only, with a star; wordmark only; 20 OFL brand fonts → print/stickers_v2/
- 2026-11-10 Stickers on the machine: only production stickers (wordmark, warranty ★, safety, rating plate, service, connection labels); marketing stickers go on packaging/showroom, pipe markers on site pipes. 2D mock-ups on the original renders replace the 3D attempt (Dev: 3D looked like a cheap game). → print/stickers_v2/mockup/
- 2026-11-10 Graphics level (Dev: renders look low-poly; want at least RDR1-on-low): research shows the renderer isn't the limit, the content is (flat colours on primitives, no textures, no props, studio ambient). Free test `Film04X` proves PBR maps + HDRI + props on the same engine close most of the gap; path A (same engine, real content) first, EEVEE plates second, Unreal not now. → docs/research/2026-11-10_graphics_level.md
- 2026-11-10 Modal, actual (billing summary via `.github/workflows/modal-billing.yml`, read-only): **devwaghela44** metered $43.68 this month, $30 credits used up, **$12.77 billed** (overage: Nov 4 $3.64, Nov 5 $25.74, Nov 6 $13.39). **forbiddenelon** metered $16.62, $16.60 of credits used, $0 billed, **$13.40 credits left** (Nov 5 $7.07, Nov 6 $9.55). Months reset on the 1st (UTC). Repo secrets `MODAL_TOKEN_*` = devwaghela44 (used by modal-render/film02/film02v3); forbiddenelon = `FORBIDDEN_MODAL_*` in the GitHub environment `MODAL_TOKEN_ID` (film03, modal-status). Film 04's Nov 6 renders were split across both accounts. Rule (Dev): use nothing that charges money, so no render on devwaghela44 until December.
- 2026-11-10 Asset-library keys tested (read-only + one free download link each): BlenderKit OK (free account devwaghela44), Sketchfab OK (basic/free account), Hugging Face OK (free, fine-grained read token). Keys live with Dev, never in the repo.
- 2026-11-11 **Film 05 "A day at Enrich" v1** (Dev brief 10 Nov, made overnight without Dev): 3:43, 720p60, Lily; for Enrich's CEO. Spine = one Enrich salon's day (10 AM → 10 PM clock), not the spa film's lift-outs. Real assets: AVITOR + tank modelled in Blender from the CAD renders (deck size 990×460×1270), the salon modelled in Blender, 13 bought-in CC-BY/royalty-free models (salon chairs, basins, pedicure, nail, facial, plants, AC unit). Per-1,000 sq ft numbers (~18% of the film), no competitor or "VRF" named ("a regular AC system"). Rendered on forbiddenelon only, $3.26 all-in (render $2.63, test $0.63), $0 billed. → render/results/film05/f05_v1/f05_v1.mp4, docs/films/05_enrich_*.md
- 2026-11-11 Render cost rule learned: software-WebGL cost on Modal is dominated by per-pixel lighting (IBL), shadow-map redraws and AO; for Film 05: no GTAO, shadows redrawn only on change, IBL only in studio shots, 3D layer at 1024×576 scaled to 720p (type stays 720p): −57% per frame.
- 2026-11-11 · Film 05 v2 Enrich: the per-1,000 sq ft cut is reversed (Dev: "Keep it"). The full film ships as rendered, no end numbers card.
- 2026-11-11 · Film 05 v2 Enrich delivered (720p60, 3:43). Spoken "comprehensive" (e28, 195.20–195.82 s) removed: voice muted, 1 kHz bleep (Dev; audio-only, no re-render). On-screen text at 3:12 and the end card still says "3-year comprehensive warranty" until the type layer is redone. Modal (projetx) spend for the film: ~$15 of the $30 monthly credit.
- 2026-11-11 · Film 05 v2, duplicate spend (session on branch gallant): not knowing the epic-gates session had already finished the film, it queued 784–6000 and 10001–13390 on projetx again at 64 spp; one job ran in full but its 100.86 MB segment was refused by GitHub (frames lost), the second was stopped by Dev mid-render. ≈ $8.7 of projetx credit wasted, nothing kept. Lesson: read every active branch before starting (see 00_LATEST_CONTEXT.md).
- 2026-11-12 · Rule (Dev): warranty is "3-year warranty on the outdoor unit", never "comprehensive"; range is seven models, 3/5/8/10/12/16/20 TR. AI promo fixed (film/ai_promo/fix_warranty_add_tons.py): warranty line replaced in place, a 4 s tonnage card added before "Come and see it run." (music repeats one bar at a silent gap). Still saying "comprehensive": Film 05 on-screen text, Films 01/02/04, stickers v2 (warranty sticker), cost sheet, brochure art.
- 2026-11-12 · AVITOR_Pitch v2 (deliver/pitch): warranty → "3-year warranty on the outdoor unit" (slides 5, 9, 11 of the deck); model slide simplified to seven tiles 3/5/8/10/12/16/20 TR (kW, COP, TER, sizes removed); "3 to 16 TR" → "3 to 20 TR".
- 2026-11-12 · Asset standard (Dev): one accurate AVITOR + regular-way kit as a frozen, reused standard; discussion first. The attached GLB = the machine film's AI model (809k tris, no scale, coil side guessed): reference only, not master. → docs/research/2026-11-12_asset_standard.md
- 2026-11-12 · Quality standard (Dev): films still amateur; message right, craft wrong. Rules: design first (real floor plans, reference per shot), on-ground realism, cinematography not game camera, subject never blocked, indoor units shot from the room, pipes highlighted when spoken, colour script, directed voice + music + Foley, standard assets frozen in assets/standard/. → docs/QUALITY_STANDARD.md
- 2026-11-12 · AVITOR look (Dev): fan opening in the left half of the front, simple circular grille, no fan visible outside; pipes with realistic bends; CAD renders/AI model are not the final look. → docs/QUALITY_STANDARD.md
- 2026-11-12 · Asset sheet (Dev): up to 100 assets in 4 tiers (AVITOR system, regular-way kit, building fabric, setting packs with ≥3 variants each so films don't look alike); no tiny items. Next agent builds ONE asset (AVITOR v2) and waits for Dev's go. → assets/ASSET_SHEET.md, docs/AGENT_PROMPT_assets.md
- 2026-11-12 · Film 05 v2 reviewed against QUALITY_STANDARD: fails 7 of 8 checks; every mistake added as a "Don't" in docs/QUALITY_STANDARD.md. INSPECTION F5 corrected (no "comprehensive").
- 2026-11-12 · Calculation rules adopted from Jivo's calculator into docs/CALCULATIONS.md (sizing, diversity, block load, piping, hot-water energy). Its cost, payback, heat-load physics and 5.5/8/11/18 TR module list were not adopted (flawed or conflicting).
- 2026-11-12 · Tier 5 'production accelerators' (Dev): ~50 ready sets, pre-connected system assemblies, light/fx/camera/grade presets and dressing packs, so films are mostly render time; cap raised to 150. Review of Tier 1–2: chiller_air rebuild, socket notch, AVITOR coil grid, re-framed proofs. → assets/TIER5_BRIEF.md
- 2026-11-12 · Tier 6 general library (Dev: not only premium, not only buildings; insides must never look empty): 100 = building essentials 15 + normal furniture 15 + fill packs and vignettes 25 + premium 27 + information design 18; small items grouped into packs; sample first: vignette_living_coffee_table. → assets/TIER6_BRIEF.md
- 2026-11-12 · Tier 4 Salon / Spa / Gym Pack Complete (#32 to #46): 15 standard assets delivered across 5 batches (styling station, chair, backwash unit, pedicure chair, manicure table, reception desk, retail shelf, hood dryer, treatment bed, shower set, vanity basin, jacuzzi, locker bench, treadmill, gym rack). Each asset features ≥3 distinct variants, deterministic build.py generator, glTF 2.0 GLB, compressed .blend (<25 MB), SPEC.md, and 2160x720 3-variant proof render. Total tri budgets strictly maintained under 80k each with local $0 CPU Cycles execution. Batch 5 committed and pushed cleanly to claude/gallant-mccarthy-u715j8.
- 2026-11-12 · Tier 4 Hotel Pack Batch 6 Delivered (#47 to #49): 3 luxury guestroom assets completed (hotel_bed, hotel_desk_tv, rain_shower_enclosure) with ≥3 distinct variants each, deterministic build.py, glTF 2.0 GLB, compressed .blend (<25 MB), SPEC.md, and 2160x720 3-variant Cycles proof renders. Triangle budgets: 14,884 tris (hotel_bed), 10,456 tris (hotel_desk_tv), 30,044 tris (rain_shower_enclosure). Total CPU Cycles render times ~13–21 s/frame. Committed and pushed to claude/gallant-mccarthy-u715j8.
