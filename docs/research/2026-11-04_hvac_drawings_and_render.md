# 2026-11-04 · Two real HVAC layouts, pro Blender method, Modal cost

Source: two consultant HVAC layouts for one Mumbai high-rise duplex (lower + upper level), shared by Dev on 4 Nov:
one "chiller" (AVITOR-type: chilled water + hot water) option, one Mitsubishi VRF option. **Read for piping and sizing
only; the home's layout, client and consultant are not used in any film.** PDFs: `docs/reference/hvac_layouts/` (private repo, Dev).

## What the drawings show
**AVITOR-type (chiller) option**
- One 8 TR outdoor unit per level, in the same corner of the outdoor deck/utility; a **200 L hot-water tank** beside it.
- **Four pipes** leave the machine: chilled-water supply + return (green) and hot-water supply + return (red/cyan).
  They travel as **one tidy bundle** along the facade and corridor ceilings, parallel, never crossing, then tee off:
  chilled water to every indoor unit, hot water to every toilet (6 toilets).
- Hot water has a **return line** = a recirculating loop (needs Dev's confirmation before the film says "hot at the tap at once").
- Indoor units: **1-way linear cassettes** (1.5 / 2.0 / 2.5 TR) in bedrooms and kitchen; **ducted fan-coils**
  (3.0 TR, 1,200 CFM) hidden in the corridor false ceiling, feeding long linear slot grilles in living/dining.
- Catalogue sizes on the sheet: 2.0–2.5 TR cassette body 1600 × 600 × 235 mm, panel 1780 × 660 × 42, ceiling
  cut-out 1730 × 630, trap door 600 × 600; 1.0–1.5 TR body 1054 × 425 × 169, panel 1180 × 465 × 25, trap door 600 × 450.

**VRF option**
- Outdoor units in the **same corner**: 16 HP (1220 × 740 × 1650 mm) lower level, 12 HP (920 × 740 × 1650) upper.
- One refrigerant route per level (drawn as one line = liquid + gas pair) with **branch joints** at every indoor unit.
- Indoor units: ducted units 1100 × 732 × 250 (trap door 1500 × 1100) and 1400 × 732 × 250, plus 1-way cassettes;
  separate fresh-air/exhaust units. **No hot water at all** → each toilet needs its own geyser and power point.
- Both options need **condensate drains** from every indoor unit (fair: AVITOR's cassettes drip too).
- Capacities differ between the two designs (VRF ≈ 22 TR nominal vs 2 × 8 TR); this is not a like-for-like sizing
  study, so **the film must not claim AVITOR needs less capacity** from these sheets.

## What was wrong in draft 2 (fix in the production build)
1. Square 600 mm cassettes → linear 1-way cassettes + ducted fan-coils with slot grilles.
2. Pipes laid freely at one height → bundles in corridor false ceilings/bulkheads, along walls, tees at each branch, hangers.
3. No condensate drains on either side.
4. No hot-water return loop; the tank's place beside the machine must match.
5. Machine on a narrow ledge → utility corner of the outdoor deck, the same spot for both systems.

## Pro Blender method (3-minute research + practice)
- **Pipes from a route, never by hand.** One Geometry Nodes "pipe maker": snapped path points → Fillet Curve (bend
  radius ≈ 1.5 × diameter) → Curve to Mesh with the real diameter, insulation as an outer layer, fittings and hangers
  instanced at tees and every ~1.5 m. [OSArch HVAC designer workflow](https://community.osarch.org/discussion/comment/27661),
  [How I make pipes](https://blend.beehiiv.com/p/how-to-make-pipes), [Kavaeric tubes guide](https://kavaeric.notion.site/Modelling-tubes-and-pipes-8338698225784e70b2991ad8a49a61b9)
- **Ports are named objects.** Every pipe starts and ends on a named port of a machine, tank, cassette or tap.
  A **pipe check script runs before every render** and fails the job if an end is > 5 mm from its port, two pipes
  intersect (BVH overlap test), or a pipe floats with no hanger within 2 m. Floating/overlapping pipes become impossible.
- Real-world scale from catalogue sizes; real lenses (24–35 mm inside), eased camera curves, motion blur.
- **Flow** = a gradient scrolling one way along the curve's length parameter, speed from one driver; whole pipes never glow.
- Cutaways with a section box/clip shader (no deleted geometry), so the same set works for every shot.
- Instancing and linked library assets for repeats; one shared set, shots link to it.
- Render: adaptive sampling (noise threshold ~0.01–0.05), OptiX/OIDN denoise with denoise passes, bounce limits only
  after an A/B, persistent data. [BlenderNation](https://www.blendernation.com/2026/06/02/stop-wasting-days-rendering-in-blender/),
  [iRendering fixes](https://irendering.net/blender-render-taking-forever-9-fixes-before-you-blame-your-gpu/)
- No fluid simulation (water in a pipe is invisible); a small volume for shower steam only.

## Modal cost and speed (2:04, 1080p)
Rates (third-party mirrors of Modal's page, 2026): L40S ≈ $1.95/h, A10 ≈ $1.10/h, L4 ≈ $0.80/h, H100 ≈ $3.95/h.
[Spheron summary](https://www.spheron.network/blog/modal-gpu-pricing-2026-per-second-billing/), [xpay snapshot](https://www.xpay.sh/agent-ready-index/modal/).
Modal's own Blender example renders **Cycles** on L40S across many containers ([Modal docs](https://modal.com/docs/examples/blender_video));
**EEVEE headless on Linux is fragile** (needs a display/EGL), so it must pass a one-time test before we count on it.
L40S ≈ 2.5–3× an RTX 4060 in Cycles (estimate; 4060 ≈ 3,100 Blender score, [Renderjuice](https://www.development.renderjuice.com/gpus/rtx-4060-for-blender)).

| Quality, 30 fps (3,720 frames) | GPU-hours (L40S) | Cost | 10 GPUs, wall clock | RTX 4060 PC |
|---|---|---|---|---|
| EEVEE (if the headless test passes) | ~1.5–2 | **~$3–4** | ~15–20 min | ~3 h, free |
| Cycles heroes + EEVEE rest | ~6–8 | ~$12–16 | ~45–60 min | ~4–5 h, free |
| Cycles everything (final look) | ~14–16 | ~$28–32 | ~1.5–2 h | ~9–12 h, free |

45 fps = × 1.5 on every row. Ten GPUs cost the same as one (same GPU-hours) plus ~2–5 min start-up each; they only
make it faster. Modal can't be driven from a cloud session (gRPC); it needs the GitHub Actions bridge (Dev's OK pending).

## Measured on Modal, test 001 (4 Nov, 720p, Cycles 96 spp adaptive + OIDN, CUDA)
| GPU | Shot | Seconds per frame | Cost per frame (GPU + 4 CPU + 12 GB) |
|---|---|---|---|
| L40S | hero clip, 1280 x 720 | 1.2 | $0.00075 |
| L4 | plumbing clip, 1280 x 720 | 3.4 | $0.0010 |
| L4 | ceiling clip, 1280 x 720 | 4.9 | $0.0015 |
| L4 | stills, 1472 x 828 | 4.3–7.2 | $0.0013–0.0022 |
Set build inside a container: 5–21 s. Container start ~30 s. **L40S is faster and cheaper per frame: use it.**
Full 2:04 at 720p30 = 3,720 frames: every frame rendered on L40S ≈ **$2.8–4.2**; with drift-on-stills and cards for
~40% of the time ≈ **$1.7–2.5**; 10 L40S containers ≈ 10–15 min. 1080p30 ≈ 2.25x the pixels ≈ $6–9.
