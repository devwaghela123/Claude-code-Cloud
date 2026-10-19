"""Five sticker drafts for a 3 ft x 3 ft surface. Every sticker is at least 5 x 5 in.
Facts used only from the AVITOR deck: 16 / 30 deg C air, 7 / 55 deg C water, up to 40% less power*, no gas (only water),
3-year comprehensive warranty*, patent applied, +91 95941 32813."""
import math

from reportlab.lib.colors import CMYKColor

from kit import (IN, INK, Sticker, text, fit_size, logo, logo_h, path_rrect, path_circle, path_poly, arrow_poly, fill_path,
                 grad_path, stroke_path, arc_arrow, chevrons)
import icons

PHONE = "+91 95941 32813"


def bg(c, w, h, b, color):
    fill_path(c, path_rrect(c, -b, -b, w + 2 * b, h + 2 * b, 0), color)


def bg_grad(c, w, h, b, cols, vertical=False):
    p = path_rrect(c, -b, -b, w + 2 * b, h + 2 * b, 0)
    grad_path(c, p, 0, 0 if vertical else h * 0.5, 0 if vertical else w, h if vertical else h * 0.5, cols)


def glow(c, x, y, r, color, strength=0.55):
    col = INK[color]
    inner = CMYKColor(col.cyan * strength, col.magenta * strength, col.yellow * strength, col.black * strength)
    c.saveState()
    p = path_circle(c, x, y, r)
    c.clipPath(p, stroke=0, fill=0)
    c.radialGradient(x * IN, y * IN, r * IN, [inner, CMYKColor(0, 0, 0, 0, alpha=0)] if False else [inner, INK["navy"]], extend=False)
    c.restoreState()


COOL = ["ice", "blue"]
HOT = ["gold", "red"]


# ==================================================================================== draft 1: MIDNIGHT
def d1():
    nav = ["navy", "navy2"]

    def logo_st(c, b, w=17, h=6):
        bg_grad(c, w, h, b, nav)
        lw = 11.6
        logo(c, "lockup", (w - lw) / 2, (h - logo_h("lockup", lw)) / 2 + 0.05, lw, ink="white")

    def flow(medium, out):
        def draw(c, b, w=11, h=5):
            bg_grad(c, w, h, b, nav)
            cols = COOL if medium == "cold" else HOT
            cx = 1.35
            p = path_circle(c, cx, h / 2, 0.9); fill_path(c, p, "navy2")
            stroke_path(c, p, cols[0], 2.2)
            (icons.snowflake(c, cx, h / 2, 0.55, cols[0]) if medium == "cold" else icons.drop(c, cx, h / 2, 1.05, cols[0]))
            text(c, ("CHILLED WATER" if medium == "cold" else "HOT WATER"), 2.65, 3.05, 17, "SFM", cols[0], align="l", track=0.16)
            text(c, "OUT" if out else "IN", 2.6, 1.35, 88, "SFB", "white", align="l", track=-0.02)
            x0, x1 = (6.3, 10.3) if out else (10.3, 6.3)
            ap = path_poly(c, arrow_poly(x0, h / 2 - 0.35, x1, h / 2 - 0.35, 0.75, 2.1, 1.25))
            grad_path(c, ap, min(x0, x1), 0, max(x0, x1), 0, cols if out else cols[::-1])
        return draw

    def air(c, b, w=7.5, h=8.5):
        bg_grad(c, w, h, b, nav, vertical=True)
        for dx in (-1.9, 0, 1.9):
            ap = path_poly(c, arrow_poly(w / 2 + dx, 3.9, w / 2 + dx * 1.12, 7.6, 0.42, 1.25, 0.95))
            grad_path(c, ap, 0, 3.9, 0, 7.6, ["blue", "ice"])
        text(c, "AIR OUT", w / 2, 2.55, 44, "SFB", "white", track=0.04)
        text(c, "Keep the top clear.", w / 2, 1.8, 18, "SFR", "mist")
        text(c, "Do not block airflow.", w / 2, 1.15, 18, "SFR", "mist")

    def both(c, b, w=16, h=7.5):
        bg_grad(c, w, h, b, nav)
        cx, cy, r = 3.6, h / 2, 2.35
        arc_arrow(c, cx, cy, r, 200, 345, 0.42, "cyan", head=0.75)
        arc_arrow(c, cx, cy, r, 20, 165, 0.42, "red", head=0.75)
        icons.snowflake(c, cx - 0.62, cy, 0.5, "ice"); icons.drop(c, cx + 0.62, cy, 0.95, "amber")
        text(c, "COOL ROOMS  ·  HOT WATER", 7.0, 5.15, 17, "SFM", "ice", align="l", track=0.14)
        text(c, "Both at", 7.0, 3.55, 62, "SFB", "white", align="l")
        text(c, "the same time.", 7.0, 2.2, 62, "SFB", "amber", align="l")

    def pct(c, b, w=6.5, h=6.5):
        bg_grad(c, w, h, b, nav, vertical=True)
        text(c, "UP TO", w / 2, 5.15, 16, "SFM", "mist", track=0.3)
        text(c, "40%", w / 2, 2.6, 118, "SFB", "green", track=-0.03)
        text(c, "less power*", w / 2, 1.75, 26, "SFB", "white")
        text(c, "*Savings depend on how much cooling and", w / 2, 0.95, 8.5, "SFR", "mist")
        text(c, "hot water you use together.", w / 2, 0.75, 8.5, "SFR", "mist")

    def nogas(c, b, w=6.5, h=6.5):
        bg_grad(c, w, h, b, nav, vertical=True)
        icons.drop(c, w / 2, 4.3, 2.1, "cyan")
        text(c, "No gas inside.", w / 2, 2.15, 30, "SFB", "white")
        text(c, "Only water.", w / 2, 1.2, 30, "SFB", "ice")

    def patent(c, b, w=5.5, h=5.5):
        bg(c, w, h, b, "navy")
        r = w / 2
        stroke_path(c, path_circle(c, r, r, r - 0.32), "gold", 1.6)
        stroke_path(c, path_circle(c, r, r, r - 1.02), "gold", 0.8)
        icons.text_on_circle(c, "PATENT APPLIED · PATENT APPLIED · ", r, r, r - 0.75, 19, "SFB", "gold", start_deg=90, full=True)
        logo(c, "lockup", r - 1.05, r - 0.5, 2.1, ink="white", tagline=False)

    def temps(c, b, w=9, h=10):
        bg_grad(c, w, h, b, nav, vertical=True)
        text(c, "WHAT IT DELIVERS", 0.7, h - 1.05, 15, "SFM", "mist", align="l", track=0.25)
        rows = [("Cool air, down to", "16°C", "ice", "snow"), ("Warm air, up to", "30°C", "amber", "sun"),
                ("Chilled water, down to", "7°C", "cyan", "drop"), ("Hot water, up to", "55°C", "red", "drop")]
        for i, (lab, val, col, ic) in enumerate(rows):
            y = h - 2.75 - i * 1.95
            {"snow": lambda: icons.snowflake(c, 1.15, y + 0.3, 0.45, col), "sun": lambda: icons.sun(c, 1.15, y + 0.3, 0.5, col),
             "drop": lambda: icons.drop(c, 1.15, y + 0.3, 0.95, col)}[ic]()
            text(c, lab, 2.1, y + 0.55, 17, "SFR", "mist", align="l")
            text(c, val, 2.05, y - 0.35, 44, "SFB", col, align="l")
            if i < 3:
                p = c.beginPath(); p.moveTo(0.7 * IN, (y - 0.75) * IN); p.lineTo((w - 0.7) * IN, (y - 0.75) * IN); stroke_path(c, p, "navy2", 1.0)

    def warranty(c, b, w=16, h=5):
        bg_grad(c, w, h, b, nav)
        icons.shield_check(c, 1.6, h / 2, 2.4, "gold", check="navy")
        text(c, "3-year", 3.2, 2.6, 44, "SFB", "gold", align="l")
        text(c, "comprehensive warranty*", 3.2, 1.75, 22, "SFM", "white", align="l")
        p = c.beginPath(); p.moveTo(10.0 * IN, 1.0 * IN); p.lineTo(10.0 * IN, 4.0 * IN); stroke_path(c, p, "navy2", 1.2)
        icons.phone(c, 10.9, 2.75, 1.0, "white")
        text(c, "Service & enquiries", 11.6, 3.1, 16, "SFR", "mist", align="l")
        text(c, PHONE, 11.6, 2.15, 26, "SFB", "white", align="l")
        text(c, "*T&C apply", w - 0.45, 0.45, 8.5, "SFR", "mist", align="r")

    def clear(c, b, w=12, h=5):
        bg_grad(c, w, h, b, nav)
        for (x0, x1) in ((3.0, 0.8), (9.0, 11.2)):
            fill_path(c, path_poly(c, arrow_poly(x0, h / 2, x1, h / 2, 0.3, 1.0, 0.7)), "amber")
        text(c, "KEEP CLEAR", w / 2, 2.65, 34, "SFB", "white", track=0.06)
        text(c, "Leave open space around the unit", w / 2, 1.7, 18, "SFR", "mist")

    S = [
        Sticker("S01", "Brand", 17, 6, ("rrect", 0.6), logo_st, at=(1.5, 29.0)),
        Sticker("S02", "Patent applied seal", 5.5, 5.5, ("circle",), patent, at=(19.75, 29.25)),
        Sticker("S03", "Air out", 7.5, 8.5, ("rrect", 0.8), air, at=(27.0, 26.5)),
        Sticker("S04", "Both at the same time", 16, 7.5, ("rrect", 0.8), both, at=(1.5, 20.25)),
        Sticker("S05", "40% less power", 6.5, 6.5, ("rrect", 0.8), pct, at=(18.75, 20.75)),
        Sticker("S06", "No gas, only water", 6.5, 6.5, ("rrect", 0.8), nogas, at=(27.5, 18.75)),
        Sticker("S07", "Chilled water out", 11, 5, ("rrect", 0.6), flow("cold", True), at=(1.5, 13.75)),
        Sticker("S08", "Chilled water in", 11, 5, ("rrect", 0.6), flow("cold", False), at=(1.5, 7.75)),
        Sticker("S09", "Hot water out", 11, 5, ("rrect", 0.6), flow("hot", True), at=(13.5, 13.75)),
        Sticker("S10", "Hot water in", 11, 5, ("rrect", 0.6), flow("hot", False), at=(13.5, 7.75)),
        Sticker("S11", "What it delivers", 9, 10, ("rrect", 0.8), temps, at=(25.5, 7.75)),
        Sticker("S12", "Warranty & contact", 16, 5, ("rrect", 0.6), warranty, at=(1.5, 1.5)),
        Sticker("S13", "Keep clear", 12, 5, ("rrect", 0.6), clear, at=(18.5, 1.5)),
    ]
    return "Draft 1 - Midnight", "Navy, glowing red and blue flow - matches the keynote film.", S


# ==================================================================================== draft 2: GALLERY
def d2():
    ink = "navy"

    def card(c, w, h, b):
        bg(c, w, h, b, "white")

    def hair(c, x0, y0, x1, y1, cols, width=0.11):
        p = path_poly(c, arrow_poly(x0, y0, x1, y1, width, width * 5.5, width * 4.5))
        grad_path(c, p, min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), cols if x1 >= x0 and y1 >= y0 else cols[::-1])

    def logo_st(c, b, w=16, h=6):
        card(c, w, h, b)
        lw = 10.5
        logo(c, "lockup", (w - lw) / 2, (h - logo_h("lockup", lw)) / 2, lw, ink=ink)

    def flow(medium, out):
        def draw(c, b, w=10, h=5):
            card(c, w, h, b)
            cols = COOL if medium == "cold" else HOT
            text(c, "Chilled water" if medium == "cold" else "Hot water", 0.75, 3.25, 26, "SFM", ink, align="l")
            text(c, "out" if out else "in", 0.75, 1.75, 52, "SFB", cols[1], align="l")
            if out: hair(c, 4.0, 1.25, 9.2, 1.25, cols)
            else: hair(c, 9.2, 1.25, 4.0, 1.25, cols)
            p = c.beginPath(); p.circle((9.2 if out else 4.0) * IN, 1.25 * IN, 0.08 * IN)
        return draw

    def air(c, b, w=7, h=9):
        card(c, w, h, b)
        for k, dx in enumerate((-1.7, -0.55, 0.55, 1.7)):
            hair(c, w / 2 + dx, 3.6, w / 2 + dx * 1.25, 7.9 - abs(dx) * 0.35, ["ice", "blue"], 0.1)
        text(c, "Air out", w / 2, 2.0, 40, "SFB", ink)
        text(c, "Please keep the top clear", w / 2, 1.15, 17, "SFR", "grey")

    def both(c, b, w=18, h=6):
        card(c, w, h, b)
        p = path_rrect(c, 0.9, 2.55, w - 1.8, 0.16, 0.08)
        grad_path(c, p, 0.9, 0, w - 0.9, 0, ["ice", "blue", "amber", "red"], [0, 0.42, 0.58, 1])
        text(c, "Cool rooms.", 0.9, 3.4, 40, "SFB", "blue", align="l")
        text(c, "Hot water.", w - 0.9, 3.4, 40, "SFB", "red", align="r")
        text(c, "Both at the same time.", w / 2, 1.2, 34, "SFM", ink)

    def pct(c, b, w=6.5, h=6.5):
        card(c, w, h, b)
        text(c, "Up to", w / 2, 5.2, 20, "SFM", "grey")
        text(c, "40%", w / 2, 2.75, 110, "SFB", ink, track=-0.03)
        text(c, "less power*", w / 2, 1.85, 26, "SFM", "green")
        text(c, "*Savings depend on how much cooling and hot water you use together.", w / 2, 0.6, 6.8, "SFR", "grey")

    def nogas(c, b, w=6.5, h=6.5):
        card(c, w, h, b)
        icons.drop(c, w / 2, 4.3, 2.0, "cyan")
        text(c, "No gas inside.", w / 2, 2.1, 30, "SFB", ink)
        text(c, "Only water.", w / 2, 1.15, 30, "SFM", "cyan")

    def patent(c, b, w=5.5, h=5.5):
        card(c, w, h, b)
        r = w / 2
        p = path_circle(c, r, r, r - 0.3)
        grad_path(c, p, 0, 0, w, w, ["ice", "blue", "amber", "red"], [0, 0.45, 0.55, 1])
        fill_path(c, path_circle(c, r, r, r - 0.42), "white")
        icons.text_on_circle(c, "PATENT APPLIED · PATENT APPLIED · ", r, r, r - 0.9, 18, "SFM", ink, full=True)
        logo(c, "lockup", r - 0.95, r - 0.45, 1.9, ink=ink, tagline=False)

    def temps(c, b, w=16, h=6):
        card(c, w, h, b)
        cols = [("16°C", "Cool air", "blue"), ("30°C", "Warm air", "amber"), ("7°C", "Chilled water", "cyan"), ("55°C", "Hot water", "red")]
        for i, (v, lab, col) in enumerate(cols):
            x = 2.0 + i * 4.0
            text(c, v, x, 2.6, 52, "SFB", col)
            text(c, lab, x, 1.6, 17, "SFM", ink)
            if i: p = c.beginPath(); p.moveTo((x - 2.0) * IN, 1.4 * IN); p.lineTo((x - 2.0) * IN, 4.4 * IN); stroke_path(c, p, "mist", 0.8)

    def warranty(c, b, w=12, h=5):
        card(c, w, h, b)
        text(c, "3-year comprehensive warranty*", w / 2, 3.2, 26, "SFB", ink)
        text(c, PHONE, w / 2, 1.85, 30, "SFM", "blue")
        text(c, "*T&C apply", w / 2, 0.75, 9, "SFR", "grey")

    def clear(c, b, w=5.5, h=5.5):
        card(c, w, h, b)
        r = w / 2
        for a in (0, 90, 180, 270):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            hair(c, r + ca * 0.9, r + 0.35 + sa * 0.9, r + ca * 2.2, r + 0.35 + sa * 2.2, ["mist", "amber"], 0.1)
        text(c, "Keep", r, r + 0.5, 22, "SFB", ink)
        text(c, "clear", r, r + 0.0, 22, "SFB", ink)
        text(c, "Do not block airflow", r, 0.6, 12, "SFR", "grey")

    S = [
        Sticker("S01", "Brand", 16, 6, ("rrect", 3.0), logo_st, at=(10.0, 29.0)),
        Sticker("S02", "Air out", 7, 9, ("rrect", 3.5), air, at=(1.5, 25.0)),
        Sticker("S03", "Patent applied seal", 5.5, 5.5, ("circle",), patent, at=(28.5, 29.0)),
        Sticker("S04", "Both at the same time", 18, 6, ("rrect", 3.0), both, at=(9.0, 21.5)),
        Sticker("S05", "40% less power", 6.5, 6.5, ("circle",), pct, at=(28.0, 21.0)),
        Sticker("S06", "Chilled water out", 10, 5, ("rrect", 2.5), flow("cold", True), at=(1.5, 14.5)),
        Sticker("S07", "Chilled water in", 10, 5, ("rrect", 2.5), flow("cold", False), at=(13.0, 14.5)),
        Sticker("S08", "No gas, only water", 6.5, 6.5, ("circle",), nogas, at=(28.0, 13.0)),
        Sticker("S09", "Hot water out", 10, 5, ("rrect", 2.5), flow("hot", True), at=(1.5, 8.5)),
        Sticker("S10", "Hot water in", 10, 5, ("rrect", 2.5), flow("hot", False), at=(13.0, 8.5)),
        Sticker("S11", "Temperatures", 16, 6, ("rrect", 3.0), temps, at=(1.5, 1.0)),
        Sticker("S12", "Warranty & contact", 12, 5, ("rrect", 2.5), warranty, at=(19.0, 1.5)),
        Sticker("S13", "Keep clear", 5.5, 5.5, ("circle",), clear, at=(24.5, 7.0)),
    ]
    return "Draft 2 - Gallery", "White, quiet, Apple-clean: hairline gradient arrows, lots of air.", S


# ==================================================================================== draft 3: ARROWFORMS
def d3():
    """the stickers ARE arrows: die-cut arrow shapes that point the eye around the panel"""
    def arrow_shape(w, h, notch=True, head=0.38):
        hl = h * head * 2.2
        pts = [(0, 0), (w - hl, 0), (w, h / 2), (w - hl, h), (0, h)]
        if notch: pts.insert(5, (h * 0.45, h / 2))
        return pts[::-1] if False else pts

    def flow(medium, out, w=13, h=5):
        cols = COOL if medium == "cold" else HOT
        def draw(c, b):
            p = path_rrect(c, -b, -b, w + 2 * b, h + 2 * b, 0)
            if out: grad_path(c, p, 0, 0, w, 0, ["navy", cols[1], cols[0]], [0, 0.55, 1])
            else: grad_path(c, p, w, 0, 0, 0, ["navy", cols[1], cols[0]], [0, 0.55, 1])
            x = 2.6 if out else w - 2.6 - 6.4
            text(c, "CHILLED WATER" if medium == "cold" else "HOT WATER", x, 3.0, 19, "SFM", "white", align="l", track=0.14)
            text(c, "OUT" if out else "IN", x, 1.1, 72, "SFB", "white", align="l")
            chevrons(c, x + 4.4, 1.35, 2.2, 1.0, 3, "white", gap=0.45, thick=0.2) if out else None
        pts = arrow_shape(w, h)
        if not out:
            pts = [(w - x, y) for x, y in pts][::-1]
        return Sticker("", "", w, h, ("poly", pts, 0.18), draw)

    def up_arrow(w=8, h=10):
        pts = [(w * 0.22, 0), (w * 0.78, 0), (w * 0.78, h * 0.55), (w, h * 0.55), (w / 2, h), (0, h * 0.55), (w * 0.22, h * 0.55)]
        def draw(c, b):
            grad_path(c, path_rrect(c, -b, -b, w + 2 * b, h + 2 * b, 0), 0, 0, 0, h, ["navy", "blue", "ice"], [0, 0.6, 1])
            text(c, "AIR", w / 2, 3.3, 46, "SFB", "white", track=0.05)
            text(c, "OUT", w / 2, 1.6, 46, "SFB", "white", track=0.05)
            text(c, "KEEP CLEAR", w / 2, 0.75, 15, "SFM", "white")
        return Sticker("", "", w, h, ("poly", pts[::-1] if False else pts, 0.2), draw)

    def banner(w=18, h=6.5):
        pts = [(0, 0), (w - 1.6, 0), (w, h / 2), (w - 1.6, h), (0, h), (1.6, h / 2)]
        def draw(c, b):
            bg(c, w, h, b, "navy")
            lw = 11.0
            logo(c, "lockup", (w - lw) / 2 - 0.1, (h - logo_h("lockup", lw)) / 2, lw, ink="white")
        return Sticker("", "", w, h, ("poly", pts, 0.2), draw)

    def loop(w=12, h=12):
        def draw(c, b):
            bg(c, w, h, b, "navy")
            r = w / 2
            arc_arrow(c, r, r, r - 1.25, 205, 335, 0.6, "cyan", head=1.1)
            arc_arrow(c, r, r, r - 1.25, 25, 155, 0.6, "red", head=1.1)
            text(c, "Cool rooms.", r, r + 1.2, 38, "SFB", "ice")
            text(c, "Hot water.", r, r - 0.05, 38, "SFB", "amber")
            text(c, "At the same time.", r, r - 1.3, 24, "SFM", "white")
        return Sticker("", "", w, h, ("circle",), draw)

    def hexa(title_lines, sub, accent, icon=None, w=7, h=7):
        R = w / 2
        pts = [(R + R * math.cos(math.radians(30 + 60 * k)), R + R * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
        def draw(c, b):
            bg(c, w, h, b, "navy")
            stroke_path(c, path_poly(c, pts, -0.28, 0.3), accent, 2.0)
            heights = [size / 72 * 1.12 for _, size, _ in title_lines]
            block = sum(heights) + (1.45 if icon else 0)
            y = R + block / 2
            if icon:
                icon(c, R, y - 0.6); y -= 1.45
            for (s_, size, col), hh in zip(title_lines, heights):
                y -= hh
                text(c, s_, R, y + hh * 0.18, size, "SFB", col)
            if sub: text(c, sub, R, 1.2, 8, "SFR", "mist")
        return Sticker("", "", w, h, ("poly", pts, 0.35), draw)

    def plaque(w=13, h=5.5):
        pts = [(0, 0), (w, 0), (w, h), (0, h)]
        def draw(c, b):
            bg(c, w, h, b, "navy")
            icons.shield_check(c, 1.5, h / 2, 2.4, "gold", check="navy")
            text(c, "3-year comprehensive warranty*", 3.0, 3.35, 22, "SFB", "white", align="l")
            text(c, "PATENT APPLIED", 3.0, 2.35, 16, "SFM", "gold", align="l", track=0.25)
            text(c, PHONE, 3.0, 1.15, 26, "SFB", "ice", align="l")
            text(c, "*T&C apply", w - 0.4, 0.4, 8, "SFR", "mist", align="r")
        return Sticker("", "", w, h, ("poly", pts, 0.6), draw)

    sts = []
    def add(sid, title, st, at):
        st.sid, st.title, st.at = sid, title, at; sts.append(st)
    add("S01", "Brand banner", banner(), (1.5, 28.5))
    add("S02", "Air out (up-arrow die-cut)", up_arrow(), (24.0, 25.0))
    add("S03", "Cool + hot loop", loop(), (1.5, 14.5))
    add("S04", "Chilled water out", flow("cold", True), (14.5, 19.25))
    add("S05", "Chilled water in", flow("cold", False), (14.5, 13.25))
    add("S06", "Hot water out", flow("hot", True), (14.5, 7.25))
    add("S07", "Hot water in", flow("hot", False), (14.5, 1.25))
    add("S08", "40% less power", hexa([("Up to", 18, "mist"), ("40%", 64, "green"), ("less power*", 22, "white")], "*Savings depend on use together.", "green"), (28.0, 16.5))
    add("S09", "No gas, only water", hexa([("No gas inside.", 26, "white"), ("Only water.", 26, "cyan")], "", "cyan",
        icon=lambda c, x, y: icons.drop(c, x, y, 1.3, "cyan")), (28.0, 8.75))
    add("S10", "Warranty, patent, contact", plaque(), (1.0, 6.5))
    add("S11", "Temperatures hex", hexa([("16° · 30°", 34, "ice"), ("air", 15, "mist"), ("7° · 55°", 34, "amber"), ("water", 15, "mist")], "", "amber"), (28.0, 1.0))
    return "Draft 3 - Arrowforms", "The stickers are the arrows: die-cut arrow shapes, a loop and hexagons that walk the eye.", sts


# ==================================================================================== draft 4: JOURNEY TILES
def d4():
    """nine 11 x 11 in tiles; placed 1 in apart they draw ONE continuous flow line across the 3 x 3 ft panel:
    cool blue enters top-left, snakes through AVITOR in the centre, and leaves bottom-right as hot red."""
    T, G, MG = 11.0, 1.0, 0.5
    # the line's path in panel coordinates (inches), a serpentine through the 3x3 grid (row 1 L->R, row 2 R->L, row 3 L->R)
    yc = [36 - (MG + T / 2 + r * (T + G)) for r in range(3)]
    xr, xl = 36 - MG - T * 0.5, MG + T * 0.25
    path = [(-1, yc[0]), (xr, yc[0]), (xr, yc[1]), (xl, yc[1]), (xl, yc[2]), (37, yc[2])]

    def color_at(u):
        stops = [(0, (62, 14, 0, 0)), (0.42, (95, 68, 0, 0)), (0.58, (0, 100, 90, 4)), (1.0, (0, 55, 92, 0))]
        for (u0, c0), (u1, c1) in zip(stops, stops[1:]):
            if u <= u1:
                k = (u - u0) / (u1 - u0)
                return CMYKColor(*[(a + (b - a) * k) / 100 for a, b in zip(c0, c1)])
        return CMYKColor(0, 0.55, 0.92, 0)

    segs = []
    total = sum(math.dist(path[i], path[i + 1]) for i in range(len(path) - 1))

    def draw_line(c, ox, oy):
        """draw the whole journey line in this tile's coordinates (clipping does the rest)"""
        acc = 0.0
        for i in range(len(path) - 1):
            (x0, y0), (x1, y1) = path[i], path[i + 1]
            L = math.dist((x0, y0), (x1, y1)); n = max(2, int(L * 3))
            for k in range(n):
                a, bb = k / n, (k + 1) / n
                xa, ya = x0 + (x1 - x0) * a - ox, y0 + (y1 - y0) * a - oy
                xb, yb = x0 + (x1 - x0) * bb - ox, y0 + (y1 - y0) * bb - oy
                p = c.beginPath(); p.moveTo(xa * IN, ya * IN); p.lineTo(xb * IN, yb * IN)
                stroke_path(c, p, color_at((acc + L * (a + bb) / 2) / total), 0.62 * IN, cap=1)
            # chevrons riding the line, every 4 in
            for k in range(int(L // 4)):
                u = (k + 0.5) * 4 / L
                if u > 1: break
                cx, cy = x0 + (x1 - x0) * u - ox, y0 + (y1 - y0) * u - oy
                ang = math.atan2(y1 - y0, x1 - x0)
                pts = [(-0.12, 0.2), (0.1, 0.0), (-0.12, -0.2)]
                rp = [(cx + px * math.cos(ang) - py * math.sin(ang), cy + px * math.sin(ang) + py * math.cos(ang)) for px, py in pts]
                p = c.beginPath(); p.moveTo(rp[0][0] * IN, rp[0][1] * IN); p.lineTo(rp[1][0] * IN, rp[1][1] * IN); p.lineTo(rp[2][0] * IN, rp[2][1] * IN)
                stroke_path(c, p, "white", 0.09 * IN, cap=1)
            acc += L

    tiles = [
        ("Cool air", "down to 16°C", "ice", "snow"), ("Warm air", "up to 30°C", "amber", "sun"), ("Chilled water", "down to 7°C", "ice", "drop"),
        (None, None, None, None), ("AVITOR", "", "white", None), ("Both", "at the same time.", "red", None),
        ("No gas inside.", "Only water.", "amber", "drop"), ("Up to 40%", "less power*", "amber", "bolt"), ("Hot water", "up to 55°C", "red", "drop"),
    ]
    sts = []
    for idx, (title, sub, col, ic) in enumerate(tiles):
        r, cidx = idx // 3, idx % 3
        ox, oy = MG + cidx * (T + G), 36 - MG - T - r * (T + G)

        def draw(c, b, ox=ox, oy=oy, title=title, sub=sub, col=col, ic=ic, idx=idx):
            grad_path(c, path_rrect(c, -b, -b, T + 2 * b, T + 2 * b, 0), 0, 0, 0, T, ["navy", "navy2"])
            draw_line(c, ox, oy)
            if idx == 4:
                fill_path(c, path_circle(c, T / 2, T / 2, 3.6), "navy")
                lw = 6.0
                logo(c, "lockup", T / 2 - lw / 2, T / 2 - logo_h("lockup", lw) / 2, lw, ink="white")
                return
            if idx == 3:
                text(c, "PATENT APPLIED", T / 2, 7.9, 30, "SFB", "gold", track=0.22)
                icons.shield_check(c, 6.6, 3.95, 1.5, "gold", check="navy")
                text(c, "3-year comprehensive warranty*", 6.6, 2.55, 17, "SFB", "white")
                text(c, PHONE, 6.6, 1.65, 24, "SFM", "ice")
                text(c, "*T&C apply", 6.6, 0.75, 9, "SFR", "mist")
                return
            if idx == 5:
                text(c, "Both", 1.0, 7.6, 84, "SFB", "white", align="l")
                text(c, "at the same time.", 1.05, 6.75, 30, "SFM", "amber", align="l")
                return
            ty = 8.0 if idx in (0, 1, 2, 5) else 3.1
            iy = ty + 1.5 if ty < 5 else ty - 0.1
            if ic == "snow": icons.snowflake(c, 1.6, ty + 0.35, 0.6, col)
            if ic == "sun": icons.sun(c, 1.6, ty + 0.35, 0.65, col)
            if ic == "drop": icons.drop(c, 1.6, ty + 0.35, 1.2, col)
            if ic == "bolt": icons.bolt(c, 1.6, ty + 0.35, 1.3, col)
            x = 2.7 if ic else 1.0
            text(c, title, x, ty, fit_size(title, "SFB", T - x - 0.8, 46), "SFB", "white", align="l")
            if sub: text(c, sub, x, ty - 0.9, 24, "SFM", col, align="l")
            if idx == 7: text(c, "*Savings depend on how much cooling and hot water you use together.", T / 2, 0.55, 7.5, "SFR", "mist")

        sts.append(Sticker(f"T{idx + 1}", ["Cool air", "Warm air", "Chilled water", "Patent + warranty + contact", "AVITOR centre",
                                           "Both at the same time", "No gas", "40% less power", "Hot water"][idx], T, T, ("rrect", 0.7), draw, at=(ox, oy)))
    return "Draft 4 - Journey Tiles", "Nine 11 in tiles; placed 1 in apart they draw one continuous cool-to-hot flow line through AVITOR.", sts


# ==================================================================================== draft 5: SPEC PLATE
def d5():
    """industrial: pipe-marker bands with chevrons, a machine data plate, hazard-striped keep-clear"""
    def stripes(c, x, y, w, h, col_a, col_b, k=0.6):
        fill_path(c, path_rrect(c, x, y, w, h, 0), col_a)
        c.saveState(); c.clipPath(path_rrect(c, x, y, w, h, 0), stroke=0, fill=0)
        i = -h
        while i < w + h:
            pts = [(x + i, y), (x + i + k * 0.5, y), (x + i + k * 0.5 + h, y + h), (x + i + h, y + h)]
            fill_path(c, path_poly(c, pts), col_b); i += k
        c.restoreState()

    def marker(medium, out, w=14, h=5):
        cols = COOL if medium == "cold" else HOT
        band = cols[1]
        def draw(c, b):
            bg(c, w, h, b, "white")
            fill_path(c, path_rrect(c, -b, h * 0.32, w + 2 * b, h * 0.36, 0), band)
            chevrons(c, (w - 4.2) if out else 0.6, h * 0.36, 3.6, h * 0.28, 4, "white", gap=0.4, thick=0.22) if out else None
            if not out:
                c.saveState(); c.translate(4.2 * IN, 0); c.scale(-1, 1)
                chevrons(c, 0.0, h * 0.36, 3.6, h * 0.28, 4, "white", gap=0.4, thick=0.22)
                c.restoreState()
            text(c, ("CHILLED WATER " if medium == "cold" else "HOT WATER ") + ("OUT" if out else "IN"), (1.0 if out else w - 1.0), h * 0.5 - 0.17, 30, "SFB", "white",
                 align="l" if out else "r", track=0.06)
            text(c, "AVITOR · HYDRONIC LINE", (1.0 if out else w - 1.0), 0.8, 13, "SFM", "navy", align="l" if out else "r", track=0.25)
            text(c, "7°C" if medium == "cold" else "up to 55°C", (w - 1.0 if out else 1.0), 0.8, 15, "SFB", band, align="r" if out else "l")
            stroke_path(c, path_rrect(c, 0.25, 0.25, w - 0.5, h - 0.5, 0.25), "navy", 1.2)
        return draw

    def plate(c, b, w=14, h=11):
        bg(c, w, h, b, "grey")
        fill_path(c, path_rrect(c, 0.35, 0.35, w - 0.7, h - 0.7, 0.35), "white")
        for (x, y) in ((0.75, 0.75), (w - 0.75, 0.75), (0.75, h - 0.75), (w - 0.75, h - 0.75)):
            fill_path(c, path_circle(c, x, y, 0.16), "grey")
        fill_path(c, path_rrect(c, 0.35, h - 2.6, w - 0.7, 2.25, 0), "navy")
        lw = 6.2
        logo(c, "wordmark", 0.9, h - 2.6 + (2.25 - logo_h("wordmark", lw)) / 2, lw, ink="white")
        text(c, "PATENT APPLIED", w - 0.9, h - 1.65, 15, "SFB", "gold", align="r", track=0.25)
        rows = [("COOL AIR", "down to 16°C"), ("WARM AIR", "up to 30°C"), ("CHILLED WATER", "down to 7°C"),
                ("HOT WATER", "up to 55°C"), ("GAS INSIDE THE HOME", "None — only water"), ("POWER", "up to 40% less*"), ("WARRANTY", "3-year comprehensive*")]
        for i, (k, v) in enumerate(rows):
            y = h - 3.4 - i * 0.95
            text(c, k, 0.9, y, 15, "SFM", "grey", align="l", track=0.12)
            text(c, v, w - 0.9, y, 19, "SFB", "navy", align="r")
            p = c.beginPath(); p.moveTo(0.9 * IN, (y - 0.3) * IN); p.lineTo((w - 0.9) * IN, (y - 0.3) * IN); stroke_path(c, p, "mist", 0.6)
        text(c, PHONE, 0.9, 0.85, 20, "SFB", "blue", align="l")
        text(c, "*Savings depend on use together. T&C apply.", w - 0.9, 0.85, 8.5, "SFR", "grey", align="r")

    def air(c, b, w=8, h=8):
        bg(c, w, h, b, "navy")
        chevrons(c, 1.6, 3.2, 4.8, 3.9, 3, "ice", gap=0.45, thick=0.38, up=True)
        text(c, "AIR OUT", w / 2, 1.75, 40, "SFB", "white", track=0.08)
        text(c, "DO NOT COVER", w / 2, 0.85, 14, "SFM", "ice", track=0.3)

    def clear(c, b, w=14, h=5):
        stripes(c, -b, -b, w + 2 * b, h + 2 * b, "navy", "amber", k=0.9)
        fill_path(c, path_rrect(c, 0.9, 0.9, w - 1.8, h - 1.8, 0.2), "white")
        text(c, "KEEP CLEAR", w / 2, 2.4, 40, "SFB", "navy", track=0.1)
        text(c, "OPEN SPACE AROUND THE UNIT", w / 2, 1.4, 15, "SFM", "grey", track=0.2)

    def both(c, b, w=10, h=8):
        bg(c, w, h, b, "white")
        fill_path(c, path_rrect(c, -b, h / 2, w + 2 * b, h / 2 + b, 0), "blue")
        fill_path(c, path_rrect(c, -b, -b, w + 2 * b, h / 2 + b, 0), "red")
        icons.snowflake(c, 1.5, h * 0.75, 0.75, "white")
        text(c, "COOL ROOMS", 2.7, h * 0.75 - 0.25, 34, "SFB", "white", align="l")
        icons.drop(c, 1.5, h * 0.25, 1.4, "white")
        text(c, "HOT WATER", 2.7, h * 0.25 - 0.25, 34, "SFB", "white", align="l")
        fill_path(c, path_rrect(c, 0.6, h / 2 - 0.55, w - 1.2, 1.1, 0.55), "white")
        text(c, "AT THE SAME TIME", w / 2, h / 2 - 0.18, 22, "SFB", "navy", track=0.14)

    def brand(c, b, w=14, h=5):
        bg(c, w, h, b, "navy")
        lw = 9.6
        logo(c, "lockup", (w - lw) / 2, (h - logo_h("lockup", lw)) / 2, lw, ink="white")

    def nogas(c, b, w=7, h=7):
        bg(c, w, h, b, "white")
        stroke_path(c, path_rrect(c, 0.3, 0.3, w - 0.6, h - 0.6, 0.4), "cyan", 3)
        icons.drop(c, w / 2, 4.6, 1.8, "cyan")
        text(c, "NO GAS INSIDE", w / 2, 2.5, 26, "SFB", "navy", track=0.05)
        text(c, "ONLY WATER", w / 2, 1.5, 26, "SFB", "cyan", track=0.05)

    S = [
        Sticker("S01", "Brand", 14, 5, ("rrect", 0.25), brand, at=(1.0, 30.0)),
        Sticker("S02", "Air out", 8, 8, ("rrect", 0.25), air, at=(16.5, 27.0)),
        Sticker("S03", "Machine data plate", 14, 11, ("rrect", 0.4), plate, at=(1.0, 17.5)),
        Sticker("S04", "Cool rooms / hot water", 10, 8, ("rrect", 0.25), both, at=(25.5, 26.0)),
        Sticker("S05", "Chilled water out", 14, 5, ("rrect", 0.3), marker("cold", True), at=(16.5, 20.5)),
        Sticker("S06", "Chilled water in", 14, 5, ("rrect", 0.3), marker("cold", False), at=(16.5, 14.75)),
        Sticker("S07", "Hot water out", 14, 5, ("rrect", 0.3), marker("hot", True), at=(16.5, 9.0)),
        Sticker("S08", "Hot water in", 14, 5, ("rrect", 0.3), marker("hot", False), at=(16.5, 3.25)),
        Sticker("S09", "No gas, only water", 7, 7, ("rrect", 0.4), nogas, at=(1.0, 9.0)),
        Sticker("S10", "Keep clear", 14, 5, ("rrect", 0.3), clear, at=(1.0, 2.5)),
    ]
    return "Draft 5 - Spec Plate", "Industrial honesty: pipe-marker bands, a machine data plate, hazard-striped keep-clear.", S


DRAFTS = [d1, d2, d3, d4, d5]
