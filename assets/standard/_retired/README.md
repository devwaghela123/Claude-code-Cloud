# Retired Standard Kit Assets (`assets/standard/_retired/`)

**Do not load or reference any asset in this folder in new films.** Moved here on **2026-11-26** per `docs/method/RETIRED_PATTERNS.md`.

| Retired asset | Why it failed | Canonical replacement |
|---|---|---|
| `fx_airflow` | Solid neon NURBS streamlines & arrowheads read as a 2017 mobile game diorama (already banned in `docs/TECHNICALS.md` §10). | `film/lib/lookdev.py:add_coanda_airflow()` — restrained anisotropic volumetric cool-air mist (`Anisotropy=0.62`, density ≤ 0.14), zero arrows/tubes. |
| `fx_waterflow` | Standalone neon UV pulse pipes disconnected from real `mep.py` geometry. | `film/lib/lookdev.py:pipe_flow_material()` on real `film/lib/mep.py` runs (driven directly by `flow.U` / `pu` & `pd`, zero AOV edge aliasing) + `add_water_stream_and_steam()` for taps/showers (`IOR 1.333`). |
| `flow_ribbons` | Swept glowing plastic ribbons floating in mid-air. | Same physical replacements in `film/lib/lookdev.py`. |
