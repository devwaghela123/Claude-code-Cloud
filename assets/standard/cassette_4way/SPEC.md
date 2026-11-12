# cassette_4way · v1 (12 Nov 2026, awaiting Dev approval)

Standard 4-way ceiling cassette, chilled-water (AVITOR side). Generic premium design, no brand marks.
Build: `cd /tmp && /home/user/bpyenv/bin/python /home/user/Claude-code-Cloud/assets/standard/cassette_4way/build.py`
(shared code: `_lib/std_indoor.py`, `build_4way`).

## Dimensions (metres in the file)
| part | size | source |
|---|---|---|
| body | 840 x 840 x 288 mm, 45° cut corners | 840 x 840 is the industry body (Mitsubishi PLA-ZM 840 x 840 x 258/298; Daikin round-flow 840 x 840). 288 = Daikin FWC chilled-water round-flow cassette |
| decoration panel | 950 x 950 x 50 mm | 950 x 950 everywhere (Mitsubishi 40 mm, Samsung WindFree 48 mm, Daikin BYCQ140 50/60 mm); 50 mm chosen |
| outlets | 4 slots, 620 x 94 mm, 55 mm border to the panel edge | layout of current 4-way panels (proportions, not a copy of any one brand) |
| return grille | 600 x 600 mm, fine bars at 11.5 mm pitch, 1.5 mm recess and 2 mm shadow gap; filter behind | typical centre intake grille |
| louvres | 4 motorised flaps, open 30° (outer edge down), pivot pins at both ends | `louvre_deg` in build.py |
| corner covers | 4 caps, seams 12 mm past the slot ends | removable corner pockets for hanger access |
| display | front-left corner (−X, −Y): smoked window, run lamp (green, lit), timer + filter lamps (off), IR receiver | |
| water connections | 3/4" BSP brass, hex + thread, on the +X side, labelled CHW IN / CHW OUT | Daikin FWF-B: 3/4" BSP female water connections |
| condensate drain | white PVC socket Ø26 (VP20), raised (pump-lifted), labelled DRAIN | Daikin FWF-B: drain I.D. 25 / VP20 O.D. 26; built-in drain pump, ~700 mm lift (Daikin ASEAN catalogue); Carrier 42GW: float-switched condensate pump, Ø25 drain |
| hangers | 4 steel brackets on the cut corners, M10 rods to 200 mm above the body (`rod_up`), nuts + washers | |

Bounds: 0.950 x 0.950 x 0.550 m (panel face z = −0.050 to rod tops z = +0.500).

## Origin, orientation, ports
- Origin: ceiling plane centre. z = 0 is the **underside of the ceiling board**: the panel's top flange seats there and its
  face is 50 mm below (z = −0.050), facing down. Real panels stand proud of the ceiling by their height; place the
  root on the ceiling surface and the panel sits correctly. Body, pipes and hangers are above z = 0.
- Front (display corner, the corner nearest a −Y camera) faces −Y.
- Ports (local −Z along the pipe leaving the unit, all pointing +X):
  `PORT_chw_supply_1` (0.474, 0.06, 0.16) · `PORT_chw_return_1` (0.474, 0.16, 0.16) · `PORT_drain_1` (0.47, 0.26, 0.225).
- `internals` empty (child of the root): 4-sided coil, copper headers to the connections, turbo fan + motor, bellmouth,
  drain pan and drain pump, for x-ray / cutaway shots. Hide it for normal shots (it sits inside the opaque casing).

## Materials
Panel frame `white_abs` with rough 0.20 + coat 0.25 (slightly glossier); grille, louvres `white_abs`; slot wells and
plenum `black_plastic`; filter local `ind_filter_mesh`; casing `galvanized`; fittings `brass`; drain `upvc_white`;
hangers `steel_brushed`; display local `ind_smoked_window`, `ind_led_green`, `ind_led_amber_off`.

## Stats
Triangles: see the build log line `STD cassette_4way` (≈ 26k; budget 80k).

## Sources
- Mitsubishi Electric UK, PLA-ZM data: 840 (950) x 840 (950) x 258 / 298 (40) mm — https://library.mitsubishielectric.co.uk/pdf/download_full/4165
- Daikin fan-coil catalogue (EEDEN11-400), FWC-BT/BF round-flow chilled-water cassette 840 x 840 x 288 mm, 26 kg — https://splitsystema48.ru/image/catalog/doc/EEDEN11-400_FanCoilUnits_tcm135-213349.pdf
- Daikin UK decoration panel data sheet (BYCQ140), 950 x 950 — https://www.daikin.co.uk/content/dam/dauk/document-library/data-sheet/ac/controls-and-accessories/New%20Decoration%20Panel%20Data%20sheet.pdf ; NBS FXFQ-B — https://source.thenbs.com/product/fxfq-b-r410a-3x3-cassette/gaaku79CLHncHkEJicPvMQ/pSew5qafuVmiZQvDiYzP5B
- Samsung WindFree 4-way panel 950 x 48 x 950 (PC4NUFMAN), ~15,700 micro-holes — https://samsung-climatesolutions.com/gb/b2b/products/dvm/windfree-4-way-cassette.html
- Daikin FWF-B manual: 3/4" BSP water connections, drain I.D. 25 / VP20 — https://www.manualslib.com/manual/816776/Daikin-Fwf-Bt.html?page=32
- Carrier 42GW hydronic cassette: Ø25 drain, float-switched condensate pump — https://www.alarko-carrier.com.tr/Data/Files/Dokumanlar/brosur/fancoil-carrier-42gw-brs.pdf
- Daikin ASEAN catalogue: built-in drain pump, 700 mm lift — https://www.scribd.com/document/631080723/Catalogue-Daikin-50Hz-Asean
(Figures from search extracts of these pages; the PDFs themselves could not be opened from this session.)

## Known gaps
- Grille is a bar pattern, not a micro-perforated (WindFree-style) face: geometry would blow the budget; can be a
  material variant later.
- Connection positions on the body are generic (side, near a corner), not from one maker's drawing.
- Internals are simplified blocks (readable in x-ray, not engineering-accurate).
- Hanger rods stop 200 mm above the body; films extend or replace them to reach the slab.
