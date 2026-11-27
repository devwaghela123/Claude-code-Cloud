# Keynote v2 build: progress log (read this first when resuming)

## Status: PRODUCTION APPROVED by Dev (28 Nov 03:20 IST): full film tonight, ~8 h, Dev asleep, do not ask.
Money: projetx <= $10 real (hard cap in code), forbiddenelon free ~$3 first, never devwaghela44.
Approach (Dev): no 3-pass loops; single-frame checks of crucial shots on the local VM ($0); then render sequences.
VO: re-record all 19 Lily lines; only fixes: seven models 3-20 TR; 3-year warranty on the outdoor unit* (no "comprehensive"); AVITOR said right.

### Log
- 03:25 spend cap built (film/tools/spend_cap.py + workflow), CLAUDE.md rule added.
Timer: a scheduled check-in fires at 07:10 IST (trig_015K3FzuvpC7UzYcVZtTTypC). Do not start renders before Dev approves.

## Assessment (28 Nov, 03:00 IST)
**Modal billing (read live via modal-billing.yml, run 46070719471, $0):**
| Account | Metered Nov | Credit used | Billed (real money) | Left |
|---|---|---|---|---|
| projetx | $39.01 | $30.00 | **$8.66 already billed** | $0 free: every new job is real money |
| forbiddenelon | $27.02 | $26.96 | $0 | ~$3 free |
| devwaghela44 | not checked (never used) | | | |
Credits reset 1 Dec (UTC), about 3 days.

**Cost of the film (measured rates):** 3:15 at 30 fps = ~5,850 frames. New-method frames measured 3-5 s each on L40S at
64 spp after warm-up (nm8 runs) -> ~$7-9 at 32-48 spp, ~$12-14 at 64 spp, plus GPU RIFE 30->60 (~$1-2), Remotion type
layer (~$2 CPU fan-out), contact sheets/proofs (~$0.5). **Total ~ $10-16.**

**Voice:** no clean stems of the original Lily VO exist in the repo (only the final mix inside the old MP4). Patching two
lines means re-voicing all 19 lines with Lily (same voice, same settings) on the GitHub runner (XI_KEY), ~2,400 characters.
Fixed lines: "Seven models, from three to twenty tons." / "...comes with a three-year warranty on the outdoor unit." (on
screen: "3-year warranty on the outdoor unit*" + "*Terms and conditions apply."), "AVITOR" never "Avatar".

**Tools:** Remotion project film/mg (no node_modules here; CI/Modal path film/tools/modal_remotion.py exists, proven).
GPU RIFE: not in the repo yet (needs a Modal function, rife-ncnn-vulkan or Practical-RIFE, + a test). minterpolate banned.
**Assets:** every named asset exists (asm_ceiling_xray, floor_heating, fcu_ducted, wall_split_indoor, cassette_compact,
ahu, fx_thermal, energy_meter_display, product_plinths, geyser, split facade, vrf_outdoor, pool_module, warranty_badge,
hotel/hospital/office/factory sets, apartment_block, penthouse_terrace, showers, controller_panel). Many are untextured
legacy builds (Antigravity flaw #4): usable as mid/background, not as hero.
**End card (Keynote.tsx):** PATENT APPLIED, +91 98201 12340 | +91 91526 13999, A701, 7th Floor, Integrated Arcade
(Karma Siddhi), Above Laxmi Farsan, Near Natural Ice Creams, RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400 077.

## Plan once approved (7-8 h)
1. Voice: re-voice 19 lines (Lily) on the runner -> timing -> scene lengths (>= 187 s).
2. Build: one scene file per world (home exterior + court, interiors x5, stage, regular-way, places), all shots as
   cameras in few .blends (multi-camera pattern from nm8), preflight + light_check per camera.
3. One-frame 1080p contact sheet of every shot on Modal (~$0.3), review, fix.
4. Sequences at 30 fps, 32-48 spp, chunks <= 1,500 frames, budget cap per job.
5. GPU RIFE 30->60 on Modal; Remotion 4b type layer at native 1080p60; mix -16 LUFS; stitch; verify; push.
- 03:35 voice: 19 Lily lines generated (render/results/f05v3/kv2_vo/vo), 151 s of speech; timing = original scene slots -> 3:18.75 (/tmp timeline in film/keynote_v2/kv2_timeline.json)
- 03:40 RIFE: running a downloaded binary was blocked on this VM; switched to native 60 fps for camera moves + 2560x1440 plates moved in post at 60 fps (no interpolation at all)
- 03:55 batch 1 "kv2_plates" (forbiddenelon, free): 6 Antigravity rooms + 3 round-3 stills + 10 stage plates
- 04:20 batch 2 "kv2_motion" (projetx, guard $6): 5 native-60 moves (reveal, court, cutaway, pool, heat shimmer) + regular-way plates + floor section
- next: kv2_edit.py (local): plates moved at 60 fps, 4b type, VO + score + Foley at -16 LUFS -> film/out/AVITOR_keynote_v2_1080p60.mp4
- 03:35 batch 1 plates done ($0.39 guard, forbiddenelon free). Found + fixed modal_batch bug (multi-blend results filed under the wrong shot); plates re-filed by eye (each image unmistakable); stage frame 3 lost, re-rendered in batch 2
- 03:40 batch 2 (motion) relaunched on projetx; batch 3 queued: court/cutaway re-render with Antigravity's glowing ARCH_PIPE emission cut (Dev: no neon)
- 03:40 editor + audio done and proven: 46 proof frames (type, count-up, numerals, footnote, end card); audio -16.4 LUFS, 3:19
- 04:55 DELIVERED film/out/AVITOR_keynote_v2_1080p60.mp4 (3:18.7, 1920x1080, 60 fps native, 11,924 frames, -16.4 LUFS, 90 MB two-pass H.264); full-quality master (146 MB) in deliver/keynote_v2_master/ (2 parts + join command)
- Spend (Modal billing, read 23:16 UTC): projetx $3.06 real money (cap $10); forbiddenelon $0.33 free credit; devwaghela44 untouched
- Open (not done tonight): row/flat/office places are kit-built stand-ins (no hotel/hospital/office interiors); no wall controller; heat shimmer subtle; 30->60 RIFE not used (native 60 instead)
## Status: DONE. The 07:10 IST check-in has nothing left to resume.
