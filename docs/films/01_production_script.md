# Film 01 · Residential & commercial · Production script v6.1 (4 Nov 2026)

**Status: final for the first production test.** One blocker left for public release: **B1** (is "up to 40% less power"
true against VRF + geysers, or only against split ACs + geysers?). Replaces the twin-tower script v5 (`01_shot_script.md`).

- 2:04 · 16:9 · **720p, 30 fps** (first production) · voice: Lily · no people on screen · type: Figtree (open licence;
  SF Pro's licence only covers Apple-platform mock-ups, so it stays out of public films).
- **The idea in one line:** every AC throws its heat outside. AVITOR puts that heat into your hot water first, so one
  machine and a few water pipes give every room cool air and every tap hot water.
- **Who it's for:** owners and buyers of large Mumbai flats first; developers, architects and consultants second
  (offices, restaurants, hotels at the end).
- **How it should feel:** the Apple way. One idea per scene, slow camera, few words, nothing to read twice. Every
  on-screen line is six words or fewer and stays up at least 2.5 s. Knowledge is kept, not dropped: every claim has a
  fact behind it (tags → `docs/INSPECTION.md`).
- **The set:** one Mumbai 4BHK (about 2,200 sq ft, four bedrooms, four bathrooms) on a high floor. The same flat on both
  sides; only the system changes. Indoor units follow real consultant layouts (`docs/reference/hvac_layouts/`):
  slim one-way cassettes in the bedrooms, a hidden ceiling unit with a long slot grille in the living room, the pipe
  bundle in the corridor ceiling, a drain from every indoor unit (both systems), the machine and its tank in the
  utility corner outside the kitchen.
- **Colour key** (labelled the first time each appears): blue = cold water, orange = hot water, violet = refrigerant gas
  (VRF only; copper read too close to hot-water orange in the proofs), red glow = an electric heater working.
- **Pipes are exact:** every pipe starts and ends on a real connection, is held by a hanger or clamp at least every
  1.5 m, never crosses another pipe, and drains fall towards the bathrooms. A check script blocks the render otherwise.

---

## The film, scene by scene (plain words)

### 1 · Mumbai · 0:00–0:09
**You see:** dusk over the sea. A tall tower; the camera drifts slowly towards one flat high up as its lights come on.
**You read:** "Cool rooms." then "Hot water." (two lines, one after the other).
**You hear:** "Every home needs two things, every day."
**Why:** we name the two needs before we name any machine (rule from 2 Nov: lead with the need).

### 2 · The usual way · 0:09–0:30 (the only VRF scene)
**You see:** the same flat from above with the roof lifted off; the ceiling turns to glass. In the utility corner, a
VRF outdoor unit. Violet gas pipes run through the corridor ceiling and branch to every room's indoor unit. Then four
geysers light up red, one in each bathroom, each on its own power point. A small counter: "1 outdoor unit · 4 geysers".
Then a close-up of the outdoor unit: its fan spins and hot air shimmers out of it.
**You read:** "gas pipes" and "geyser" as small labels (once each); then "Every AC throws its heat outside."
**You hear:** "Usually, that means an air conditioner for the rooms… and a geezer in every bathroom. And every air
conditioner throws its heat outside."
**Why:** it's the honest, ordinary setup, shown as neatly as ours, with no mocking. It sets up the one idea: that heat
is wasted. About 17% of the film.
**Facts:** F13 (gas pipes to every indoor unit), F15 (a geyser is ~2 kW), basic AC physics.

### 3 · The turn · 0:30–0:40
**You see:** the same corner, same camera. A clean wipe: the VRF unit becomes an AVITOR with its hot-water tank
beside it. The tank glows warm orange from the bottom up.
**You read:** "AVITOR keeps it."
**You hear:** "AVITOR puts that heat into your hot water first."
**Why:** the whole product in one sentence. "First" keeps it honest: when the tank is full, the spare heat goes out
like any AC (F10).

### 4 · Headline one: No geysers · 0:40–0:48
**You see:** a bathroom in the VRF flat, the geyser on the wall. Wipe to the same bathroom with AVITOR: a clean wall,
the shower running, a little steam.
**You read (big, alone on screen):** "No geysers."
**You hear:** "No geezers. In any bathroom."
**Facts:** F10, F15.

### 5 · The plumbing, at the machine · 0:48–1:05
**You see:** a slow move around AVITOR's water side. Four connections. Two short pipes go to the tank (the hot loop).
Two go into the home (cold water, out and back). From the tank, hot water goes out to the bathrooms and comes back.
The building's cold supply tops up the tank. Each pipe is labelled once as it lights up.
**You read:** "cold water, to the rooms" · "hot water, to the taps".
**You hear:** "Four water pipes go into your home. Two carry cold water to the rooms. Two carry hot water to every
bathroom. AVITOR keeps its gas outside, in the machine."
**Why:** this is the plumbing story Dev asked for: how the machine connects, in one look.
**Facts:** F6 (gas stays at the machine), drawings (four pipes; hot water has a return).

### 6 · Through the home · 1:05–1:22
**You see:** back to the glass-ceiling view, AVITOR flat. The four pipes draw themselves out of the corner, along the
corridor ceiling in one tidy bundle, teeing off: blue to every room's indoor unit, orange to every bathroom. Then the
camera drops into the corridor ceiling and glides along the bundle: hangers every 1.5 m, insulation, small drains
falling away towards the bathrooms.
**You read:** "No gas work inside your home."
**You hear:** "They run together, through the ceiling. Blue to every room. Orange to every bathroom. No gas work inside
your home: just water pipes, tested with water."
**Facts:** F6, F12, F13 vs F14.

### 7 · Every room · 1:22–1:36
**You see:** a bedroom: the slim cassette in the ceiling, a soft cool shimmer of air. The living room: the long slot
grille. A bathroom: the shower running.
**You read:** "Air at 16 °C" near the cassette · "Water up to 55 °C" at the shower.
**You hear:** "Cool air in every room. Hot water in every bathroom. At the same time, from one machine."
**Facts:** F1, F10, F12.

### 8 · Headline two: Up to 40% less power · 1:36–1:46
**You see:** the flat at night from outside, every window lit, the machine in its corner.
**You read (big, alone on screen):** "Up to 40% less power.*"
Footnote, small, 4 s: "*Compared with a separate AC and geysers. Savings depend on how much cooling and hot water you
use together."
**You hear:** "The heat your AC used to throw away now heats your water. Up to forty percent less power."
**Facts:** F2. **Blocker B1** before any public release.

### 9 · Bigger buildings · 1:46–1:56
**You see:** an office or restaurant roof: four AVITORs side by side, each with its tank, piping in neat parallel runs.
**You read:** "Offices. Restaurants. Hotels."
**You hear:** "Offices, restaurants and hotels run several, side by side."
**Facts:** F8 (one AVITOR per home; bigger buildings run several).

### 10 · Close · 1:56–2:04
**You see:** AVITOR, three-quarter view, the logo catching the light. End card on calm grey.
**You read:** "AVITOR" · "Cool rooms. Hot water. One machine." · "Jivo Smart Climtech" · "3-year comprehensive
warranty on the outdoor unit."
**You hear:** "AVITOR. One machine, for every room and every tap."
**Facts:** F5.

Timing: 9 + 21 + 10 + 8 + 17 + 17 + 14 + 10 + 10 + 8 = 124 s.

---

## Critique of v6.0 (ruthless pass) and what changed in v6.1
| # | Finding (v6.0) | Fix in v6.1 |
|---|---|---|
| 1 | "AVITOR keeps it" in the voice implied it never throws heat out. False when the tank is full (F10). | Voice says "puts that heat into your hot water **first**"; the screen line stays short. |
| 2 | "Rooms at 16 °C": 16 °C is the air leaving the cassette, not the room. | "Air at 16 °C". |
| 3 | Counting pipes backfires: VRF shows 2 gas pipes, AVITOR 4 water pipes, so VRF looks simpler. | No pipe count on the VRF side; AVITOR's point is "only water, no gas work inside", not fewer pipes. |
| 4 | "Like any water pipe" hints that any plumber can install it. Not claimed by Jivo. | Replaced with "just water pipes, tested with water" (F14). |
| 5 | Where does the tank's water come from? Without a cold feed, an engineer spots a missing pipe. | A cold supply pipe from the building tops up the tank. |
| 6 | Drains were missing on both sides (draft 2). | A drain from every indoor unit on both systems, falling 1:100 to the bathrooms. |
| 7 | "Geysers come off the walls" implies retrofitting a VRF flat (not possible yet, F9). | "No geysers. In any bathroom." |
| 8 | Hot-water return shown in the drawings could be read as "instant hot water", which isn't confirmed. | The return is drawn, but no claim about waiting time. |
| 9 | VRF scene drawn messier than ours would be unfair (ASCI). | Same neat routing, hangers and insulation on both sides. |
| 10 | AVITOR blowing no warm air at all implies it never rejects heat. | AVITOR's fan turns gently; no "zero heat" visual claim. |
| 11 | Tank size and tonnage on screen invite checks we can't back for this flat. | No litres or tons stated for the flat; "one machine" only. |
| 12 | Some voice lines repeated the screen text word for word. | The screen carries the claim and the voice the reason, except the two headlines. |
| 13 | SF Pro used for public type: licence risk. | Figtree (OFL). |
| 14 | "40% less power" still waits on B1. | Kept, with the footnote; blocks public release only. |
| 15 | Proof frames: copper gas lines and orange hot water look alike in the plan view. | Gas is violet in the x-ray key. |
| 16 | Proof frames: bathroom tiles read as a cave; bedroom showed no bed; roof sat in a void; tank hid the four connections. | White large-format tiles; new bedroom, roof (city behind) and plumbing cameras. |

## The first production test (≈ $0.50 on Modal)
Small pieces of every scene, at full production quality (Cycles, 720p30): real 3D camera moves for scenes 5, 6
(inside the ceiling) and 10; single frames with slow camera drift, wipes and pipe animations for the rest. The pipes'
draw-in and the water flow come from data the render writes into every pixel (distance along each pipe), so they
animate without rendering every frame. A budget guard stops the GPUs before $0.50.

## Test 001 on Modal (4 Nov): what came back, what's wrong, what's fixed
Result: `render/results/modal/film01_test_001/` (53 s sampler, 720p30, every scene; report.json has seconds and cost).
Spent about **$0.30** of the $0.50 cap (estimate from container seconds at list prices; Modal's usage page is exact).
| Finding | Status |
|---|---|
| "hot water, to the taps" label ran off the top of the frame | fixed (offset, labels clamped inside the frame) |
| Hot pipes read brown on black insulation in the close-ups | fixed (stronger hot tint in real-look shots) |
| Ceiling clip got 51 of 90 frames, so it froze ~1.5 s; plumbing clip 75 of 90 | fixed in the cut (clip scenes last as long as their frames); next run on L40S |
| Frames lived only on the GitHub machine, so a re-cut meant a re-render | fixed: every frame is now kept in the Modal volume `avitor-film01-frames` |
| Tower opener and bedroom are plain next to the rest | open: facade detail, sunset grade, bedroom styling |
| Cool-air wisps under the cassette barely visible | open |
