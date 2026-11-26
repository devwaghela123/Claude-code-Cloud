"""Enrich v4 floor plan + camera paths (plan step 1). One source for the drawing and, later, the set builder.
  python floorplan.py docs/films/img/05_enrich_v4_plan.png
Units: metres. x = west->east, y = shopfront (south, y=0) -> back (north). 8.0 x 12.8 m = 102.4 m2 = 1,102 sq ft.
Sizing (docs/CALCULATIONS.md): 1,102 x 8.75 / 1,000 = 9.6 TR indoor -> 5 cassettes x 2 TR = 10 TR (never undersized);
outdoor 9.6 / 1.25 = 7.7 -> one 8 TR AVITOR; 500 L tank (8 TR makes up to ~912 L/hr at 570 L/hr per 5 TR)."""
import math
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle

W, D, YARD = 8.0, 12.8, 6.4
ZONES = [  # name, x, y, w, h, colour
    ("Nails + pedicure\nby the window", 0.3, 0.5, 2.6, 2.1, "#e9dccb"),
    ("Reception", 5.0, 1.6, 2.4, 0.7, "#d9c6a5"),
    ("Retail", 7.45, 0.5, 0.4, 2.2, "#d9c6a5"),
    ("Wash zone: 3 basins face the room", 1.2, 10.0, 5.6, 2.4, "#cfe0e6"),
    ("Store", 0.2, 10.0, 0.9, 2.6, "#ddd"),
]
STATIONS = [(0.0, y) for y in (3.4, 4.9, 6.4, 7.9)] + [(W, y) for y in (3.4, 4.9, 6.4, 7.9)]
CASSETTES = [(2.4, 4.2), (5.6, 4.2), (2.4, 7.4), (5.6, 7.4), (4.0, 10.6)]
BASINS = [(2.4, 11.9), (4.0, 11.9), (5.6, 11.9)]
AVITOR = (4.4, D + 1.4, 1.25, 0.46)    # x, y, w, d (front faces north, into the yard; ports on its west side)
TANK = (2.9, D + 1.65, 0.375)
SLEEVE = (3.3, D)                      # one wall sleeve, 2.9 m up, into the ceiling plenum

# camera: id, start (x, y), end (x, y), look-at (x, y), lens mm, height m, what it shows
CAMS = [
    ("1", (4.0, -6.0), (4.0, -4.8), (4.0, 2.0), 35, 1.5, "Hook: Enrich storefront, slow push"),
    ("2", (6.3, 0.9), (6.0, 2.6), (3.6, 11.0), 24, 1.5, "Into the salon down the aisle: stations both sides, wash at the back"),
    ("3", (4.0, 9.3), (4.0, 8.4), (4.0, 0.0), 28, 1.5, "Reverse: stations + window light"),
    ("4", (3.6, 3.6), (3.6, 7.6), (0.0, 5.6), 35, 1.4, "Slide along the west stations (mirrors, products, capes)"),
    ("5", (4.0, 6.6), (4.0, 7.6), (4.0, 12.0), 35, 1.4, "Wash zone, basins running"),
    ("6", (1.2, 5.6), (1.6, 5.6), (5.6, 7.4), 35, 1.5, "Cassette from the room, facing its outlet"),
    ("7", (6.4, D + 6.0), (5.2, D + 6.0), (5.0, D + 1.6), 35, 1.4, "AVITOR hero in the yard, 4.4 m away (branded front fills ~55% of the height)"),
    ("8", (0.8, D + 4.8), (1.4, D + 4.6), (3.6, D + 0.6), 35, 1.6, "Tank + the 4-pipe bundle into one sleeve"),
]


def wedge(ax, p, look, lens, col):
    ang = math.atan2(look[1] - p[1], look[0] - p[0]); h = math.atan(18 / lens); r = 2.4
    pts = [p, (p[0] + r * math.cos(ang - h), p[1] + r * math.sin(ang - h)), (p[0] + r * math.cos(ang + h), p[1] + r * math.sin(ang + h))]
    ax.add_patch(Polygon(pts, closed=True, fc=col, ec=col, alpha=0.18, lw=0.8))


def draw(out):
    fig, ax = plt.subplots(figsize=(9, 16), dpi=130)
    ax.add_patch(Rectangle((0, 0), W, D, fc="#f6f2ec", ec="#333", lw=2.5))
    ax.add_patch(Rectangle((0, D), W, YARD, fc="#e4e4e0", ec="#777", lw=1, ls="--"))
    ax.text(0.15, D + YARD - 0.35, "Service yard (behind the building)", fontsize=9, color="#555")
    ax.plot([0.3, 4.6], [0, 0], color="#6aa8d8", lw=6); ax.plot([6.2, 7.7], [0, 0], color="#6aa8d8", lw=6)
    ax.text(4.65, -0.35, "door", fontsize=8); ax.text(0.3, -0.45, "Shopfront glazing (south light)", fontsize=8, color="#3d7fb0")
    ax.plot([6.6, 7.4], [D, D], color="#f6f2ec", lw=4); ax.text(6.55, D - 0.35, "staff door", fontsize=7)
    for n, x, y, w, h, c in ZONES:
        ax.add_patch(Rectangle((x, y), w, h, fc=c, ec="#999", lw=0.8)); ax.text(x + 0.08, y + h - 0.3, n, fontsize=7.5, va="top")
    for i, (x, y) in enumerate(STATIONS):
        s = 1 if x == 0 else -1
        ax.add_patch(Rectangle((x if s > 0 else x - 0.12, y - 0.55), 0.12, 1.1, fc="#bcd", ec="#678", lw=0.8))  # mirror on the wall
        ax.add_patch(Circle((x + s * 0.95, y), 0.32, fc="#8a5a3c", ec="#333", lw=0.6))                           # chair faces the mirror
    ax.text(0.15, 8.75, "4 stations, chairs face\ntheir mirrors (west wall)", fontsize=7)
    ax.text(5.6, 8.75, "4 stations (east wall)", fontsize=7)
    ax.annotate("", xy=(4.0, 9.4), xytext=(4.0, 3.0), arrowprops=dict(arrowstyle="<->", color="#aaa"))
    ax.text(4.08, 6.0, "clear aisle 4 m", fontsize=7, color="#888", rotation=90)
    for x, y in CASSETTES:
        ax.add_patch(Rectangle((x - 0.475, y - 0.475), 0.95, 0.95, fc="none", ec="#1f6fd1", lw=1.4, ls=":"))
    ax.text(4.1, 3.55, "5 ceiling cassettes x 2 TR (dotted)", fontsize=7, color="#1f6fd1")
    for x, y in BASINS:
        ax.add_patch(Rectangle((x - 0.35, y - 0.35), 0.7, 0.7, fc="white", ec="#555", lw=0.8))
    x, y, w, d = AVITOR
    ax.add_patch(Rectangle((x, y), w, d, fc="#f3f3f1", ec="#c33", lw=2)); ax.text(x + w + 0.1, y + 0.05, "AVITOR 8 TR\n(only machine)", fontsize=8, color="#c33")
    tx, ty, tr = TANK; ax.add_patch(Circle((tx, ty), tr, fc="white", ec="#c33", lw=1.5)); ax.text(tx - 1.85, ty - 0.1, "500 L tank", fontsize=8)
    bx = [x, 3.7, 3.7, SLEEVE[0]]; by = [y + 0.23, y + 0.23, D + 0.3, D]
    for k, (dx, c) in enumerate(((-0.09, "#1f6fd1"), (-0.03, "#1f6fd1"), (0.03, "#d12f1f"), (0.09, "#d12f1f"))):
        ax.plot([v + dx for v in bx[:3]] + [bx[3] + dx], [by[0] + dx, by[1] + dx, by[2], by[3]], color=c, lw=1.2)
    ax.text(0.2, D + 0.75, "4 pipes, one parallel bundle,\none sleeve (2 blue, 2 red)", fontsize=7)
    cols = plt.cm.tab10.colors
    for i, (cid, a, b, look, lens, hgt, what) in enumerate(CAMS):
        c = cols[i % 10]; wedge(ax, b, look, lens, c)
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=c, lw=2))
        ax.add_patch(Circle(a, 0.22, fc=c, ec="white", lw=1)); ax.text(a[0], a[1], cid, color="white", fontsize=8, ha="center", va="center", weight="bold")
    ax.set_xlim(-1.0, W + 1.0); ax.set_ylim(-6.6, D + YARD + 0.6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Enrich v4: floor plan + cameras (1,102 sq ft, one 8 TR AVITOR)\nwedge = what the lens sees; arrow = the move",
                 fontsize=11)
    leg = "\n".join(f"{c[0]}  {c[4]} mm, {c[5]} m: {c[6]}" for c in CAMS)
    fig.text(0.02, 0.0, leg, fontsize=7.5, va="top", family="monospace")
    fig.savefig(out, bbox_inches="tight"); print("PLAN", out)


if __name__ == "__main__":
    draw(sys.argv[1])
