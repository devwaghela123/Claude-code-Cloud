# Asset Specification: `asm_regular_vrf` (#121, Tier 5 B2 System Assembly)

Conventional top-discharge VRF outdoor unit(s) + high-pressure brazed copper refrigerant risers + Y-branch refnet joints + ceiling indoor cassettes for AVITOR vs. VRF contrast shots.

- **Files:** `build.py`, `asm_regular_vrf.blend`, `asm_regular_vrf.glb`, `proof.jpg` (3 views, 720p, Cycles 48 spp, 39.84 s total on local CPU).
- **Origin:** plant/ceiling base Z=0 per variant, front faces −Y, metres, Z up.

## Variants (measured by `build.py` on the last build)
| Variant | Bounding box (m) | Tris |
|---|---|---|
| `rooftop_vrf_refnet_tree`: top-discharge VRF outdoor unit on roof curb feeding twin brazed copper lines, Y-branch refnet joints, and 4 indoor cassettes | 4.600 × 2.205 × 3.121 | — |
| `multi_module_vrf_manifold`: twin banked VRF outdoor modules with oil-equalization line, high-pressure gas/liquid risers, and ceiling distribution boxes | 4.500 × 2.050 × 3.081 | — |
| `leaky_brazed_joint_cutaway`: diagnostic cutaway highlighting multi-port brazed copper header joints above a finished ceiling with flare nuts and insulation seams | 2.800 × 1.950 × 0.817 | — |
| **Total** | | **66,548** (≤ 80k) |

## Invariants
- Clearly contrasts high-pressure refrigerant in occupied ceiling voids against AVITOR's hydronic loop, pivot check passed (`3 root(s) OK`), local CPU only ($0).

