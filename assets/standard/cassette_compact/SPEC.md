# cassette_compact · v1 (12 Nov 2026, awaiting Dev approval)

4-way compact ceiling cassette for 600 x 600 grid ceilings, chilled-water (AVITOR side). Generic premium design, no
brand marks. Same design language as `cassette_4way` (shared code `_lib/std_indoor.py`, `build_4way`).
Build: `cd /tmp && /home/user/bpyenv/bin/python /home/user/Claude-code-Cloud/assets/standard/cassette_compact/build.py`

## Dimensions
| part | size | source |
|---|---|---|
| body | 575 x 575 x 260 mm, 45° cut corners | Daikin FXZQ-A / FXZA: 575 x 575 x 260 (Fujitsu KVLA 570 x 570 x 245, Haier MRV 570 x 570 x 260) |
| decoration panel | 620 x 620 x 46 mm | Daikin FXZQ-A decoration panel 620 x 620 x 46; Haier PB-620KB; fits a 600 grid (Daikin SkyAir compact brochure) |
| outlets | 4 slots, 384 x 64 mm, 40 mm border | proportions of current compact panels |
| return grille | 380 x 380 mm, bars at 10.5 mm pitch, filter behind | |
| louvres | open 30° (outer edge down) | |
| display | front-left corner (−X, −Y) | |
| water / drain | 3/4" BSP brass CHW IN / CHW OUT, PVC drain Ø26 (pump-lifted), +X side | Daikin FWF-B (2x2 chilled-water cassette, fits the 600 module): 3/4" BSP, VP20 drain |
| hangers | 4 brackets on the cut corners, M10 rods to 200 mm above the body | |

Bounds: 0.670 x 0.671 x 0.511 m (hanger tabs stand 25 mm outside the panel line, above the ceiling).

## Origin, orientation, ports
- Origin: ceiling plane centre; z = 0 = underside of the ceiling tile, panel face at z = −0.046 facing down, body above.
- Front (display corner) towards −Y.
- Ports (local −Z along the pipe, all pointing +X): `PORT_chw_supply_1` (0.3415, −0.03, 0.14) ·
  `PORT_chw_return_1` (0.3415, 0.06, 0.14) · `PORT_drain_1` (0.3375, 0.15, 0.20).
- `internals` empty: coil, headers, turbo fan, drain pan, pump (x-ray only).

## Materials
As `cassette_4way`.

## Stats
Triangles ≈ 24k (budget 80k); exact figure in the build log line `STD cassette_compact`.

## Sources
- Daikin FXZQ-A product table (unit 575 x 575 x 260, panel 620 x 620 x 46) — https://www.daikin.eu/en_us/products/product.table.html/FXZQ-A.html ; FXZA-A — https://www.daikin.eu/en_us/products/product.table.html/FXZA-A.html
- Daikin Australia SkyAir compact cassette brochure (620 panel, 600 grid, 575 body) — https://www.daikin.com.au/sites/default/files/PCSAU2011-Daikin-SkyAir-Compact-Cassette-Brochure_LR.pdf
- Fujitsu AUXG24KVLA 570 x 570 x 245 — https://fujitsu-general.com/uk/products/split/cassette/aueg24kvla.html
- Haier MRV cassette 620 (570 x 570 x 260, PB-620KB) — https://haierhvac.eu/sites/haierhvac-eu/files/2026-01/251204_PF_MRV_Indoor_R410A_Cassette_620-ENG.pdf
- Daikin FWF-D 2x2 chilled-water cassette fits the 600 x 600 module — https://refindustry.com/news/new-items/daikin-release-of-the-new-fwf-d-2-x-2-fancoil-ceiling-mounted-cassette ; FWF-B connections — https://www.manualslib.com/manual/816776/Daikin-Fwf-Bt.html?page=32

## Known gaps
Same as `cassette_4way` (bar grille not micro-perforated; generic connection positions; simplified internals).
