"""Quality gates on a run of consecutive frames (rule 3b): noise boiling and sharpness.
  python gates.py <dir with fNNNN.jpg> <first> <last> [scale WxH]
Boiling = mean |f_t - (f_t-1 + f_t+1)/2| in grey levels (luminance): for a slow, constant-speed move the neighbours'
average predicts the frame almost exactly, so what is left is render noise that changes frame to frame.
Sharpness = variance of the Laplacian (higher = crisper)."""
import sys

import numpy as np
from PIL import Image, ImageFilter


def load(p, size=None):
    im = Image.open(p).convert("L")
    if size: im = im.resize(size, Image.LANCZOS)
    return np.asarray(im).astype(np.float32)


def gates(d, a, b, size=None):
    fr = [load(f"{d}/f{f:04d}.jpg", size) for f in range(a, b + 1)]
    boil = [float(np.mean(np.abs(fr[i] - (fr[i - 1] + fr[i + 1]) / 2))) for i in range(1, len(fr) - 1)]
    lap = np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], np.float32)
    sharp = []
    for g in fr[::10]:
        k = (g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:] - 4 * g[1:-1, 1:-1]); sharp.append(float(k.var()))
    return round(float(np.median(boil)), 3), round(float(np.median(sharp)), 1)


if __name__ == "__main__":
    size = tuple(map(int, sys.argv[4].split("x"))) if len(sys.argv) > 4 else None
    print(gates(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), size))
