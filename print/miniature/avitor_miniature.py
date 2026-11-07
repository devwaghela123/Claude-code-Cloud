"""AVITOR desk miniature v2: the machine as in the original CAD renders (materials/02_product_renders, patent fig. 1),
its hot-water tank, and the four pipes: two red from the machine's hot ports into the tank, two blue from its chilled
ports down into the plinth (on to the building). On an engraved plinth.
   python avitor_miniature.py <out_dir>
Units: mm, Z up, front = -Y. The machine follows the renders' proportions, W : D : H = 1 : 0.49 : 1.30 (wide, as Dev's approved film model;
the details from the front, coil-side and patent views): a tall cabinet with rounded corner posts, a flat lid with rounded corners,
upper and lower panels split at 53% of the height, the fan (guard of rings + an X of struts) centred in the upper front,
the finned coil behind a square wire grid on the upper back, the hose fittings low on the left side, vent slots on the
right side's lower panel, two foot rails.
Two plinths: 'plinth' (solid) and 'plinth_glow' (a pocket underneath for a 38 mm LED tealight; print 'tank_glow' in
translucent PETG and the tank lights up warm, like it is full of hot water)."""
import math, os, sys
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_B = os.path.join(HERE, "..", "brochure", "fonts", "sf", "SFPRODISPLAYBOLD.OTF")
FONT_M = os.path.join(HERE, "..", "brochure", "fonts", "sf", "SFPRODISPLAYMEDIUM.OTF")

W, D, H = 64.0, 31.5, 83.0          # machine: wide (W : D : H = 1 : 0.49 : 1.30, as the film model Dev approved)
TR, TH = 18.75, 73.0                # tank
PL, PW, PT = 150.0, 72.0, 18.0      # plinth
TX, UX, YC = -39.0, 25.75, 3.0      # tank and machine centres (x), both at y = YC; 14 mm between them for the pipes
CLR = 0.25
PR = 1.5                            # pipe radius (3 mm pipes), fittings 4.4 mm
FOOT = 2.2                          # foot rail height
F = -D / 2                          # front face (local)
SEAM = 0.53 * H
# ports on the left side (local y, z): blue (chilled) at the outer edges, red (hot) inside them, so no pipe crosses another
P_BLUE = [(-11.0, 0.40 * H), (11.0, 0.40 * H)]
P_RED = [(-4.5, 0.26 * H), (4.5, 0.19 * H)]


def machine():
    # cabinet: panels set 0.4 mm inside four rounded corner posts
    post = 3.4
    body = cq.Workplane("XY").box(W - 0.8, D - 0.8, H - FOOT - 2.0, centered=(True, True, False)).translate((0, 0, FOOT))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = cq.Workplane("XY").box(post, post, H - FOOT - 2.0, centered=(True, True, False)).translate((sx * (W / 2 - post / 2), sy * (D / 2 - post / 2), FOOT))
            body = body.union(p.edges("|Z").fillet(1.2))
    lid = cq.Workplane("XY").box(W + 1.0, D + 1.0, 2.0, centered=(True, True, False)).translate((0, 0, H - 2.0)).edges("|Z").fillet(2.6).edges(">Z").fillet(0.5)
    feet = cq.Workplane("XY")
    for sx in (-1, 1):
        feet = feet.union(cq.Workplane("XY").box(5.0, D - 5.0, FOOT + 0.3, centered=(True, True, False)).translate((sx * (W / 2 - 6.0), 0, 0)))
    m = body.union(lid).union(feet)
    # the panel split at 53% of the height, all round (a 0.5 mm groove between posts)
    for (bw, bd, x, y) in [(W - 2 * post, 1.0, 0, F + 0.2), (W - 2 * post, 1.0, 0, D / 2 - 0.2), (1.0, D - 2 * post, -W / 2 + 0.2, 0), (1.0, D - 2 * post, W / 2 - 0.2, 0)]:
        m = m.cut(cq.Workplane("XY").box(bw, bd, 0.5).translate((x, y, SEAM)))
    # the fan, centred in the upper front panel: recess, hub, guard rings (raised to the face), an X of struts proud of it
    R = min(0.3 * W, (H - 2.0 - SEAM) / 2 - 2.0); fz = (SEAM + H - 2.0) / 2        # the fan fills the upper panel
    m = m.cut(cq.Workplane("XZ", origin=(0, F + 0.4 - 0.01, 0)).center(0, fz).circle(R).extrude(-2.2))
    guard = cq.Workplane("XZ", origin=(0, F + 0.4 - 0.01, 0)).center(0, fz).circle(3.0).extrude(-2.25)       # hub
    for k in range(4):                                                                                          # four blades, deep in the recess
        bl = cq.Workplane("XY").box(2.6, 0.6, R * 0.85).translate((0, F + 0.4 + 1.7, fz + R * 0.45)).rotate((0, F, fz), (0, 1, fz), k * 90 + 20)
        guard = guard.union(bl)
    for i in range(1, 8):
        r = R * (i + 0.6) / 8.2
        guard = guard.union(cq.Workplane("XZ", origin=(0, F + 0.4 - 0.01, 0)).center(0, fz).circle(r + 0.32).circle(r - 0.32).extrude(-0.9))
    m = m.union(guard.intersect(cq.Workplane("XZ", origin=(0, F + 0.4 - 0.02, 0)).center(0, fz).circle(R + 0.01).extrude(-2.3)))
    for a in (45, -45):                                                                                         # the X struts, to four mounting points
        st = cq.Workplane("XY").box(0.8, 0.7, 2 * R + 4.0).translate((0, F + 0.4 - 0.25, fz)).rotate((0, F, fz), (0, 1, fz), a)
        m = m.union(st)
    m = m.union(cq.Workplane("XZ", origin=(0, F + 0.4 + 0.3, 0)).center(0, fz).circle(R + 0.9).circle(R).extrude(0.6))   # guard rim
    # the coil grid on the upper back: a square wire grid over a recessed finned coil
    gx0, gx1, gz0, gz1 = -W / 2 + post + 0.6, W / 2 - post - 0.6, 0.49 * H, H - 3.2
    gw, gh = gx1 - gx0, gz1 - gz0
    B = D / 2 - 0.4
    m = m.cut(cq.Workplane("XY").box(gw, 1.6, gh, centered=(True, True, False)).translate(((gx0 + gx1) / 2, B, gz0)))
    for i in range(int(gw / 0.9)):                                                                              # fins, fine vertical ribs on the recess floor
        m = m.union(cq.Workplane("XY").box(0.35, 0.5, gh, centered=(True, True, False)).translate((gx0 + 0.45 + i * 0.9, B - 0.55, gz0)))
    nc, nr = 17, 11
    for i in range(nc + 1):
        m = m.union(cq.Workplane("XY").box(0.7, 1.7, gh, centered=(True, True, False)).translate((gx0 + i * gw / nc, B + 0.05, gz0)))
    for j in range(nr + 1):
        m = m.union(cq.Workplane("XY").box(gw, 1.7, 0.7, centered=(True, True, False)).translate(((gx0 + gx1) / 2, B + 0.05, gz0 + j * (gh - 0.7) / nr)))
    # vent slots on the right side's lower panel (two columns of six)
    for c in (-5.5, 5.5):
        for r in range(6):
            m = m.cut(cq.Workplane("XY").box(1.2, 2.6, 1.0).translate((W / 2 - 0.4, c, FOOT + 8 + r * 3.4)))
    # the hose fittings on the left side: a collar and a short socket for each pipe
    for (y, z) in P_BLUE + P_RED:
        m = m.union(cq.Workplane("YZ", origin=(-W / 2 + 0.4, 0, 0)).center(y, z).circle(2.2).extrude(-1.0))
    # a small wordmark on the lower front panel
    m = m.union(cq.Workplane("XZ", origin=(0, F + 0.4, 0)).center(0, 0.30 * H).text("AVITOR", 4.6, 0.4, fontPath=FONT_B, halign="center", valign="center", kind="bold"))
    return m.translate((UX, YC, 0))


def pipes():
    """Two red: from the hot fittings straight into the tank wall. Two blue: from the chilled fittings out 4 mm, then down
    into the plinth (2.5 mm pins into sockets), as if on to the building. Same-height runs never cross."""
    out = []
    xm = UX - W / 2 - 0.6                                       # fitting face
    for (y, z) in P_RED:
        yy = YC + y
        xt = TX + math.sqrt(TR ** 2 - y ** 2) - 0.6             # 0.6 mm into the tank wall
        out.append(("red", cq.Workplane("YZ", origin=(xm, 0, 0)).center(yy, z).circle(PR).extrude(-(xm - xt))))
    for (y, z) in P_BLUE:
        yy = YC + y
        xd = xm - 4.0
        run = cq.Workplane("YZ", origin=(xm, 0, 0)).center(yy, z).circle(PR).extrude(-(xm - xd))
        elbow = cq.Workplane("XY").sphere(PR).translate((xd, yy, z))
        drop = cq.Workplane("XY").circle(PR).extrude(z + 2.5).translate((xd, yy, -2.5))
        out.append(("blue", run.union(elbow).union(drop)))
    return out


def tank(hollow=False):
    """One revolved profile (watertight): skirt, base ring, body, raised band, domed top (a spherical cap of 0.28 R)."""
    skirt_r, base_h = TR - 1.2, 5.0
    body_h = TH - base_h - TR * 0.28
    h = TR * 0.28; rs = (TR ** 2 + h ** 2) / (2 * h); ztop = base_h + body_h; bz = base_h + body_h * 0.8
    def prof(o):
        r = TR - o
        zm = ztop + h - rs + math.sqrt((rs - o) ** 2 - (r * 0.5) ** 2)
        zb = 0.0 if o == 0 else -0.01
        pts = [(0, zb), (skirt_r - o, zb), (skirt_r - o, base_h)]
        if o == 0:
            pts += [(TR + 0.25, base_h), (TR + 0.25, base_h + 1.9), (TR, base_h + 1.9), (TR, bz - 2.2), (TR + 0.45, bz - 2.2), (TR + 0.45, bz + 2.2), (TR, bz + 2.2)]
        else:
            pts += [(r, base_h)]
        pts += [(r, ztop)]
        return cq.Workplane("XZ").polyline(pts).threePointArc((r * 0.5, zm), (0, ztop + h - o)).close().revolve(360, (0, 0, 0), (0, 1, 0))
    t = prof(0)
    if hollow:
        t = t.cut(prof(1.6))
    return t.translate((TX, YC, 0))


def plinth(glow=False):
    p = cq.Workplane("XY").box(PL, PW, PT, centered=(True, True, False)).translate((0, 0, -PT))
    p = p.edges(">Z").chamfer(2.0).edges("<Z").chamfer(0.8)
    for sx in (-1, 1):                                                                   # pockets: the machine's foot rails
        p = p.cut(cq.Workplane("XY").box(5.0 + 2 * CLR, D - 5.0 + 2 * CLR, 1.5, centered=(True, True, False)).translate((UX + sx * (W / 2 - 6.0), YC, -1.5)))
    p = p.cut(cq.Workplane("XY").circle(TR - 1.2 + CLR).extrude(1.5).translate((TX, YC, -1.5)))           # the tank's skirt
    xd = UX - W / 2 - 0.6 - 4.0
    for (y, z) in P_BLUE:                                                                # sockets where the blue pipes go down
        p = p.cut(cq.Workplane("XY").circle(PR + 0.2).extrude(3.0).translate((xd, YC + y, -3.0)))
    p = p.cut(cq.Workplane("XZ", origin=(0, -PW / 2, 0)).center(0, -PT / 2 - 0.4).text("Weather changes. AVITOR doesn't.", 6.0, -0.7, fontPath=FONT_M, halign="center", valign="center"))
    p = p.cut(cq.Workplane("XY").center(0, -PW / 2 + 9.0).text("AVITOR®   ·   SMART HYDRONIC SYSTEM", 3.4, -0.6, fontPath=FONT_M, halign="center", valign="center"))
    back = cq.Plane(origin=(0, PW / 2, 0), xDir=(-1, 0, 0), normal=(0, 1, 0))
    p = p.cut(cq.Workplane(back).center(0, -PT / 2).text("PATENT APPLIED", 3.2, -0.6, fontPath=FONT_M, halign="center", valign="center"))
    if glow:
        p = p.cut(cq.Workplane("XY").circle(19.8).extrude(14.5).translate((TX, YC, -PT - 0.01)))
        p = p.cut(cq.Workplane("XY").circle(TR - 1.2 - 1.6 - 1.2).extrude(PT).translate((TX, YC, -PT)))
    return p


dz = -1.5                                           # the parts sit 1.5 mm down in their pockets
mach, tk, tkg = machine(), tank(), tank(hollow=True)
pp = pipes()
red = [s for c, s in pp if c == "red"]; blue = [s for c, s in pp if c == "blue"]
pipes_all = red[0]
for s in red[1:] + blue: pipes_all = pipes_all.union(s)
mach_p = mach.union(pipes_all)                      # the machine with its four pipes (prints upright, tree supports under the pipes)
parts = {"machine": mach, "machine_with_pipes": mach_p, "pipes": pipes_all, "tank": tk, "tank_glow": tkg,
         "plinth": plinth(), "plinth_glow": plinth(glow=True)}
for name, solid in parts.items():
    cq.exporters.export(solid, os.path.join(OUT, f"AVITOR_mini_{name}.stl"), tolerance=0.02, angularTolerance=0.1)
    print("stl", name)
one = parts["plinth"].union(mach_p.translate((0, 0, dz))).union(tk.translate((0, 0, dz)))
cq.exporters.export(one, os.path.join(OUT, "AVITOR_mini_assembled.stl"), tolerance=0.02, angularTolerance=0.1)

# coloured STEP + GLB: printed parts plus thin colour inlays (band, wordmark, fan, engraving fill)
skirt_r, base_h = TR - 1.2, 5.0
body_h = TH - base_h - TR * 0.28; bz = base_h + body_h * 0.8
band = cq.Workplane("XY").circle(TR + 0.5).circle(TR + 0.05).extrude(4.4).translate((TX, YC, bz - 2.2 + dz))
logo = cq.Workplane("XZ", origin=(0, F + 0.4 - 0.05, 0)).center(0, 0.30 * H).text("AVITOR", 4.6, 0.4, fontPath=FONT_B, halign="center", valign="center", kind="bold").translate((UX, YC, dz))
fan_disk = cq.Workplane("XZ", origin=(0, F + 0.4 + 2.15, 0)).center(0, (SEAM + H - 2.0) / 2).circle(min(0.3 * W, (H - 2.0 - SEAM) / 2 - 2.0) - 0.05).extrude(0.1).translate((UX, YC, dz))
fill_f = cq.Workplane("XZ", origin=(0, -PW / 2 + 0.65, 0)).center(0, -PT / 2 - 0.4).text("Weather changes. AVITOR doesn't.", 6.0, 0.05, fontPath=FONT_M, halign="center", valign="center")
fill_t = cq.Workplane("XY", origin=(0, 0, -0.55)).center(0, -PW / 2 + 9.0).text("AVITOR®   ·   SMART HYDRONIC SYSTEM", 3.4, 0.05, fontPath=FONT_M, halign="center", valign="center")
WHITE, CHAR, GOLD = cq.Color(0.91, 0.90, 0.87), cq.Color(0.09, 0.10, 0.11), cq.Color(0.80, 0.70, 0.52)
def build(glow):
    a = cq.Assembly(name="AVITOR_miniature_glow" if glow else "AVITOR_miniature")
    a.add(parts["plinth_glow" if glow else "plinth"], name="plinth", color=CHAR)
    a.add(mach.translate((0, 0, dz)), name="machine", color=WHITE)
    if glow: a.add(tkg.translate((0, 0, dz)), name="tank_glow", color=cq.Color(1.0, 0.62, 0.30, 0.75))
    else:
        a.add(tk.translate((0, 0, dz)), name="tank", color=WHITE); a.add(band, name="tank_band", color=cq.Color(0.78, 0.08, 0.17))
    for i, s in enumerate(red): a.add(s.translate((0, 0, dz)), name=f"pipe_hot_{i + 1}", color=cq.Color(0.76, 0.21, 0.17))
    for i, s in enumerate(blue): a.add(s.translate((0, 0, dz)), name=f"pipe_chilled_{i + 1}", color=cq.Color(0.17, 0.36, 0.77))
    a.add(logo, name="wordmark", color=cq.Color(0.12, 0.12, 0.13))
    a.add(fan_disk, name="fan_shadow", color=cq.Color(0.05, 0.05, 0.06))
    a.add(fill_f, name="engraving_front", color=GOLD); a.add(fill_t, name="engraving_top", color=GOLD)
    return a
build(False).save(os.path.join(OUT, "AVITOR_miniature.step"))
build(False).save(os.path.join(OUT, "AVITOR_miniature.glb"))
build(True).save(os.path.join(OUT, "AVITOR_miniature_glow.glb"))
print("done")
