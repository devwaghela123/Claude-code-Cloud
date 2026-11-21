"""Export the JIVO and AVITOR logo systems from jivo_master.json / avitor_master.json.
Every variant in PDF (CMYK, opens in CorelDRAW), EPS (CMYK, written directly), AI (PDF-compatible), SVG (RGB, named
objects) and PNG (transparent, 3000 px), plus a one-page logo sheet per brand.  python export.py <out_dir>"""
import json, os, shutil, sys
import numpy as np, cairosvg
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import pathdata as PD

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
MM = 72 / 25.4
FONTS = os.path.join(HERE, "..", "..", "..", "print", "stickers", "fonts")
pdfmetrics.registerFont(TTFont("Inter", os.path.join(FONTS, "Inter-400-normal.ttf")))
pdfmetrics.registerFont(TTFont("InterSB", os.path.join(FONTS, "Inter-600-normal.ttf")))

# ---------------------------------------------------------------- palettes: name -> (HEX, CMYK %)
PAL = {
    "jivo_red":   ("#CC0215", (0, 100, 90, 15), "Jivo Red"),
    "jivo_navy":  ("#1B1A4A", (100, 95, 35, 40), "Jivo Navy"),
    "avitor_red": ("#F1041C", (0, 100, 90, 4), "AVITOR Red"),
    "avitor_blue": ("#0446F9", (95, 68, 0, 0), "AVITOR Blue"),
    "black":      ("#000000", (0, 0, 0, 100), "Black"),
    "white":      ("#FFFFFF", (0, 0, 0, 0), "White"),
}


def load(name):
    J = json.load(open(os.path.join(HERE, name)))
    return {k: PD.parse(v["d"]) for k, v in J["elements"].items()}


jv = load("jivo_master.json")
JIVO = {"J": jv["J"], "I": jv["I_V"][:1], "V": jv["I_V"][1:], "O_ring": jv["O_ring"], "star": jv["star"], "tagline": jv["tagline"]}
av = load("avitor_master.json")
AVITOR = {"symbol_delta": av["mark"], "symbol_bar_red": av["mark-bar-red"], "symbol_bar_blue": av["mark-bar-blue"],
          "wordmark": av["wordmark"], "registered": av["registered"], "bar_red": av["bar-red"], "bar_blue": av["bar-blue"],
          "tagline": av["tagline"]}
NONZERO = {("JIVO", "tagline")}            # font outlines: non-zero winding; traced shapes: even-odd

# ---------------------------------------------------------------- variants: (brand, file name, elements, colouring)
JIVO_ROLE = {"J": "red", "I": "red", "V": "red", "star": "red", "O_ring": "navy", "tagline": "navy"}
AV_ROLE = {"symbol_delta": "ink", "wordmark": "ink", "registered": "ink", "tagline": "ink",
           "symbol_bar_red": "red", "bar_red": "red", "symbol_bar_blue": "blue", "bar_blue": "blue"}
JIVO_SCHEMES = {
    "colour":         {"red": "jivo_red", "navy": "jivo_navy"},
    "colour_on_dark": {"red": "jivo_red", "navy": "white"},
    "black":          {"red": "black", "navy": "black"},
    "white":          {"red": "white", "navy": "white"},
}
AV_SCHEMES = {
    "colour":         {"ink": "black", "red": "avitor_red", "blue": "avitor_blue"},
    "colour_on_dark": {"ink": "white", "red": "avitor_red", "blue": "avitor_blue"},
    "black":          {"ink": "black", "red": "black", "blue": "black"},
    "white":          {"ink": "white", "red": "white", "blue": "white"},
}
LAYOUTS = {
    "JIVO": {"logo": list(JIVO), "wordmark": [k for k in JIVO if k != "tagline"], "symbol": ["O_ring", "star"]},
    "AVITOR": {"lockup": list(AVITOR),
               "wordmark": ["wordmark", "registered", "bar_red", "bar_blue", "tagline"],
               "symbol": ["symbol_delta", "symbol_bar_red", "symbol_bar_blue"]},
}
WIDTH_MM = {"JIVO": 100.0, "AVITOR": 100.0}    # the primary layout's width; the other layouts keep the same scale


def elements(brand): return JIVO if brand == "JIVO" else AVITOR


def colour_of(brand, el, scheme):
    role = (JIVO_ROLE if brand == "JIVO" else AV_ROLE)[el]
    return (JIVO_SCHEMES if brand == "JIVO" else AV_SCHEMES)[scheme][role]


def objects(brand, names, scheme):
    """the drawable objects of a variant: (id, contours, palette key, nonzero?). In one-colour variants every shape is
    merged into one compound outline (skia path ops), so touching parts (the delta and its bars) never show a seam"""
    if scheme in ("black", "white"):
        import pathops
        acc = None
        for n in names:
            p = to_skia(elements(brand)[n], (brand, n) not in NONZERO)
            acc = p if acc is None else pathops.op(acc, p, pathops.PathOp.UNION)
        return [(f"{brand}_{scheme}", from_skia(acc), colour_of(brand, names[0], scheme), True)]
    return [(f"{brand}_{n}", elements(brand)[n], colour_of(brand, n, scheme), (brand, n) in NONZERO) for n in names]


def to_skia(contours, evenodd):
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
    out, segs, cur, start = [], [], None, None
    for verb, pts in path.segments:
        if verb == "moveTo": cur = start = np.array(pts[0], float); segs = []
        elif verb == "lineTo": e = np.array(pts[0], float); segs.append(("L", cur, e)); cur = e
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


def layout_bbox(brand, names):
    lo, hi = np.array([1e9, 1e9]), np.array([-1e9, -1e9])
    for n in names:
        a, b = PD.bbox(elements(brand)[n]); lo, hi = np.minimum(lo, a), np.maximum(hi, b)
    return lo, hi


SCALE = {}                                     # logo units -> mm, fixed per brand from its primary layout
for brand, prim in (("JIVO", "logo"), ("AVITOR", "lockup")):
    lo, hi = layout_bbox(brand, LAYOUTS[brand][prim]); SCALE[brand] = WIDTH_MM[brand] / (hi[0] - lo[0])


def svg_d(contours, ox, oy, nd=3):
    f = lambda p: f"{p[0] - ox:.{nd}f},{p[1] - oy:.{nd}f}"
    out = []
    for segs in contours:
        s = [f"M{f(segs[0][1])}"] + [f"L{f(g[2])}" if g[0] == "L" else f"C{f(g[2])} {f(g[3])} {f(g[4])}" for g in segs]
        out.append(" ".join(s) + "Z")
    return " ".join(out)


def write_svg(path, brand, names, scheme, title):
    lo, hi = layout_bbox(brand, names); w, h = hi - lo; s = SCALE[brand]
    body = []
    for oid, cont, key, nz in objects(brand, names, scheme):
        body.append(f'  <path id="{oid}" d="{svg_d(cont, lo[0], lo[1])}" fill="{PAL[key][0]}" fill-rule="{"nonzero" if nz else "evenodd"}"/>')
    svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
           f'width="{w * s:.3f}mm" height="{h * s:.3f}mm" viewBox="0 0 {w:.3f} {h:.3f}">\n  <title>{title}</title>\n'
           f'  <g id="{brand}_{scheme}">\n' + "\n".join("  " + b for b in body) + "\n  </g>\n</svg>\n")
    open(path, "w").write(svg)
    return svg


def draw_pdf(c, brand, names, scheme, x0, y0, scale, page_h=None):
    """draw onto a ReportLab canvas: (x0, y0) = bottom-left of the logo box in pt, scale = pt per logo unit"""
    lo, hi = layout_bbox(brand, names)
    for oid, cont, key, nz in objects(brand, names, scheme):
        C, M, Y, K = PAL[key][1]
        c.setFillColorCMYK(C / 100, M / 100, Y / 100, K / 100)
        p = c.beginPath()
        X = lambda q: x0 + (q[0] - lo[0]) * scale
        Yf = lambda q: y0 + (hi[1] - q[1]) * scale
        for segs in cont:
            p.moveTo(X(segs[0][1]), Yf(segs[0][1]))
            for g in segs:
                if g[0] == "L": p.lineTo(X(g[2]), Yf(g[2]))
                else: p.curveTo(X(g[2]), Yf(g[2]), X(g[3]), Yf(g[3]), X(g[4]), Yf(g[4]))
            p.close()
        c.drawPath(p, stroke=0, fill=1, fillMode=canvas.FILL_NON_ZERO if nz else canvas.FILL_EVEN_ODD)


def write_pdf(path, brand, names, scheme, title):
    lo, hi = layout_bbox(brand, names); s = SCALE[brand] * MM
    c = canvas.Canvas(path, pagesize=((hi[0] - lo[0]) * s, (hi[1] - lo[1]) * s))
    c.setTitle(title); c.setAuthor("Jivo Smart Climtech Solutions Pvt. Ltd."); c.setCreator("logo_system/export.py")
    draw_pdf(c, brand, names, scheme, 0, 0, s); c.showPage(); c.save()


def write_eps(path, brand, names, scheme, title):
    lo, hi = layout_bbox(brand, names); s = SCALE[brand] * MM; W, H = (hi - lo) * s
    L = ["%!PS-Adobe-3.0 EPSF-3.0", f"%%BoundingBox: 0 0 {int(np.ceil(W))} {int(np.ceil(H))}",
         f"%%HiResBoundingBox: 0 0 {W:.3f} {H:.3f}", f"%%Title: {title}", "%%Creator: logo_system/export.py",
         "%%LanguageLevel: 2", "%%Pages: 1", "%%EndComments", "%%Page: 1 1", "gsave"]
    X = lambda q: f"{(q[0] - lo[0]) * s:.3f} {(hi[1] - q[1]) * s:.3f}"
    for oid, cont, key, nz in objects(brand, names, scheme):
        C, M, Y, K = PAL[key][1]
        L.append(f"% {oid}")
        L.append(f"{C / 100:.3f} {M / 100:.3f} {Y / 100:.3f} {K / 100:.3f} setcmykcolor newpath")
        for segs in cont:
            L.append(f"{X(segs[0][1])} moveto")
            for g in segs:
                L.append(f"{X(g[2])} lineto" if g[0] == "L" else f"{X(g[2])} {X(g[3])} {X(g[4])} curveto")
            L.append("closepath")
        L.append("fill" if nz else "eofill")
    L += ["grestore", "showpage", "%%EOF"]
    open(path, "w").write("\n".join(L) + "\n")


def write_png(path, svg, width_px=3000):
    cairosvg.svg2png(bytestring=svg.encode(), write_to=path, output_width=width_px)


# ---------------------------------------------------------------- the logo sheet (one A4 landscape page per brand)
def sheet(path, brand):
    W, H = 297 * MM, 210 * MM
    c = canvas.Canvas(path, pagesize=(W, H)); c.setTitle(f"{brand} logo system"); c.setAuthor("Jivo Smart Climtech Solutions Pvt. Ltd.")
    prim = "logo" if brand == "JIVO" else "lockup"
    m = 14 * MM
    c.setFillColorCMYK(0, 0, 0, 1); c.setFont("InterSB", 16); c.drawString(m, H - m - 4, f"{brand} logo system")
    c.setFont("Inter", 7.5); c.setFillColorCMYK(0, 0, 0, 0.6)
    c.drawString(m, H - m - 16, "Master vector artwork. Use these files; never re-trace, stretch, recolour or rebuild the logo.")
    # tiles: every layout x scheme
    layouts = LAYOUTS[brand]; schemes = list(JIVO_SCHEMES if brand == "JIVO" else AV_SCHEMES)
    top = H - m - 28; tile_h = 34 * MM; gap = 4 * MM
    tile_w = (W - 2 * m - gap * (len(schemes) - 1)) / len(schemes)
    dark = (0.82, 0.78, 0.38, 0.62) if brand == "JIVO" else (0.75, 0.65, 0.45, 0.85)
    for r, (lname, names) in enumerate(layouts.items()):
        y = top - (r + 1) * tile_h - r * gap
        for k, sch in enumerate(schemes):
            x = m + k * (tile_w + gap)
            bg = {"colour": (0, 0, 0, 0.03), "black": (0, 0, 0, 0.03), "colour_on_dark": dark, "white": dark}[sch]
            c.setFillColorCMYK(*bg); c.rect(x, y, tile_w, tile_h, stroke=0, fill=1)
            lo, hi = layout_bbox(brand, names); lw, lh = hi - lo
            sc = min((tile_w - 14 * MM) / lw, (tile_h - 14 * MM) / lh)
            draw_pdf(c, brand, names, sch, x + (tile_w - lw * sc) / 2, y + (tile_h - lh * sc) / 2 + 2 * MM, sc)
            c.setFont("Inter", 6); c.setFillColorCMYK(0, 0, 0, 0.55) if sch in ("colour", "black") else c.setFillColorCMYK(0, 0, 0, 0)
            c.drawString(x + 3 * MM, y + 2.5 * MM, f"{brand}_{lname}_{sch}")
    # swatches
    y = top - len(layouts) * (tile_h + gap) - 6 * MM
    keys = ["jivo_red", "jivo_navy"] if brand == "JIVO" else ["avitor_red", "avitor_blue", "black"]
    c.setFont("InterSB", 8); c.setFillColorCMYK(0, 0, 0, 1); c.drawString(m, y, "Colours")
    for k, key in enumerate(keys):
        hx, cm, nm = PAL[key]; x = m + k * 62 * MM
        c.setFillColorCMYK(*(v / 100 for v in cm)); c.rect(x, y - 16 * MM, 12 * MM, 12 * MM, stroke=0, fill=1)
        c.setFillColorCMYK(0, 0, 0, 1); c.setFont("InterSB", 7.5); c.drawString(x + 15 * MM, y - 6.5 * MM, nm)
        c.setFont("Inter", 6.5); c.setFillColorCMYK(0, 0, 0, 0.7)
        rgb = tuple(int(hx[i:i + 2], 16) for i in (1, 3, 5))
        c.drawString(x + 15 * MM, y - 10.5 * MM, f"CMYK {cm[0]} {cm[1]} {cm[2]} {cm[3]}")
        c.drawString(x + 15 * MM, y - 14 * MM, f"RGB {rgb[0]} {rgb[1]} {rgb[2]}   HEX {hx}")
    # rules
    x = m + len(keys) * 62 * MM + 4 * MM
    c.setFillColorCMYK(0, 0, 0, 1); c.setFont("InterSB", 8); c.drawString(x, y, "Use")
    c.setFont("Inter", 6.5); c.setFillColorCMYK(0, 0, 0, 0.75)
    rules = (["Clear space: the height of the I on every side.", "Minimum size: 25 mm wide in print, 120 px on screen.",
              "Tagline and wordmark are one unit in the full logo."] if brand == "JIVO" else
             ["Clear space: the height of the A on every side.", "Minimum size: lockup 25 mm, wordmark 30 mm, symbol 8 mm.",
              "The bars are always red | blue, red on the left."])
    for i, t in enumerate(rules): c.drawString(x, y - (6.5 + 4 * i) * MM, t)
    if brand == "JIVO":
        c.setFont("Inter", 5.8); c.setFillColorCMYK(0, 0, 0, 0.55)
        c.drawString(m, 10 * MM, "Jivo colours are sampled from a photo of the printed card: check them against a printed proof or the original artwork before a large run.")
    c.showPage(); c.save()


def main():
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    fmts = {"PDF": "01_PDF_CMYK_open_in_CorelDRAW", "EPS": "02_EPS_CMYK", "AI": "03_AI_Illustrator_PDF_compatible",
            "SVG": "04_SVG_RGB_screen", "PNG": "05_PNG_transparent_3000px"}
    n = 0
    for brand in ("JIVO", "AVITOR"):
        for d in fmts.values(): os.makedirs(os.path.join(OUT, brand, d), exist_ok=True)
        for lname, names in LAYOUTS[brand].items():
            for sch in (JIVO_SCHEMES if brand == "JIVO" else AV_SCHEMES):
                base = f"{brand}_{lname}_{sch}"; title = f"{brand} {lname} ({sch.replace('_', ' ')})"
                write_pdf(os.path.join(OUT, brand, fmts["PDF"], base + ".pdf"), brand, names, sch, title)
                shutil.copy(os.path.join(OUT, brand, fmts["PDF"], base + ".pdf"), os.path.join(OUT, brand, fmts["AI"], base + ".ai"))
                write_eps(os.path.join(OUT, brand, fmts["EPS"], base + ".eps"), brand, names, sch, title)
                svg = write_svg(os.path.join(OUT, brand, fmts["SVG"], base + ".svg"), brand, names, sch, title)
                write_png(os.path.join(OUT, brand, fmts["PNG"], base + ".png"), svg)
                n += 1
        sheet(os.path.join(OUT, brand, f"{brand}_logo_sheet.pdf"), brand)
    print(n, "variants x 5 formats ->", OUT)


if __name__ == "__main__":
    main()
