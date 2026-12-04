import sys
import numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert("RGBA")).astype(np.float32)
a = im[..., 3]
ys, xs = np.where(a > 200)
y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
h, w = a.shape; s = (y1 - y0)
py0, py1, px = int(s * .03), int(s * .09), int(s * .10)
Y0, Y1, X0, X1 = max(0, y0 - py0), min(h, y1 + py1), max(0, x0 - px), min(w, x1 + px)
c = im[Y0:Y1, X0:X1].copy()
ch, cw = c.shape[:2]
# feather: alpha fades to 0 towards the crop's left, right and bottom edges, so the shadow has no hard rim
fx = np.clip(np.minimum(np.arange(cw), cw - 1 - np.arange(cw)) / (px * .9), 0, 1)
fy = np.clip((ch - 1 - np.arange(ch)) / (py1 * .9), 0, 1)
f = np.outer(fy, fx); f = f * f * (3 - 2 * f)
c[..., 3] *= f
c[..., 3][c[..., 3] < 3] = 0
Image.fromarray(c.clip(0, 255).astype(np.uint8)).save(dst, optimize=True)
print(dst, c.shape)
