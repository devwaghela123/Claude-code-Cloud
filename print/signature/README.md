# Signature dual-view sculpture

From the **front** it reads as the full logo (symbol + "Signature", with the gap between them reduced from 98 px to 36 px);
from the **right side** (looking straight along its length) it reads as the S symbol in its circle. It is the intersection
of two extrusions: the front logo pushed back through the depth, and the symbol pushed across the width.

- `signature_sculpture.stl`: one solid, for printing (white). 220 × 71.5 × 58 mm overall (≈ 1.5 × an iPhone 12 long,
  an iPhone 12 wide); the sculpture itself 204 × 49 × 50.5 mm on an 8 mm base.
- `signature_sculpture.glb`: the same, coloured (white sculpture, soft white base, clear pins), real size, Y-up.
- `signature_logo_tight.png` / `_white.png`: the logo with the reduced gap (transparent / on white).
- `signature_sculpture.py`: the generator (`python signature_sculpture.py <logo> <out> [length_mm] [depth_mm] [gap_px]`).

**The pins:** seen from the side, the circle and the S slice each letter into thin front, middle and back slabs; slabs
that don't reach the base stand on 1.4 mm pins (clear in the GLB). Print in white resin or PLA; for a cleaner look print
the pins as part of the piece in clear resin, or replace them with 1.5 mm clear acrylic rods.

![front](preview/front.jpg) ![right](preview/right.jpg) ![hero](preview/hero.jpg)
