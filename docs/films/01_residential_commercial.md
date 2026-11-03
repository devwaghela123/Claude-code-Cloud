# Film 01: Residential & commercial spaces, "The Twin Test" (concept v4, 3 Nov 2026)

**Production follows the shot script v5: `01_shot_script.md`.** This page keeps the idea and the fairness rules; v4's
errors (one machine per building, roof placement for flats, split ACs instead of VRF, the noise contrast, the old
geyser lines) are fixed there (inspection log #1–5, #14, #22).

Supersedes v1–v3 (git history). ~2:25 (Dev allows up to 2:40), 720p60, 9:16 + 20–30 s cut-downs. Voice: Lily. No humans.
Facts: `HANDOFF.md`, `docs/MACHINE.md` §7. Taste: `docs/TASTE.md`. Full-render cost approved by Dev (3 Nov).

## The idea
Two **identical towers** side by side: flats above, offices and shops below. Same city, same heat, same homes, same
day. The only difference is the system: left, ACs + geysers; right, AVITOR. The film runs a few **fair tests** on
them, in the spirit of the old battery ads (one torch climbs the whole way, the other stops on the second floor). Each
test makes one complex fact obvious without a single hard word. Between the tests, the v3 photoreal **"See the heat
move"** x-ray takes us inside a flat, an office and a villa. Tests ≈ 40% of the film, inside story ≈ 60%.

## Structure and voice-over (~335 words)
| Time | Part | Voice-over | Picture · fact carried |
|---|---|---|---|
| 0:00–0:10 | Two buildings | "Two identical buildings. Same homes. Same offices. Same heat outside. One difference." | Dawn, the twin towers. Labels: "AC + geysers" · "AVITOR". |
| 0:10–0:40 | **Test 1: one day's power** | "Give both the same power for one whole day. The first cools its rooms and throws the heat into the street. Then its geysers burn more power to heat the water. By late afternoon, it has run out. AVITOR keeps the heat it takes out of the rooms, and turns it into hot water. Same comfort, on up to forty percent less power. It lasts all day." | Equal power bars fill. Time-lapse 6 AM → midnight. Left: units hum on every ledge, geysers glow, its bar drains; at ~4:45 PM it greys out and freezes. Right keeps going, calm, to midnight. **Fact: up to 40% less power*** (same budget, 60% of the day vs all of it). |
| 0:40–1:00 | **Test 2: the morning rush** | "Seven in the morning. Everyone wants a hot shower, at once. Here, every geyser has to heat up first. Here, the water is already hot, on every floor, all the way to the top. A five ton AVITOR makes about five hundred and seventy liters of hot water an hour." | Left: geysers glowing one by one, flats waiting. Right: hot water climbs floor by floor to the top, like the torch up the rope. **Fact: 570 L/hr from 5 TR, hot water ready.** |
| 1:00–1:28 | Inside (x-ray) | "Inside, every room gets its own temperature, all at the same time. Cool in the bedroom, warm in the living room when the weather turns, a warm floor underfoot. Downstairs, the offices and the showroom stay cool all day, and the washrooms and the pantry get their hot water from the same machine. And for a villa, it warms the floors, and even the pool." | Photoreal flat → thermal x-ray: heat leaving the rooms, into the shaft, into the tank, out of the shower; the office floor; a short villa tile. **Facts: 16° / 30° / 55°, simultaneous, warm floor, pool.** |
| 1:28–1:48 | **Test 3: putting it in** | "Putting it in is easy on the building. Here, gas lines run to every room, and a machine hangs off every balcony. Here, AVITOR sits in the shaft, or on the roof. Only water flows inside, through your plumbing, and even your old geyser lines." | Split x-ray: left, glowing gas lines in every wall, units on every balcony; right, one unit in the shaft, water along the plumbing, old geyser lines lit, cassettes in the false ceiling, balconies empty. **Facts: no gas indoors, reuses geyser lines, nothing on the balcony.** |
| 1:48–2:04 | **Test 4: a bad day** | "And on a bad day? Here, one failed unit leaves a room without cooling, often fixed from a ledge outside. Here, AVITOR goes into safe mode, keeps the building running, and tells you on your phone. One machine, in one place, reached from inside." | Left: one room turns red and stays red; a ledge 14 floors up. Right: a fault icon, safe mode, the home stays cool; a phone lights up; the shaft door from the corridor. **Facts: safe mode, alerts, easy repair.** |
| 2:04–2:14 | Safety | "No gas in your rooms. No heater on your bathroom wall. Nothing hanging outside your windows. And a leak is only ever a wet patch you can see." | Three quiet frames; one drop on a tile. |
| 2:14–2:25 | Close | "Seven models, from three to twenty tons. A three-year comprehensive warranty on the outdoor unit. Weather changes. AVITOR doesn't." | Both towers at night: left still grey, right glowing; the seven units; end card + footnote. |

## Rules for the tests (so they're honest)
- **Same building, same day, same comfort**; only the system changes. Compare with generic "AC + geysers", never a brand.
- **Test 1's numbers come from the claim itself:** "up to 40% less" means AC + geysers need ~1.67× the power, so on
  AVITOR's daily budget they last ~60% of the day (≈ 4:45 PM of a 6 AM–midnight day). Footnote on screen:
  "*Illustration. Up to 40%; savings depend on how much cooling and hot water you use together."
- **Noise:** never "silent". AVITOR has a compressor and fans too. What's true: one machine, in the shaft, nothing at
  your windows. Sound design does the work: many hums on the left, one distant hum on the right.
- India's ad code (ASCI Chapter IV) allows comparisons that are factual, can be substantiated and don't denigrate.
  → `docs/research/2026-11-03_comparative_ads.md`

## How it's made
Unchanged from v3: Blender EEVEE Next photoreal plates (towers, flat, office, shaft, villa tile), Cycles for two hero
shots, Remotion for the x-ray, the power bars, split-screen, grey-out freezes, labels and the phone alert. The twin
towers are one model rendered in two states, so the tests cost little extra. ~2:25 at 60 fps ≈ 8,700 frames; full
render on Modal L4s in ~8–12 min, roughly US$2.5–5 (approved); report spend each time.

**Teaser made (3 Nov):** `film/out/film01_twin_test_teaser_720p60.mp4`, 11 s, no voice. Test 1 in one shot: 6 AM →
4:48 PM the AC + geysers tower runs out, greys out and freezes in its card; AVITOR runs to midnight, scans to x-ray and
hot water climbs every floor. Built by `film/scenes/twin_test.py` (8 Cycles plates, one per time of day, real Poly Haven
skies from one location + 2 x-ray layers) and `film/tools/twin_comp.py` (time-lapse, heat haze over every split unit,
split cards, x-ray climb, type, sound design). Compute: ~5.5 min plates + ~2 min composite on 4 CPU cores, US$0.
Next proof: the real-to-x-ray transition inside the flat.

## To confirm
- The shaft is reached from inside the building; cassettes sit in a false ceiling.
- Safe mode keeps the building cooling (deck: "one fault never shuts the house").
