"""AVITOR desk miniature (1:16): the machine and its hot-water tank on an engraved plinth. No pipes.
Exports printable STLs (per part + one assembled), a STEP assembly and a coloured GLB.
   python avitor_miniature.py <out_dir>
Units: millimetres, Z up. Proportions follow the film model (film/mg/src/f02/gear.ts: AV 1.0 x 0.46 x 1.3 m, tank R 0.3 x H 1.17 m).
Two plinths: 'plinth' (solid) and 'plinth_glow' (a pocket underneath for a 38 mm LED tealight; print 'tank_glow' in
translucent PETG and the tank lights up warm, like it is full of hot water)."""
import os, sys
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_B = os.path.join(HERE, "..", "brochure", "fonts", "sf", "SFPRODISPLAYBOLD.OTF")
FONT_M = os.path.join(HERE, "..", "brochure", "fonts", "sf", "SFPRODISPLAYMEDIUM.OTF")

S = 62.5                        # mm per metre (1:16)
W, D, H = 1.0 * S, 0.46 * S, 1.3 * S
TR, TH = 0.3 * S, 1.17 * S
PL, PW, PT = 150.0, 72.0, 18.0  # plinth
UX, TX, YC = 22.0, -38.0, 3.0   # machine and tank centres on the plinth (x), both at y = YC
CLR = 0.25                       # fit clearance for the pockets


def machine():
    z0, z1 = 0.06 * S, H - 0.03 * S
    body = cq.Workplane("XY").box(W, D, z1 - z0, centered=(True, True, False)).translate((0, 0, z0)).edges("|Z").fillet(2.4)
    # corner posts suggested by a shallow groove 3.5 mm in from each vertical edge (front and back faces)
    for sx in (-1, 1):
        for face_y in (D / 2, -D / 2):
            g = cq.Workplane("XY").box(0.5, 0.8, z1 - z0 - 6, centered=(True, True, False)).translate((sx * (W / 2 - 3.6), face_y, z0 + 3))
            body = body.cut(g)
    cap = cq.Workplane("XY").box(W + 1.9, D + 1.9, 2.5, centered=(True, True, False)).translate((0, 0, z1)).edges("|Z").fillet(1.6).edges(">Z").fillet(0.8)
    feet = cq.Workplane("XY")
    for sx in (-1, 1):
        feet = feet.union(cq.Workplane("XY").box(6.25, D - 6.25, z0 + 0.4, centered=(True, True, False)).translate((sx * (W / 2 - 6.9), 0, 0)))
    m = body.union(cap).union(feet)
    # front = -Y (it faces the plaque; on an XZ sketch plane text reads correctly from -Y, extrude(+) goes toward -Y)
    F = -D / 2
    # the seam between the upper (fan) and lower panels, front and left side
    m = m.cut(cq.Workplane("XY").box(W - 7.5, 1.0, 0.5).translate((0, F, 0.6 * S)))
    m = m.cut(cq.Workplane("XY").box(1.0, D - 7.5, 0.5).translate((-W / 2, 0, 0.6 * S)))
    # the fan: a round recess with a raised bezel, a wire grille of rings and two diagonal spokes, a hub
    fz, R = 0.96 * S, 0.27 * S
    m = m.cut(cq.Workplane("XZ", origin=(0, F - 0.01, 0)).center(0, fz).circle(R).extrude(-1.8))
    m = m.union(cq.Workplane("XZ", origin=(0, F + 0.3, 0)).center(0, fz).circle(R + 1.5).circle(R).extrude(0.9))
    grille = cq.Workplane("XY")
    for i in range(2, 9):
        r = R * i / 8.6
        grille = grille.union(cq.Workplane("XZ", origin=(0, F - 0.01, 0)).center(0, fz).circle(r + 0.35).circle(r - 0.35).extrude(-1.85))
    for a in (45, -45):
        grille = grille.union(cq.Workplane("XY").box(0.8, 1.85, 2 * R).rotate((0, 0, 0), (0, 1, 0), a).translate((0, F + 0.92, fz)))
    grille = grille.union(cq.Workplane("XZ", origin=(0, F - 0.01, 0)).center(0, fz).circle(3.6).extrude(-1.85))
    m = m.union(grille.intersect(cq.Workplane("XZ", origin=(0, F - 0.02, 0)).center(0, fz).circle(R).extrude(-1.9)))
    # the back coil grille: a recessed panel left with a grid of bars
    gw, gh, gz = W - 10, 0.62 * S, 0.66 * S
    m = m.cut(cq.Workplane("XY").box(gw, 1.6, gh, centered=(True, True, False)).translate((0, D / 2, gz)))
    bars = cq.Workplane("XY")
    for i in range(11):
        bars = bars.union(cq.Workplane("XY").box(0.8, 1.6, gh, centered=(True, True, False)).translate((-gw / 2 + 0.4 + i * (gw - 0.8) / 10, D / 2, gz)))
    for j in range(9):
        bars = bars.union(cq.Workplane("XY").box(gw, 1.6, 0.8, centered=(True, True, False)).translate((0, D / 2, gz + j * (gh - 0.8) / 8)))
    m = m.union(bars)
    # the wordmark, raised 0.5 mm on the lower front panel; the status LED slot top right (seen from the front)
    m = m.union(cq.Workplane("XZ", origin=(0, F, 0)).center(0, 0.36 * S).text("AVITOR", 6.2, 0.5, fontPath=FONT_B, halign="center", valign="center", kind="bold"))
    m = m.cut(cq.Workplane("XY").box(6.0, 1.0, 0.7).translate((W / 2 - 0.16 * S, F, 1.22 * S)))
    # four port caps on the left side (no pipes): two chilled, two hot
    for z in (0.86, 0.72, 0.42, 0.28):
        cap_ = cq.Workplane("YZ", origin=(-W / 2, 0, 0)).center(0.07 * S, z * S).circle(2.1).extrude(-1.2)
        m = m.union(cap_)
    return m.translate((UX, YC, 0))


def tank(hollow=False):
    """One revolved profile (watertight): skirt, base ring, body, raised band, domed top (a spherical cap of 0.28 R)."""
    import math
    skirt_r, base_h = TR - 1.2, 5.0
    body_h = TH - base_h - TR * 0.28
    h = TR * 0.28; rs = (TR ** 2 + h ** 2) / (2 * h); ztop = base_h + body_h; bz = base_h + body_h * 0.8
    def prof(o):                                                   # o = inward offset (0 = outer skin)
        r = TR - o
        zm = ztop + h - rs + math.sqrt((rs - o) ** 2 - (r * 0.5) ** 2)
        pts = [(0, -0.0 if o == 0 else -0.01), (skirt_r - o, -0.0 if o == 0 else -0.01), (skirt_r - o, base_h)]
        if o == 0:
            pts += [(TR + 0.25, base_h), (TR + 0.25, base_h + 1.9), (TR, base_h + 1.9), (TR, bz - 2.2), (TR + 0.45, bz - 2.2), (TR + 0.45, bz + 2.2), (TR, bz + 2.2)]
        else:
            pts += [(r, base_h)]
        pts += [(r, ztop)]
        w = cq.Workplane("XZ").polyline(pts).threePointArc((r * 0.5, zm), (0, ztop + h - o * 1.0)).close()
        return w.revolve(360, (0, 0, 0), (0, 1, 0))
    t = prof(0)
    if hollow:                                                     # 1.6 mm walls, open at the bottom, for the light
        t = t.cut(prof(1.6))
    return t.translate((TX, YC, 0))


def plinth(glow=False):
    p = cq.Workplane("XY").box(PL, PW, PT, centered=(True, True, False)).translate((0, 0, -PT))
    p = p.edges(">Z").chamfer(2.0).edges("<Z").chamfer(0.8)
    # locating pockets: the machine's two feet and the tank's skirt (1.5 mm deep)
    for sx in (-1, 1):
        p = p.cut(cq.Workplane("XY").box(6.25 + 2 * CLR, D - 6.25 + 2 * CLR, 1.5, centered=(True, True, False)).translate((UX + sx * (W / 2 - 6.9), YC, -1.5)))
    p = p.cut(cq.Workplane("XY").circle(TR - 1.2 + CLR).extrude(1.5).translate((TX, YC, -1.5)))
    # engraving: the line on the front face, the name along the top front edge, a small mark on the back
    p = p.cut(cq.Workplane("XZ", origin=(0, -PW / 2, 0)).center(0, -PT / 2 - 0.4).text("Weather changes. AVITOR doesn't.", 6.0, -0.7, fontPath=FONT_M, halign="center", valign="center"))
    p = p.cut(cq.Workplane("XY", origin=(0, 0, 0)).center(0, -PW / 2 + 9.0).text("AVITOR®   ·   SMART HYDRONIC SYSTEM", 3.4, -0.6, fontPath=FONT_M, halign="center", valign="center"))
    back = cq.Plane(origin=(0, PW / 2, 0), xDir=(-1, 0, 0), normal=(0, 1, 0))       # reads correctly from behind
    p = p.cut(cq.Workplane(back).center(0, -PT / 2).text("PATENT APPLIED", 3.2, -0.6, fontPath=FONT_M, halign="center", valign="center"))
    if glow:                                                       # a tealight pocket under the tank, and a light window up into it
        p = p.cut(cq.Workplane("XY").circle(19.8).extrude(14.5).translate((TX, YC, -PT - 0.01)))
        p = p.cut(cq.Workplane("XY").circle(TR - 1.6 - 1.6).extrude(PT).translate((TX, YC, -PT)))
    return p


parts = {"machine": machine(), "tank": tank(), "tank_glow": tank(hollow=True), "plinth": plinth(), "plinth_glow": plinth(glow=True)}
for name, solid in parts.items():
    cq.exporters.export(solid, os.path.join(OUT, f"AVITOR_mini_{name}.stl"), tolerance=0.02, angularTolerance=0.1)
    print("stl", name)
# one assembled, single-piece STL (solid version) for a one-colour print or a resin print
one = parts["plinth"].union(parts["machine"].translate((0, 0, -1.5))).union(parts["tank"].translate((0, 0, -1.5)))
cq.exporters.export(one, os.path.join(OUT, "AVITOR_mini_assembled.stl"), tolerance=0.02, angularTolerance=0.1)
# STEP + GLB assembly, coloured: the printed parts plus thin colour inlays (band, wordmark, fan, port caps, engraving fill)
import math
dz = -1.5
skirt_r, base_h = TR - 1.2, 5.0
body_h = TH - base_h - TR * 0.28; bz = base_h + body_h * 0.8
band = cq.Workplane("XY").circle(TR + 0.5).circle(TR + 0.05).extrude(4.4).translate((TX, YC, bz - 2.2 + dz))
logo = cq.Workplane("XZ", origin=(0, -D / 2 - 0.05, 0)).center(0, 0.36 * S).text("AVITOR", 6.2, 0.5, fontPath=FONT_B, halign="center", valign="center", kind="bold").translate((UX, YC, dz))
fan_disk = cq.Workplane("XZ", origin=(0, -D / 2 + 1.75, 0)).center(0, 0.96 * S).circle(0.27 * S - 0.05).extrude(0.1).translate((UX, YC, dz))
def ports(zs):
    w = cq.Workplane("XY")
    for z in zs: w = w.union(cq.Workplane("YZ", origin=(-W / 2 - 1.15, 0, 0)).center(0.07 * S, z * S).circle(1.6).extrude(-0.15))
    return w.translate((UX, YC, dz))
fill_f = cq.Workplane("XZ", origin=(0, -PW / 2 + 0.65, 0)).center(0, -PT / 2 - 0.4).text("Weather changes. AVITOR doesn't.", 6.0, 0.05, fontPath=FONT_M, halign="center", valign="center")
fill_t = cq.Workplane("XY", origin=(0, 0, -0.55)).center(0, -PW / 2 + 9.0).text("AVITOR®   ·   SMART HYDRONIC SYSTEM", 3.4, 0.05, fontPath=FONT_M, halign="center", valign="center")
asm = cq.Assembly(name="AVITOR_miniature")
asm.add(parts["plinth"], name="plinth", color=cq.Color(0.09, 0.10, 0.11))
asm.add(parts["machine"].translate((0, 0, dz)), name="machine", color=cq.Color(0.91, 0.90, 0.87))
asm.add(parts["tank"].translate((0, 0, dz)), name="tank", color=cq.Color(0.91, 0.90, 0.87))
asm.add(band, name="tank_band", color=cq.Color(0.78, 0.08, 0.17))
asm.add(logo, name="wordmark", color=cq.Color(0.12, 0.12, 0.13))
asm.add(fan_disk, name="fan_shadow", color=cq.Color(0.05, 0.05, 0.06))
asm.add(ports((0.86, 0.72)), name="ports_chilled", color=cq.Color(0.18, 0.42, 1.0))
asm.add(ports((0.42, 0.28)), name="ports_hot", color=cq.Color(0.88, 0.06, 0.16))
asm.add(fill_f, name="engraving_front", color=cq.Color(0.80, 0.70, 0.52))
asm.add(fill_t, name="engraving_top", color=cq.Color(0.80, 0.70, 0.52))
asm.save(os.path.join(OUT, "AVITOR_miniature.step"))
asm.save(os.path.join(OUT, "AVITOR_miniature.glb"))
# the glow version as its own GLB (translucent warm tank on the tealight plinth)
g2 = cq.Assembly(name="AVITOR_miniature_glow")
g2.add(parts["plinth_glow"], name="plinth_glow", color=cq.Color(0.09, 0.10, 0.11))
g2.add(parts["machine"].translate((0, 0, dz)), name="machine", color=cq.Color(0.91, 0.90, 0.87))
g2.add(parts["tank_glow"].translate((0, 0, dz)), name="tank_glow", color=cq.Color(1.0, 0.62, 0.30, 0.75))
g2.add(logo, name="wordmark", color=cq.Color(0.12, 0.12, 0.13))
g2.add(fan_disk, name="fan_shadow", color=cq.Color(0.05, 0.05, 0.06))
g2.save(os.path.join(OUT, "AVITOR_miniature_glow.glb"))
print("done")
