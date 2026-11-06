# Film 04: "See the heat" (factories), 4:02

Audience: factory owners (from first-generation MSME owners to group MDs): plain words, real physics, numbers on their bill.
Arc (Dev): gain trust → get close → profit → win. Ego, gently: "You built this... every rupee it costs, you know."
Concept (new, not the dollhouse keynote of Films 01–03): **a thermal camera**. A scan line turns the plant into a thermal
image (ironbow, auto-ranged 18–60 °C) and shows where the money leaves as heat. Palette: industrial dusk/night, safety yellow.
Code: `film/mg/src/f04/` (plant.ts, dir04.ts, Stage04.tsx with the thermal pass, Film04.tsx), `f04_timeline.py`, `f04_mix.py`,
VO `render/film04/f04_vo.json` (Lily, played 4% faster). Research: `docs/research/2026-11-06_factories.md`.

## Scenes
1 open (ego) · 2 thermal on · 3 chiller throws heat into the sky (46 °C) · 4 boiler makes heat again (180 °C flue) ·
5 "same heat, paid for twice" · 6 meet AVITOR: 7 °C / 16 °C / 55 °C · 7 the cycle cut open (cold side, compressor "like a
pump lifting water to a tank", hot side; 2 °C / 58 °C gas from MACHINE.md) · 8 gas never leaves the machine; seven models;
patent; warranty · 9 your factory, roof off: chilled supply + return headers to process tanks and the AHU · 10 the heat goes
into the one tank: 570 L/hr per 5 TR · 11 wash bay, CIP rinse, canteen, showers · 12 clean rooms: overcool to dry, reheat
from the same hot water · 13 the bill: units (kVAh) + peak (kVA); up to 40% · 14 30,000 → 12,000 units → ₹85,000+/month;
diesel days 3× · 15 the Tesla (static, interior removed, mirrors blacked) + map card Mumbai⇄Delhi ×30 with postcards ·
16 factory data (ASI, Udyam) · 17 the 12 industries along an estate road · 18 "cools something and washes something";
steel/cement/glass are not for us (thermal: white-hot) · 19 safe mode, team notified, one app · 20 close + end card.

## Inspection (one line each)
- Facts: only locked machine numbers; 570 L scaling marked estimate; 40% footnoted vs separate chiller + electric heating.
- Bill numbers: ₹7.11/kVAh (MERC MYT, MSEDCL HT FY 2026-27) used; demand, wheeling, duty excluded → understates savings.
- Honesty as trust: names the plants it is NOT for; dairy left off the 12 (milk needs 4 °C).
- Pipes: two blue (supply/return headers, drops to each consumer), two red (unit→tank, tank loop to wash bay/showers),
  real ports, hangers every 1.5 m, no crossings (checked by coordinates).
- Gas wording: "the gas never leaves the machine" (MACHINE §7). No "no gas work on site".
- Type: one title at a time, kicker in safety yellow, left-aligned pointer blocks on a scrim; spot readings only in thermal.
- Weakness: the estate sheds and heavy plants are simple; the process line is generic (not one specific industry).

## v2, queued (Dev 6 Nov; apply only after Dev has seen v1)
- All-India, not Maharashtra: "at around ₹7 a unit" (HT industrial energy charges sit ~₹5–7.5 by state: MH ₹7.11/kVAh,
  TN ~₹7.5, Haryana ₹6.55–6.95, WB ₹6–7, Punjab ₹5.25–5.5, Gujarat ₹4.3 + demand/fuel adders), shown as "~₹7", savings "~₹85,000".
- Machine explained for a layman first, owner second, with time to take it in: a fridge beat (cold inside, warm back
  — in thermal), then "AVITOR does the same at factory scale, but puts the warm side into water", then the three parts
  (cold side, compressor = a pump for heat, hot side) one per beat, slower; jargon only after the picture.

## v2 (Dev 6 Nov: too targeted; prove it; never "12 industries"; explain the machine simply, no internals; 30 °C warm air; 1080p)
- Machine: "Meet AVITOR" → the canteen fridge in thermal (cold inside, warm back) → "same idea at factory scale: takes heat
  from where you don't want it, puts it where you do" (thermal: the process vessel cools, the tank heats) → four outputs
  (7 °C chilled water, 16 °C cool air, 55 °C hot water, 30 °C warm air in winter). The compressor cutaway is gone.
- Proof instead of a list: one temperature scale, AVITOR's band 7–55 °C, eleven kinds of factory placed row by row with
  their typical cooling and hot-water needs; all inside. Then "every factory has people" (floor air, canteen, showers,
  winter warmth); steel/cement/glass off the scale (honest); "if your factory cools something and washes something, AVITOR fits."
- Bill: "~₹7 a unit, anywhere in India", "~₹85,000 a month"; diesel 3× moved into the panel subline.
- Fillers cut ("Now, your factory", "Now, the bill"), voice 7% faster → 4:00. Rendered 1920×1080 (--scale 1.5).
