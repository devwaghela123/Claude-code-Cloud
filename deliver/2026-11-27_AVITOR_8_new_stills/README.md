# AVITOR: 8 new stills (New Method), 27 Nov 2026

Eight new 1920×1080 stills built by Claude under the new rules (`docs/method/`). None of them repeats the earlier
eight (living, court, bathroom, studio reveal, bungalow pool, bedroom, kitchen, cutaway). All of them were rendered
in one Modal run (projetx), for about **$0.10** real ($0.23 guard estimate).

## What's in this folder
| Path | What |
|---|---|
| `00_contact_sheet.jpg` | All eight on one page, labelled |
| `01_stills_1080p/` | The eight finals, 1920×1080 JPG |
| `02_process/` | Lookdev rounds 1 to 5 (low-res CPU previews, $0) and the last preview of each shot |
| `03_code/stills_nm8.py` | The scene script: builds all eight scenes into one .blend, with one camera per frame |
| `03_code/nm8_stills_v1.json` | The Modal job (8 frames, 64 spp, $1 cap) |
| `03_code/set-proof-modal.yml`, `modal_batch.py` | The GitHub workflow and the Modal renderer that ran it |
| `03_code/library_used_readonly/` | Snapshot of the library it uses (std, archkit, lookdev, mep, preflight, light_check, home_v2, style). **Reference only, never import from here**: the live copies are in the repo paths below. |
| `04_checks/` | Preflight + pipe check + render log, and the final light check on each frame |

## The eight shots
| # | File | Scene | New-method features shown |
|---|---|---|---|
| 1 | `01_study_sunrise.jpg` | Home study, low sun through teak fins | Daylight glass + portal, 1-way slot cassette, cool-air veil |
| 2 | `02_dining_night.jpg` | Dinner table, linear pendant, garden wall lit outside | Warm practicals vs cool night, 4-way cassette, IES downlights |
| 3 | `03_floor_section.jpg` | Layered floor-heating section on a stage | Pipe loop through `mep.py`, hot-flow pulse, clips, manifold, valve |
| 4 | `04_roof_court.jpg` | Rooftop terrace: AVITOR in its own court | 1:1 AVITOR + 500 L tank + four-pipe bundle into the core (0 pipe problems) |
| 5 | `05_laundry_morning.jpg` | Utility room | Washer on the AVITOR hot line (real ports), hot tap with IOR 1.333 water + steam |
| 6 | `06_media_night.jpg` | Media room, sunset film on screen | Screen as light source, sconces, cassette + cool-air veil |
| 7 | `07_foyer_dusk.jpg` | Double-height foyer, floating stair | Tall daylight window, grazing wall wash, globe pendants |
| 8 | `08_roof_plan.jpg` | The roof court from straight above | Plan view: unit, tank, hot (copper) / cold (blue) pipes, long shadows |

## Where things live in the repo
- Scene script: `film/keynote_v2/stills_nm8.py`
- Modal job: `render/sets/nm8_stills_v1.json`
- Raw frames from Modal: `render/results/sets/nm8_stills_v1/f0001…f0008.jpg`
- Contact sheet: `docs/films/img/nm8_stills/00_contact_sheet.jpg`
- Library: `assets/standard/_lib/std.py`, `assets/standard/arch_kit/archkit.py`, `film/lib/lookdev.py`, `film/lib/mep.py`, `film/lib/preflight.py`, `film/tools/light_check.py`
- Decision log line: `docs/DECISIONS.md` (27 Nov)

## How to re-run
- Free local preview (CPU): `python film/keynote_v2/stills_nm8.py --preview 1,2,3 out_dir 480 12`
- Modal render: change anything in `render/sets/nm8_stills_v1.json` and push it to `claude/gallant-mccarthy-u715j8`. The workflow builds the .blend, renders frames 1–8 and pushes them back.

## Reviewer notes (open)
- Shots 1 and 5: the plaster reads brownish, not white (the old "brown" look); shot 1's fins look a bit like bars.
- Shot 4: the sky came out so dark it reads as night, not sunrise.
- Shot 5: the hot tap's water and steam barely show.
- Bug found in the new library: `archkit.wall()` never returns for a wall with no openings (worked around in the script).
