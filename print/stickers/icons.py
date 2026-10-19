"""Small vector icons for the stickers (inches)."""
import math

from kit import IN, INK, fill_path, path_poly, stroke_path, arrow_poly


def _col(color):
    return INK[color] if isinstance(color, str) else color


def snowflake(c, cx, cy, r, color, w=0.09):
    for k in range(3):
        a = math.radians(90 + k * 60)
        dx, dy = math.cos(a) * r, math.sin(a) * r
        p = c.beginPath(); p.moveTo((cx - dx) * IN, (cy - dy) * IN); p.lineTo((cx + dx) * IN, (cy + dy) * IN)
        stroke_path(c, p, color, w * IN)
        for sgn in (1, -1):
            bx, by = cx + dx * 0.62 * sgn, cy + dy * 0.62 * sgn
            for side in (1, -1):
                b = a + (math.pi if sgn < 0 else 0) + side * math.radians(140)
                q = c.beginPath(); q.moveTo(bx * IN, by * IN); q.lineTo((bx + math.cos(b) * r * 0.32) * IN, (by + math.sin(b) * r * 0.32) * IN)
                stroke_path(c, q, color, w * 0.85 * IN)


def drop(c, cx, cy, h, color):
    w = h * 0.68
    p = c.beginPath()
    p.moveTo(cx * IN, (cy + h / 2) * IN)
    p.curveTo((cx + w * 0.18) * IN, (cy + h * 0.25) * IN, (cx + w / 2) * IN, (cy + h * 0.02) * IN, (cx + w / 2) * IN, (cy - h * 0.16) * IN)
    p.curveTo((cx + w / 2) * IN, (cy - h * 0.38) * IN, (cx + w * 0.26) * IN, (cy - h / 2) * IN, cx * IN, (cy - h / 2) * IN)
    p.curveTo((cx - w * 0.26) * IN, (cy - h / 2) * IN, (cx - w / 2) * IN, (cy - h * 0.38) * IN, (cx - w / 2) * IN, (cy - h * 0.16) * IN)
    p.curveTo((cx - w / 2) * IN, (cy + h * 0.02) * IN, (cx - w * 0.18) * IN, (cy + h * 0.25) * IN, cx * IN, (cy + h / 2) * IN)
    p.close()
    fill_path(c, p, color)


def bolt(c, cx, cy, h, color):
    s = h / 1.0
    pts = [(0.08, 0.5), (-0.26, -0.04), (-0.02, -0.04), (-0.1, -0.5), (0.26, 0.06), (0.02, 0.06)]
    pts = [(cx + x * s, cy + y * s) for x, y in pts][::-1]
    fill_path(c, path_poly(c, pts), color)


def sun(c, cx, cy, r, color, w=0.08):
    p = c.beginPath(); p.circle(cx * IN, cy * IN, r * 0.42 * IN); fill_path(c, p, color)
    for k in range(8):
        a = math.radians(k * 45)
        q = c.beginPath(); q.moveTo((cx + math.cos(a) * r * 0.62) * IN, (cy + math.sin(a) * r * 0.62) * IN)
        q.lineTo((cx + math.cos(a) * r) * IN, (cy + math.sin(a) * r) * IN)
        stroke_path(c, q, color, w * IN)


def thermo_arrow(c, cx, cy, h, color, up=True):
    """a slim arrow, up (warmer) or down (cooler)"""
    y0, y1 = (cy - h / 2, cy + h / 2) if up else (cy + h / 2, cy - h / 2)
    fill_path(c, path_poly(c, arrow_poly(cx, y0, cx, y1, h * 0.14, h * 0.42, h * 0.32)), color)


def shield_check(c, cx, cy, h, color, check="white"):
    w = h * 0.82
    p = c.beginPath()
    p.moveTo(cx * IN, (cy + h / 2) * IN)
    p.lineTo((cx + w / 2) * IN, (cy + h * 0.36) * IN)
    p.curveTo((cx + w / 2) * IN, (cy - h * 0.05) * IN, (cx + w * 0.3) * IN, (cy - h * 0.35) * IN, cx * IN, (cy - h / 2) * IN)
    p.curveTo((cx - w * 0.3) * IN, (cy - h * 0.35) * IN, (cx - w / 2) * IN, (cy - h * 0.05) * IN, (cx - w / 2) * IN, (cy + h * 0.36) * IN)
    p.close()
    fill_path(c, p, color)
    q = c.beginPath()
    q.moveTo((cx - w * 0.22) * IN, (cy + h * 0.0) * IN); q.lineTo((cx - w * 0.05) * IN, (cy - h * 0.16) * IN); q.lineTo((cx + w * 0.25) * IN, (cy + h * 0.17) * IN)
    stroke_path(c, q, check, h * 0.09 * IN)


def phone(c, cx, cy, h, color):
    p = c.beginPath(); p.roundRect((cx - h * 0.28) * IN, (cy - h / 2) * IN, h * 0.56 * IN, h * IN, h * 0.1 * IN)
    stroke_path(c, p, color, h * 0.07 * IN)
    q = c.beginPath(); q.circle(cx * IN, (cy - h * 0.36) * IN, h * 0.05 * IN); fill_path(c, q, color)


def text_on_circle(c, s, cx, cy, r, size, font, color, start_deg=90, track=0.0, inward=False, full=False):
    """characters laid clockwise around a circle starting at start_deg (inches; size in pt); full=True spreads them round the whole ring"""
    from reportlab.pdfbase import pdfmetrics
    from kit import _face
    font = _face(font, size)
    widths = [pdfmetrics.stringWidth(ch, font, size) / IN + track * size / IN for ch in s]
    if full:
        extra = (2 * math.pi * r - sum(widths)) / len(s)
        widths = [w + extra for w in widths]
    total = sum(widths)
    ang = math.radians(start_deg) + (total / 2) / r
    c.setFillColor(_col(color)); c.setFont(font, size)
    for ch, wch in zip(s, widths):
        mid = ang - (wch / 2) / r
        c.saveState()
        c.translate((cx + math.cos(mid) * r) * IN, (cy + math.sin(mid) * r) * IN)
        c.rotate(math.degrees(mid) - 90)
        c.drawCentredString(0, 0, ch)
        c.restoreState()
        ang -= wch / r
