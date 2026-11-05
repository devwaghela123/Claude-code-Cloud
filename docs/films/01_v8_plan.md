# Film 01 v8 · plan (4 Nov 2026) · awaiting Dev's OK, nothing rendered

## What went wrong in v7 (Dev's notes, accepted)
Too "Disney film": whole-flat plan views too small at 720p and they raise "water in my ceiling?"; long pauses;
20–50 s explained only by voice; 1:05–1:40 wrong (valves/replacement) and confusing; app line wrong; "40%" said, never
shown; bland flat backgrounds in the keynote; keynote's bungalow = half-knowledge.

## The goal
A buyer, developer or consultant understands, in one viewing, why one AVITOR replaces AC + geysers, why only water in
the ceiling is safer and easier to live with than gas, and why it costs less to run. Nothing claimed that the docs
don't back.

## Approach: keynote spine + rendered proof
- **Keynote structure** (from `film/edit/mg_lines.py`): one idea per beat, the line on screen is the line said, numbers
  given a meaning (570 L ≈ 10 showers), rule of three, comparison, recap, one more thing.
- **Explain with big diagrams, prove with renders.** Clean animated schematics (one room, one pipe run, one valve at a
  time, drawn large) carry the explanation; Blender renders (machine, pipes, cassette, valves) appear as big panels to
  show it's real. Never a whole flat in one frame.
- **Backgrounds never flat:** layered gradients with grain and slow light: deep navy for the base, Netflix red for the
  problem, warm amber for hot water, glacier blue for cold.

## Facts checked against the documentation (where Dev's version changed, it says so)
- **One room serviced, the rest keep running:** documented (`docs/MACHINE.md` §5: "a valve per unit lets a room be shut
  off") and standard hydronic practice. v7's "close the valves, swap the machine" is dropped.
- **VRF repair:** Dev's "the whole system shuts down" is mostly right. The usual approach to a refrigerant leak shuts the
  whole system down; the repair recovers the gas, brazes, pressure-tests, vacuums and recharges. Some newer VRFs can
  isolate a section, so the film says "a standard VRF" and "usually".
- **App:** comes from Dev (not in the docs). It fits the patent's IoT remote monitoring + alarms (F11). The film says it
  is a dedicated app to control AVITOR, and that Jivo's team is notified automatically. Marked as Dev's claim.
- **40%:** kept as "up to 40% less power*" with the deck's footnote; shown as the mechanism (heat routed into the tank
  instead of thrown out, the geyser's power gone), not my own kW maths.
- **Avoided:** model count (deck says five 3–16 TR, Dev on 2 Nov said seven 3–20 TR); "hot shower the moment you turn it
  on" (depends on the return loop, F18).

## Structure (~2:40, Lily, every beat = one on-screen idea)
1 Two needs · 2 You pay twice (AC throws heat out, geyser makes it again) · 3 A standard VRF (gas in every ceiling, a
geyser in every bathroom, a leak usually stops the whole system) · 4 One machine: AVITOR · 5 Both at once (the heat path,
tank first, then out) · 6 Numbers with meaning (570 L ≈ 10 showers, 16/55/7 °C, 24×7) · 7 Up to 40%, shown · 8 Only
water inside: four pipes from the machine, one room at a time · 9 Water in the ceiling? (every AC already has a drain;
insulated; tested 24 h; a wet patch you can see) · 10 Service one room, the rest keep running vs VRF · 11 The app (control,
automatic alerts to Jivo's team, sleep peacefully, safe mode not breakdown) · 12 Homes to hotels (bigger buildings run
several side by side) · 13 Recap + warranty · 14 Weather changes. AVITOR doesn't.

## Build and budget ($5 cap)
- Renders: ~12 Blender shots (new: cassette with its own two valves closing, AC outdoor unit dumping heat, geyser close-up,
  brazed joint, studio hero) + reuse of stored frames, 1080p30, Cycles on 10–14 L40S in parallel: ~$2.5–3.2, ~8 min.
- Stage + diagrams: Remotion (the keynote's pipeline), rendered on Modal CPUs in parallel: ~$1–1.5, ~15 min. Fallback:
  free on the GitHub runner, slower.
- Voice: ~2,400 characters, which is about all that's left on the free ElevenLabs plan; the free plan is also non-commercial.
