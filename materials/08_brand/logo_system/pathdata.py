"""Tiny SVG path-data parser (absolute and relative M L H V C S Q T Z) -> contours of ('L'|'C', points...)."""
import re
import numpy as np

TOK = re.compile(r"[MLHVCSQTZmlhvcsqtz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")


def parse(d):
    toks = TOK.findall(d); i = 0; cmd = None
    contours, segs = [], []
    cur = start = np.zeros(2); last_c = None
    def num():
        nonlocal i; v = float(toks[i]); i += 1; return v
    while i < len(toks):
        if re.match(r"[A-Za-z]", toks[i]): cmd = toks[i]; i += 1
        rel = cmd.islower(); C = cmd.upper()
        base = cur if rel else np.zeros(2)
        if C == "Z":
            if np.linalg.norm(cur - start) > 1e-9: segs.append(("L", cur, start))
            if segs: contours.append(segs)
            segs = []; cur = start; last_c = None
            continue
        if C == "M":
            if segs: contours.append(segs); segs = []
            cur = start = base + np.array([num(), num()]); cmd = "l" if rel else "L"; last_c = None
        elif C == "L":
            e = base + np.array([num(), num()]); segs.append(("L", cur, e)); cur = e; last_c = None
        elif C == "H":
            e = np.array([(cur[0] if rel else 0) + num(), cur[1]]); segs.append(("L", cur, e)); cur = e; last_c = None
        elif C == "V":
            e = np.array([cur[0], (cur[1] if rel else 0) + num()]); segs.append(("L", cur, e)); cur = e; last_c = None
        elif C == "C":
            c1 = base + np.array([num(), num()]); c2 = base + np.array([num(), num()]); e = base + np.array([num(), num()])
            segs.append(("C", cur, c1, c2, e)); cur = e; last_c = c2
        elif C == "S":
            c1 = 2 * cur - last_c if last_c is not None else cur
            c2 = base + np.array([num(), num()]); e = base + np.array([num(), num()])
            segs.append(("C", cur, c1, c2, e)); cur = e; last_c = c2
        elif C in "QT":
            if C == "Q": q = base + np.array([num(), num()])
            else: q = 2 * cur - last_c if last_c is not None else cur
            e = base + np.array([num(), num()])
            segs.append(("C", cur, cur + 2 / 3 * (q - cur), e + 2 / 3 * (q - e), e)); cur = e; last_c = q
    if segs: contours.append(segs)
    return contours


def bbox(contours):
    pts = []
    for segs in contours:
        for g in segs:
            if g[0] == "L": pts += [g[1], g[2]]
            else:
                p0, c1, c2, p1 = g[1:]
                t = np.linspace(0, 1, 33)[:, None]
                pts += list((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * p1)
    P = np.array(pts); return P.min(0), P.max(0)
