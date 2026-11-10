# Review: "Jivo SCS Pitch Pack" (Smeet, customer / dealer / investor), 10 Nov 2026

Checked against the repo's sources: `HANDOFF.md` locked facts, `docs/MACHINE.md`, the 12 Oct deck, the patent spec,
the two 5 TR BOMs, `docs/research/2026-11-02_niche_films.md`, the contact site and cards.

## The real problem
Every audience is blocked by the same missing thing: **measured proof** (COP, kWh saved, payback on a real site).
The pack hides that from customers and dealers ("made in Gujarat", "AI learns", "15-point safety") and admits it to
investors ("proof points to add: prototype test data"). One forwarded PDF exposes the gap to everyone.
Goal = first 3–5 paid, metered pilot sites with heavy cooling + hot-water demand. Their data then feeds all three pitches.

## Fatal (fix before anything goes out)
1. **No AVITOR anywhere.** Branded "JIVO SCS". Rule: the product is AVITOR®; don't name JIVO on marketing. Films, brochure, keynote, stickers all say AVITOR → the buyer can't connect the pitch to anything they've seen.
2. **"Smart Comfort Solutions" is not the company name** (Jivo Smart *Climtech* Solutions Pvt Ltd). An investor checks MCA and finds a mismatch.
3. **"Hybrid VRF, evolved" / "VRF-type".** Hybrid VRF (HVRF) is **Mitsubishi Electric's** product name. We sell *against* VRF ("the energy a standard VRF throws away"; "no gas inside your home"). Result: we sound like a Mitsubishi copy, invite a head-to-head with no test data, and risk a trademark problem.
4. **The strongest facts are missing:** up to 40% less power* · 570 L/hr hot water (5 TR) · 16 / 7 / 55 °C · only water inside the home, no gas · 3-year warranty · patent applied · seven models 3–20 TR · "stops you paying twice". It sells inverter / AI / IoT instead, which every AC brand claims.
5. **Wrong email:** `smeet@jivoscs.com` in the pitch; card and contact site say `smeetdharamshi@jivoscs.com`. Leads go nowhere if `smeet@` isn't set up.
6. **Three audiences in one file.** A customer forwarded this sees "no prototype test data". A dealer sees the investor gaps. Split into three files.
7. **Internal note left in:** "Items shown as [bracketed gold text] need your figures before this goes out." Plus 15 empty brackets.

## Claims that break under one question
| Claim | Problem | What it leads to |
|---|---|---|
| Cooling, heating, hot water **and air purification at the same time** | Purifier is only an "embodiment" in the patent; not in either BOM or the deck. Room heating and room cooling can't run at once on one chilled-water loop; the patent switches modes. "At the same time" is true only for cooling + hot water. | Misleading-ad complaint (ASCI / CCPA); the first buyer who asks for warm and cool rooms at once is lost. |
| "Four machines, **four power bills**" | One house has one power bill. | A sharp buyer laughs, and every later claim is doubted. |
| "**Less outdoor space**" | A hot-water tank sits next to the machine (we draw it at 0.9× the machine's height). Geysers live in bathrooms, not outside. | The site visit shows more equipment outside, not less. Say "no geysers on your walls". |
| "Built for India, **230 V / 50 Hz**" | The 30 Apr BOM has 3-phase fans and a Copeland ZW-61 compressor (I believe 3-phase; confirm). 8–20 TR will be 3-phase. | Sold into a single-phase home, then the install stalls. Confirm per model. |
| "**Made in Gujarat**" | The partner is only "identified" and the NDA is "in process" (the pack's own investor page). | A false origin claim in front of customers; a customer who checks knows it's false. |
| "**15-point safety architecture**" | Nowhere in the patent, deck or BOM. | "Name the 15." Silence. |
| "**AI learns your usage**, flags faults **before** a breakdown" | The controller is a PLC (ANIO 30D). The patent's "AI" is AQI monitoring. The deck promises phone alerts + safe mode, not prediction. The app is "in development". | You're promising software that doesn't exist. Use "phone alerts, safe mode, not breakdown". |
| "**Inverter** efficiency" | The 3 Apr BOM offered an inverter compressor; the 30 Apr build uses a Copeland ZW-61 (fixed-speed scroll, as far as I know). | A technical buyer opens the box: credibility gone. |
| Indoor units "cassette, ducted, wall-mount **or fan coil**" | Cassette, ducted and wall-mount *are* fan coils. | Reads as not knowing the product. |
| "Every building that needs cooling also needs hot water" | False (offices, retail, data centres). The 40% depends on using both together (the deck's own footnote). | Wrong customers, savings that never show up, warranty fights. |
| "Heater for winter" | Mumbai premium buyers don't own one. | Fine for Delhi / North only. |

## Dealer pitch
- **"Your VRF crew can install it, no new trade."** The building side is water: pressure test, flushing, air purging, insulation, CPVC/PPR hot lines, plus refrigerant work at the machine. VRF crews braze copper. → Botched water-side installs, leaks, callbacks under *our* brand. Promise Jivo training + a Jivo engineer on the first 3 jobs.
- **Missed the dealer's real money:** no brazing in ceilings, no nitrogen test of an indoor gas network, and a leak is a visible wet patch, not lost gas. That means fewer callbacks and a cheaper install crew. Say that.
- **"If it doesn't earn more than VRF, you lost nothing."** False. The dealer puts their customer relationship on an unproven product. A real guarantee: company-backed warranty, spares SLA, demo-unit buy-back, Jivo on site for the first installs.
- **All the terms are blank**, even ones we know (warranty = 3 years, outdoor unit). No price, lead time, stock or credit. Dealers decide on exactly these. Without them it's a brochure.
- **"Limited partners per territory"** is scarcity with nothing to deliver yet. Dealers have heard it a hundred times.
- **Missing assets:** Jivo's own sizing calculator, the films, the brochure, the deck's COP table. Those win jobs.

## Investor pitch
- **No competition.** An investor googles "Hybrid VRF" and finds Mitsubishi and Daikin VRV-HR + hydrobox in 30 seconds. "Deep-tech / new category" then looks naive. The honest edge: for India, cooling + hot water *at once*, only water in the building, patent applied, at an Indian price.
- **Patent left as a placeholder,** but the complete spec is filed. That's the biggest asset, hidden.
- **"BOMs costed 3 to 8 TR"**, but the range is seven models, 3–20 TR. The repo has only 5 TR BOMs, and they conflict (₹3.29–3.75 L vs ₹2.49 L, inverter vs fixed compressor, a ₹80,000 controller typo). → Diligence finds two different machines.
- **No price, gross margin, market size, LOIs, milestones, team names or amount.** An ask of "[₹ __]" isn't an ask.
- **IP leak risk:** design shared with an Ahmedabad partner while the NDA is "in process". Sign first, then say "signed".
- **Refrigerant:** R407C / R410A are HFCs under the Kigali phase-down. Expect the question and have a low-GWP path ready.
- **"AMC on every unit"** is an assumption, and AMC uptake in Indian residential is low. Say "target" and show the plan.
- **Team:** "backed by HVAC contracting experience" with no names. Name the people and roles. An independent technical lead also helps with governance questions.

## What works (keep it)
"Pays twice" problem · "the heat your AC throws outside heats your water" (matches Dev's rule) · customer close with sizing + running-cost comparison · dealer close "give us one live enquiry, we size, quote and close it with you" · asset-light + dealer-led model.

## What a top closer would do instead
1. **One offer, not three pitches:** a "Founding Site" programme. 5–10 sites with heavy simultaneous cooling + hot water (hotels, hospitals, spas, gyms, hostels, premium 4BHK+), honest pilot pricing, energy metering from day one, published results.
2. Lead every pitch with numbers already in the deck (TER 7+, 570 L/hr, 40%*), all labelled as design figures until metered.
3. Dealer: the first installs are done *with* Jivo; terms filled in; a real guarantee.
4. Investor: the money buys proof (test lab + 5 metered pilots). Milestones + competition + patent + unit economics.

## Update: it's a verbal pitch (Smeet's prep notes, not a handout)
- Dropped: "three audiences in one file" and "internal note left in" (nobody sees the file).
- Brackets = numbers Smeet must know cold; a blank in the room reads as unprepared. Spoken claims are on the record.
- Added: say AVITOR, plain words instead of "hybrid inverter thermal system", a 60-second investor spine, and a 13-question Q&A sheet
  (answers from repo facts only + what to find out before the meeting). Full version: the Claude doc "AVITOR Pitch Pack Review".
