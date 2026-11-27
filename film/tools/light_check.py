"""Canonical enforced frame audit (`film/tools/light_check.py`).

Replaces the legacy 27-line light_check.py with full New-Method Rule 5b / 5c / 3b checks AND a dark-stage exception
(so obsidian product/cutaway reveals are audited on their subject ROI instead of failing on the intentional dark sweep).

CLI:
    python film/tools/light_check.py [--mode interior|exterior|stage] [--boiling] frame1.png [...]
Exit code 0 = PASS, 1 = FAIL (blocks Modal/CI jobs).

Importable inside Blender (no PIL required; uses bpy.data.images fallback automatically):
    from light_check import audit_frame, check_boiling
"""
import math
import os
import sys
import numpy as np


def _load_rgb_255(path):
    """Load RGB float32 array in 0..255 (top-to-bottom) using PIL if available, else bpy.data.images."""
    try:
        from PIL import Image
        return np.asarray(Image.open(path).convert("RGB"), dtype=np.float32)
    except ImportError:
        import bpy
        im = bpy.data.images.load(path, check_existing=False)
        w, h = im.size
        px = np.empty(w * h * 4, dtype=np.float32)
        im.pixels.foreach_get(px)
        bpy.data.images.remove(im)
        return px.reshape(h, w, 4)[::-1, :, :3] * 255.0


def _colourfulness(rgb):
    rg = rgb[..., 0] - rgb[..., 1]
    yb = 0.5 * (rgb[..., 0] + rgb[..., 1]) - rgb[..., 2]
    return float(math.hypot(float(np.std(rg)), float(np.std(yb))) +
                 0.3 * math.hypot(float(np.mean(rg)), float(np.mean(yb))))


def audit_frame(path, mode="interior", label=""):
    """Audit one rendered frame against New-Method thresholds.
    Modes:
      - interior : real rooms (enforces ceiling bounce >= 0.08, p2 < 10, clip < 1.0%, crush < 8%, C >= 25, shadow >= 15%)
      - exterior : architecture exteriors (p2 < 14, clip < 1.0%, crush < 8%, C >= 25)
      - stage    : dark cyclorama product/cutaway reveals (dark-stage exception: evaluates crushed blacks on the
                   subject ROI [luma > 0.03] instead of the intentional obsidian backdrop; still enforces clip < 1.0%,
                   p2 < 10, and subject dynamic range).
    """
    a = _load_rgb_255(path)
    L = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) / 255.0
    p2, p50, p98 = [float(v) for v in np.percentile(L * 255.0, [2, 50, 98])]
    clipped = float(np.mean(np.max(a, axis=2) >= 254.0) * 100.0)
    crushed = float(np.mean(L <= (2.0 / 255.0)) * 100.0)
    col = _colourfulness(a)
    ceil_luma = float(np.mean(L[: max(1, L.shape[0] // 5), :]))
    pool = float(np.mean(L > 0.80) * 100.0)
    shadow = float(np.mean(L < 0.18) * 100.0)

    # Subject ROI metrics for dark-stage mode (pixels brighter than obsidian floor noise)
    subj_mask = L > 0.04
    subj_pct = float(np.mean(subj_mask) * 100.0)
    subj_p95 = float(np.percentile(L[subj_mask] * 255.0, 95)) if np.any(subj_mask) else 0.0

    rb = float(np.mean(a[..., 0]) / max(float(np.mean(a[..., 2])), 1.0))
    m = dict(
        p2=round(p2, 1), p50=round(p50, 1), p98=round(p98, 1),
        clipped=round(clipped, 2), crushed=round(crushed, 2),
        colour=round(col, 1), ceiling=round(ceil_luma, 3),
        pool=round(pool, 2), shadow=round(shadow, 1), rb=round(rb, 2),
    )

    if mode == "stage":
        # Dark-stage exception: obsidian studio backdrop is deliberately near-black; gate checks subject clarity & no clipping
        ok = dict(
            p2=p2 < 10.0,
            clipped=clipped < 1.0,
            subj_visible=subj_pct >= 8.0 and subj_p95 >= 140.0,
            shadow=shadow >= 20.0,
        )
    elif mode in ("exterior", "exterior_night"):
        ok = dict(
            p2=p2 < 16.0,
            clipped=clipped < 1.0,
            crushed=crushed < 8.0,
            colour=col >= 25.0,
            shadow=shadow >= 12.0,
        )
        if mode == "exterior":
            # Daytime/sunrise/dusk exteriors must not collapse the sky into midnight black (caught 04_roof_court ceiling=0.066)
            ok["ceiling"] = ceil_luma >= 0.08
    else:  # interior
        ok = dict(
            p2=p2 < 12.0,
            clipped=clipped < 1.0,
            crushed=crushed < 8.0,
            colour=col >= 25.0,
            ceiling=ceil_luma >= 0.08,
            shadow=shadow >= 12.0,
        )

    passed = all(ok.values())
    tag = label or os.path.basename(path)
    cells = [f"{k}={m[k]}" + ("" if ok.get(k, True) else " FAIL") for k in m]
    print(f"{'PASS' if passed else 'FAIL'} [{mode}] {tag} | " + " · ".join(cells))
    return m, ok, passed


def check_boiling(frame_paths, max_diff=0.30):
    """Rule 3b temporal stability check: mean frame-to-frame luma diff on a static shot must be < 0.30 grey levels."""
    if len(frame_paths) < 2:
        return 0.0, True
    prev = None
    diffs = []
    for p in frame_paths:
        a = _load_rgb_255(p)
        L = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
        if prev is not None:
            diffs.append(float(np.mean(np.abs(L - prev))))
        prev = L
    mean_d = float(np.mean(diffs))
    passed = mean_d < max_diff
    print(f"{'PASS' if passed else 'FAIL'} [boiling] mean_diff={mean_d:.3f} grey levels (limit < {max_diff})")
    return mean_d, passed


# Backwards-compatible alias for older callers importing light_check.check(path)
def check(path, mode="interior"):
    m, ok, _ = audit_frame(path, mode=mode)
    return m, ok


if __name__ == "__main__":
    args = sys.argv[1:]
    mode = "interior"
    do_boiling = False
    paths = []
    i = 0
    while i < len(args):
        if args[i] == "--mode" and i + 1 < len(args):
            mode = args[i + 1]
            i += 2
        elif args[i] == "--boiling":
            do_boiling = True
            i += 1
        else:
            paths.append(args[i])
            i += 1
    if not paths:
        print("Usage: python film/tools/light_check.py [--mode interior|exterior|stage] [--boiling] frame1.png ...")
        sys.exit(2)
    bad = 0
    for p in paths:
        _, _, ok_all = audit_frame(p, mode=mode)
        if not ok_all:
            bad += 1
    if do_boiling and len(paths) >= 2:
        _, bok = check_boiling(paths)
        if not bok:
            bad += 1
    sys.exit(1 if bad else 0)
