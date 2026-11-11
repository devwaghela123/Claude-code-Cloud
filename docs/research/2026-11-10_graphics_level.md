# Graphics level: from "low poly" to RDR1-class, free first (10 Nov 2026)

Dev's brief: Film 04's information design is right; the picture is not. Target: at least *Red Dead Redemption 1 on low*
(PS3-era: real textures, shadows, ambient occlusion, atmosphere; not photoreal, not high polycount). Free path first, to see
how it turns out before anything is built. Research only; nothing in Film 04 was changed.

## 1. What is actually wrong (read from the engine, not guessed)
`film/mg/src/f04/Stage04.tsx` already has ACES tone mapping, 2k PCF shadows, GTAO ambient occlusion, bloom, fog, vignette.
The renderer is not the limit. The limit is the **content**: every surface is a flat colour on a box/cylinder
(`MeshStandardMaterial({color})`), there is not one albedo/normal/roughness map in Film 04, the ambient light is a
studio `RoomEnvironment` (not a sky), and there is no clutter (no props, decals, cables, stains, signage). That is the
"2016 game" read. RDR1 itself is low-poly by today's standards; its look is textures + lighting + set dressing.

## 2. The test (zero cost, this session's CPU)
A parallel composition `Film04X` (`film/mg/src/f04x/`, Film 04 untouched) re-skins the built world after `buildWorld`:
CC0 PBR maps from Poly Haven on every big surface (asphalt ground, corrugated-iron cladding and roof, concrete plinths/road,
rusted boiler, concrete office), the sky HDRI `qwantani_dusk_2` for ambient light and reflections (the painted sky dome
stays, so the palette stays), PCF-soft shadows, exposure 1.15, and nine CC0 glTF props by the dock (barrels, jerrycan,
crates, hand truck, storage cart, road barriers, ladder, bins). Same frames, same camera, before/after:
`docs/research/img/2026-11-10_graphics_level_ab.jpg` (bottom row: a Video 1 Cycles frame as the ceiling already in the repo).

Result: the exterior reads as a lit, lived-in yard; the interior gains a real floor and wall. Render time per still on this
CPU: 16 s → 23 s (textures + soft shadows; no new passes). Still left to polish in the test: cladding tint too dark
(the corrugated diffuse is dark; use the original colour with only the normal/roughness maps), interior floor should be
trowelled/epoxy not stained concrete, props don't yet join the fades or the thermal pass (`prepFade`, `userData.heat`).

Assets (all CC0, gitignored under `film/assets/ph` and `film/mg/public/`): textures asphalt_02, concrete_floor_02,
corrugated_iron_02, metal_plate, painted_concrete, rusty_metal_02, concrete_wall_008 (1k); HDRIs industrial_sunset_puresky,
kloofendal_48d_partly_cloudy_puresky, qwantani_dusk_2_puresky (1k); models Barrel_01, metal_jerrycan, hand_truck,
industrial_storage_cart, concrete_road_barrier, ladder_sectioned_01, cardboard_box_01, plastic_crate_01, metal_trash_can
(glTF 1k). Re-fetch: `python3 film/tools/fetch_assets.py` for .blend, or the Poly Haven files API (`/files/<id>`, keys
`Diffuse/nor_gl/Rough/AO`, `hdri`, `gltf`) as `film/mg/src/f04x/upgrade.ts` expects.

## 3. The options, weighed
| | What it is | Look ceiling | Cost / film | Keeps the Remotion timeline, thermal pass, word-synced type? | Verdict |
|---|---|---|---|---|---|
| **A. Same engine, real content** | three.js + PBR maps, HDRI, CC0 glTF props, hero buildings modelled in Blender → glTF, decals | RDR1-low to GTA V-ish raster | ~$2 (Modal CPU, unchanged) | Yes, all of it | **Do first.** The test shows most of the gap closes here. |
| **B. Blender EEVEE Next plates + Remotion type** | raster with screen-space GI, soft shadows, volumetrics, SSR, DoF, motion blur | one notch above A; interiors get bounce light | ~$1–2 (L40S, 1–3 s/frame) | Camera from the timeline via bpy; type composited (Video 1 already did this) | Step two for interiors if A's flat indoor light shows. |
| **C. Blender Cycles** | path tracing (Video 1, Film 01 v9–v11) | above RDR1, photoreal | ~$1–5 (L40S, 64 spp) | Same as B | Already proven; use for hero shots, not whole films (iteration speed). |
| **D. Unreal 5 / Godot 4** | game engines (Lumen GI, Nanite, Megascans; Godot: Movie Maker mode) | best out of the box | free software, needs a GPU workstation (RTX 4060 PC), new pipeline | No; everything rebuilt | Not now: Dev excluded Unreal for main shots (3 Nov); the 4060 PC is a company PC with nothing installed. Revisit only if A+B fall short. |

The default answer ("switch to Unreal/Cycles") is not better here: it throws away the thing Dev just rated ("the
information is so well assembled") - the director, cues on spoken words, the thermal pass, cheap CPU re-cuts - for a look
that the test shows is mostly materials and dressing.

## 4. What A takes to do properly (per film)
1. **Material library** (`world/pbr.ts`, from the test's `upgrade.ts`): 12–15 CC0 sets at 2k, assigned by role (cladding,
   roof, floor, plinth, asphalt, painted steel, stainless, rubber, glass) at build time, not by heuristics after.
2. **Hero buildings as real models**: the shed with purlins, gutters, downpipes, bolted base plates, cable trays, cages,
   signage, worn edges; built in Blender (free) with `film/lib/*` and exported to glTF (Draco) for the engine.
3. **Set dressing**: 30–40 props per world (Poly Haven, Sketchfab CC0 filter, BlenderKit free), decals (oil, tyre marks,
   road paint, drains), cables, puddles with reflections.
4. **Light**: HDRI matched to the scene's hour + 2–3 practical lamps with shadows; keep GTAO; add contact shadows under props.
5. **Camera/post**: depth of field on the hero shots, light motion blur (Remotion `--muted` multi-sample or a post pass),
   film grain, a LUT; fog with height falloff.
6. **Proof** before any full render: two 3-second clips of the hero plant (exterior dusk, interior cut-away) on Modal CPU
   (~$0.10); check frame time with textures at 1080p (memory per tab; 6 tabs/32 GB containers were set for v12).
Estimate: 2–3 working days for Film 04's world; the other films reuse the library.

## 5. Free sources (licences checked)
Poly Haven (CC0: textures, HDRIs, models; API, no key) · ambientCG (CC0 textures) · Sketchfab (filter "CC0"/CC-BY, needs
attribution for CC-BY) · BlenderKit free tier (royalty-free, key in use) · Quixel Megascans on Fab: a free selection exists;
check the per-asset licence before use (not CC0). Everything used goes into `film/CREDITS.md`.
