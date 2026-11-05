# Where the outdoor unit lives in a premium high-rise flat (5 Nov 2026), for Film 01

Dev (5 Nov): good high-rise 4BHKs have a dedicated HVAC shaft for machines like ours; AVITOR does not sit on the balcony.

- **Dedicated space, not the façade or the balcony.** Indian society guidelines send outdoor units to the space the
  building provides first: a pre-allocated AC ledge, a utility balcony or a shared service shaft; open façades and
  sunshades are often barred. [NoBrokerHood: AC installation guidelines](https://www.nobrokerhood.com/blog/ac-installation-guidelines/)
  (search snippet; the page itself was blocked from this session).
- **Why:** a unit hung outside a 23rd-floor balcony went viral in April 2026 after a technician refused to service it.
  [Navbharat Live](https://navbharatlive.com/viral/viral-video-ac-outdoor-unit-installed-dangerously-on-23rd-floor-technician-refuses-service-1708848.html)
- **Hard numbers we built to:** Hong Kong Buildings Department, *Guidelines for Design and Safety Provisions for the AC
  Platforms* (Dec 2016):
  - access from inside the unit or a common area through a maintenance door, at least 500 × 900 mm;
  - working space at least 400 mm in front of or behind the unit and 300 mm at each side;
  - a ventilation gap of at least 100 mm to the screen;
  - screens no more than 50 mm thick, at least 70 % open in elevation, in operable panels.

  [BD circular CL_GDASP2016e](https://www.bd.gov.hk/doc/en/resources/codes-and-references/practice-notes-and-circular-letters/circular/CL_GDASP2016e.pdf)
- **Per-flat plant rooms** take in condenser air through a louvre on one external wall and discharge it through another.
  Hong Kong practice favours re-entrants and light wells for looks. (CityU / IIR abstracts; also `2026-11-03_vrf_shafts.md`)
- **Louvre blades:** keep the tilt under about 15° so the discharge isn't blocked (LG outdoor-unit cabin manual).
- **Dev's site photo (3 Nov):** a unit on a concrete ledge in a recess, black insulated pipes, white drain pipes and a
  slatted screen. Stacked units heat their own shaft, so the screen must breathe (`2026-11-03_vrf_shafts.md`).

**What the set does (`film/scenes/film01_v9_flat.py`):**
- **The shaft:** a corner HVAC shaft beside the balcony, with full-height anodised louvres on both outside faces
  (12° blades, 120 mm pitch, about 80 % open).
- **The unit:** its fan faces the east louvres with a 100 mm gap, the working space behind it is 0.6 m, and the tank
  stands at the south end.
- **Fittings:** a concrete floor with a trap, the stack's UPVC drain riser, an isolator and an LED batten.
- **Access:** a flush charcoal service door from the balcony.
- **The pipes:** the four water pipes rise in the shaft and pass through UPVC sleeves into the living-room ceiling.

**Not verified:** no Mumbai project drawing or photo of an ODU shaft was reachable from this session (image hosts blocked
or rate-limited). Swap in Dev's site photos if the proportions look off.
