# Canonical IES Photometric Profiles (`assets/standard/_lib/ies/`)

All architectural downlights and exterior wall sconces use these LM-63-1995 IES profiles via `film/lib/lookdev.py:add_recessed_downlight()` (never bare Cycles `SPOT` circles or giant invisible ceiling `AREA` slabs).

| File | Beam half-angle | Peak intensity | Use |
|---|---|---|---|
| `downlight_36deg.ies` | 22° (36° full cone) | 1000.0 cd at 0° | Accent spots (art walls, shower backlight, task islands) |
| `downlight_55deg.ies` | 34° (55° full cone) | 1000.0 cd at 0° | General ceiling & soffit architectural pools |
| `sconce_updown.ies` | 28° down + 0.72 up lobe | 1000.0 cd at 0° | Exterior courtyard / facade architectural wall washers |

## Calibration formula (verified in Blender 4.2 & 5.2 Cycles)
Cycles' `ShaderNodeTexIES` multiplies the raw candela value in the `.ies` file directly into `Emission.Strength`. Because these LM-63 files peak at `1000 cd`, plugging `Strength = 1.0` multiplies `Point.energy` by `1000×` and instantly blows the frame to pure RGB 255.

Setting `ies.inputs["Strength"].default_value = 2.5 / PEAK_CD` (= `0.0025` for `PEAK_CD = 1000.0`) normalizes peak candela to `2.5`, so `Point.energy` reads directly in intuitive architectural lamp-wattage equivalents (`30–140 W` indoor pools, `100–280 W` accent/shower backlights). Verified by unit test in `film/lib/lookdev.py:verify_ies_calibration()`.
