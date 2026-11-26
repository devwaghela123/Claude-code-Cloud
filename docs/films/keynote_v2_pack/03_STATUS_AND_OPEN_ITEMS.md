# Status and open items (26 Nov 2026)

## Done
- Old keynote analysed frame by frame (11,444 frames); per-scene metrics and contact sheets.
- Redesign plan, 19 scenes, same words: `plan/06_keynote_v2_REDESIGN.md`.
- Architecture kit (new asset `arch_kit`) and the kit-built hero home; AVITOR court; interiors (living, bedroom,
  bathroom); the regular-way tower; the AVITOR stage.
- Concept frames + before/after boards; three font / information options.
- Rules updated: one AVITOR body 1:1 (25 Nov); buildings from the kit; script kept word for word; contradictions
  in `QUALITY_STANDARD.md` closed (old AVITOR notes, lenses, colour threshold).

## Decisions for Dev
1. **Script conflicts** (kept word for word as asked): "six models … 3 to 20" vs the seven-model range; "comprehensive
   warranty" vs the banned word. Keep, or allow these two lines to change?
2. **Fonts and information system:** A (lower third, no box), B (one centred line), C (facts pinned to objects), or a
   mix (B for statements, C for facts) — `screenshots/type_options.jpg`.
3. **30 fps or native 60 fps** (Enrich v4 rendered 30 and interpolated to 60).
4. **People** in the home (a family seen from behind) or none.
5. **Render budget:** $6–8 (32 spp) or $11–14 (64 spp) on Modal.

## Known weaknesses (concept stage)
- Bedroom feature wall behind the bed doesn't show; interiors a little dim; the lawn is flat; the tree asset reads
  cartoonish; the regular-way windows read pale and the geyser isn't visible.
- Scenes 13 and 15 (hotels / hospitals / offices / industry; home types) need those buildings rebuilt from the kit.
- `film/tools/light_check.py` still uses the retired light gates; `std.M()` doesn't clamp albedo yet (from the 25 Nov
  review).
- Enrich v4's 4:18 master isn't in the repo (only the 2:32 cut + the 10 edited inserts); it can be rebuilt from them
  without rendering.

## Where things are
- GitHub: https://github.com/devwaghela123/Claude-code-Cloud (branch `claude/gallant-mccarthy-u715j8`)
- Dev's local copy: `/Users/devwaghela/JIVO DESK/Claude-code-Cloud` (as recorded in the repo's build notes)
- Cloud working copy: `/home/user/Claude-code-Cloud`
