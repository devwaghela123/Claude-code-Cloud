"""Print toolkit for AVITOR stickers v2. Units are millimetres; ReportLab draws in points.

Legibility is enforced, not hoped for: every line of text is set by its CAP HEIGHT in mm and given the distance it must
be read from. A line fails the build if  cap height < distance / 150  or  cap height < 3.0 mm.
(Normal 6/6 vision resolves letters ~5 arc-minutes tall = distance / 688. Distance / 150 is ~4.6x that, so the line still
reads for people with weak or uncorrected eyesight. 3.0 mm caps is about 12 pt in Inter.)
All text is shaped with HarfBuzz (correct kerning and correct Hindi conjuncts) and written as vector outlines, so the
print shop never substitutes a font."""
import math, os, re
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from reportlab.lib.colors import CMYKColor, CMYKColorSep

MM = 72.0 / 25.4
BLEED = 3.0           # mm
MARK = 14.0           # mm margin outside bleed for crop marks + slug
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

def cmyk(c, m, y, k): return CMYKColor(c / 100, m / 100, y / 100, k / 100)
CUT = CMYKColorSep(0, 1, 0, 0, spotName="CutContour")

# ------------------------------------------------------------------ legibility log
RULE_DIV, FLOOR = 150.0, 3.0
LOG = []          # (family, sticker, text, cap_mm, distance_m, required_mm)
CTX = {"family": "", "sticker": ""}

class LegibilityError(Exception): pass

def need(cap_mm, dist_m, text):
    if not CTX.get("check", True): return
    req = max(FLOOR, dist_m * 1000 / RULE_DIV)
    LOG.append((CTX["family"], CTX["sticker"], text, round(cap_mm, 2), dist_m, round(req, 2)))
    if cap_mm + 1e-6 < req:
        raise LegibilityError(f"{CTX['family']}/{CTX['sticker']}: '{text}' cap {cap_mm:.2f} mm < {req:.2f} mm needed at {dist_m} m")

# ------------------------------------------------------------------ fonts (HarfBuzz shaping -> outlines)
_F = {}
def font(name):
    if name not in _F:
        path = os.path.join(FONTS, name + ".ttf")
        blob = hb.Blob.from_file_path(path)
        tt = TTFont(path)
        upm = tt["head"].unitsPerEm
        cap = getattr(tt["OS/2"], "sCapHeight", 0) or 0
        gs = tt.getGlyphSet()
        if not cap:                                   # measure the H
            from fontTools.pens.boundsPen import BoundsPen
            bp = BoundsPen(gs); gs[tt.getBestCmap()[ord("H")]].draw(bp); cap = bp.bounds[3]
        _F[name] = dict(hbfont=hb.Font(hb.Face(blob)), gs=gs, order=tt.getGlyphOrder(), upm=upm, cap=cap,
                        asc=tt["hhea"].ascent, desc=tt["hhea"].descent)
    return _F[name]

class _Pen(BasePen):
    def __init__(self, gs, p, ox, oy, s):
        super().__init__(gs); self.p, self.ox, self.oy, self.s = p, ox, oy, s
    def _moveTo(self, a): self.p.moveTo(self.ox + a[0] * self.s, self.oy + a[1] * self.s)
    def _lineTo(self, a): self.p.lineTo(self.ox + a[0] * self.s, self.oy + a[1] * self.s)
    def _curveToOne(self, a, b, c):
        s, ox, oy = self.s, self.ox, self.oy
        self.p.curveTo(ox + a[0] * s, oy + a[1] * s, ox + b[0] * s, oy + b[1] * s, ox + c[0] * s, oy + c[1] * s)
    def _qCurveToOne(self, a, b):
        x0, y0 = self._getCurrentPoint()
        c1 = (x0 + 2 / 3 * (a[0] - x0), y0 + 2 / 3 * (a[1] - y0)); c2 = (b[0] + 2 / 3 * (a[0] - b[0]), b[1] + 2 / 3 * (a[1] - b[1]))
        self._curveToOne(c1, c2, b)
    def _closePath(self): self.p.close()

def _shape(text, fname):
    f = font(fname)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(f["hbfont"], buf, {"kern": True, "liga": True})
    return f, buf.glyph_infos, buf.glyph_positions

def size_for_cap(fname, cap_mm):
    f = font(fname); return cap_mm * MM * f["upm"] / f["cap"]          # point size

def width(text, fname, cap_mm, track=0.0):
    f, infos, pos = _shape(text, fname)
    s = size_for_cap(fname, cap_mm) / f["upm"]
    return (sum(p.x_advance for p in pos) * s + track * size_for_cap(fname, cap_mm) * max(0, len(infos) - 1)) / MM

def text(c, s, fname, cap_mm, x, y, color, align="l", track=0.0, dist=0.5, check=True):
    """Draw s with its baseline at y (mm), x = left/centre/right per align. Returns width in mm."""
    if check: need(cap_mm, dist, s)
    f, infos, pos = _shape(s, fname)
    size = size_for_cap(fname, cap_mm); k = size / f["upm"]; tr = track * size
    w = (sum(p.x_advance for p in pos) * k + tr * max(0, len(infos) - 1)) / MM
    x0 = x - (w / 2 if align == "c" else (w if align == "r" else 0))
    p = c.beginPath(); cx = x0 * MM; y0 = y * MM
    for info, ps in zip(infos, pos):
        f["gs"][f["order"][info.codepoint]].draw(_Pen(f["gs"], p, cx + ps.x_offset * k, y0 + ps.y_offset * k, k))
        cx += ps.x_advance * k + tr
    c.setFillColor(color); c.drawPath(p, stroke=0, fill=1, fillMode=1)
    return w

def fit(s, fname, cap_mm, max_w, track=0.0):
    """largest cap height <= cap_mm that fits max_w (mm)"""
    w = width(s, fname, cap_mm, track)
    return cap_mm if w <= max_w else cap_mm * max_w / w

def wrap(s, fname, cap_mm, max_w, track=0.0):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if width(t, fname, cap_mm, track) <= max_w or not cur: cur = t
        else: lines.append(cur); cur = wd
    if cur: lines.append(cur)
    return lines

def para(c, s, fname, cap_mm, x, y_top, max_w, color, lead=1.85, align="l", track=0.0, dist=0.5, check=True):
    """wrapped text block; first baseline at y_top - cap; baseline step = cap x lead. Returns the last baseline y."""
    y = y_top - cap_mm; last = y
    for ln in wrap(s, fname, cap_mm, max_w, track):
        text(c, ln, fname, cap_mm, x, y, color, align, track, dist, check); last = y; y -= cap_mm * lead
    return last

def para_h(s, fname, cap_mm, max_w, lead=1.85, track=0.0):
    n = len(wrap(s, fname, cap_mm, max_w, track)); return cap_mm + (n - 1) * cap_mm * lead

# ------------------------------------------------------------------ the wordmark (official SVG, no delta symbol)
_TOK = re.compile(r"[MLHVCZmlhvcz]|-?\d*\.?\d+(?:[eE][-+]?\d+)?")
def _parse_d(d):
    toks = _TOK.findall(d); ops, i, cmd, cx, cy, sx, sy = [], 0, None, 0.0, 0.0, 0.0, 0.0
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; i += 1
            if cmd in "Zz": ops.append(("Z",)); cx, cy = sx, sy
            continue
        rel = cmd.islower(); C = cmd.upper()
        if C == "M":
            x, y = float(toks[i]), float(toks[i + 1]); i += 2
            if rel: x += cx; y += cy
            ops.append(("M", x, y)); cx, cy, sx, sy = x, y, x, y; cmd = "l" if rel else "L"
        elif C == "L":
            x, y = float(toks[i]), float(toks[i + 1]); i += 2
            if rel: x += cx; y += cy
            ops.append(("L", x, y)); cx, cy = x, y
        elif C == "H":
            x = float(toks[i]); i += 1; x = x + cx if rel else x; ops.append(("L", x, cy)); cx = x
        elif C == "V":
            y = float(toks[i]); i += 1; y = y + cy if rel else y; ops.append(("L", cx, y)); cy = y
        elif C == "C":
            v = [float(toks[i + k]) for k in range(6)]; i += 6
            if rel: v = [v[k] + (cx if k % 2 == 0 else cy) for k in range(6)]
            ops.append(("C", *v)); cx, cy = v[4], v[5]
        else: i += 1
    return ops

def _load(fname):
    s = open(os.path.join(ROOT, "materials", "08_brand", "logos_white", fname)).read()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]
    parts = []
    for m in re.finditer(r'<g([^>]*)>\s*<path d="([^"]*)"[^>]*fill="(#[0-9A-Fa-f]{6})"', s):
        attrs, d, fill = m.groups(); tx = ty = 0.0; sc = 1.0
        tm = re.search(r"translate\(([-\d.]+),([-\d.]+)\)\s*scale\(([-\d.]+)\)", attrs)
        if tm: tx, ty, sc = (float(v) for v in tm.groups())
        gid = re.search(r'id="([^"]+)"', attrs).group(1)
        parts.append((gid, fill.upper(), [(o[0], *[(v * sc + (tx if k % 2 == 0 else ty)) for k, v in enumerate(o[1:])]) for o in _parse_d(d)]))
    return vb, parts
WORDMARK = _load("AVITOR-wordmark-R-white.svg")
RED, BLUE = cmyk(0, 100, 90, 4), cmyk(95, 55, 0, 0)

def wordmark(c, x, y, w, ink, bars=True, tagline=False, bar_red=None, bar_blue=None):
    """bottom-left at (x, y) mm, width w mm. Returns height in mm. Tagline off by default (it is too small at sticker sizes)."""
    (vx, vy, vw, vh), parts = WORDMARK
    use = [p for p in parts if tagline or p[0] != "tagline"]
    ys = [o[k] for _, _, ops in use for o in ops if o[0] != "Z" for k in range(2, len(o), 2)]
    top, bot = min(ys), max(ys); hh = bot - top
    k = w * MM / vw
    for gid, fill, ops in use:
        if fill == "#FFFFFF": col = ink
        elif fill in ("#F71426", "#F1041C"):
            if not bars: continue
            col = bar_red or RED
        else:
            if not bars: continue
            col = bar_blue or BLUE
        p = c.beginPath()
        X = lambda px: x * MM + (px - vx) * k
        Y = lambda py: y * MM + (bot - py) * k
        for o in ops:
            if o[0] == "M": p.moveTo(X(o[1]), Y(o[2]))
            elif o[0] == "L": p.lineTo(X(o[1]), Y(o[2]))
            elif o[0] == "C": p.curveTo(X(o[1]), Y(o[2]), X(o[3]), Y(o[4]), X(o[5]), Y(o[6]))
            else: p.close()
        c.setFillColor(col); c.drawPath(p, stroke=0, fill=1, fillMode=1)
    return w * hh / vw

def wordmark_h(w, tagline=False):
    (vx, vy, vw, vh), parts = WORDMARK
    ys = [o[k] for g, _, ops in parts if tagline or g != "tagline" for o in ops if o[0] != "Z" for k in range(2, len(o), 2)]
    return w * (max(ys) - min(ys)) / vw

# ------------------------------------------------------------------ shapes
def rrect(c, x, y, w, h, r, fill=None, stroke=None, lw=0.0):
    p = c.beginPath(); p.roundRect(x * MM, y * MM, w * MM, h * MM, max(0.0, r) * MM)
    if fill is not None: c.setFillColor(fill)
    if stroke is not None: c.setStrokeColor(stroke); c.setLineWidth(lw * MM)
    c.drawPath(p, stroke=1 if stroke is not None else 0, fill=1 if fill is not None else 0)

def rect(c, x, y, w, h, fill): c.setFillColor(fill); c.rect(x * MM, y * MM, w * MM, h * MM, stroke=0, fill=1)

def line(c, x1, y1, x2, y2, col, lw):
    c.setStrokeColor(col); c.setLineWidth(lw * MM); c.setLineCap(0); c.line(x1 * MM, y1 * MM, x2 * MM, y2 * MM)

def poly(c, pts, fill=None, stroke=None, lw=0.0, close=True):
    p = c.beginPath(); p.moveTo(pts[0][0] * MM, pts[0][1] * MM)
    for q in pts[1:]: p.lineTo(q[0] * MM, q[1] * MM)
    if close: p.close()
    if fill is not None: c.setFillColor(fill)
    if stroke is not None: c.setStrokeColor(stroke); c.setLineWidth(lw * MM); c.setLineJoin(1)
    c.drawPath(p, stroke=1 if stroke is not None else 0, fill=1 if fill is not None else 0)

def circle(c, x, y, r, fill=None, stroke=None, lw=0.0):
    if fill is not None: c.setFillColor(fill)
    if stroke is not None: c.setStrokeColor(stroke); c.setLineWidth(lw * MM)
    c.circle(x * MM, y * MM, r * MM, stroke=1 if stroke is not None else 0, fill=1 if fill is not None else 0)

def hgrad(c, x, y, w, h, stops, steps=120):
    """horizontal gradient as thin vector strips (prints reliably everywhere, unlike PDF shadings in some RIPs)"""
    for i in range(steps):
        t = i / (steps - 1); col = _mix(stops, t)
        rect(c, x + w * i / steps, y, w / steps + 0.05, h, col)

def _mix(stops, t):
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]; t1, c1 = stops[i + 1]
        if t <= t1:
            u = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return CMYKColor(*[a + (b - a) * u for a, b in zip((c0.cyan, c0.magenta, c0.yellow, c0.black), (c1.cyan, c1.magenta, c1.yellow, c1.black))])
    return stops[-1][1]

# ------------------------------------------------------------------ icons (drawn in a square box: x, y = bottom-left, s = size mm)
def icon(c, name, x, y, s, col, bg=None):
    cx, cy, r = x + s / 2, y + s / 2, s / 2
    c.setStrokeColor(col); c.setFillColor(col); c.setLineCap(1); c.setLineJoin(1)
    if name == "snow":
        lw = s * 0.075; c.setLineWidth(lw * MM)
        for i in range(3):
            a = math.pi / 3 * i
            dx, dy = math.cos(a) * r * 0.92, math.sin(a) * r * 0.92
            c.line((cx - dx) * MM, (cy - dy) * MM, (cx + dx) * MM, (cy + dy) * MM)
            for sgn in (1, -1):
                for t in (0.55,):
                    px, py = cx + sgn * dx * t, cy + sgn * dy * t
                    for b in (1, -1):
                        aa = a + (math.pi if sgn < 0 else 0) + b * 0.75
                        c.line(px * MM, py * MM, (px - math.cos(aa) * r * 0.30) * MM, (py - math.sin(aa) * r * 0.30) * MM)
    elif name == "sun":
        circle(c, cx, cy, r * 0.42, fill=col)
        c.setLineWidth(s * 0.075 * MM)
        for i in range(8):
            a = math.pi / 4 * i
            c.line((cx + math.cos(a) * r * 0.62) * MM, (cy + math.sin(a) * r * 0.62) * MM, (cx + math.cos(a) * r * 0.92) * MM, (cy + math.sin(a) * r * 0.92) * MM)
    elif name in ("drop", "drop_hot"):
        p = c.beginPath(); top = y + s * 0.96; bc = y + s * 0.34; rr = s * 0.31
        p.moveTo(cx * MM, top * MM)
        p.curveTo((cx + rr * 0.35) * MM, (top - s * 0.18) * MM, (cx + rr) * MM, (bc + rr * 0.55) * MM, (cx + rr) * MM, bc * MM)
        p.curveTo((cx + rr) * MM, (bc - rr * 0.56) * MM, (cx + rr * 0.56) * MM, (bc - rr) * MM, cx * MM, (bc - rr) * MM)
        p.curveTo((cx - rr * 0.56) * MM, (bc - rr) * MM, (cx - rr) * MM, (bc - rr * 0.56) * MM, (cx - rr) * MM, bc * MM)
        p.curveTo((cx - rr) * MM, (bc + rr * 0.55) * MM, (cx - rr * 0.35) * MM, (top - s * 0.18) * MM, cx * MM, top * MM)
        p.close(); c.drawPath(p, stroke=0, fill=1)
    elif name == "flame":
        p = c.beginPath(); b = y + s * 0.06
        p.moveTo(cx * MM, b * MM)
        p.curveTo((cx - r * 0.75) * MM, b * MM, (cx - r * 0.8) * MM, (y + s * 0.5) * MM, (cx - r * 0.35) * MM, (y + s * 0.68) * MM)
        p.curveTo((cx - r * 0.3) * MM, (y + s * 0.55) * MM, (cx - r * 0.1) * MM, (y + s * 0.5) * MM, (cx - r * 0.05) * MM, (y + s * 0.55) * MM)
        p.curveTo((cx - r * 0.2) * MM, (y + s * 0.8) * MM, (cx + r * 0.05) * MM, (y + s * 0.9) * MM, (cx + r * 0.15) * MM, (y + s * 0.96) * MM)
        p.curveTo((cx + r * 0.3) * MM, (y + s * 0.75) * MM, (cx + r * 0.85) * MM, (y + s * 0.6) * MM, (cx + r * 0.75) * MM, (y + s * 0.3) * MM)
        p.curveTo((cx + r * 0.65) * MM, (y + s * 0.12) * MM, (cx + r * 0.35) * MM, b * MM, cx * MM, b * MM)
        p.close(); c.drawPath(p, stroke=0, fill=1)
    elif name == "fan":
        for i in range(3):
            a = 2 * math.pi / 3 * i + 0.3
            p = c.beginPath(); p.moveTo(cx * MM, cy * MM)
            a1, a2 = a - 0.25, a + 0.75
            p.curveTo((cx + math.cos(a1) * r * 0.9) * MM, (cy + math.sin(a1) * r * 0.9) * MM, (cx + math.cos(a2) * r * 1.05) * MM, (cy + math.sin(a2) * r * 1.05) * MM,
                      (cx + math.cos(a + 0.5) * r * 0.25) * MM, (cy + math.sin(a + 0.5) * r * 0.25) * MM)
            p.close(); c.drawPath(p, stroke=0, fill=1)
        circle(c, cx, cy, r * 0.16, fill=col)
        if bg is not None: circle(c, cx, cy, r * 0.07, fill=bg)
    elif name == "bolt":
        pts = [(0.58, 0.98), (0.20, 0.44), (0.47, 0.44), (0.36, 0.02), (0.80, 0.58), (0.52, 0.58), (0.66, 0.98)]
        poly(c, [(x + s * a, y + s * b) for a, b in pts], fill=col)
    elif name == "star":
        pts = []
        for i in range(10):
            a = math.pi / 2 + math.pi / 5 * i; rr = r if i % 2 == 0 else r * 0.43
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 1.0 - r * 0.06))
        poly(c, pts, fill=col)
    elif name == "house":
        lw = s * 0.08; c.setLineWidth(lw * MM)
        poly(c, [(x + s * 0.12, y + s * 0.5), (cx, y + s * 0.9), (x + s * 0.88, y + s * 0.5)], stroke=col, lw=lw, close=False)
        poly(c, [(x + s * 0.24, y + s * 0.58), (x + s * 0.24, y + s * 0.1), (x + s * 0.76, y + s * 0.1), (x + s * 0.76, y + s * 0.58)], stroke=col, lw=lw, close=False)
    elif name == "earth":
        lw = s * 0.09
        line(c, cx, y + s * 0.95, cx, y + s * 0.5, col, lw)
        for i, ww in enumerate((0.9, 0.6, 0.3)):
            yy = y + s * (0.5 - i * 0.17); line(c, cx - s * ww / 2, yy, cx + s * ww / 2, yy, col, lw)
    elif name == "phone":
        rrect(c, x + s * 0.3, y + s * 0.05, s * 0.4, s * 0.9, s * 0.07, stroke=col, lw=s * 0.07)
        line(c, cx - s * 0.06, y + s * 0.15, cx + s * 0.06, y + s * 0.15, col, s * 0.06)
    elif name == "wind":
        lw = s * 0.08
        for i, (yy, ln) in enumerate(((0.7, 0.62), (0.5, 0.82), (0.3, 0.55))):
            line(c, x + s * 0.08, y + s * yy, x + s * (0.08 + ln), y + s * yy, col, lw)
    elif name == "gauge":
        c.setLineWidth(s * 0.08 * MM)
        p = c.beginPath(); p.arc((cx - r * 0.9) * MM, (cy - r * 0.9) * MM, (cx + r * 0.9) * MM, (cy + r * 0.9) * MM, -30, 240); c.drawPath(p, stroke=1, fill=0)
        line(c, cx, cy, cx + r * 0.55, cy + r * 0.45, col, s * 0.08); circle(c, cx, cy, r * 0.12, fill=col)
    elif name == "wrench":
        line(c, x + s * 0.2, y + s * 0.2, x + s * 0.66, y + s * 0.66, col, s * 0.14)
        circle(c, x + s * 0.72, y + s * 0.72, s * 0.2, fill=col)
        if bg is not None: circle(c, x + s * 0.8, y + s * 0.8, s * 0.09, fill=bg)

def tri(c, x, y, s, yellow, black, glyph=None, glyph_col=None):
    """ISO 3864-style warning triangle (yellow, black border), x, y bottom-left of its bounding box, s = side."""
    h = s * math.sqrt(3) / 2; rr = s * 0.06
    pts = [(x, y), (x + s, y), (x + s / 2, y + h)]
    poly(c, pts, fill=black)
    t = s * 0.09; inner = [(x + t * 1.73, y + t), (x + s - t * 1.73, y + t), (x + s / 2, y + h - t * 2)]
    poly(c, inner, fill=yellow)
    if glyph:
        g = s * 0.46; icon(c, glyph, x + s / 2 - g / 2, y + s * 0.12, g, glyph_col or black, bg=yellow)
    return h

# ------------------------------------------------------------------ IS 2379 pipeline colours (IS 5 shades), ISO 3864 safety colours
SEA_GREEN = cmyk(72, 8, 62, 18)        # IS 5 shade 217 (approximate CMYK; match to the IS 5 card on press)
CANARY = cmyk(0, 8, 88, 0)             # IS 5 shade 309
LIGHT_GREY = cmyk(10, 5, 7, 22)        # IS 5 shade 631
SAFE_YELLOW, SAFE_RED, BLACK, WHITE = cmyk(0, 12, 100, 0), cmyk(0, 100, 95, 3), cmyk(60, 50, 40, 100), cmyk(0, 0, 0, 0)

def is_arrow(c, x, y, h, col, left=False):
    """IS 2379 Fig 6A arrow (125 x 65 mm for DN <= 200), scaled to height h; x, y bottom-left."""
    k = h / 65.0; W = 125 * k; head = 30 * k; sh = 20 * k
    if not left:
        pts = [(x, y + h / 2 - sh / 2), (x + W - head, y + h / 2 - sh / 2), (x + W - head, y), (x + W, y + h / 2), (x + W - head, y + h), (x + W - head, y + h / 2 + sh / 2), (x, y + h / 2 + sh / 2)]
    else:
        pts = [(x + W, y + h / 2 - sh / 2), (x + head, y + h / 2 - sh / 2), (x + head, y), (x, y + h / 2), (x + head, y + h), (x + head, y + h / 2 + sh / 2), (x + W, y + h / 2 + sh / 2)]
    poly(c, pts, fill=col); return W

# ------------------------------------------------------------------ print page (bleed, CutContour, crop marks, slug)
def cut_path(c, x, y, w, h, r, shape="rrect"):
    c.setStrokeColor(CUT); c.setLineWidth(0.25); c.setStrokeOverprint(True) if hasattr(c, "setStrokeOverprint") else None
    p = c.beginPath()
    if shape == "circle": p.circle((x + w / 2) * MM, (y + h / 2) * MM, w / 2 * MM)
    elif shape == "arch":
        rr = w / 2
        p.moveTo(x * MM, y * MM); p.lineTo((x + w) * MM, y * MM); p.lineTo((x + w) * MM, (y + h - rr) * MM)
        p.arcTo(x * MM, (y + h - 2 * rr) * MM, (x + w) * MM, (y + h) * MM, 0, 180); p.lineTo(x * MM, y * MM); p.close()
    else: p.roundRect(x * MM, y * MM, w * MM, h * MM, r * MM)
    c.drawPath(p, stroke=1, fill=0)

def crop_marks(c, x, y, w, h):
    c.setStrokeColor(cmyk(100, 100, 100, 100)); c.setLineWidth(0.3)
    L, g = 6, BLEED + 1.5
    for (px, py, sx, sy) in ((x, y, -1, -1), (x + w, y, 1, -1), (x, y + h, -1, 1), (x + w, y + h, 1, 1)):
        c.line((px + sx * g) * MM, py * MM, (px + sx * (g + L)) * MM, py * MM)
        c.line(px * MM, (py + sy * g) * MM, px * MM, (py + sy * (g + L)) * MM)
