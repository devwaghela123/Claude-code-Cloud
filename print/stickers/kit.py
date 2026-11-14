"""Print toolkit for AVITOR stickers: CMYK inks, the vector logo, arrows, type, and print-ready pages
(bleed, CutContour spot-colour die line, crop marks). Units are inches unless noted; ReportLab works in points."""
import math
import os
import re

from reportlab.lib.colors import CMYKColor, CMYKColorSep
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

IN = 72.0
BLEED = 0.125
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")

# ---------------------------------------------------------------- inks (CMYK, 0..1)
def cmyk(c, m, y, k):
    return CMYKColor(c / 100, m / 100, y / 100, k / 100)

INK = {
    "navy": cmyk(92, 78, 38, 52),      # deep brand navy (the keynote's blue hour)
    "navy2": cmyk(85, 65, 30, 30),
    "red": cmyk(0, 100, 90, 4),        # AVITOR red
    "blue": cmyk(95, 68, 0, 0),        # AVITOR blue
    "ice": cmyk(62, 14, 0, 0),
    "cyan": cmyk(78, 22, 0, 0),
    "amber": cmyk(0, 55, 92, 0),
    "gold": cmyk(0, 28, 80, 0),
    "white": cmyk(0, 0, 0, 0),
    "paper": cmyk(2, 2, 5, 0),          # warm white
    "grey": cmyk(10, 6, 6, 22),
    "mist": cmyk(28, 16, 10, 4),
    "ink": cmyk(70, 60, 50, 85),        # rich black for small text
    "green": cmyk(68, 0, 52, 0),
}
CUT = CMYKColorSep(0, 1, 0, 0, spotName="CutContour")   # die line, spot colour every sticker printer recognises

# ---------------------------------------------------------------- type system (open-licensed, OFL)
# Display: Archivo — semi-expanded / expanded cuts echo the wide AVITOR wordmark and read like engineered signage.
# Text: Inter — built for small sizes. Roles stay the same names the drafts use: SFB (headline), SFM (label), SFR (text).
FONT_DIR = os.environ.get("FONT_DIR", os.path.join(HERE, "fonts"))
_FACES = {
    "HEAD": "Archivo-800-semi-expanded.ttf", "HEADX": "Archivo-900-expanded.ttf", "LABEL": "Archivo-600-semi-expanded.ttf",
    "TEXT": "Inter-400-normal.ttf", "TEXTM": "Inter-500-normal.ttf", "TEXTB": "Inter-600-normal.ttf",
}
for name, file in _FACES.items():
    pdfmetrics.registerFont(TTFont(name, os.path.join(FONT_DIR, file)))


def _face(font, size):
    """optical sizing: headline/label faces below ~14 pt hand over to Inter, which stays crisp small"""
    if font == "SFB": return "HEAD" if size >= 13 else "TEXTB"
    if font == "SFM": return "LABEL" if size >= 14 else "TEXTM"
    if font == "SFR": return "TEXT"
    return font


def text(c, s, x, y, size, font="SFB", color="white", align="c", track=None):
    """x, y in inches; size in points; track = letter spacing in em (default: tighter for big headlines,
    open for small all-caps labels)."""
    face = _face(font, size)
    if track is None:
        track = -0.015 if (face == "HEAD" and size >= 40) else (0.08 if (s.isupper() and size < 24) else 0.0)
    c.setFillColor(INK[color] if isinstance(color, str) else color)
    w = pdfmetrics.stringWidth(s, face, size) + track * size * max(0, len(s) - 1)
    x0 = x * IN - (w / 2 if align == "c" else (w if align == "r" else 0))
    t = c.beginText(x0, y * IN)
    t.setFont(face, size)
    t.setCharSpace(track * size)
    t.textOut(s)
    c.drawText(t)
    return w / IN


def fit_size(s, font, max_w_in, size):
    w = pdfmetrics.stringWidth(s, _face(font, size), size) / IN
    return size if w <= max_w_in else size * max_w_in / w


# ---------------------------------------------------------------- the logo (vector, from the official SVG)
_TOK = re.compile(r"[MLHVCZmlhvcz]|-?\d*\.?\d+(?:[eE][-+]?\d+)?")


def _parse_d(d):
    toks = _TOK.findall(d)
    ops, i, cmd, cx, cy, sx, sy = [], 0, None, 0.0, 0.0, 0.0, 0.0
    num = lambda: float(toks[i])
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; i += 1
            if cmd in "Zz":
                ops.append(("Z",)); cx, cy = sx, sy
            continue
        rel = cmd.islower(); C = cmd.upper()
        if C == "M":
            x, y = float(toks[i]), float(toks[i + 1]); i += 2
            if rel: x += cx; y += cy
            ops.append(("M", x, y)); cx, cy, sx, sy = x, y, x, y
            cmd = "l" if rel else "L"
        elif C == "L":
            x, y = float(toks[i]), float(toks[i + 1]); i += 2
            if rel: x += cx; y += cy
            ops.append(("L", x, y)); cx, cy = x, y
        elif C == "H":
            x = float(toks[i]); i += 1
            if rel: x += cx
            ops.append(("L", x, cy)); cx = x
        elif C == "V":
            y = float(toks[i]); i += 1
            if rel: y += cy
            ops.append(("L", cx, y)); cy = y
        elif C == "C":
            v = [float(toks[i + k]) for k in range(6)]; i += 6
            if rel: v = [v[k] + (cx if k % 2 == 0 else cy) for k in range(6)]
            ops.append(("C", *v)); cx, cy = v[4], v[5]
        else:
            i += 1
    return ops


def _load_logo(fname):
    p = os.path.join(ROOT, "film", "mg", "public", fname)
    if not os.path.exists(p): p = os.path.join(ROOT, "materials", "08_brand", "logos_white", fname)   # the brand folder since Nov
    s = open(p).read()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]
    parts = []
    for m in re.finditer(r'<g([^>]*)>\s*<path d="([^"]*)"[^>]*fill="(#[0-9A-Fa-f]{6})"', s):
        attrs, d, fill = m.groups()
        tx, ty, sc = 0.0, 0.0, 1.0
        tm = re.search(r"translate\(([-\d.]+),([-\d.]+)\)\s*scale\(([-\d.]+)\)", attrs)
        if tm:
            tx, ty, sc = (float(v) for v in tm.groups())
        gid = re.search(r'id="([^"]+)"', attrs).group(1)
        parts.append((gid, fill.upper(), [(o[0], *[(v * sc + (tx if k % 2 == 0 else ty)) for k, v in enumerate(o[1:])]) for o in _parse_d(d)]))
    return vb, parts


LOGOS = {"lockup": _load_logo("AVITOR-lockup-white.svg"), "wordmark": _load_logo("AVITOR-wordmark-R-white.svg")}


def logo(c, kind, x, y, w, ink="white", bars=True, mark_only=False, tagline=True):
    """Draw the logo with its bottom-left at (x, y) inches, width w inches. ink = colour for the white parts."""
    (vx, vy, vw, vh), parts = LOGOS[kind]
    k = w * IN / vw
    for gid, fill, ops in parts:
        if mark_only and not gid.startswith("mark"):
            continue
        if not tagline and gid == "tagline":
            continue
        if fill == "#FFFFFF":
            col = INK[ink] if isinstance(ink, str) else ink
        elif fill in ("#F71426", "#F1041C"):
            if not bars: continue
            col = INK["red"]
        else:
            if not bars: continue
            col = INK["blue"]
        p = c.beginPath()
        for o in ops:
            X = lambda px: x * IN + (px - vx) * k
            Y = lambda py: y * IN + (vh - (py - vy)) * k
            if o[0] == "M": p.moveTo(X(o[1]), Y(o[2]))
            elif o[0] == "L": p.lineTo(X(o[1]), Y(o[2]))
            elif o[0] == "C": p.curveTo(X(o[1]), Y(o[2]), X(o[3]), Y(o[4]), X(o[5]), Y(o[6]))
            else: p.close()
        c.setFillColor(col)
        c.drawPath(p, stroke=0, fill=1, fillMode=0)
    return w * vh / vw          # height in inches


def logo_h(kind, w):
    (_, _, vw, vh), _ = LOGOS[kind]
    return w * vh / vw


# ---------------------------------------------------------------- shapes (all in inches, inflate = grow outward)
def path_rrect(c, x, y, w, h, r, d=0.0):
    p = c.beginPath()
    p.roundRect((x - d) * IN, (y - d) * IN, (w + 2 * d) * IN, (h + 2 * d) * IN, max(0.0, r + d) * IN)
    return p


def path_circle(c, cx, cy, r, d=0.0):
    p = c.beginPath(); p.circle(cx * IN, cy * IN, (r + d) * IN); return p


def offset_poly(pts, d):
    """Offset a simple CCW polygon outward by d (miter, clamped)."""
    n = len(pts); out = []
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    s = 1 if area > 0 else -1
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        def nrm(a, b):
            dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
            return (dy / L * s, -dx / L * s)
        n1, n2 = nrm(p0, p1), nrm(p1, p2)
        bx, by = n1[0] + n2[0], n1[1] + n2[1]; L = math.hypot(bx, by) or 1
        cosh = (n1[0] * bx + n1[1] * by) / L
        m = d / max(cosh, 0.35)
        out.append((p1[0] + bx / L * m, p1[1] + by / L * m))
    return out


def path_poly(c, pts, d=0.0, round_r=0.0):
    pts = offset_poly(pts, d) if d else pts
    p = c.beginPath()
    if round_r <= 0:
        p.moveTo(pts[0][0] * IN, pts[0][1] * IN)
        for q in pts[1:]: p.lineTo(q[0] * IN, q[1] * IN)
        p.close(); return p
    n = len(pts)                                      # rounded corners via quadratic-ish beziers
    def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    first = True
    for i in range(n):
        a, b, cc = pts[i - 1], pts[i], pts[(i + 1) % n]
        la = math.dist(a, b); lb = math.dist(b, cc)
        ra = min(round_r, la / 2) / la; rb = min(round_r, lb / 2) / lb
        p1, p2 = lerp(b, a, ra), lerp(b, cc, rb)
        if first: p.moveTo(p1[0] * IN, p1[1] * IN); first = False
        else: p.lineTo(p1[0] * IN, p1[1] * IN)
        p.curveTo(*(v * IN for v in lerp(p1, b, 0.55)), *(v * IN for v in lerp(p2, b, 0.55)), p2[0] * IN, p2[1] * IN)
    p.close(); return p


def arrow_poly(x0, y0, x1, y1, shaft, head_w, head_l):
    """Straight arrow from (x0,y0) to tip (x1,y1) as a CCW polygon."""
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    bx, by = x1 - ux * head_l, y1 - uy * head_l
    s, h = shaft / 2, head_w / 2
    pts = [(x0 + nx * s, y0 + ny * s), (bx + nx * s, by + ny * s), (bx + nx * h, by + ny * h), (x1, y1),
           (bx - nx * h, by - ny * h), (bx - nx * s, by - ny * s), (x0 - nx * s, y0 - ny * s)]
    area = sum(pts[i][0] * pts[(i + 1) % 7][1] - pts[(i + 1) % 7][0] * pts[i][1] for i in range(7))
    return pts if area > 0 else pts[::-1]


def fill_path(c, p, color):
    c.setFillColor(INK[color] if isinstance(color, str) else color)
    c.drawPath(p, stroke=0, fill=1)


def grad_path(c, p, x0, y0, x1, y1, colors, positions=None):
    """Clip to path p and paint a linear CMYK gradient (inches)."""
    c.saveState()
    c.clipPath(p, stroke=0, fill=0)
    cols = [INK[k] if isinstance(k, str) else k for k in colors]
    c.linearGradient(x0 * IN, y0 * IN, x1 * IN, y1 * IN, cols, positions, extend=True)
    c.restoreState()


def stroke_path(c, p, color, width_pt, cap=1, dash=None):
    c.setStrokeColor(INK[color] if isinstance(color, str) else color)
    c.setLineWidth(width_pt); c.setLineCap(cap); c.setLineJoin(1)
    if dash: c.setDash(*dash)
    c.drawPath(p, stroke=1, fill=0)
    if dash: c.setDash()


def arc_arrow(c, cx, cy, r, a0, a1, width, color, head=0.0):
    """Arc stroke from a0 to a1 degrees (CCW positive) with an optional filled head at a1 (inches)."""
    p = c.beginPath()
    steps = 48
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        X, Y = (cx + r * math.cos(a)) * IN, (cy + r * math.sin(a)) * IN
        (p.moveTo if i == 0 else p.lineTo)(X, Y)
    stroke_path(c, p, color, width * IN, cap=1)
    if head:
        a = math.radians(a1); sgn = 1 if a1 > a0 else -1
        tx, ty = -math.sin(a) * sgn, math.cos(a) * sgn            # tangent direction
        px, py = cx + r * math.cos(a), cy + r * math.sin(a)
        tip = (px + tx * head * 0.9, py + ty * head * 0.9)
        nx, ny = math.cos(a), math.sin(a)
        pts = [(px + nx * head * 0.6, py + ny * head * 0.6), tip, (px - nx * head * 0.6, py - ny * head * 0.6)]
        fill_path(c, path_poly(c, pts), color)


def chevrons(c, x, y, w, h, n, color, gap=0.35, thick=0.28, up=False):
    """n chevrons inside the box, pointing right (or up)."""
    for i in range(n):
        if up:
            yy = y + i * (h / n)
            pts = [(x, yy), (x + w / 2, yy + h / n * (1 - gap) * 0.9), (x + w, yy), (x + w, yy + thick), (x + w / 2, yy + h / n * (1 - gap) * 0.9 + thick), (x, yy + thick)]
        else:
            xx = x + i * (w / n)
            pts = [(xx, y + h), (xx + w / n * (1 - gap), y + h / 2), (xx, y), (xx + thick, y), (xx + thick + w / n * (1 - gap), y + h / 2), (xx + thick, y + h)]
        area = sum(pts[k][0] * pts[(k + 1) % 6][1] - pts[(k + 1) % 6][0] * pts[k][1] for k in range(6))
        fill_path(c, path_poly(c, pts if area > 0 else pts[::-1]), color)


# ---------------------------------------------------------------- print pages
class Sticker:
    def __init__(self, sid, title, w, h, shape, draw, at=(0, 0)):
        self.sid, self.title, self.w, self.h, self.shape, self.draw, self.at = sid, title, w, h, shape, draw, at
        assert w >= 5 and h >= 5, f"{sid}: stickers must be at least 5 x 5 in ({w} x {h})"

    def die(self, c, ox, oy, d=0.0):
        """the sticker outline (shape) with origin offset, inflated by d"""
        kind, *args = self.shape
        if kind == "rrect":
            return path_rrect(c, ox, oy, self.w, self.h, args[0], d)
        if kind == "circle":
            return path_circle(c, ox + self.w / 2, oy + self.h / 2, self.w / 2, d)
        if kind == "poly":
            pts = [(ox + px, oy + py) for px, py in args[0]]
            return path_poly(c, pts, d, args[1] if len(args) > 1 else 0.0)
        raise ValueError(kind)


MARGIN = 0.75


def print_page(c, st, draft_name):
    """one sticker per page, at 100%: artwork to bleed, CutContour die line, crop marks, slug line."""
    pw, ph = st.w + 2 * MARGIN, st.h + 2 * MARGIN
    c.setPageSize((pw * IN, ph * IN))
    ox, oy = MARGIN, MARGIN
    c.saveState()
    c.clipPath(st.die(c, ox, oy, BLEED), stroke=0, fill=0)
    c.translate(ox * IN, oy * IN)
    st.draw(c, BLEED)                                 # artwork, told how far to extend backgrounds
    c.restoreState()
    c.saveState()
    c.setStrokeOverprint(True)
    stroke_path(c, st.die(c, ox, oy), CUT, 0.25)
    c.restoreState()
    reg = CMYKColor(1, 1, 1, 1)
    c.setStrokeColor(reg); c.setLineWidth(0.25)
    for (x, y) in ((ox, oy), (ox + st.w, oy), (ox, oy + st.h), (ox + st.w, oy + st.h)):
        sx = -1 if x == ox else 1; sy = -1 if y == oy else 1
        c.line((x + sx * 0.25) * IN, y * IN, (x + sx * 0.6) * IN, y * IN)
        c.line(x * IN, (y + sy * 0.25) * IN, x * IN, (y + sy * 0.6) * IN)
    text(c, f"AVITOR stickers · {draft_name} · {st.sid} {st.title} · {st.w:g} x {st.h:g} in (trim) · bleed {BLEED} in · die line = CutContour",
         0.25, 0.25, 6.5, "SFR", "ink", align="l")
    c.showPage()


def layout_page(c, stickers, draft_name, panel=36.0, note=""):
    """36 x 36 in placement guide at 100%: the panel, every sticker at its spot, ids."""
    c.setPageSize((panel * IN + 2 * IN, panel * IN + 3 * IN))
    ox, oy = 1.0, 1.0
    p = path_rrect(c, ox, oy, panel, panel, 0.3)
    fill_path(c, p, INK["paper"])
    stroke_path(c, p, "grey", 1.0)
    c.setDash(6, 6)
    for k in range(1, 6):
        c.setStrokeColor(INK["grey"]); c.setLineWidth(0.3)
        c.line((ox + k * panel / 6) * IN, oy * IN, (ox + k * panel / 6) * IN, (oy + panel) * IN)
        c.line(ox * IN, (oy + k * panel / 6) * IN, (ox + panel) * IN, (oy + k * panel / 6) * IN)
    c.setDash()
    for st in stickers:
        x, y = st.at
        c.saveState()
        c.clipPath(st.die(c, ox + x, oy + y), stroke=0, fill=0)
        c.translate((ox + x) * IN, (oy + y) * IN)
        st.draw(c, 0.0)
        c.restoreState()
        stroke_path(c, st.die(c, ox + x, oy + y), "grey", 0.5, dash=(3, 3))
        text(c, st.sid, ox + x + 0.15, oy + y - 0.35, 14, "SFB", "ink", align="l")
    text(c, f"{draft_name} — placement guide on the 3 ft x 3 ft panel (this page prints at 100%; dashed grid = 6 in)", ox, oy + panel + 1.2, 28, "SFB", "ink", align="l")
    if note:
        text(c, note, ox, oy + panel + 0.55, 18, "SFR", "ink", align="l")
    c.showPage()
