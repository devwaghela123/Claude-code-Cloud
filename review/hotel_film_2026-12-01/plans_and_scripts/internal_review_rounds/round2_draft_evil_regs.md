# Round 2 (internal): draft → evil review → regulations check

Dev, 30 Nov:
- Redo the script. Not an emotional commercial: an **explainer like Enrich / the keynote**, showing how AVITOR works
  with *their* hotel.
- Blender, no humans.
- Target **upper-mid to top tier Indian full-service hotels** (Lemon Tree Premier / Courtyard-class up to ITC / Taj-class).
- Show Dev only the post-processed script.

## Draft (straight)
Enrich's spine applied to a hotel, about 3:00:
1. hook: the hotel at 7 am + the line;
2. their day;
3. the regular way;
4. AVITOR (plant, pipes, outputs);
5. busiest hour;
6. savings;
7. peace of mind;
8. sizes;
9. close.

## Evil review (round 2)
1. **The busiest-hour beat is ambiguous in a hotel.** There are two peaks: the 7 am shower rush (low cooling) and the
   wedding / banquet evening (high both). The draft only had one.
   - **Fix:** keep both, and explain the morning honestly. Heat from cooling the rooms all night is banked in the
     tanks (F10 + storage), so the morning rush draws on it. This is the one insight a chief engineer respects.
2. **"One machine" (Enrich) is false for a hotel.** A hotel needs a row of units.
   - **Fix:** say "one system"; show the row of identical 1:1 bodies, sized by `CALCULATIONS.md` (see the appendix in
     the script), never counted on screen. Dev needs to confirm (rule 3b was written for single sites).
3. **The regular way, Indian truth.** Indian hotels typically run a chiller or VRF plant for cooling and a boiler
   (often diesel) or heat pumps for hot water (ITC Rajputana case).
   - **Fix:** show both plants on the same hotel, "today". VRF runs refrigerant lines to every room (F13). Say it as a
     fact, not a sneer.
4. **Too many outputs.** The 4 outputs are fine only if each gets its own picture and ≥ 3 s (TASTE readability).
   7 °C chilled water needs a reason to exist in a hotel: the banquet hall's air-handling unit. That's true and
   useful.
5. **Peace of mind is a list.** Five items in 24 s is over the readability rule.
   - **Fix:** 4 items, each with its own picture:
     1. no gas above any guest room;
     2. safe mode in the row (one unit pauses, the rest run);
     3. phone alert + team;
     4. standard parts.

     The warranty goes to the end card.
6. **Overclaims to kill:**
   - "any hotel";
   - "all your hot water";
   - any number other than F1–F5;
   - hot water above 55 °C anywhere (no steam room, no dishwasher rinse, no laundry hot wash);
   - "instant hot water" (F18 says don't claim it);
   - "silent".
7. **Lived-in without people:** hotel traces only. Signage is generic; no real brand.
8. **Legionella:** never imply AVITOR is the hotel's only hot-water plant. Jivo engineering answer before publishing.

## Regulations check (round 2 final script)
| Rule | Result |
|---|---|
| Hook in 10 s | PASS (hotel at 6:55 → shower chorus → line → AVITOR row in hero light) |
| Product facts F1–F6, F8, F10, F11, F13, F20 | PASS; safe-mode depiction to confirm with Jivo |
| Warranty wording + T&C · up to 40% + footnote + comparison picture · no rupee maths · repairs wording | PASS |
| Never "close / shut" | PASS |
| AVITOR 7b: 1:1, real decals, fully in frame, in its walled court, no type on it | PASS (planned; preflight gate) |
| "One machine on screen" (3b) | CONFLICT → hotels show a row (F8 + configurations in CLAUDE.md); Dev to confirm |
| Pipes via `mep.py`, insulated, no glow, supply + return (F18) | PASS (planned) |
| Camera 3b, light 5b, PBR 5c, finish 5d, physical air/water | PASS (planned) |
| 4b info: one idea at a time, ≥ 24 px, tags pinned, split image for comparisons | PASS |
| No humans (TASTE) | PASS (traces + off-screen sound) |
| Indian upper-mid → top tier, full-service, no real brand | PASS |
| Every film rendered fresh | PASS (new sets) |
| Budget: $10 cap in CLAUDE.md vs Dev's "use real money" | CONFLICT → quote after the calibration render |
| Legionella | OPEN (blocks publishing) |
