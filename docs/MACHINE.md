# The AVITOR machine, from simple to deep

Sources: the patent spec (`materials/04_patent/COMPLETE_SPEC_JIVO_SMART_CLIMETECH.docx`), the two 5 TR BOMs
(`materials/09_bom_and_loads/`), the pitch deck (`materials/01_decks/`), and the lessons taught to Dev in chat.
Locked marketing facts are in `HANDOFF.md`; anything below marked *estimate* is ours, not Jivo's.

## 1. One line
One outdoor machine that cools the home and heats the water **at the same time**. The heat it pulls out of the rooms
becomes the hot water, instead of being thrown into the street. Up to 40% less power than a separate AC + geyser.

## 2. The five parts (how Dev learned it)
1. **What sits where.** One box outside. Inside it, three loops that never mix:
   - **gas loop** (refrigerant, sealed, never leaves the box): evaporator → compressor → condenser → expansion valve → back;
   - **cold water loop** (pump P1): box → indoor units (fan coils) in each room → back. Leaves at **7 °C**, returns ~12 °C;
   - **hot water loop** (pump P2): tank bottom → condenser → tank, up to **55 °C**.
   Diagrams: `docs/img/avitor_part1_layout.png`, `docs/img/avitor_condenser_explained.png`, `docs/img/avitor_how_heat_moves.png`. The gas is "the delivery van".
2. **Cold side (evaporator).** Low pressure (~5 bar) makes the refrigerant boil at ~2 °C, colder than the 12 °C water, so
   heat flows from the water into the gas. Boiling soaks up heat (like sweat). Water comes out at 7 °C.
3. **Compressor (the engine).** That gas is only ~5–10 °C; it can't heat 55 °C water (heat only flows hot → cold).
   Squeezing it (like a diesel engine squeezing air) lifts it to ~80 °C. Same heat, made hotter, plus the motor's work.
4. **Hot side (condenser).** At ~16 bar (R134a) the gas condenses at ~58 °C and hands its heat to the tank water → up to 55 °C.
   That's why 55 °C is the ceiling. Then the **expansion valve** (a tiny orifice / EEV) drops it back to 5 bar and 2 °C.
5. **The brain.** A PLC (ANIO 30D controller) + 6 solenoid valves (SV-1…SV-6) + temperature/pressure sensors decide
   which heat exchanger is condenser and which is evaporator, minute by minute. (Modes in §4.)

Key ideas that unlocked it for Dev:
- **Pressure sets the boiling point** (pressure cooker: 1 bar → water boils at 100 °C, ~2 bar → ~120 °C). Bar = pressure; air around us = 1 bar, a tyre ≈ 2 bar.
- **Heat exchanger** = two fluids side by side with a copper wall; heat crosses, fluids never touch (hot milk vessel in a basin of cold water; car radiator).
- The **compressor is a heat pump that lifts heat uphill**, like a water pump lifting water to an overhead tank.
- Heat balance, 5 TR: ~17.6 kW taken from the chilled water + ~5–6 kW compressor work (*estimate*) ≈ 23 kW into hot water —
  enough for ~570 L/hr from ~20 to 55 °C. About 75% of the hot water's heat is heat the house was getting rid of anyway.
- A normal split AC runs the same cycle, but its gas goes through copper pipes into your rooms and its hot side dumps
  heat into the air. In AVITOR the gas stays in the box; only **water** goes into the house (UPVC pipes, no gas indoors).
- **The tank is a heat battery:** stores hot water, prevents short cycling; hot water rises to the top (stratification).

## 3. Parts list (5 TR), from the BOMs
| Part | 3 Apr 2026 sheet | 30 Apr 2026 sheet |
|---|---|---|
| Compressor | GMCC/Mitsubishi inverter ₹90,000 **or** Emerson ZBW-38 ₹43,950 | Copeland ZW-61 ₹42,000 |
| Air coil | 30×30×4R, 7 mm inner-grooved, 10–12 FPI | CC 35×40×3R ₹27,708 |
| Condenser (shell & tube) | Penex ₹27,000 | ₹29,500 |
| Evaporator (shell & tube) | STCO-1-005 ₹27,500 | ₹27,500 |
| Expansion | Danfoss ETS 6-25 EEV + EKE1A superheat controller + AKS 32R + sensor | TX-02 ₹2,250 + Orifice No. 6 (mechanical TXV) |
| Solenoid valves | Danfoss EVR10 ×5 + EVR 1-1/8" ×1, 6 coils | EVR10 ×5 + EVR16 5/8" ×1 |
| Fans | Hicool 4D-450 ×2 (9,000 m³/h at 50 Pa) | 400S 3-phase ×2 |
| Protection | HP auto/manual + LP switches | KP15 pressure switch |
| Pumps | Adeleno ×2 | — |
| Expansion tanks | FKR-618 9 L ×3 | — |
| Receiver | 6 L liquid receiver | — |
| Tank | — | SS 30 L (₹0) |
| Refrigerant | R410A 4 kg | R407C 5 kg |
| Controller | ANIO 30D ₹80,000 (likely ₹8,000 typo) | ANIO 30D ₹8,500 |
| Total | ₹3,74,532 (G col) / ₹3,29,082 (K col), 500 nos; electricals ₹0 | ₹2,49,143, 500 qty |
**Current (Dev, 5 Dec): inverter compressor; rated figures proven in Jivo's Mumbai tests over the last 2–3 months.**
Compressor + 3 heat exchangers + pumps ≈ ₹1.69 lakh (68%) of the 30 Apr build. "We bought the parts; the invention is the system."

Refrigerants: R410A (higher pressure, common in modern ACs) vs R407C (older blend, lower pressure, glide). Both HFCs under phase-down.
**Current (Dev, 14 Nov): AVITOR uses R134a.** This supersedes the R410A (tech sheet) and R407C (30 Apr BOM) above.
R134a is a single-component HFC, lower pressure than R410A, widely used in heat-pump water heaters and chillers.
At ~58 °C condensing it runs at about 16 bar, not ~25 bar.

## 4. Modes (patent: "air-source load balancing")
- **Simultaneous heating + cooling:** evaporator (7) makes chilled water, condenser (5) makes hot water. SV1 open, SV2 closed.
- **Cooling continuation** (hot tank full first): PLC closes SV1, opens SV2 → the **finned air coil (4) + fans become the
  condenser**; spare heat goes to the air, like a normal AC.
- **Heating continuation** (rooms cool, still need hot water): liquid feed to the evaporator stops; the **air coil becomes the
  evaporator** and pulls heat from outside air (heat-pump mode; cold air is dumped outside).
- **Winter:** warm air up to 30 °C to the rooms (marketing fact).
- Also in the patent: liquid receiver for charge redistribution, safe mode / self-diagnostics and alarms (fault flowchart,
  Fig. 4), AQI monitoring, IoT remote monitoring.
- **Open flag:** the patent's valve manifold *includes a 4-way reversing valve*; **neither BOM lists one**. Check with engineering
  whether the BOM is missing it or the build achieves the modes with solenoids only.

## 5. The home side
Hydronic fan coil units (copper/aluminium coil, water inside) in each room; a valve per unit lets a room be shut off.
Cool air leaves the indoor coil at ~16 °C. UPVC/insulated pipes carry water, not gas.
Bill impact reference: `materials/09_bom_and_loads/4BHK_electrical_load.xlsx` (connected 31.58 kW, max demand 17.07 kW;
ACs 9.5 kW connected; 4 geysers 8 kW) — the geysers' 8 kW is what AVITOR's recovered heat replaces.

## 6. Product range and claims
Seven models 3–20 TR (3, 5, 8, 10, 12, 16, 20) — corrected by Dev on 2 Nov 2026. 16 / 30 / 7 / 55 °C. 570 L/hr hot water from 5 TR. Up to 40% less power vs AC + geyser.
3-year warranty on the outdoor unit. Patent applied (Form 2 complete spec, "Hydronic chiller system and control method for
simultaneous heating and cooling"). Segments in the keynote: bungalows, penthouses, row houses, hotels, hospitals (VO also:
offices, industry, defence).

## 7. Installation and sizing (Dev, 2 Nov 2026)
- **Gas:** refrigerant is handled **on site at the machine** (not fully preloaded), but it never leaves the outdoor unit:
  only water goes into the building. Never say "arrives sealed" or "no gas work on site".
- **Pipes in the home:** UPVC, concealed and protected (not exposed). The **indoor units are copper inside**: the cassette's
  coil is copper tubes with aluminium fins, with water (not gas) flowing through it.
  *Check:* UPVC is a cold-water pipe in Indian practice (rated ~45–60 °C); hot-water lines are normally CPVC (IS 15778,
  up to ~82–93 °C). For 55 °C hot water, confirm the hot-water lines are CPVC (or PPR), not UPVC.
- **Bigger buildings:** several units can run side by side, but the 16 and 20 TR models exist so fewer machines are needed.
- **Hot-water storage:** one large tank or several smaller ones; sized by usage and the machine's tonnage, customisable
  per owner, using **Jivo's own sizing calculator software**.
- **Retrofit into a building with VRF:** not possible yet; in development. Don't claim it.
- **Flats:** the outdoor unit goes in the building's **shaft area** (Dev, 3 Nov).
- **Existing homes:** AVITOR can feed the existing geyser lines, so the geysers come off the walls.
- **Pipe materials:** don't name them in films; if asked, follow the installation documents (CPVC/PPR for hot water is the Indian norm).
