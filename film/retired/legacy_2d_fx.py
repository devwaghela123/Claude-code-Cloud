"""RETIRED 2D post-render flow hacks (moved out of active film code on 2026-11-26).

Why retired (see `docs/method/RETIRED_PATTERNS.md` & `docs/reviews/2026-11-26_method_review.md`):
- `heat_haze()` painted a 2D sine wobble + orange tint on top of already-rendered 8-bit frames with no depth occlusion.
- `flow()` drew blurry floating 2D dots along screen-space polylines that ignored real pipe occlusion & lighting.
- `cool_air()` stamped Gaussian-blurred blue ovals over the ceiling cassette regardless of room geometry.

Canonical replacements (ALL in `film/lib/lookdev.py`, evaluated physically in Cycles linear HDR before AgX):
- Cool air      -> `lookdev.add_coanda_airflow()`
- Pipe water    -> `lookdev.pipe_flow_material()` on `film/lib/mep.py` runs (`pu`/`pk`/`pd` AOVs + sub-pixel waves)
- Tap / shower  -> `lookdev.add_water_stream_and_steam()` (`IOR 1.333` refractive stream + backlit rising steam)
"""


def _retired(name):
    raise RuntimeError(
        f"RETIRED FX '{name}()' is banned for all new films (see docs/method/RETIRED_PATTERNS.md). "
        "Use film/lib/lookdev.py physical/AOV flow helpers instead."
    )


def heat_haze(*args, **kwargs):
    return _retired("heat_haze")


def flow(*args, **kwargs):
    return _retired("flow")


def cool_air(*args, **kwargs):
    return _retired("cool_air")
