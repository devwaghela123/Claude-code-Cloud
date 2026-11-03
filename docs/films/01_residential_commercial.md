# Film 01: Flats, for the 1,500 sq ft+ homeowner (concept v3, 3 Nov 2026)

Supersedes v1/v2 (git history). ~100 s, 720p60 master (Dev), 9:16 + 20–30 s cut-downs. Voice: Lily. No humans.
Facts: `HANDOFF.md`, `docs/MACHINE.md` §7. Taste: `docs/TASTE.md`.

## Why v1/v2 wouldn't sell a flat
- **Wrong point of view.** A mixed-use building seen from the street is a developer's view. A flat owner has to see
  *his* flat: his bedroom, his bathroom wall, his balcony.
- **Features, not reasons.** "Cools and heats at once" is a spec. What he feels every day is waiting for the geyser,
  the outdoor unit eating his balcony, the hot water running out after two showers, a technician hanging outside
  the 14th floor.
- **Install was an abstract diagram.** He wants to know what happens to *his home*: where the machine goes, what gets
  broken, what's left on the walls.
- **Repair and safety were missing,** and they are what a family actually worries about.
- **Commercial diluted it.** Offices get their own film; this one is only the flat.
- **The keynote's cartoon world can't make a ₹-crore flat look desirable.** It needs photoreal.

## The concept: "See the heat move"
**Photoreal flat + an x-ray layer.** Real interiors make him want it; at the key moments the picture slides into a
**thermal x-ray**, the keynote's clarity, showing where the heat goes: out of the bedrooms, into the shaft, into the
tank, out of the shower. Then back to real. Neither the keynote (all graphics) nor Video 1 (all 3D), but both,
joined by one signature transition.

A 2,000 sq ft, 14th-floor Mumbai flat, one day compressed from 6 AM to midnight, told only through traces of life:
steam on a mirror, an open book, a schoolbag, a cup. The AVITOR stands in the building's **shaft** (Dev).

## Script v3 (~245 words)
| Time | Voice-over | Picture |
|---|---|---|
| 0:00–0:08 | "Six in the morning. The shower is already hot. Nobody switched on a geyser." | Dawn through the window; a rain shower starts, steam rolls, the mirror fogs. Clean bathroom wall: no geyser. |
| 0:08–0:20 | "In most homes, that takes two machines. The AC cools your rooms, while its outdoor unit heats the air outside. Then a geyser burns power to make heat all over again. You pay twice." | Thermal x-ray of the flat next door: outdoor units on the balcony and ledges, heat pouring into the street; a geyser glowing on every bathroom wall. Camera drops past a ledge unit, 14 floors of air below. |
| 0:20–0:36 | "AVITOR is one machine, standing in your building's shaft. It cools your rooms, and instead of heating the air outside, it heats your water. All at the same time." | The shaft door glides open: the AVITOR, big in frame, tank beside it. X-ray: heat drifts out of the bedrooms, into the shaft, into the tank, out of the shower, **all at once**. |
| 0:36–0:50 | "Every room gets its own temperature. Cool in the bedroom, warm in the living room when the weather turns, a warm floor underfoot. Hot water at every tap, the moment you turn it on." | Room by room in one long glide: faint blue air lines from the bedroom cassette (16°), the living-room floor glowing warm in x-ray (30°), the kitchen tap steaming (55°). |
| 0:50–1:02 | "Putting it in is easy on your home. The machine goes in the shaft. Water pipes follow your plumbing, even your old geyser lines, to slim cassettes in the ceiling. No gas lines through your bedrooms. Nothing on your balcony." | X-ray build sequence: unit into the shaft, water lines tracing the existing plumbing routes, cassettes settling into the false ceiling, the geyser lifting off the wall, the balcony emptied and returned to plants and a chair. |
| 1:02–1:16 | "Care is easy too. One machine, in one place, reached from inside the building. If a part ever has a problem, it goes into safe mode, keeps your home running, and tells you on your phone. A three-year comprehensive warranty on the outdoor unit." | The shaft door from the corridor; a phone on a side table lights up with a calm alert; the flat stays cool and lit throughout. |
| 1:16–1:28 | "No gas in your rooms. No heater on your bathroom wall. Nothing hanging outside your windows. Just water. And a leak is only ever a wet patch you can see." | Three quick, quiet frames: bedroom ceiling, bathroom wall, the clean facade from outside; one drop on a floor tile. |
| 1:28–1:40 | "Up to forty percent less power. Seven models, from three to twenty tons. Weather changes. AVITOR doesn't." | Midnight, the city through the window; end card: wordmark, "Patent applied", office numbers, address, *footnote. |

## What a 1,500 sq ft+ owner gets, and where the film says it
| He wants | The film shows | Source |
|---|---|---|
| Comfort | every room its own temperature, at once; warm floor; hot water instantly | deck, HANDOFF |
| Lower bills | up to 40% less power* | locked |
| Space | nothing on the balcony; no geyser on the bathroom wall | Dev (shaft placement, geyser lines reused) |
| Easy install | machine in the shaft, pipes along the plumbing and old geyser lines, cassettes in the false ceiling | Dev |
| Easy repair | one machine, one place, reached from inside the building; safe mode; phone alert; warranty | deck, patent |
| Safety | no gas in the rooms; no heater in the bathroom; nothing outside the windows; leaks are visible water | deck, Dev |

**To confirm (assumed in the script):** the shaft is reached from inside the building (corridor or utility door);
cassettes need a false ceiling, which premium flats have.

## How it's made (decided)
| Layer | Tool | Why |
|---|---|---|
| Photoreal flat, shaft, machine | **Blender 4.2+ EEVEE Next** (ray-traced EEVEE), our accurate AVITOR model | Near-photoreal at ~1–2 s a frame instead of Cycles' ~10 s, so 720p60 stays inside the budget; volumetric steam, glass, warm light |
| Two hero shots (machine macro, steam in light) | Blender Cycles | where only path tracing looks right |
| Thermal x-ray, airflow lines, labels, timers, phone alert | **Remotion** (the keynote toolkit) over the 3D plates, with masks from Blender | exact, re-timeable to the voice, cheap to re-cut |
| Voice | ElevenLabs Lily | same voice as the keynote |
**Rejected:** AI video for main shots (mangles the product, no continuity); Unreal Engine 5 (best realism per frame but a
new pipeline that can't run in the cloud; not worth the risk for this film).

**Render (720p60, 6,000 frames):** EEVEE on Modal L4 GPUs, 20–30 in parallel → ~6–10 min, roughly US$1.5–3; Remotion
layer ~US$0.5. A full render may cross US$2.50, so ask first (CLAUDE.md); tests cost cents. Free alternative: the
friend's RTX 4060 PC overnight. Re-cuts render only the changed shots. Modal is launched from the laptop (blocked here).

**First proof:** two 3-second clips: the shaft door opening on the AVITOR, and the photoreal-to-x-ray transition.
