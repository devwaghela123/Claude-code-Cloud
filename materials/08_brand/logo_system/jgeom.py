"""The J and the star of the JIVO logo, constructed from a few measured parameters (fitted to the source)."""
import numpy as np, cv2


def quarter(p0, p1, k, vertical_first):
    """cubic from p0 to p1: tangent vertical at p0 and horizontal at p1 (or the reverse); k = squareness
    (0.5523 = circular arc, larger = squarer)"""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    if vertical_first:
        c1 = np.array([p0[0], p0[1] + k * (p1[1] - p0[1])]); c2 = np.array([p1[0] + k * (p0[0] - p1[0]), p1[1]])
    else:
        c1 = np.array([p0[0] + k * (p1[0] - p0[0]), p0[1]]); c2 = np.array([p1[0], p1[1] + k * (p0[1] - p1[1])])
    return ("C", p0, c1, c2, p1)


def J_path(q):
    P = lambda x, y: np.array([x, y], float)
    pts = []
    a, b = P(q["stem_l"], q["cap"]), P(q["stem_r"], q["cap"])
    c = P(q["stem_r"], q["jo"]); bo = P(q["cxo"], q["yb"]); d = P(q["term_l"], q["jo"])
    e, f = P(q["term_l"], q["term_t"]), P(q["term_r"], q["term_t"])
    g = P(q["term_r"], q["ji"]); bi = P(q["cxi"], q["ybi"]); h = P(q["stem_l"], q["ji"])
    return [[("L", a, b), ("L", b, c), quarter(c, bo, q["ko"], True), quarter(bo, d, q["ko"], False), ("L", d, e),
             ("L", e, f), ("L", f, g), quarter(g, bi, q["ki"], True), quarter(bi, h, q["ki"], False), ("L", h, a)]]


def raster(contours, shape, up):
    pts_all = []
    for segs in contours:
        pts = []
        for g in segs:
            if g[0] == "L": pts.append(g[1])
            else:
                p0, c1, c2, p1 = g[1:]
                for t in np.linspace(0, 1, 60, endpoint=False):
                    pts.append((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * p1)
        pts_all.append(np.round(np.array(pts) * up).astype(np.int32))
    m = np.zeros(shape, np.uint8); cv2.fillPoly(m, pts_all, 1); return m.astype(bool)


def fit_params(q, free, mask, up, steps=(4, 2, 1, 0.5, 0.25), kstep=(0.06, 0.03, 0.015, 0.008, 0.004)):
    iou = lambda qq: (lambda m: (m & mask).sum() / (m | mask).sum())(raster(J_path(qq), mask.shape, up))
    best = iou(q)
    for st, ks in zip(steps, kstep):
        improved = True
        while improved:
            improved = False
            for key in free:
                for sgn in (1, -1):
                    qq = dict(q); qq[key] += sgn * (ks if key.startswith("k") else st)
                    v = iou(qq)
                    if v > best + 1e-6: q, best, improved = qq, v, True
    return q, best


def fit_bezier_free(P, iters=8):
    """one cubic through P[0] .. P[-1] with both control points free (least squares, chord-length then Newton)"""
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u /= u[-1]
    for _ in range(iters):
        b1 = 3 * (1 - u) ** 2 * u; b2 = 3 * (1 - u) * u ** 2
        rhs = P - ((1 - u) ** 3)[:, None] * P[0] - (u ** 3)[:, None] * P[-1]
        M = np.stack([b1, b2], 1)
        c1, c2 = np.linalg.lstsq(M, rhs, rcond=None)[0]
        ctrl = (P[0], c1, c2, P[-1])
        t = u[:, None]
        B = (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * P[-1]
        D1 = 3 * (1 - t) ** 2 * (c1 - P[0]) + 6 * (1 - t) * t * (c2 - c1) + 3 * t ** 2 * (P[-1] - c2)
        D2 = 6 * (1 - t) * (c2 - 2 * c1 + P[0]) + 6 * t * (P[-1] - 2 * c2 + c1)
        num = np.sum((B - P) * D1, 1); den = np.sum(D1 * D1, 1) + np.sum((B - P) * D2, 1)
        u = np.clip(u - np.where(np.abs(den) > 1e-9, num / den, 0), 0, 1); u[0], u[-1] = 0, 1
    err = np.linalg.norm(B - P, axis=1)
    return ctrl, float(err.mean()), float(err.max())


def star_from_mask(mask, up):
    """the star = 4 tips joined by 4 single cubics, each fitted to the original edge between its two tips"""
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    C = max(cs, key=cv2.contourArea)[:, 0, :].astype(float) / up
    # light smoothing along the contour
    k = 9; w = np.ones(k) / k
    Cs = np.stack([np.convolve(np.concatenate([C[-k:, j], C[:, j], C[:k, j]]), w, "same")[k:-k] for j in range(2)], 1)
    tips_i = [int(np.argmin(C[:, 1])), int(np.argmax(C[:, 0])), int(np.argmax(C[:, 1])), int(np.argmin(C[:, 0]))]
    order = sorted(tips_i)
    segs, info = [], []
    for a, b in zip(order, order[1:] + [order[0] + len(C)]):
        idx = np.arange(a, b + 1) % len(C)
        P = Cs[idx].copy(); P[0], P[-1] = C[a % len(C)], C[b % len(C)]
        ctrl, me, mx = fit_bezier_free(P)
        segs.append(("C",) + tuple(ctrl)); info.append((round(me, 2), round(mx, 2)))
    return [segs], info


def polygon_from_mask(mask, up, n_vertices, snap_h=True):
    """a polygon-by-design letter (I, V): approximate the outline with n vertices, then refit every edge as the
    least-squares line through its own edge points (corners excluded) and rebuild corners as intersections"""
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    C = max(cs, key=cv2.contourArea)[:, 0, :].astype(float)
    eps = 1.0
    while True:
        ap = cv2.approxPolyDP(C.astype(np.float32), eps, True)[:, 0, :]
        if len(ap) <= n_vertices: break
        eps *= 1.15
    # indices of the approx vertices on the contour
    vi = [int(np.argmin(np.linalg.norm(C - v, axis=1))) for v in ap]
    order = np.argsort(vi); vi = [vi[i] for i in order]
    lines = []
    for a, b in zip(vi, vi[1:] + [vi[0] + len(C)]):
        idx = np.arange(a, b) % len(C); m = len(idx); cut = max(2, int(m * 0.12))
        P = C[idx[cut:m - cut]] if m > 2 * cut + 2 else C[idx]
        c = P.mean(0); _, _, vt = np.linalg.svd(P - c); d = vt[0]
        if snap_h and abs(d[1]) < 0.02 * abs(d[0]): d = np.array([1.0, 0.0]); c = np.array([c[0], np.median(P[:, 1])])
        if abs(d[0]) < 0.02 * abs(d[1]): d = np.array([0.0, 1.0]); c = np.array([np.median(P[:, 0]), c[1]])
        lines.append((c, d))
    verts = []
    for (p, d), (q, e) in zip([lines[-1]] + lines[:-1], lines):
        den = d[0] * e[1] - d[1] * e[0]
        t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
        verts.append((p + d * t) / up)
    n = len(verts)
    return [[("L", verts[i], verts[(i + 1) % n]) for i in range(n)]]
