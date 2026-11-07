"""AVITOR desk miniature v5: the machine as in the original CAD renders (materials/02_product_renders, patent fig. 1),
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

# measured from the CAD renders by solving each render's camera from the box corners (fit error 1.2 and 1.5 px):
# body W : D : H = 0.70 : 0.31 : 1; seam at 0.46 H; fan dia 0.40 H, centre 0.72 H, 0.05 H left of centre;
# coil grid on the back from 0.47 H to under the lid; hose fittings on the left at 0.37 H and 0.22 H, mid-depth.
HB = 81.3                           # body height (lid on top: 83 mm overall)
W, D, H = 0.70 * HB, 0.31 * HB, HB + 1.7
TR, TH = 18.75, 73.0
PL, PW, PT = 150.0, 72.0, 18.0
TX, UX, YC = -36.0, 26.25, 3.0      # tank and machine centres (x), both at y = YC; 15 mm between them for the pipes
CLR = 0.25
PR = 1.25                           # pipe radius (2.5 mm pipes), fitting collars 3.4 mm
FOOT = 1.2                          # the skid under the cabinet
F = -D / 2                          # front face (local)
SEAM = 0.46 * HB
P_BLUE = [(0.056 * HB, 0.37 * HB), (-0.007 * HB, 0.37 * HB)]     # (local y, z) on the left side: chilled pair (upper)
P_RED = [(0.055 * HB, 0.22 * HB), (-0.008 * HB, 0.22 * HB)]      # hot pair (lower), as in the render
BLUE_OUT = [10.5, -9.0]             # the blue pipes step to these y before dropping, clear of the red pair


def machine():
    post, ins = 0.055 * W, 0.3                                           # corner posts; panels set 0.3 mm in from them
    body = cq.Workplane("XY").box(W - 2 * ins, D - 2 * ins, HB - FOOT, centered=(True, True, False)).translate((0, 0, FOOT))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = cq.Workplane("XY").box(post, post, HB - FOOT, centered=(True, True, False)).translate((sx * (W / 2 - post / 2), sy * (D / 2 - post / 2), FOOT))
            body = body.union(p.edges("|Z").fillet(post * 0.45))
    lid = cq.Workplane("XY").box(W + 1.8, D + 1.8, 1.7, centered=(True, True, False)).translate((0, 0, HB)).edges("|Z").fillet(3.0).edges(">Z").fillet(0.4)
    skid = cq.Workplane("XY")
    for sx in (-1, 1):
        skid = skid.union(cq.Workplane("XY").box(4.0, D - 3.0, FOOT + 0.2, centered=(True, True, False)).translate((sx * (W / 2 - 5.0), 0, 0)))
    m = body.union(lid).union(skid)
    Fi, Bi, Li, Ri = F + ins, D / 2 - ins, -W / 2 + ins, W / 2 - ins
    # the panel split at 0.46 H, all round
    for (bw, bd, x, y) in [(W - 2 * post, 0.9, 0, Fi), (W - 2 * post, 0.9, 0, Bi), (0.9, D - 2 * post, Li, 0), (0.9, D - 2 * post, Ri, 0)]:
        m = m.cut(cq.Workplane("XY").box(bw, bd, 0.45).translate((x, y, SEAM)))
    # screw heads at the panel corners (tiny dimples), front and left side
    for (x, z) in [(-W / 2 + post + 1.6, SEAM + 1.6), (W / 2 - post - 1.6, SEAM + 1.6), (-W / 2 + post + 1.6, HB - 1.8), (W / 2 - post - 1.6, HB - 1.8),
                   (-W / 2 + post + 1.6, SEAM - 1.6), (W / 2 - post - 1.6, SEAM - 1.6), (-W / 2 + post + 1.6, FOOT + 1.8), (W / 2 - post - 1.6, FOOT + 1.8)]:
        m = m.cut(cq.Workplane("XZ", origin=(0, Fi - 0.01, 0)).center(x, z).circle(0.35).extrude(-0.3))
    # the fan: a recess, four blades and a hub deep inside, a guard of rings, an X of struts out to four mounting feet
    R, fx, fz = 0.20 * HB, -0.05 * HB, 0.72 * HB
    m = m.cut(cq.Workplane("XZ", origin=(0, Fi - 0.01, 0)).center(fx, fz).circle(R).extrude(-2.4))
    inner = cq.Workplane("XZ", origin=(0, Fi - 0.01, 0)).center(fx, fz).circle(2.8).extrude(-2.45)
    for k in range(4):
        bl = cq.Workplane("XY").box(R * 0.42, 0.6, R * 0.82).translate((fx + R * 0.12, Fi + 1.9, fz + R * 0.45)).rotate((fx, Fi, fz), (fx, Fi + 1, fz), k * 90 + 25)
        inner = inner.union(bl)
    for i in range(1, 9):
        r = R * (i + 0.4) / 9.0
        inner = inner.union(cq.Workplane("XZ", origin=(0, Fi - 0.01, 0)).center(fx, fz).circle(r + 0.3).circle(r - 0.3).extrude(-0.8))
    m = m.union(inner.intersect(cq.Workplane("XZ", origin=(0, Fi - 0.02, 0)).center(fx, fz).circle(R + 0.01).extrude(-2.5)))
    for a in (45, -45):
        st = cq.Workplane("XY").box(0.7, 0.6, 2 * R + 5.0).translate((fx, Fi - 0.3, fz)).rotate((fx, Fi, fz), (fx, Fi + 1, fz), a)
        m = m.union(st)
        for e in (-1, 1):                                                   # the struts' mounting feet
            ang = math.radians(a); px, pz = fx + e * math.sin(ang) * (R + 2.5), fz + e * math.cos(ang) * (R + 2.5)
            m = m.union(cq.Workplane("XZ", origin=(0, Fi + 0.1, 0)).center(px, pz).rect(1.6, 1.6).extrude(0.7))
    m = m.union(cq.Workplane("XZ", origin=(0, Fi + 0.2, 0)).center(fx, fz).circle(R + 0.6).circle(R).extrude(0.5))     # guard rim
    # the coil grid on the upper back: from the +X post to the -X edge, 0.47 H to under the lid
    gx0, gx1, gz0, gz1 = -W / 2 + 0.6, W / 2 - post - 0.4, 0.47 * HB, HB - 0.6
    gw, gh = gx1 - gx0, gz1 - gz0
    m = m.cut(cq.Workplane("XY").box(gw, 1.4, gh, centered=(True, True, False)).translate(((gx0 + gx1) / 2, Bi, gz0)))
    for i in range(int(gw / 0.8)):
        m = m.union(cq.Workplane("XY").box(0.3, 0.5, gh, centered=(True, True, False)).translate((gx0 + 0.4 + i * 0.8, Bi - 0.45, gz0)))
    nc, nr = 15, 12
    for i in range(nc + 1):
        m = m.union(cq.Workplane("XY").box(0.7, 1.5, gh, centered=(True, True, False)).translate((gx0 + i * gw / nc, Bi + 0.05, gz0)))
    for j in range(nr + 1):
        m = m.union(cq.Workplane("XY").box(gw, 1.5, 0.7, centered=(True, True, False)).translate(((gx0 + gx1) / 2, Bi + 0.05, gz0 + j * (gh - 0.7) / nr)))
    # the hose fittings on the left side: a collar for each pipe
    for (y, z) in P_BLUE + P_RED:
        m = m.union(cq.Workplane("YZ", origin=(Li, 0, 0)).center(y, z).circle(1.7).extrude(-1.0))
    return m.translate((UX, YC, 0))


def pipes():
    """Two red: from the hot fittings straight into the tank wall. Two blue: out 2.5 mm, sideways (clear of the red pair),
    then down into the plinth (2.5 mm pins into sockets), as if on to the building. Nothing crosses."""
    out = []
    xm = UX - W / 2 + 0.3 - 1.0                                  # the fitting face
    for (y, z) in P_RED:
        xt = TX + math.sqrt(TR ** 2 - y ** 2) - 0.6
        out.append(("red", cq.Workplane("YZ", origin=(xm, 0, 0)).center(YC + y, z).circle(PR).extrude(-(xm - xt))))
    for (y, z), yo in zip(P_BLUE, BLUE_OUT):
        xd = xm - 2.5
        w = cq.Workplane("YZ", origin=(xm, 0, 0)).center(YC + y, z).circle(PR).extrude(-(xm - xd))
        w = w.union(cq.Workplane("XY").sphere(PR).translate((xd, YC + y, z)))
        y0, y1 = sorted((YC + y, YC + yo))
        w = w.union(cq.Workplane("XZ", origin=(0, y0, 0)).center(xd, z).circle(PR).extrude(-(y1 - y0)))
        w = w.union(cq.Workplane("XY").sphere(PR).translate((xd, YC + yo, z)))
        w = w.union(cq.Workplane("XY").circle(PR).extrude(z + 2.5).translate((xd, YC + yo, -2.5)))
        out.append(("blue", w))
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


BLANK = os.environ.get("BLANK") == "1"   # no engraving at all (for printing at a shop before launch)


def plinth(glow=False):
    p = cq.Workplane("XY").box(PL, PW, PT, centered=(True, True, False)).translate((0, 0, -PT))
    p = p.edges(">Z").chamfer(2.0).edges("<Z").chamfer(0.8)
    for sx in (-1, 1):                                                                   # pockets: the machine's two skids
        p = p.cut(cq.Workplane("XY").box(4.0 + 2 * CLR, D - 3.0 + 2 * CLR, 1.5, centered=(True, True, False)).translate((UX + sx * (W / 2 - 5.0), YC, -1.5)))
    p = p.cut(cq.Workplane("XY").circle(TR - 1.2 + CLR).extrude(1.5).translate((TX, YC, -1.5)))           # the tank's skirt
    xd = UX - W / 2 + 0.3 - 1.0 - 2.5
    for yo in BLUE_OUT:                                                                  # sockets where the blue pipes go down
        p = p.cut(cq.Workplane("XY").circle(PR + 0.2).extrude(3.0).translate((xd, YC + yo, -3.0)))
    if not BLANK: p = p.cut(cq.Workplane("XZ", origin=(0, -PW / 2, 0)).center(0, -PT / 2 - 0.4).text("Weather changes. AVITOR doesn't.", 6.0, -0.7, fontPath=FONT_M, halign="center", valign="center"))
    if not BLANK: p = p.cut(cq.Workplane("XY").center(0, -PW / 2 + 9.0).text("AVITOR®   ·   SMART HYDRONIC SYSTEM", 3.4, -0.6, fontPath=FONT_M, halign="center", valign="center"))
    back = cq.Plane(origin=(0, PW / 2, 0), xDir=(-1, 0, 0), normal=(0, 1, 0))
    if not BLANK: p = p.cut(cq.Workplane(back).center(0, -PT / 2).text("PATENT APPLIED", 3.2, -0.6, fontPath=FONT_M, halign="center", valign="center"))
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
fan_disk = cq.Workplane("XZ", origin=(0, F + 0.3 + 2.35, 0)).center(-0.05 * HB, 0.72 * HB).circle(0.20 * HB - 0.05).extrude(0.1).translate((UX, YC, dz))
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
    a.add(fan_disk, name="fan_shadow", color=cq.Color(0.05, 0.05, 0.06))
    a.add(fill_f, name="engraving_front", color=GOLD); a.add(fill_t, name="engraving_top", color=GOLD)
    return a
build(False).save(os.path.join(OUT, "AVITOR_miniature.step"))
build(False).save(os.path.join(OUT, "AVITOR_miniature.glb"))
build(True).save(os.path.join(OUT, "AVITOR_miniature_glow.glb"))
print("done")
