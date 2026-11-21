"""Raster -> clean vector: potrace, then make it 'drawn' rather than 'traced':
near-straight curves become exact lines, collinear runs merge into one line, near-horizontal/vertical lines snap
exactly, and edge coordinates shared across the logo (cap line, baseline, stem edges) are clustered to one value."""
import math
import numpy as np
import potrace


def trace(mask, scale=1.0, origin=(0.0, 0.0), alphamax=1.0, opttol=0.2, turd=20):
    """bool mask (True = ink) -> list of contours; each contour is a list of segments
    ('L', p0, p1) or ('C', p0, c1, c2, p1), in output units: (px * scale + origin)"""
    pl = potrace.Bitmap(~np.asarray(mask, bool)).trace(   # potracer: False = ink
        turdsize=turd, alphamax=alphamax, opticurve=True, opttolerance=opttol)
    o = np.array(origin, float)
    P = lambda q: np.array([q.x, q.y], float) * scale + o
    out = []
    for cv in pl:
        segs, cur = [], P(cv.start_point)
        for s in cv.segments:
            if s.is_corner:
                c, e = P(s.c), P(s.end_point)
                segs += [("L", cur, c), ("L", c, e)]
            else:
                c1, c2, e = P(s.c1), P(s.c2), P(s.end_point)
                segs.append(("C", cur, c1, c2, e))
            cur = segs[-1][-1]
        out.append(segs)
    return out


def _dist_to_line(p, a, b):
    d = b - a; n = np.linalg.norm(d)
    return abs(d[0] * (p - a)[1] - d[1] * (p - a)[0]) / n if n > 1e-9 else np.linalg.norm(p - a)


def to_lines(contours, tol, ratio=0.03):
    """cubic whose control points lie within tol of the chord, and within ratio x its length -> line
    (the ratio keeps the short pieces of a large-radius arc as curves, so arcs do not become facets)"""
    out = []
    for segs in contours:
        new = []
        for s in segs:
            if s[0] == "C":
                _, a, c1, c2, b = s
                L = np.linalg.norm(b - a); dv = max(_dist_to_line(c1, a, b), _dist_to_line(c2, a, b)) if L > 1e-9 else 0
                if L > 1e-9 and dv < tol and dv < ratio * L:
                    s = ("L", a, b)
            if s[0] == "L" and np.linalg.norm(s[2] - s[1]) < 1e-9:
                continue
            new.append(s)
        out.append(new)
    return out


def _ang(s):
    d = s[2] - s[1]; return math.degrees(math.atan2(d[1], d[0]))


def merge_lines(contours, max_deg=1.0, max_dev=None):
    """merge consecutive lines (cyclic) whose directions differ by < max_deg and whose shared vertex sits within max_dev of the merged line"""
    out = []
    for segs in contours:
        changed = True
        while changed and len(segs) > 2:
            changed = False
            n = len(segs)
            for i in range(n):
                a, b = segs[i], segs[(i + 1) % n]
                if a[0] == "L" and b[0] == "L":
                    da = (_ang(a) - _ang(b) + 180) % 360 - 180
                    dev = _dist_to_line(a[2], a[1], b[2])
                    if abs(da) < max_deg and (max_dev is None or dev < max_dev):
                        m = ("L", a[1], b[2])
                        if i + 1 < n: segs = segs[:i] + [m] + segs[i + 2:]
                        else: segs = [m] + segs[1:-1]
                        changed = True
                        break
        out.append(segs)
    return out


def snap(contours, snap_deg=1.5, cluster=0.0):
    """lines within snap_deg of horizontal/vertical become exact; their y (resp. x) values are clustered across the
    whole logo within `cluster`; vertices are then rebuilt as line intersections (or projections next to curves)"""
    # 1. describe every line as (kind, value) or free
    desc = []
    for segs in contours:
        d = []
        for s in segs:
            if s[0] != "L": d.append(None); continue
            a = _ang(s) % 180
            if min(a, 180 - a) < snap_deg: d.append(["H", (s[1][1] + s[2][1]) / 2])
            elif abs(a - 90) < snap_deg: d.append(["V", (s[1][0] + s[2][0]) / 2])
            else: d.append(["F", s[1].copy(), s[2] - s[1]])
        desc.append(d)
    # 2. cluster H y-values and V x-values (weighted by line length would be nicer; plain mean is enough here)
    if cluster > 0:
        for kind in "HV":
            vals = sorted({round(x[1], 6) for d in desc for x in d if x and x[0] == kind})
            groups, g = [], []
            for v in vals:
                if g and v - g[0] > cluster: groups.append(g); g = []
                g.append(v)
            if g: groups.append(g)
            mp = {v: float(np.mean(gr)) for gr in groups for v in gr}
            for d in desc:
                for x in d:
                    if x and x[0] == kind: x[1] = mp[round(x[1], 6)]

    def line_of(x):            # -> (point, direction)
        if x[0] == "H": return np.array([0.0, x[1]]), np.array([1.0, 0.0])
        if x[0] == "V": return np.array([x[1], 0.0]), np.array([0.0, 1.0])
        return x[1], x[2]

    def proj(p, L):
        q, d = L; d = d / np.linalg.norm(d); return q + d * np.dot(p - q, d)

    def inter(L1, L2):
        (p, d), (q, e) = L1, L2
        den = d[0] * e[1] - d[1] * e[0]
        if abs(den) < 1e-9: return None
        t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
        return p + d * t

    out = []
    for segs, d in zip(contours, desc):
        segs = [list(s) for s in segs]; n = len(segs)
        for i in range(n):
            j = (i + 1) % n
            a, b = segs[i], segs[j]
            v = a[-1]
            if d[i] and d[j]:
                nv = inter(line_of(d[i]), line_of(d[j]))
                if nv is None or np.linalg.norm(nv - v) > 50 * max(cluster, 1e-3) + 2: nv = proj(v, line_of(d[i]))
            elif d[i]: nv = proj(v, line_of(d[i]))
            elif d[j]: nv = proj(v, line_of(d[j]))
            else: continue
            delta = nv - v
            a[-1] = nv; b[1] = nv
            if a[0] == "C": a[3] = a[3] + delta
            if b[0] == "C": b[2] = b[2] + delta
        out.append([tuple(s) for s in segs])
    return out


def _rdp(pts, eps):
    if len(pts) < 3: return pts
    a, b = pts[0], pts[-1]
    d = [_dist_to_line(p, a, b) for p in pts[1:-1]]
    i = int(np.argmax(d)) + 1
    if d[i - 1] > eps: return _rdp(pts[:i + 1], eps)[:-1] + _rdp(pts[i:], eps)
    return [a, b]


def simplify_runs(contours, eps):
    """Douglas-Peucker on every run of consecutive lines: removes notch vertices from straight edges"""
    out = []
    for segs in contours:
        n = len(segs)
        if all(g[0] == "L" for g in segs):           # closed polygon: split at the two farthest vertices
            pts = [g[1] for g in segs]
            i = 0; j = int(np.argmax([np.linalg.norm(p - pts[0]) for p in pts]))
            i = int(np.argmax([np.linalg.norm(p - pts[j]) for p in pts]))
            if i > j: i, j = j, i
            A = _rdp(pts[i:j + 1], eps); B = _rdp(pts[j:] + pts[:i + 1], eps)
            poly = A[:-1] + B[:-1]
            out.append([("L", poly[k], poly[(k + 1) % len(poly)]) for k in range(len(poly))])
            continue
        k0 = next(k for k in range(n) if segs[k][0] == "C")
        segs = segs[k0:] + segs[:k0]                   # start at a curve
        new, run = [], []
        for g in segs + [None]:
            if g is not None and g[0] == "L": run.append(g); continue
            if run:
                pts = _rdp([r[1] for r in run] + [run[-1][2]], eps)
                new += [("L", pts[k], pts[k + 1]) for k in range(len(pts) - 1)]; run = []
            if g is not None: new.append(g)
        out.append(new)
    return out


def drop_short(contours, min_len):
    """a segment shorter than min_len sitting between two lines (a corner the blur chamfered) is removed;
    snap() then rebuilds the sharp corner as the intersection of the two lines"""
    out = []
    for segs in contours:
        changed = True
        while changed and len(segs) > 3:
            changed = False; n = len(segs)
            for i in range(n):
                g, a, b = segs[i], segs[i - 1], segs[(i + 1) % n]
                if a[0] == "L" and b[0] == "L" and np.linalg.norm(g[-1] - g[1]) < min_len:
                    mid = (g[1] + g[-1]) / 2
                    segs = list(segs)
                    segs[i - 1] = ("L", a[1], mid); segs[(i + 1) % n] = ("L", mid, b[2])
                    del segs[i]; changed = True; break
        out.append(segs)
    return out


def cluster_angles(contours, deg):
    """free (diagonal) lines whose angles agree within deg get the same angle: parallel strokes become truly parallel"""
    lines = [(ci, si) for ci, segs in enumerate(contours) for si, g in enumerate(segs) if g[0] == "L"]
    angs = {k: _ang(contours[k[0]][k[1]]) % 180 for k in lines}
    order = sorted(lines, key=lambda k: angs[k])
    groups, g = [], []
    for k in order:
        if g and angs[k] - angs[g[0]] > deg: groups.append(g); g = []
        g.append(k)
    if g: groups.append(g)
    out = [list(s) for s in contours]
    for gr in groups:
        if len(gr) < 2: continue
        L = [np.linalg.norm(contours[c][s][2] - contours[c][s][1]) for c, s in gr]
        m = float(np.average([angs[k] for k in gr], weights=L))
        for c, s in gr:
            _, a, b = contours[c][s]; mid = (a + b) / 2; h = np.linalg.norm(b - a) / 2
            d = b - a; sign = 1 if math.cos(math.radians(m - math.degrees(math.atan2(d[1], d[0])))) >= 0 else -1
            u = sign * np.array([math.cos(math.radians(m)), math.sin(math.radians(m))])
            out[c][s] = ("L", mid - u * h, mid + u * h)
    return [[tuple(g) for g in s] for s in out]


def clean(contours, line_tol, merge_deg=1.2, snap_deg=1.5, cluster=0.0, max_dev=None, rdp=0.0, min_len=0.0, ang_cluster=0.0):
    c = to_lines(contours, line_tol)
    if rdp: c = simplify_runs(c, rdp)
    c = merge_lines(c, merge_deg, max_dev)
    if min_len: c = drop_short(c, min_len); c = merge_lines(c, merge_deg, max_dev)
    if ang_cluster: c = cluster_angles(c, ang_cluster)
    c = snap(c, snap_deg, cluster)
    c = merge_lines(c, 0.05, 0.02)          # collinear pieces left after snapping -> one line
    return c


def svg_d(contours, nd=2):
    f = lambda p: f"{p[0]:.{nd}f},{p[1]:.{nd}f}"
    out = []
    for segs in contours:
        if not segs: continue
        s = [f"M{f(segs[0][1])}"]
        for g in segs:
            s.append(f"L{f(g[2])}" if g[0] == "L" else f"C{f(g[2])} {f(g[3])} {f(g[4])}")
        out.append(" ".join(s) + "Z")
    return " ".join(out)


def bbox(contours):
    pts = np.array([p for segs in contours for g in segs for p in g[1:]])
    return pts.min(0), pts.max(0)


def stats(contours):
    nl = sum(1 for s in contours for g in s if g[0] == "L"); nc = sum(1 for s in contours for g in s if g[0] == "C")
    return f"{len(contours)} paths, {nl} lines, {nc} curves"


def polygonize(contours, min_len, merge_deg=2.5):
    """for shapes that are polygons by design (bars, A, V, I, T, the delta): keep only the real edges
    (lines >= min_len), drop kinks/notch curves between them, and rebuild every corner as an intersection"""
    out = []
    for segs in contours:
        edges = [g for g in segs if g[0] == "L" and np.linalg.norm(g[2] - g[1]) >= min_len]
        if len(edges) < 3: out.append(segs); continue
        poly = [("L", g[1], g[2]) for g in edges]
        poly = merge_lines([poly], merge_deg)[0] if False else poly
        # merge consecutive near-collinear edges (they were split by a kink)
        merged = []
        for g in poly:
            if merged:
                h = merged[-1]; da = (_ang(h) - _ang(g) + 180) % 360 - 180
                if abs(da) < merge_deg: merged[-1] = ("L", h[1], g[2]); continue
            merged.append(g)
        if len(merged) > 3:
            da = (_ang(merged[-1]) - _ang(merged[0]) + 180) % 360 - 180
            if abs(da) < merge_deg: merged[0] = ("L", merged[-1][1], merged[0][2]); merged.pop()
        n = len(merged); verts = []
        for i in range(n):
            a, b = merged[i], merged[(i + 1) % n]
            p, d = a[1], a[2] - a[1]; q, e = b[1], b[2] - b[1]
            den = d[0] * e[1] - d[1] * e[0]
            verts.append(p + d * (((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den) if abs(den) > 1e-9 else a[2])
        out.append([("L", verts[i - 1], verts[i]) for i in range(n)])
    return out


# ---------------------------------------------------------------- fairing: corners kept, everything between them
# re-fitted with the fewest cubic Beziers inside a tolerance (Schneider's algorithm, Graphics Gems 1990)
def _sample(seg, n):
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    if seg[0] == "L": return seg[1] + (seg[2] - seg[1]) * t
    p0, c1, c2, p1 = seg[1:]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * p1


def _tan_in(seg):  # direction arriving at the segment end
    d = seg[-1] - (seg[1] if seg[0] == "L" else seg[3]); return d / (np.linalg.norm(d) + 1e-12)


def _tan_out(seg):  # direction leaving the segment start
    d = (seg[2]) - seg[1]; return d / (np.linalg.norm(d) + 1e-12)


def _bez(ctrl, t):
    p0, c1, c2, p1 = ctrl; t = t[:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * p1


def _bez_d(ctrl, t, order=1):
    p0, c1, c2, p1 = ctrl; t = t[:, None]
    if order == 1: return 3 * (1 - t) ** 2 * (c1 - p0) + 6 * (1 - t) * t * (c2 - c1) + 3 * t ** 2 * (p1 - c2)
    return 6 * (1 - t) * (c2 - 2 * c1 + p0) + 6 * t * (p1 - 2 * c2 + c1)


def _fit_one(P, u, t0, t1):
    A1 = (3 * (1 - u) ** 2 * u)[:, None] * t0; A2 = (3 * (1 - u) * u ** 2)[:, None] * t1
    C = np.array([[np.sum(A1 * A1), np.sum(A1 * A2)], [np.sum(A1 * A2), np.sum(A2 * A2)]])
    tmp = P - _bez((P[0], P[0], P[-1], P[-1]), u)
    X = np.array([np.sum(A1 * tmp), np.sum(A2 * tmp)])
    det = np.linalg.det(C); seg = np.linalg.norm(P[-1] - P[0])
    a1, a2 = (np.linalg.solve(C, X) if abs(det) > 1e-12 else (seg / 3, seg / 3))
    if a1 < 1e-6 * seg or a2 < 1e-6 * seg: a1 = a2 = seg / 3
    return (P[0], P[0] + t0 * a1, P[-1] + t1 * a2, P[-1])


def _fit(P, t0, t1, tol, depth=0):
    if len(P) == 2 or np.linalg.norm(P[-1] - P[0]) < 1e-9:
        d = np.linalg.norm(P[-1] - P[0]) / 3; return [(P[0], P[0] + t0 * d, P[-1] + t1 * d, P[-1])]
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u /= u[-1]
    for _ in range(6):
        ctrl = _fit_one(P, u, t0, t1)
        d = np.linalg.norm(_bez(ctrl, u) - P, axis=1); i = int(np.argmax(d))
        if d[i] < tol: return [ctrl]
        # Newton reparametrisation
        B, B1, B2 = _bez(ctrl, u) - P, _bez_d(ctrl, u), _bez_d(ctrl, u, 2)
        num = np.sum(B * B1, 1); den = np.sum(B1 * B1, 1) + np.sum(B * B2, 1)
        u = np.clip(u - np.where(np.abs(den) > 1e-12, num / den, 0), 0, 1); u[0], u[-1] = 0, 1
        u = np.maximum.accumulate(u)
    if depth > 12 or len(P) < 6: return [ctrl]
    i = min(max(i, 2), len(P) - 3)
    tc = P[i - 1] - P[i + 1]; tc /= np.linalg.norm(tc) + 1e-12
    return _fit(P[:i + 1], t0, tc, tol, depth + 1) + _fit(P[i:], -tc, t1, tol, depth + 1)


def _dense(segs, step):
    pts = []
    for g in segs:
        L = np.linalg.norm(g[-1] - g[1]) if g[0] == "L" else sum(np.linalg.norm(np.diff(_sample(g, 16), axis=0), axis=1))
        pts.append(_sample(g, max(2, int(L / step))))
    P = np.concatenate(pts)
    # resample uniformly by arc length
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))])
    t = np.arange(0, d[-1], step)
    return np.stack([np.interp(t, d, np.append(P[:, j], P[0, j])) for j in range(2)], 1)


def _gauss(P, s, closed):
    w = np.exp(-0.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2); w /= w.sum()
    if closed:
        ext = np.concatenate([P[-3 * s:], P, P[:3 * s]])
    else:  # reflect about the fixed ends
        ext = np.concatenate([2 * P[0] - P[1:3 * s + 1][::-1], P, 2 * P[-1] - P[-3 * s - 1:-1][::-1]])
    Q = np.stack([np.convolve(ext[:, j], w, "valid") for j in range(2)], 1)
    if not closed: Q[0], Q[-1] = P[0], P[-1]
    return Q


def fair(contours, corner_deg=50.0, window=3.0, sigma=2.0, tol=0.8, straight=0.6, step=0.4, min_line=20.0):
    """re-fit every contour as if drawn: corners = places where the outline turns more than corner_deg within
    +-window units (rounded-off trace corners count as corners and come back sharp); each run between corners is
    smoothed (Gaussian, sigma units) and fitted with the fewest cubics within tol, or made a line if it is straight
    within max(straight, 0.004 x its length); a corner between two lines is their exact intersection"""
    out = []
    for segs in contours:
        P = _dense(segs, step); n = len(P); w = max(2, int(window / step))
        din = P - np.roll(P, w, 0); dout = np.roll(P, -w, 0) - P
        cosang = np.sum(din * dout, 1) / (np.linalg.norm(din, axis=1) * np.linalg.norm(dout, axis=1) + 1e-12)
        turn = np.degrees(np.arccos(np.clip(cosang, -1, 1)))
        cand = [i for i in range(n) if turn[i] > corner_deg and turn[i] >= turn[(i - 1) % n] and turn[i] >= turn[(i + 1) % n]]
        corners = []
        for i in cand:                                       # one corner per turning region
            if corners and (i - corners[-1]) < 2 * w and turn[i] > turn[corners[-1]]: corners[-1] = i
            elif not corners or (i - corners[-1]) >= 2 * w: corners.append(i)
        if len(corners) > 1 and (corners[0] + n - corners[-1]) < 2 * w:
            if turn[corners[-1]] > turn[corners[0]]: corners[0] = corners[-1]
            corners.pop()
        s = max(1, int(sigma / step))
        if not corners:                                      # smooth closed curve
            Q = _gauss(P, s, True); h = n // 2
            Q = np.vstack([Q, Q[:1]])
            t0 = Q[1] - Q[-2]; t0 /= np.linalg.norm(t0); th = Q[h + 1] - Q[h - 1]; th /= np.linalg.norm(th)
            out.append([("C",) + tuple(c) for c in _fit(Q[:h + 1], t0, -th, tol) + _fit(Q[h:], th, -t0, tol)])
            continue
        runs = []
        for k, c0 in enumerate(corners):
            c1 = corners[(k + 1) % len(corners)]
            idx = np.arange(c0, c1 + 1) if c1 > c0 else np.concatenate([np.arange(c0, n), np.arange(0, c1 + 1)])   # one corner: the whole loop
            R = P[idx]
            if len(R) > 6 * s + 2: R = _gauss(R, s, False)
            a, b = R[0], R[-1]; L = np.linalg.norm(b - a)
            dev = max(_dist_to_line(p, a, b) for p in R) if len(R) > 2 else 0
            if dev < max(straight, 0.004 * L) or len(R) < 5:
                runs.append(["L", a, b]); continue
            # a straight lead-in / lead-out flowing tangentially into a curve (a stem running into a bowl):
            # split it off as an exact line, so straight edges stay straight
            def straight_len(Rr):
                lo, hi = 0, len(Rr) - 1
                while hi - lo > 1:
                    k = (lo + hi) // 2
                    if max(_dist_to_line(p, Rr[0], Rr[k]) for p in Rr[:k + 1]) < straight: lo = k
                    else: hi = k
                return lo
            k0 = straight_len(R); k1 = straight_len(R[::-1])
            pre = k0 if np.linalg.norm(R[k0] - R[0]) > min_line else 0
            suf = k1 if np.linalg.norm(R[-1 - k1] - R[-1]) > min_line else 0
            if pre + suf >= len(R) - 5: pre = suf = 0
            if pre: runs.append(["L", R[0], R[pre]])
            mid = R[pre:len(R) - suf]
            t0 = (R[pre] - R[0]) if pre else (mid[min(w, len(mid) - 1)] - mid[0]); t0 = t0 / (np.linalg.norm(t0) + 1e-12)
            t1 = (R[len(R) - 1 - suf] - R[-1]) if suf else (mid[max(-w - 1, -len(mid))] - mid[-1]); t1 = t1 / (np.linalg.norm(t1) + 1e-12)
            runs.append(["C", mid, t0, t1, bool(pre), bool(suf)])
            if suf: runs.append(["L", R[len(R) - 1 - suf], R[-1]])
        # corners between two lines: exact intersection
        m = len(runs)
        for k in range(m):
            a, b = runs[k], runs[(k + 1) % m]
            if a[0] == "L" and b[0] == "L":
                p, d = a[1], a[2] - a[1]; q, e = b[1], b[2] - b[1]
                den = d[0] * e[1] - d[1] * e[0]
                cosj = abs(np.dot(d, e)) / (np.linalg.norm(d) * np.linalg.norm(e) + 1e-12)
                if abs(den) > 1e-9 and cosj < 0.97:
                    x = p + d * (((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den)
                    if np.linalg.norm(x - a[2]) < 3 * window: a[2] = x; b[1] = x
        new = []
        for k, r in enumerate(runs):
            if r[0] == "L": new.append(("L", r[1], r[2]))
            else:
                R = r[1].copy()
                if runs[k - 1][0] == "L": R[0] = runs[k - 1][2]
                if runs[(k + 1) % m][0] == "L": R[-1] = runs[(k + 1) % m][1]
                if np.linalg.norm(R[-1] - R[0]) < 1e-6:       # a closed run (single corner): fit it in two halves
                    h = len(R) // 2; th = R[h + 1] - R[h - 1]; th /= np.linalg.norm(th) + 1e-12
                    new += [("C",) + tuple(c) for c in _fit(R[:h + 1], r[2], -th, tol) + _fit(R[h:], th, r[3], tol)]
                else:
                    new += [("C",) + tuple(c) for c in _fit(R, r[2], r[3], tol)]
        out.append(new)
    return out


# ---------------------------------------------------------------- boolean operations (skia-pathops)
def to_skia(contours, evenodd=True):
    import pathops
    p = pathops.Path()
    for segs in contours:
        p.moveTo(*segs[0][1])
        for g in segs:
            if g[0] == "L": p.lineTo(*g[2])
            else: p.cubicTo(*g[2], *g[3], *g[4])
        p.close()
    p.fillType = pathops.FillType.EVEN_ODD if evenodd else pathops.FillType.WINDING
    return p


def from_skia(path):
    import pathops
    out, segs, cur, start = [], [], None, None
    for verb, pts in path.segments:
        if verb == "moveTo": cur = start = np.array(pts[0], float); segs = []
        elif verb == "lineTo":
            e = np.array(pts[0], float); segs.append(("L", cur, e)); cur = e
        elif verb == "curveTo":
            c1, c2, e = (np.array(q, float) for q in pts); segs.append(("C", cur, c1, c2, e)); cur = e
        elif verb == "qCurveTo":
            c, e = np.array(pts[0], float), np.array(pts[-1], float)
            segs.append(("C", cur, cur + 2 / 3 * (c - cur), e + 2 / 3 * (c - e), e)); cur = e
        elif verb in ("closePath", "endPath"):
            if np.linalg.norm(cur - start) > 1e-6: segs.append(("L", cur, start))
            if segs: out.append(segs)
            segs = []
    return out


def boolean(a, b, operation):
    import pathops
    ops = {"difference": pathops.PathOp.DIFFERENCE, "union": pathops.PathOp.UNION, "intersection": pathops.PathOp.INTERSECTION}
    return from_skia(pathops.op(to_skia(a), to_skia(b), ops[operation]))
