"""Rule 5b measured checks on rendered frames (docs/QUALITY_STANDARD.md). A frame that fails is relit, not shipped.
   python light_check.py frame1.png [frame2.jpg ...]       (exit code 1 if any frame fails)
Checks (display-referred luma, 0-1): median < 0.45 · 2nd percentile < 10/255 · clipped (luma >= 0.98) < 1% ·
colourfulness (Hasler-Suesstrunk) >= 30 · a light pool (>= 1% of pixels above 0.80) · real shadow (>= 15% below 0.18)."""
import sys
import numpy as np
from PIL import Image

def check(path):
    a = np.asarray(Image.open(path).convert("RGB"), float)
    L = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) / 255
    rg = a[..., 0] - a[..., 1]; yb = 0.5 * (a[..., 0] + a[..., 1]) - a[..., 2]
    col = np.hypot(rg.std(), yb.std()) + 0.3 * np.hypot(rg.mean(), yb.mean())
    m = dict(median=np.median(L), p2=np.percentile(L, 2) * 255, clipped=(L >= 0.98).mean() * 100, colour=col,
             pool=(L > 0.80).mean() * 100, shadow=(L < 0.18).mean() * 100)
    ok = dict(median=m["median"] < 0.45, p2=m["p2"] < 10, clipped=m["clipped"] < 1, colour=m["colour"] >= 30,
              pool=m["pool"] >= 1, shadow=m["shadow"] >= 15)
    return m, ok

if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]:
        m, ok = check(p); bad += not all(ok.values())
        cells = [f"{k} {m[k]:.2f}{'' if ok[k] else ' ✗'}" for k in m]
        print(f"{'PASS' if all(ok.values()) else 'FAIL'}  {p.split('/')[-1]}  " + " · ".join(cells))
    sys.exit(1 if bad else 0)
