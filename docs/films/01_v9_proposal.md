# Film 01 v9 proposal (5 Nov 2026): rebuild, not re-cut

## Diagnosis
- v8_003 is final_003's plates (same tower, AC box, geyser bathroom, rooftop) re-cut into slide templates. Both share the
  root problems: procedural low-poly assets, flat lighting, no camera life, and info carried by text cards.
- Correction to the v8 review: installation, one-room servicing and leak safety ARE in Dev's Film 01 brief (prompts 7–9).
  The keynote's "no servicing / no tech" rules don't apply to this catered property film. What still breaks the brief:
  the "heat from your rooms" wording (prompt 4), the delta end card, "litres", readability, cheap graphics, the amateur renders.
- Keynote gaps to fix (Dev): a bungalow sets the first impression; bland backgrounds; okay-ish models.

## The differentiator: one Mumbai flat, two systems
The whole film lives in one place: a single high-rise 4BHK, built once at real scale from the consultant drawings.
- The same flat appears twice, split down the middle: VRF + geysers on one side, AVITOR on the other (Dev prompt 1).
- The camera never shows the whole flat small: it dives room by room (bedroom, bathroom, kitchen, corridor ceiling,
  utility deck), so every frame is readable at 1080p.
- Information is Apple-style type set inside the 3D frame, anchored to the thing it names; no rounded cards on gradients.
- Two big visual moments: "No geysers" (every geyser in the VRF half switches off and disappears in one move) and
  "Up to 40% less power" (both halves' meters run side by side; AVITOR's visibly slower), not a bar chart.
- Plumbing is the hero: four pipes leave AVITOR as one bundle in the corridor false ceiling, tee to each cassette and
  toilet, on hangers, insulated; leak = a wet patch you can see vs invisible gas; one cassette's two valves close, that
  room pauses, the rest keep running; on the VRF side one leak greys out every room.
- Opens on the Mumbai skyline and the building (not a bungalow); closes on all building types, then the end card.

## How it's made (budget ≤ $5)
- Hero shots in Blender Cycles (~40 s total, 6–8 shots with eased camera moves): real Poly Haven / BlenderKit furniture and
  materials, HDRI + area lights, AgX, motion blur, DOF; pipes from routes with the named-port pipe check.
- Everything between them in the keynote engine (Remotion + three.js), restyled: layered graded backgrounds, real
  materials, the same flat as a clean 3D model, Lily on word timestamps.
- Estimate: Cycles 1,200 frames 1080p on L40S ≈ $2–2.5; Remotion CPU fan-out ≈ $2. Two-still proof first ($0.50).

## Keep vs rebuild
- Keep: the facts (deck, patent, install pack, drawings), the v8 script's beat order with fixes, the pipe-check method,
  Lily's voice settings, the AVITOR unit model (needs a materials/sticker pass).
- Rebuild: the flat set, every shot, all graphics. No frames from v8 or final_003.

## Open for engineering (before lines go on screen)
1. Factory-charged and sealed? 2. Pipe type and size for a 4BHK? 3. Hot-water return loop at the tap? 4. Retrofit onto
existing VRF routes? 5. Several units in parallel for big buildings.
