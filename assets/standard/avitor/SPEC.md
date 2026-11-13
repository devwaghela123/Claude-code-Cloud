# avitor: AVITOR outdoor hydronic unit (Standard Kit hero asset) · v1 (draft, awaiting Dev approval)

The central hero unit of the AVITOR system. Cools the indoor spaces and heats water simultaneously with zero gas inside the building.

Build command:
```bash
cd /tmp && /Users/devwaghela/bpyenv/bin/python /Users/devwaghela/JIVO\ DESK/Claude-code-Cloud/assets/standard/avitor/build.py
```

---

## 1. Variants (roots in `avitor.glb` / `avitor.blend`)
| Root | Capacity | Dimensions W × D × H (mm) | Tris | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `STD_avitor__5tr_closed` | 5 TR | 990 × 460 × 1,450 | 83,948 | Primary hero model for exterior shots |
| `STD_avitor__5tr_open` | 5 TR | 990 × 460 × 1,450 | 115,970 | Cutaway / technical reveal of interior loops |
| `STD_avitor__3tr_closed` | 3 TR | 990 × 460 × 1,100 | 73,980 | Residential / compact variant |
| `STD_avitor__8tr_closed` | 8 TR | 1,250 × 460 × 1,820 | 97,604 | Commercial / high-capacity variant |

*Note on bounding box width:* Pipe nozzles and unions on the left (-X) side panel project outward by 85 mm plus insulated line runs, bringing total envelope width to ~1.47–2.13 m.

---

## 2. Real Dimensions & Engineering Sources
- **Pitch Deck (Slide 10) & BOM Specifications (Elevated +14% per Dev review):**
  - 3 TR: 990 W × 460 D × 1,100 H mm (+14.0% height)
  - 5 TR: 990 W × 460 D × 1,450 H mm (+14.17% height)
  - 8 TR: 1,250 W × 460 D × 1,820 H mm (+13.75% height)
- **Internal Component Dimensions (from 5 TR BOM & CAD renders):**
  - Evaporator (Shell & Tube STCO-1-005): Ø140 mm × 660 mm length
  - Condenser (Shell & Tube Penex): Ø140 mm × 660 mm length
  - Water Pumps (Adeleno P1 chilled / P2 hot): Ø110 mm casing, 215 mm height
  - Compressor (Copeland Scroll / GMCC Inverter): Ø160 mm × 410 mm height
  - Axial Fan: Ø472 mm circular aperture (5 TR), 4-blade sickle geometry, behind circular slotted grille
  - Base Skid: Galvanized C-channel rails with neoprene vibration isolation pads and stainless anchor bolts
  - Service Hardware: Dual quarter-turn coin latches on lower access door; recessed lifting pocket handles on side panels

---

## 3. What is Modelled (Dev Corrections Applied)
- **Front Face:**
  - Fan opening situated strictly in the **left half** of the front face, shifted comfortably rightwards towards center (`FX = -0.115` on 5 TR, shifted from `-0.190` so it does not hug the corner post).
  - Grille is a **simple circular flush bezel** with concentric slotted rings. **No wire guard; no fan blades visible from standard camera angles.**
  - AVITOR relief wordmark (0.4 mm proud, from brand SVG; **no delta symbol**) placed cleanly in the upper right.
  - Horizontal seam at 0.45 H dividing upper fan/coil chamber and lower mechanical bay.
  - Dual quarter-turn slotted service coin latches on the lower access door.
  - Neoprene vibration isolators under the base skid rails.
- **Pipes & Fluid Loops:**
  - Realistic filleted pipe bends with true centreline bend radius ($R = 50\text{ mm} = 1.5\times \text{OD}$ long-radius elbows). Zero sharp polyline corners.
  - Insulated chilled water (blue jacket) and hot water (red jacket) lines.
  - Stainless steel braided flexible pump couplings.
  - Refrigerant copper lines (suction, discharge, liquid line, expansion valve block).
  - Pipe clearance verified: minimum clearance between active pipe surfaces is >4.5 mm (no mesh clashes).
- **Back & Coil Side:**
  - Full-width finned air coil with aluminium fins and copper U-bends on back.
  - Protective expanded wire mesh guard over the finned coil.
- **Lower Mechanical Bay (Open Variant):**
  - Shell-and-tube evaporator (teal) and condenser (red).
  - Two Adeleno water circulation pumps (cast iron casing + motor).
  - Hermetic scroll compressor on vibration damping rubber grommets.
  - Electrical control enclosure with DIN rail MCBs and terminal blocks.

---

## 4. Connection Ports
All ports are empties parented to the root, with local -Z pointing along the pipe exit direction:

| Port Empty | Function | Location (5 TR) | Direction | Size |
| :--- | :--- | :--- | :--- | :--- |
| `PORT_chw_supply_1` | Chilled water supply to indoor FCUs | Left (-X), $z = 0.470\text{ m}$ | -X | 1" BSP Union |
| `PORT_chw_return_1` | Chilled water return from FCUs | Left (-X), $z = 0.470\text{ m}$ | -X | 1" BSP Union |
| `PORT_hw_supply_1` | Hot water supply to storage tank | Left (-X), $z = 0.279\text{ m}$ | -X | 1" BSP Union |
| `PORT_hw_return_1` | Hot water return from storage tank | Left (-X), $z = 0.279\text{ m}$ | -X | 1" BSP Union |
| `PORT_drain_1` | Condensate drain nipple | Rear-right base pan | -Z | Ø18 mm hose |

---

## 5. Materials
- **Cabinet:** `std.powder_coat` (#D6D3CB warm grey powder coat with micro-roughness).
- **Grille:** `avitor_grille` (#CFCCC4 satin warm grey).
- **Internal Vessels:** `avitor_hx_teal` (Evaporator) & `avitor_hx_red` (Condenser).
- **Pumps:** `avitor_pump_casing` (#3E4A57) & `steel_brushed`.
- **Insulated Jackets:** `jacket_blue` (Chilled water) & `jacket_red` (Hot water).
- **Base Skid:** `galvanized` hot-dip spangle metal.

## v3 branding (13 Nov, Dev: "the machine doesn't have the AVITOR logo, no branding")
- The old 3D wordmark was single-colour dark grey at 15% of the width, so it disappeared on screen.
- It's replaced by the **full-colour wordmark decal** from `materials/08_brand/logos_black/AVITOR-wordmark-R-black.svg`
  (black letters, red/blue bar, SMART HYDRONIC SYSTEM, ®), rendered to `tex/avitor_wordmark_color.png`:
  - **large, 56% of the width, centred on the lower front door** (closed variants);
  - small, 24% of the width, at the top right of the fan panel (all variants).
- No delta symbol.

## v4 (13 Nov): rebuilt to Jivo's deck renders (`materials/03_deck_images/image-11-1.jpg`, `image-4-1.jpg`)
Dev: "it looks like a normal AC unit with a rectangle block below it… there needs to be the delta logo… the grille is
just a flat thing".
- **Fan guard:** black, domed 28 mm proud of the panel. Concentric round-wire rings, an X of four spokes, a hub cap and
  a rim, on a dark bezel. The fan blades are visible behind it, as on the deck renders. This replaces the flat light
  slotted disc; Dev's newer instruction wins over the 12 Nov "no fan visible" note.
- **Delta logo** in full colour at the top right of the fan panel (as on the deck renders). This is a Dev override of
  the "no delta symbol" rule, for the machine itself. The full-colour wordmark is on the lower door (44% of the width).
- **Details:**
  - pressed intake vent slots beside the fan;
  - a weatherproof electrical junction box with lid screws, gland and a conduit into the side panel, above the pipe
    nozzles.
- **Viewer files:** `avitor_5tr_closed.glb`, `avitor_5tr_open.glb` (single units, origin at the floor). `avitor.glb`
  has all variants.
