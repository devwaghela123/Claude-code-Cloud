# AVITOR for Hotels: the film, v1 (1 Dec 2026, made overnight while Dev slept)

**Delivered 1 Dec: `film/out/AVITOR_for_Hotels_v1_1080p60_web.mp4`, 3:30.6, 1080p, native 60 fps, Lily, −16 LUFS.**
Render: 12,156 frames at 20 spp on L40S. Batches fA and fB ran on forbiddenelon, which went past its free credit; batch pB ran on projetx's December credit. Real money ≈ $2.85.

 Rendered fresh on Modal through the GitHub runner (the cloud session cannot
reach Modal's gRPC). Every shot is its own job, cut into 150–180-frame chunks, so any shot is re-rendered alone.

- Picture: `film/hotel/hotel_film.py` (shot table `SHOTS_FILM`; reuses `hotel_stills.py` builders).
- Modal: `film/tools/modal_hotel_film.py`, started by pushing `render/hotel_jobs/<name>.json`
  (`.github/workflows/hotel-film-modal.yml`); clips land in `render/hotel_film/<name>/`.
- Cut: `film/hotel/hotel_collect.py`, then `film/hotel/hotel_cut.py`. Titles, the grey room, the end card and the
  whole mix are applied in the cut, so wording fixes never need a re-render.
- Voice: `film/hotel/hotel_vo.py` (23 lines, 159.5 s).

## Dev's notes (1 Dec, 03:07) → what changed
| Note | Done |
|---|---|
| Rooms look empty, "not a hotel" | Furnished rooms. The tower's rooms are lit and furnished behind the glass. The gym and kitchen use the furnished standard sets. |
| The cluster of AVITORs looks bad | A roof court with **two AVITORs and two big hot-water tanks**, between two stone risers, under a slatted shade roof. Four clean pipes per unit, all through `mep.py` (check 0). |
| Tank missing | Two big tanks (the 500 L asset scaled 1.35×, ≈1,200 L). Its printed capacity is hidden so it can't contradict the maths. |
| Show the indoor-unit types "unintentionally" | 4-way cassettes (rooms, gym), floor-standing tower (lounge), one-way cassette (lounge ceiling), hi-wall (laundry). None are named. |
| "Standard VRF" → standard cooling system | Voice and titles say "a standard cooling system"; "VRF" is never said. |
| Name the hotel | Five Wrenfield flags (teal, white W) on poles in front of the canopy, plus the existing fascia sign. |
| X-ray floor with a beam | The floor stays solid; a scan beam crosses it and shows the loop glowing red (heating) or blue (cooling). Bath and lounge. |
| No zoom-on-stills | Every shot is a real camera move rendered at 60 fps, and the world moves: fans spin about their own axis, flags wave, the beam sweeps, the safe-mode lamp lights up. |
| Hot-water maths for a bigger machine | See below. |

## Hot-water maths shown on screen (estimates, flagged in the footnote)
- **The 100-key, 55,000 sq ft film hotel:** about 344 TR, so about 18 machines (17 × 20 TR + 1 × 5 TR). Not shown.
- **One 20 TR machine:**
  - 20 TR of cooling is about 70.3 kW.
  - The 5 TR model's measured data is 20 kW of cooling and 6.4 kW of input, giving 26.4 kW of heat, so heat ≈ 1.32 × cooling.
  - So 20 TR gives about 93 kW of heat. Heating water from 15 to 55 °C, that is ≈ **2,000 L/hr**.
  - It is not 4 × 570 = 2,280 L/hr: the "5 TR" model actually cools 5.7 TR.
  - The 570 L/hr check: 26.4 kW × 3600 / (4.186 × 40) = 568 L/hr ✓.
- **Morning rush, 7 to 9 am, two 20 TR machines plus two 1,200 L tanks:**
  - made live: 2 × 2,000 × 2 h = 8,000 L;
  - stored overnight: 2,400 L;
  - total ≈ **10,400 L at 55 °C**.
- **Where those 10,400 L go:**

  | Use | Litres |
  |---|---|
  | About 100 showers (at the keynote's 57 L of 55 °C water per 10-minute shower) | 5,700 |
  | Kitchen dishwash and pot-wash | 1,600 |
  | Laundry pre-heat | 2,000 |
  | Spa and gym | 1,100 |

- **Needs Jivo:** the 20 TR heat output, and the tank sizing. Jivo's sizing software decides both.

## Shot list (seconds)
| # | Shot | s | Voice line | Notes |
|---|---|---|---|---|
| S01 | The Wrenfield, push-in, flags | 8.0 | h01 | |
| S02a / b / c | Cool air: lounge, guest room, gym | 7.0 | h02 | |
| S03a / b / c | Hot water: bath, kitchen pot-wash, laundry | 6.8 | h03 | |
| S04 | Floor heating beam | 4.8 | h04 | |
| S05 | Today: standard outdoor units on the roof | 7.6 | h05 | |
| S06 | Boiler room | 5.0 | h06 | "You pay twice." |
| S07 | Section: copper gas pipes above every bed | 7.8 | h07 | |
| S08 | Stage: a light rises, the fan spins up | 11.0 | h08 | Cards: cooling system / water heater / energy saver, then the wordmark |
| S09 | Roof court reveal, two AVITORs and two tanks | 17.4 | h09 | "One system" cards |
| S10 | Section: only water inside | 13.4 | h10 | |
| S11 | Guest room: cassette, 16 °C | 4.2 | h11 | |
| S12 | Laundry: up to 55 °C | 5.0 | h12 | |
| S13a / b | Court: the hot-water maths | 19.4 | h13 | |
| S14a / b | Winter warm floor (bath) / summer cool floor (lounge) | 10.2 | h14 | |
| S15 | Court at dusk: switches by itself, stores heat | 7.8 | h15 | |
| S16 | Same space: standard cooling system vs AVITOR | 15.0 | h16 | |
| S17 | Hotel, low angle | 5.4 | h17 | Up to 40% less power* |
| S18 | Section | 12.0 | h18 | No gas above any guest; one room greys out |
| S19a / b | Safe-mode lamp / phone alert | 9.6 | h19 | |
| S20 | Open AVITOR on the stage | 5.2 | h20 | |
| S21 | Crane out from the court | 14.0 | h21 | Segments; seven models, 3–20 TR |
| S22 | Hotel at dusk | 6.0 | h22 | 3-year warranty on the outdoor unit* |
| END | End card | 8.0 | h23 | Wordmark, PATENT APPLIED, numbers, address |

## Open items for Dev and Jivo
- **Floor cooling** (S14b) isn't in the facts register. 7 °C water under a floor would condense; floor cooling
  normally runs at about 16–18 °C with a mixing valve. Jivo to confirm, or cut S14b's line.
- **Hotel hot water stored at 55 °C:** hotels expect 60 °C or more for Legionella, so the engineering answer is still needed.
- **20 TR output and tank size** in the maths: estimates (see above).
- **ElevenLabs Starter plan:** check the commercial licence before the film is published.
