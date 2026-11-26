# pipe_kit · v1 (12 Nov 2026)

AVITOR MEP hydronic and condensate pipe distribution kit. Standardized prefabricated modular components and routing conventions for chilled water (`CHW`), hot water (`HW`), condensate drainage, valves, flexible connections, and overhead structural trapeze/clevis supports.

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python assets/standard/pipe_kit/build.py`
Shared library: `assets/standard/pipe_kit/style.py`

## Dimensions (metres in the file)
| component | core / spec | insulation / cladding | jacket OD / radius | source |
|---|---|---|---|---|
| **Chilled Water (CHW)** | 1" UPVC SCH40 (OD 33.4 mm, wall 3.38 mm) | 25 mm nitrile elastomeric foam + 0.5 mm PVC/alum jacket | OD 84.4 mm (R = 0.0422 m) | ASTM D1785 SCH40; BS 5970 / IS 14164 (25 mm anti-condensation insulation) |
| **Hot Water (HW)** | 1" CPVC CTS SDR11 (OD 28.58 mm, wall 2.60 mm) | 25 mm nitrile elastomeric foam + 0.5 mm PVC/alum jacket | OD 79.6 mm (R = 0.0398 m) | ASTM D2846 CTS SDR11; BS 5970 heat loss conservation |
| **Condensate Drain** | 32 mm UPVC solvent-weld (OD 32.0 mm, wall 2.40 mm) | Uninsulated solvent-weld rigid UPVC | OD 32.0 mm (R = 0.0160 m) | BS EN 1455-1 / IS 4985 |
| **Flexible Hose** | 3/4" stainless steel wire braided EPDM hose | Braided stainless jacket with chrome swivel nut | OD 25.0 mm (R = 0.0125 m) | EN 13618 vibration isolation hose |
| **Ball Valve** | 1" full-bore forged brass body, BSP female | Integrated cladding end caps, colour-coded steel lever | 200 mm stub-to-stub, 95 mm handle | MSS SP-110 / BS EN 13547 |
| **Trapeze Hanger** | 41x41 mm slotted galvanised strut channel (Unistrut) | M10 threaded suspension rods, insulated cushion clamps | Width 360 mm, drop up to 1,200 mm | MSS SP-58 / SP-69 |
| **Clevis Hanger** | M10 adjustable clevis hanger with cross bolt | Heavy-gauge galvanised steel yoke | For single insulated pipe run | MSS SP-58 Type 1 |

## Routing Conventions & Radii
- **Bend Radii:**
  - CHW & HW insulated pipe: Centre-line radius $R = 150\text{ mm} \approx 1.8\times\text{OD}$ (real long-radius insulated elbows, never sharp corners).
  - Drain pipe: Centre-line radius $R = 60\text{ mm}$.
  - Braided hose: Dynamic minimum bend radius $R = 90\text{ mm}$.
- **Support Spacing:** Maximum 1.4 m to 1.5 m between hangers (per BS 5970 / MSS SP-58 guidelines).
- **Service Separation:** CHW supply/return pair spaced 150 mm on centres; HW supply/return pair spaced 150 mm on centres.
- **Identification & UV Labeling:**
  - Flow direction arrows and service text repeat every 1.0 m (`LABEL_PERIOD = 1.0`).
  - CHW: Bold signal blue (`#0A4D9E`) with white text `CHW S` / `CHW R`.
  - HW: Bold signal red (`#B5121B`) with white text `HW S` / `HW R`.
  - AOV outputs: Compositor channels `pu` (U coordinate), `pk` (kind cold/hot mask), `pd` (flow direction $+1 / -1$) embedded for motion and x-ray flow VFX.

## Modules in kit
1. `STD_pipe_kit__chw_straight`: 1 m flanged/lap straight chilled water run.
2. `STD_pipe_kit__hw_straight`: 1 m straight hot water run.
3. `STD_pipe_kit__drain_straight`: 1 m socketed solvent weld UPVC drain run.
4. `STD_pipe_kit__chw_elbow90` / `hw_elbow90`: 90° smooth radius elbows with cladding lap collars.
5. `STD_pipe_kit__chw_tee` / `hw_tee`: Equal tee branch with reinforced crotch weld seam.
6. `STD_pipe_kit__chw_ball_valve` / `hw_ball_valve`: Inline 1" isolation ball valve.
7. `STD_pipe_kit__chw_trapeze` / `hw_trapeze`: Pre-assembled dual-pipe trapeze support.
8. `STD_pipe_kit__chw_clevis` / `hw_clevis`: Single-pipe overhead clevis hanger.
9. `STD_pipe_kit__flex_hose`: Braided stainless FCU / cassette connection jumper hose.
10. `STD_pipe_kit__drain_elbow90`: 90° injection molded UPVC elbow with socket stops.

## Materials
- Outer jacket: `jacket_blue` (`#0A4D9E`, rough 0.28, coat 0.3) / `jacket_red` (`#B5121B`, rough 0.28, coat 0.3)
- Inner foam: `insulation_black` (closed-cell nitrile foam, rough 0.85, bump 0.12)
- Pipe cores: `upvc_grey` (`#6B7280`) / `cpvc_cream` (`#E5DECB`)
- Valve & fittings: `brass`, `stainless`, `chrome`, `steel_brushed` (galvanized strut)
- Hose: `stainless_braid` procedural procedural cross-hatch micro-normal

## Sources
- ASTM D1785: Standard Specification for Poly(Vinyl Chloride) (PVC) Plastic Pipe, Schedules 40, 80, and 120.
- ASTM D2846: Standard Specification for Chlorinated Poly(Vinyl Chloride) (CPVC) Plastic Hot- and Cold-Water Distribution Systems.
- BS 5970: Code of practice for thermal insulation of pipework, ductwork and equipment in the temperature range -100 °C to +870 °C.
- MSS SP-58: Pipe Hangers and Supports - Materials, Design, Manufacture, Selection, Application, and Installation.
- IS 14164: Industrial Application and Finishing of Thermal Insulation Materials at Temperatures above -80 °C and up to 750 °C.

