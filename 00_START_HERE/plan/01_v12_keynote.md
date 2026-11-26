# Film 01 v12: "At home with AVITOR" (keynote × render, rebuilt from scratch)

Dev on v11: too long, renders not logically, technically or visually right, rushed. Model to follow: Film 02 v3.
v12 rebuilds residential + commercial in the Film 02 engine (Remotion + three.js), own palette, own world. 4:05.

**Code:** `film/mg/src/f01/` (home.ts world, gear01.ts props, dir01.ts director, Stage01.tsx, Film01.tsx type layer),
`film/mg/f01_timeline.py`, `film/mg/f01_mix.py`, VO job `render/film01v12/f01_v12_vo.json` (Lily).
**Palette:** golden hour: teal sky, apricot horizon band, sandstone floor; COOL #7CC4FF, HOT #FF6B4A, SAVE #F2C46D.
No box skyline (read as placeholder blocks), only low town lights on the horizon.

## Spine (21 scenes, one idea each, no merging)
intro → basics (16 / 55 / 30 °C) → the home (3 BHK, ~1,700 sq ft, 8 rooms) → utility yard (unit + tank, big, logos) →
pipes (two blue, two red, out and back) → bedroom → 570 L explained, then "≈ 10 showers an hour, for free" → bath →
kitchen → warm floor → all at once → the hard way (VRF throws heat outside, a geyser per bathroom, "you pay twice") →
40% bars → EV drive (Mumbai–Delhi and back) → safe mode (paused room greyed, rest runs) → app + one team + warranty →
office floor → roof bank → house types + seven models → one more thing (no gas inside, only water) → close.

## Numbers (all footnoted on screen)
- 570 L/hr at 55 °C ≈ 1,140 L at 40 °C shower temperature; a 10-min shower ≈ 100 L → ≈ 10 showers an hour (5 TR, while cooling).
- 40%: vs a separate AC and geysers doing the same work; depends on simultaneous use.
- Drive: home ≈ 1,000 kWh/month on AC + geysers; up to 40% → ≈ 400 kWh; EV ≈ 7 km/kWh → 2,800 km = Mumbai–Delhi (~1,400 km) and back. Illustration.

## Inspection log (one line each)
- Facts: only locked numbers; "the gas never leaves the machine" wording kept off-screen; no "no gas work on site". OK.
- Brand said once at the start ("This is Avitor") and in h20/h23; "geezer" spelt for the voice, "geyser" on screen.
- Picture: unit + tank in the back utility yard, not on a balcony; pipes start/end at unit, tank, cassettes, taps; two blue + two red. OK.
- Fair comparison: VRF shown doing its job; the jab is factual (heat thrown away, two bills). OK.
- Readability: one headline per beat, centred, timed to the spoken word; no text over the car (moved), end card on a dark backdrop.
- Safe mode: paused room greyed (dark veil inside its walls), its blue loop stops, others keep running.
- Slop check: no glow-everything, no box city, no stock icons, no slide transitions; objects never morph (crossfade rule).
- Weakness: the house types and seven-models beats are still the most "diagram"-like; the office floor is generic.

## v13 (Dev on v12: "definitely good", but too much repeated from Film 02; car bad; comparison merged)
- Comparison split into four scenes: hard way → VRF throws heat out → geysers make it again → "You pay twice" with
  left-aligned pointers (two machines, two bills, separate warranties).
- New "capture" scene: the plume a normal outdoor unit throws upward is drawn back into AVITOR, into the tank;
  then "up to 570 liters an hour, 5 TR, while it cools your home" (footnoted).
- Power: VRF + geysers on two heavy feeds vs AVITOR on one lighter feed (Film 02's bars dropped).
- Drive: Dev's Tesla model, 559k → 50k triangles (gltfpack), SketchUp back-face shells removed, wheels rolling on their
  real axles; the car is already moving, the road streams past, it runs ahead on "For free". New line:
  "In a home like this, Avitor saves up to 400 units of electricity every month! …".
- Roof bank of three machines removed (Dev: one big tank, not several): one bigger AVITOR, one bigger tank,
  a louvre screen rises: "Each one customised to fit the architecture."
- Building types: a tracking shot in three stops along the street instead of a line-up; "One more thing" dropped.
- Render: only the changed ranges (3578–5358, 6237–7835); first half and safe mode/app reused from v12.
