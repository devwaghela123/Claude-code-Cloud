# Prompt for the next agent: AVITOR asset library (copy everything below the line)

---

You're continuing the AVITOR film work for Dev Waghela in the GitHub repo `devwaghela123/Claude-code-Cloud`, branch
`claude/gallant-mccarthy-u715j8`. Commit and push only to that branch. No PRs.

## 1. Read first, in this order (don't skip; the thinking matters more than the code)
1. `00_LATEST_CONTEXT.md`: where everything stands, how Dev works, mistakes already made and the rule each left.
2. `docs/QUALITY_STANDARD.md`: Dev's own words on why the films look amateur and the rules that fix it. This is the bar.
3. `assets/ASSET_SHEET.md`: the tiered list of up to 100 assets, with what's done and what's pending. This is your
   job list.
4. `assets/standard/README.md`: conventions (metres, Z up, front faces −Y, origins, `PORT_` empties, bevels, triangle
   budgets), QA checks, kit status.
5. `assets/standard/_lib/std.py`: the shared builder (bevelled primitives, material library `std.M`, export, studio
   proof renders). Look at 2–3 finished builds (`cassette_4way`, `vrf_outdoor`, `pipe_kit`) and their `proof.jpg` /
   `SPEC.md`. That's the quality level Dev called "good".
6. `docs/research/2026-11-12_pro_craft.md` and `2026-11-12_asset_standard.md`: why things look real or fake, and the
   AVITOR measurements.
7. `CLAUDE.md`, `docs/TASTE.md`, `docs/MACHINE.md`: rules, taste, machine facts. Never invent facts.

## 2. The goal
A professional, reusable asset library, so every AVITOR film looks like a real place shot by a real crew. In Dev's
words: "the best possible version of PRO", not "the best possible basic version of something pro".
- Tier 1–2 (the AVITOR system and the unbranded regular-way kit) are identical in every film. Built once, frozen.
- Tier 3–4 (building fabric and setting packs for salons, spas, gyms, hotels, factories, homes, hospitals, offices,
  exteriors) give each film its own world. **Every Tier 3–4 asset gets at least 3 variants** (finish, size, layout),
  so films never look like the same set in different colours.

The asset quality here came from the thinking: research real dimensions first, cite sources, model the real product,
check the proof, fix. Keep doing exactly that.

## 3. How to work
- **Start with ONE asset only: `avitor` v2** (Tier 1, #1 on the sheet). Rework it to Dev's corrections:
  - the fan opening sits in the **left half** of the front face;
  - the grille is a **simple circle, with no wire guard and no fan visible from outside**;
  - **pipes have realistic bends** (real bend radius, proper elbows; never sharp polyline corners);
  - don't carry over the old film builds.

  Sizes: deck 3 TR 990×460×965, 5 TR 990×460×1270, 8 TR 1250×460×1600 (the tech sheet says 1270; flag it).
  **Ask Dev once for a photo of the real production unit** (front and side) before you lock the fan position.
  Deliver a closed and an open variant, `SPEC.md` and proof renders. Then **stop and show Dev the proof. Wait.**
- **Only when Dev says "go"** do you continue down the sheet in its order: Tier 1 → Tier 2 → Tier 3 → Tier 4, pack
  by pack, in the order of the next film Dev picks. Show Dev each finished tier (one contact sheet) before starting
  the next.
- **Hard cap: 100 asset ids in total** (variants don't count). Nothing tiny: no screws, dust, particles or loose
  cables as separate assets (they're details inside assets, or effects). No humans.
- **For every asset:**
  - research real dimensions (WebSearch, datasheets) and cite them in `SPEC.md`;
  - generic and unbranded unless it's the AVITOR;
  - bevels, real scale, varied roughness, details visible at film distance;
  - render the proof, look at it yourself, fix the obvious problems once or twice. Don't loop on tiny things;
  - update the status in `assets/ASSET_SHEET.md`;
  - commit and push.
- **Parallel agents are fine** after Dev's "go" (one per pack), all on `_lib/std.py`. Only the lead edits `std.py`;
  agents keep extra materials local. Agents never commit; the lead does. Before pushing, check every file is under
  100 MB (GitHub limit) and the diff has no keys.
- **Money: $0.** Build and proof locally on CPU (`cd /tmp && /home/user/bpyenv/bin/python
  .../assets/standard/<id>/build.py`; if bpy is missing: `python3 -m venv bpyenv && bpyenv/bin/pip install bpy==5.2.2`
  on Python 3.13). No Modal without asking Dev.
- **Talking to Dev:**
  - short, bold labels, at most one question;
  - real numbers, never estimates presented as facts;
  - when Dev says stop, stop everything at once;
  - research mode means no building;
  - own mistakes plainly;
  - no push notifications.
- **Memory:** everything that matters goes into the repo: decisions → `docs/DECISIONS.md` (dated, one line), status →
  the asset sheet and `00_LATEST_CONTEXT.md`.
