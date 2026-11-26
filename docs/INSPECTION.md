# Inspection: the ruthless pass before anything renders (Dev, 3 Nov 2026 · updated 26 Nov)

Every film goes **shot script + reference photos → inspection → golden lookdev + preflight → independent visual review (Builder ≠ Reviewer) → Dev's greenlight → GPU render**. The inspector is paid per real finding, so they hunt; one line per finding, no essays, no re-checking what's already sourced.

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
6. **Taste** (`docs/TASTE.md` & `docs/method/DONT.md`): no humans, Apple-calm, realistic Indian buildings, machine
   accurate 1:1 (Rule 7b) inside its own court in every home shot, no explaining the technology, no servicing schedules.
7. **Make-ability and cost:** buildable with the single canonical pipeline (`docs/TECHNICALS.md`); GPU estimate against
   the US\$2.50 rule (Modal only unless Dev approves a new vendor).
8. **Code gates & independent visual review (26 Nov):**
   - `film/lib/preflight.py` passes with `0 issues` (coplanar faces, enclosure, sightline, grounding, Rule 7b, `mep.check()`).
   - `film/tools/light_check.py` passes (using `--mode stage` only on dark cycloramas; `--boiling < 0.30` on static shots).
   - **Builder ≠ Reviewer:** lookdev stills at `1920×1080` + 1:1 crops are judged by a separate reviewer against each shot's reference photo and `docs/method/DONT.md`.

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
| F20 | Refrigerant **R134a**, sealed in the outdoor unit (overrides R410A / R407C in the older tech sheet / BOMs) | Dev, 14 Nov |
| F20 | The AVITOR app: alerts on your phone; service booked in one tap | deck slide 5, Dev 4 Nov |
| F21 | Replacing the machine: close the isolation valves, swap it; the home's pipes stay (valves at the machine on every home-side pipe) | Dev 4 Nov; confirm on Jivo's install drawings |
| F22 | 5 TR: 20.0 kW chilled water, 26.4 kW hot water, 6.4 kW in, TER 7.3 ("each kW returns over 7 kW"); 990 × 460 × 1270 mm; twin built-in pumps; anti-corrosive coil; homes 1,500 sq ft and up | deck 12 Oct, slides 5, 8, 10 |
