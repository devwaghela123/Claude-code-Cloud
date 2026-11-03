# Niche films: plan for discussion (not a render brief yet)

Seven ~100-second films, one per buyer, each showing how AVITOR fits *their* building, how it installs compared with a
VRF + geysers, and what they gain. Same promise as every AVITOR piece: understandable without skipping information,
Apple-calm, never a manual. Facts: HANDOFF.md (seven models 3–20 TR). Taste: docs/TASTE.md.

## 1. The insight that should drive the list
AVITOR pays off in proportion to **how much cooling and hot water a building needs at the same time**. The "up to 40%"
footnote says exactly that. So rank niches by simultaneous demand, not by how big the market sounds:

| Rank | Niche | Cooling | Hot water | Why it's strong |
|---|---|---|---|---|
| 1 | Hotels & resorts | every room, 24×7 | showers at 6–9 am, laundry, kitchen, pool | huge both ways, every day |
| 2 | Hospitals | wards, OT, ICU, 24×7 | bathing, laundry, kitchen | 24×7 both ways; "no gas in patient rooms" and safe mode matter most here |
| 3 | Restaurants & commercial kitchens | a kitchen is the hottest room in the building | dishwashing all service | the kitchen *makes* the heat the dishwasher needs |
| 4 | Spas, salons & gyms | treatment rooms, lounges, gym floor | showers, basins, jacuzzi, pool | small units (3–8 TR), owner-buyers, fast decisions |
| 5 | Dairy, food & pharma plants | process chilled water at 7 °C | washdown / CIP pre-heat at up to 55 °C | the purest "both at once", but needs honest limits (below) |
| 6 | Villas & gated communities | every room, warm floors | bathrooms, kitchen, pool | the original story; one AVITOR per villa, plus the clubhouse |
| 7 | Hostels, campuses & defence | dorms, messes | hundreds of showers at the same hour | in the deck; huge peak shower load; diesel savings off-grid |

## 2. Where Dev's list needs a change
- **Hospitals are missing.** They're in the deck and are probably the strongest single case. Add.
- **"Residential and commercial" are two buyers** (comfort and the bill vs running cost and uptime), and plain offices
  need little hot water. Dev kept them together (3 Nov): Film 01 shows mixed-use towers, flats above, offices and shops
  below, so the commercial side shows washrooms and pantries; hot-water-heavy businesses still get their own films.
- **"Townships" overpromises.** The biggest unit is 20 TR, so AVITOR doesn't cool a township from one plant. Frame it as
  villas and gated communities: one AVITOR per villa, one for the clubhouse pool and gym.
- **"Factories" is too broad.** Name the processes where both sides are used: dairy, food, pharma, beverages.
- **Defence and hostels** (barracks, messes, college hostels, PGs) are in the deck and share one story: many showers
  at the same hour plus cooled dorms. Worth one film.
- **Spa & salon** is right; add gyms and wellness clubs to it (same showers + cool floor story).

## 3. Honest limits that shape what we show (so nobody can catch us out)
- **55 °C is the hot-water ceiling.** No steam rooms, no sterilisation, no 60–80 °C laundry. Show showers, basins,
  jacuzzi, pool, kitchen, dishwash pre-heat, laundry pre-heat.
- **7 °C is the chilled-water floor.** Comfort and process cooling, not cold rooms. A dairy chills milk to ~4 °C, so
  AVITOR pre-cools; it doesn't replace the bulk milk chiller. Say "process cooling", not "milk chilling".
- **20 TR is the largest unit.** Big buildings use several units side by side; engineering must confirm this.
- **Legionella:** hotels and hospitals are expected to store hot water at 60 °C or above, or disinfect it periodically.
  A hospital engineer will ask. Engineering's answer needed before the hospital and hotel films.
- **Don't explain the refrigeration cycle; don't mention servicing** (taste guide). Installation is shown, not taught.

## 4. The installation comparison (the new part)
Shown as one building cut open, split down the middle: the left half done the old way, the right half with AVITOR.

| | VRF + geysers (today) | AVITOR |
|---|---|---|
| Outdoors | VRF outdoor units, and geysers or a boiler | one AVITOR (or a row of them for big buildings) |
| Through the building | copper refrigerant lines to every room, brazed on site | water pipes, insulated |
| On site | brazing, pressure test, vacuum, gas charging | plumbing only; refrigerant sealed in the outdoor unit |
| In the rooms | refrigerant gas above every ceiling | only water; a leak is a wet patch you can see |
| Bathrooms | a geyser and a power point in each | hot water from one tank |
| Electrical | AC load plus every geyser | one machine; geyser load gone |

**To confirm with engineering before we script it:** factory-charged and sealed? pipe material (PPR/UPVC, insulated)?
longest pipe run and height? retrofit into a building that already has VRF cassettes? typical install time vs a VRF?
Several units in parallel for big buildings? No numbers go on screen until they answer.

## 5. One spine, seven skins
Every film follows the same ~100-second spine, so the set looks like a family and half the shots are shared:

| Time | Beat | Shared or niche |
|---|---|---|
| 0–10 s | Their world, at its busiest hour (a hotel at 7 am, a kitchen at 9 pm, a spa at 6 pm) | niche |
| 10–25 s | How it runs today: ACs on the facade, geysers or a boiler, two bills, heat thrown into the street | niche |
| 25–45 s | AVITOR: one machine that chills, heats and saves power, all at the same time | shared machine + niche rooms |
| 45–65 s | The install, side by side (§4) | shared sequence, niche building |
| 65–85 s | What it means for them, in their units (showers per hour, covers per service, rooms per unit) | niche |
| 85–100 s | Sizes for them (e.g. spa 3–8 TR, hotel several 16–20 TR) · warranty · "Weather changes. AVITOR doesn't." · contact | shared |

Each master is 16:9; every film also gets a 9:16 cut and a 20–30 s cut-down, because niche targeting runs on Reels,
Shorts and LinkedIn, where 100 seconds is long.

## 6. How to make it (the edge of possible, without the risk)
- **Worlds:** photoreal niche interiors (spa, hotel corridor, dairy floor, hospital ward) from AI images, the same way
  Dev made the brochure photos, moved with image-to-video or 2.5D camera moves. Weeks of Blender work become days.
- **The machine and the install diagrams stay ours:** the accurate AVITOR (our 3D model) and the cut-open building in
  the keynote's 3D world (Remotion + three.js), because AI mangles products and labels.
- **Voice:** Lily (ElevenLabs), the same as the keynote. Needs the paid plan before anything goes public.
- **Render:** the keynote-style parts are cheap CPU renders (~US$2 a film on Modal); the photoreal parts go to the other
  device. Prove the look with two 3-second test clips before any full film (taste guide).

## 7. Order
Dev chose **Residential and commercial spaces** first (2 Nov); concept v4 "The Twin Test" (3 Nov). Plan: `docs/films/01_residential_commercial.md`.
Research: `docs/research/2026-11-02_niche_films.md`.

## 8. Still open
- What the other render device is (GPU, Blender version, any AI-video subscription).
- Engineering answers in §3 and §4.
