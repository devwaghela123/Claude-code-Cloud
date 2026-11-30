# Hotels & Spas commercial · Regulations check (no sugar, no salt)

Both scripts are checked against `CLAUDE.md`, `docs/QUALITY_STANDARD.md`, `docs/TASTE.md`, `docs/method/DONT.md` and
the facts register (`docs/INSPECTION.md`).
- **PASS:** meets the rule.
- **RISK:** meets it only if the build does what's written.
- **FAIL:** breaks the rule.
- **CONFLICT:** two rules disagree; needs Dev.

| Rule (source) | v1 | v2 final | Note |
|---|---|---|---|
| **Indian premium full-service hotel, not a Western boutique (Dev, 30 Nov)** | FAIL: generic boutique | **PASS** | Banquet / sangeet night, commercial kitchen, spa, roof among water tanks; jaali, brass, marigolds; chai trays. |
| No impersonation of a real brand (Artifact / publishing rule, CLAUDE facts) | — | **PASS** | Our own invented hotel; no Lemon Tree / ITC names, logos or signature interiors. |
| Kitchen and laundry within 55 °C (NICHE_FILMS §3) | — | **PASS** | Pot-wash sinks only; no dishwasher final rinse; laundry not shown. |
| Hook in the first 10 s (QS / CLAUDE) | RISK: a slow exterior push | **PASS**: sound + light chorus, "7:00 am" | |
| No "close / shut" or negative words about a client's business (CLAUDE) | PASS | **PASS** | "Do not disturb" is a guest's sign, not the business. |
| Warranty wording + asterisk + T&C (F5) | FAIL: no asterisk line | **PASS** | End card F3. |
| "Up to 40% less power" + comparison shown (CLAUDE, F2) | RISK: no footnote | **PASS** | Footnote keeps F2's comparator word for word; no hotel-plant claim. |
| No rupee maths / per-1,000 sq ft plates (CLAUDE) | PASS | **PASS** | |
| Repairs wording ("any trained technician"), never "anyone can fix it" (CLAUDE) | RISK: half-quoted | **PASS** | Dropped from the master (one idea at a time). |
| Range: seven models, 3–20 TR (F4) | PASS | **PASS** | |
| R134a sealed, only water inside (F6, F20) | PASS | **PASS** | E1 shows it. |
| AVITOR one body 1:1, fully in frame, no type on it (7b) | RISK | **RISK** | Build: every unit in the row fully in frame at the end of B3 / F2; `preflight.check_avitor_rule7b()`. |
| **One machine on screen for a single site (3b)** vs **several units side by side (CLAUDE configurations, F8)** | CONFLICT | **CONFLICT → proposed resolution** | 3b was written for homes and the salon. A hotel needs several (F8: "bigger buildings run several side by side"). Proposed: hotels show a row of identical 1:1 bodies, never counted on screen. **Dev to confirm**; logged in DECISIONS. |
| AVITOR in its own walled + louvred court (7b, DONT 12) | RISK | **PASS** (planned) | A roof plant court with walls and louvres. |
| Pipes via `mep.py`, supported, insulated, no glow (CLAUDE, DONT 6) | not specified | **PASS** (planned) | Clear sections only, no emission. |
| Camera 3b: 24–50 mm, level, f/4–5.6, no macro, no zoom on stills | RISK | **PASS** (planned) | Locked frames only where the world moves. |
| Info without boxes (4b), one idea at a time, ≥ 24 px | RISK: 9 ideas | **PASS** | 3 ideas; times as lower-third kickers; one number. |
| Light 5b / PBR 5c / finish 5d (new method) | — | **PASS** (planned) | `std` + `archkit` + `lookdev`; `light_check` per shot. |
| Physical air / water (5c, DONT 5–7) | — | **PASS** (planned) | `add_coanda_airflow`, `add_water_stream_and_steam`, `pipe_flow_material`. |
| No humans; hands only if convincing (TASTE) | PASS | **PASS** | Traces + off-screen sound. Silhouette only if Dev asks. |
| No steam room / sauna (55 °C ceiling, NICHE_FILMS §3) | RISK: "a calm spa" undefined | **PASS** | Spa = cool treatment room, showers, warm hydro pool. |
| Don't explain the technology / no servicing schedules (TASTE) | RISK: "turns heat into hot water" | **PASS** | "keeps that heat" (TASTE wording). |
| Motion is a claim: flows match real plumbing (TASTE) | — | **RISK** | E1's riser and branch layout must be engineering-plausible (supply + return, F18). |
| Every film rendered fresh; no reused frames (CLAUDE) | — | **PASS** (planned) | New sets; no keynote plates. |
| Picture lands on the spoken word (TASTE, 6) | RISK | **RISK** | Re-lock timecodes to the recorded words before the build. |
| Hot-water claims within F1 / F3 | PASS | **PASS** | 570 L/hr is dropped from the master (it is per 5 TR and invites wrong maths at hotel scale). |
| **Legionella / 60 °C storage** (NICHE_FILMS §3; research) | not addressed | **OPEN (blocks publishing)** | No line claims AVITOR is the hotel's only hot-water plant. Jivo engineering must answer before release. |
| Budget: Modal real money approved by Dev (30 Nov), hard cap $10 in `CLAUDE.md` | — | **CONFLICT** | Dev approved real money; `CLAUDE.md` still says $10. I'll quote after a calibration render and ask before spending above it. |

## Where v2 bends a rule on purpose (honest)
- **Time jumps** (7 am → 2 am → 7 am → 6 pm). The keynote's "one evening" rule is a keynote rule. Here the time *is*
  the story, labelled with kickers. Within "All at once" (D) everything is 6 pm, so "same time" is literal.
- **Several AVITORs in one frame**, per the conflict above.

## Verdict
v2 passes every hard product rule. Two items need Dev: the several-units rule for hotels, and the budget cap. One item
needs Jivo engineering before publishing: Legionella. Everything marked RISK becomes a gate in `preflight.py` /
`light_check.py` or in the independent review.
