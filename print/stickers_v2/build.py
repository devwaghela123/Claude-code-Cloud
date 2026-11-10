"""Build the AVITOR sticker pack v2.
   python build.py            -> out/AVITOR_stickers_v2_master.pdf, out/families/*.pdf, out/corel/<family>/ (PDF + EPS + SVG), out/legibility.csv
"""
import os, sys, csv, math, subprocess, shutil
import kit
from kit import MM, BLEED, MARK, text, width, wordmark, wordmark_h, rect, rrect, line, circle, cmyk, WHITE, BLACK, SEA_GREEN, CANARY, LIGHT_GREY
from families import FAMILIES
import stickers as ST
from reportlab.pdfgen import canvas

OUT = os.path.join(kit.HERE, "out")
INK, MUT, NAVY, PAPER = cmyk(80, 65, 45, 75), cmyk(45, 35, 30, 10), cmyk(92, 78, 38, 52), cmyk(1, 1, 3, 0)
SLUG = 9.0
A4L, A3L = (297, 210), (420, 297)
NAMES = {"brand": "Wordmark plate", "promise": "The promise", "numbers": "Four numbers", "water": "Only water inside", "power": "Up to 40% less power",
         "patent": "Patent applied seal", "warranty": "3-year comprehensive warranty", "indoor": "Indoor unit badge", "service": "Service & support",
         "rating": "Rating plate (fill-in)", "danger": "Electrical danger", "fan": "Moving fan", "hot": "Hot water", "refrig": "Refrigerant under pressure",
         "clear": "Keep clear", "pipe": "Pipe marker", "tag": "Valve / point tag", "earth": "Earth terminal", "port": "Connection label"}

def label(st):
    n = NAMES[st[1]]
    if st[1] == "pipe":
        e = st[7]; n = f"Pipe marker: {'chilled' if e['fluid'] == 'chw' else 'hot'} water {e['sr'].lower()}, flow {'left' if e['left'] else 'right'}"
    if st[1] == "tag": n = "Tag: " + " ".join(st[7]["lines"]).title()
    if st[1] == "port": n = f"Connection: {'chilled' if st[7]['fluid'] == 'chw' else 'hot'} water {st[7]['way'].lower()}"
    return n

def T(c, s, f, cap, x, y, col, align="l", tr=0.0):          # page furniture (not sticker artwork): no legibility gate
    return text(c, s, f, cap, x, y, col, align, tr, check=False)

def para(c, s, f, cap, x, y, w, col, lead=1.75):
    return kit.para(c, s, f, cap, x, y, w, col, lead, "l", 0, 0.5, check=False)

def page(c, size): c.setPageSize((size[0] * MM, size[1] * MM))

def header(c, size, title, sub=None, dark=False):
    W, H = size
    if dark: rect(c, 0, 0, W, H, NAVY)
    col = WHITE if dark else INK
    T(c, title, "Archivo-800-w125", 7.0, 15, H - 22, col)
    if sub: T(c, sub, "Inter-500", 3.2, 15, H - 30, cmyk(20, 10, 5, 0) if dark else MUT)
    wordmark(c, W - 15 - 38, H - 22, 38, col)

# ------------------------------------------------------------------ one sticker at 100 %
def sticker_page(c, S, st):
    code, kind, w, h, shape, where, dist = st[:7]
    pw, ph = w + 2 * (BLEED + MARK), h + 2 * (BLEED + MARK) + SLUG
    page(c, (pw, ph))
    x0, y0 = BLEED + MARK, BLEED + MARK + SLUG
    kit.CTX.update(family=S["key"], check=True)
    n0 = len(kit.LOG)
    ST.render(c, S, st, x0, y0)
    kit.CTX["check"] = False
    kit.cut_path(c, x0, y0, w, h, (S["radius"] if kind not in ("pipe",) else min(S["radius"], 4)), shape)
    kit.crop_marks(c, x0, y0, w, h)
    mine = kit.LOG[n0:]
    small = min(r[3] for r in mine) if mine else 0
    T(c, f"AVITOR stickers v2  ·  {S['code']} {S['name']}  ·  {code} {label(st)}  ·  {w} × {h} mm  ·  bleed 3 mm  ·  die line = spot 'CutContour'",
      "Inter-500", 2.2, x0, 6.0, MUT)
    T(c, f"Place: {where}.  Key line reads at {dist} m  ·  smallest text {small:.1f} mm cap height  ·  print at 100 %, do not scale", "Inter-500", 2.2, x0, 2.2, MUT)
    c.showPage()

# ------------------------------------------------------------------ family overview (A3, scaled)
def family_overview(c, S, idx):
    page(c, A3L); W, H = A3L
    rect(c, 0, 0, W, H, cmyk(3, 3, 5, 0))
    T(c, f"{S['code']}  {S['name']}", "Archivo-800-w125", 9.0, 15, H - 24, INK)
    para(c, S["idea"], "Inter-500", 3.4, 15, H - 30, 250, MUT)
    T(c, f"Type: {S['head'].split('-')[0]} (headlines)  ·  {S['body'].split('-')[0]} (text)  ·  {S['num'].split('-')[0]} (numbers)  ·  Noto Sans Devanagari / Mukta (Hindi)",
      "Inter-600", 3.0, 15, H - 47, INK)
    wordmark(c, W - 15 - 44, H - 24, 44, INK)
    def fits(k):
        x, y, rowh = 15, H - 58, 0
        for st in ST.STICKERS:
            w, h = st[2] * k, st[3] * k
            if x + w > W - 15: x = 15; y -= rowh + 9; rowh = 0
            x += w + 7; rowh = max(rowh, h)
        return y - rowh - 6 >= 20
    k = 0.36
    while not fits(k): k -= 0.005
    T(c, f"All 31 stickers shown at {k * 100:.0f} %. Every one follows at 100 % on its own page with bleed, crop marks and die line.", "Inter-500", 3.0, 15, 12, MUT)
    x, y, rowh = 15, H - 58, 0
    kit.CTX.update(family=S["key"], check=False)
    for st in ST.STICKERS:
        w, h = st[2] * k, st[3] * k
        if x + w > W - 15: x = 15; y -= rowh + 9; rowh = 0
        c.saveState(); c.translate(x * MM, (y - h) * MM); c.scale(k, k)
        ST.render(c, S, st, 0, 0, bleed=0.0)
        c.restoreState()
        T(c, st[0], "JetBrainsMono-500", 1.9, x, y - h - 3.6, MUT)
        x += w + 7; rowh = max(rowh, h)
    c.showPage()

# ------------------------------------------------------------------ front matter
def cover(c):
    page(c, A4L); W, H = A4L
    rect(c, 0, 0, W, H, NAVY)
    hgrad = kit.hgrad
    hgrad(c, 0, 0, W, 6, [(0, cmyk(70, 12, 0, 0)), (0.5, cmyk(60, 45, 30, 20)), (1, cmyk(0, 52, 92, 0))], steps=100)
    wordmark(c, 22, H - 60, 110, WHITE)
    T(c, "Sticker system v2", "Archivo-800-w125", 11, 22, H - 92, WHITE)
    T(c, "8 families  ·  31 stickers each  ·  brand, marketing and functional  ·  print-ready at 100 %", "Inter-500", 4.2, 22, H - 106, cmyk(20, 10, 5, 0))
    lines = ["Sized to be read without glasses: every line is set by its cap height for the distance it is read from,",
             "and the build refuses anything smaller (distance ÷ 150, never under 3 mm).",
             "Functional labels follow the installation pack and IS 2379 (pipeline colour code). Fonts for the brand at the end."]
    y = H - 128
    for ln in lines: T(c, ln, "Inter-500", 3.6, 22, y, WHITE); y -= 7.5
    T(c, "10 Nov 2026", "Inter-600", 3.2, 22, 18, cmyk(20, 10, 5, 0))

def spec_page(c, rows):
    page(c, A4L); W, H = A4L
    header(c, A4L, "Sizes and legibility", "Why the last print was too small, and the rule every sticker now passes")
    blocks = [
        ("The rule", "Text is set by cap height (the height of a capital H) in millimetres, for the distance it must be read from: cap height ≥ distance ÷ 150, "
                     "and never below 3.0 mm (about 12 pt). Normal 6/6 vision resolves letters about distance ÷ 688, so this is roughly 4.6× that: it still reads "
                     "for people with weak or uncorrected eyesight. The build checks every line and stops if one fails."),
        ("What went wrong before", "The October drafts set secondary lines at 6.8 to 8.5 pt, which is 1.7 to 2.1 mm caps. Fine on screen, but readable only within about "
                                   "30 cm, and not at all without reading glasses. The smallest text in this pack is 3.2 mm (footnotes, read at hand distance)."),
        ("Print", "Outdoor-grade white cast vinyl with UV laminate (the outdoor unit sits in sun and rain); rating plate on silver or white polyester. "
                  "3 mm bleed, die line as spot colour 'CutContour'. Colours are CMYK; match the pipe-marker greens, black, yellow and grey to the IS 5 shade card."),
    ]
    y = H - 42
    for t, b in blocks:
        T(c, t, "Inter-700", 3.6, 15, y, INK); y = para(c, b, "Inter-500", 3.2, 15, y - 4, 120, INK) - 9
    # table
    x0 = 146; yy = H - 40
    cols = [("Code", 0), ("Sticker", 12), ("Size mm", 66), ("Reads at", 88), ("Caps: key / smallest", 104)]
    for t, dx in cols: T(c, t, "Inter-700", 2.6, x0 + dx, yy, INK)
    yy -= 3; line(c, x0, yy, W - 15, yy, INK, 0.3); yy -= 4.8
    for r in rows:
        T(c, r[0], "JetBrainsMono-500", 2.5, x0, yy, INK)
        T(c, r[1], "Inter-500", 2.5, x0 + 12, yy, INK)
        T(c, r[2], "Inter-500", 2.5, x0 + 66, yy, INK)
        T(c, f"{r[3]} m", "Inter-500", 2.5, x0 + 88, yy, INK)
        T(c, f"{r[4]:.1f} / {r[5]:.1f} mm", "Inter-500", 2.5, x0 + 104, yy, INK)
        yy -= 4.85
    c.showPage()

def placement_page(c):
    page(c, A3L); W, H = A3L
    header(c, A3L, "Where each sticker goes", "Outdoor unit drawn to scale (5 TR: 990 × 460 × 1270 mm, from the tech sheet). Positions to confirm on the production unit.")
    k = 0.15
    def box(x, y, w, h): rrect(c, x, y, w, h, 0.8, stroke=INK, lw=0.4)
    def stk(x, y, code, w, h, col, tc=WHITE):
        rrect(c, x, y, w * k, h * k, 0.6, fill=col); T(c, code, "JetBrainsMono-700", 2.6, x + 1.4, y + 1.4, tc)
    fy = 62; FW, FH, SW = 990 * k, 1270 * k, 460 * k
    fx = 15
    box(fx, fy, FW, FH); T(c, "FRONT (990 mm)", "Inter-700", 3.2, fx, fy - 7, INK)
    stk(fx + 10, fy + FH - 10 - 90 * k, "B01", 300, 90, NAVY); stk(fx + 14 + 300 * k, fy + FH - 10 - 120 * k, "W01", 180, 120, cmyk(0, 28, 85, 0), INK)
    stk(fx + FW - 10 - 110 * k, fy + 10, "B06", 110, 110, cmyk(60, 50, 40, 60)); stk(fx + 10, fy + 10, "T03", 170, 105, cmyk(0, 60, 100, 0), INK)
    sx = fx + FW + 14
    box(sx, fy, SW, FH); T(c, "SIDE (460 mm)", "Inter-700", 3.2, sx, fy - 7, INK)
    yy = fy + FH - 8
    for code, w, h, col, tc in (("B03", 320, 110, NAVY, WHITE), ("B02", 220, 110, NAVY, WHITE), ("T02", 160, 110, cmyk(0, 100, 95, 3), WHITE),
                                ("B08", 170, 80, NAVY, WHITE), ("T05", 170, 90, cmyk(0, 12, 100, 0), INK), ("B04", 180, 100, NAVY, WHITE), ("B05", 180, 110, NAVY, WHITE)):
        yy -= h * k; stk(sx + (SW - w * k) / 2, yy, code, w, h, col, tc); yy -= 5
    bx = sx + SW + 14
    box(bx, fy, FW, FH); T(c, "BACK / COIL SIDE", "Inter-700", 3.2, bx, fy - 7, INK)
    stk(bx + (FW - 240 * k) / 2, fy + FH - 10 - 80 * k, "T06", 240, 80, cmyk(100, 55, 0, 10)); stk(bx + FW - 10 - 170 * k, fy + 10, "T01", 170, 125, cmyk(20, 14, 14, 24), INK)
    notes = [
        "W01 warranty: outdoor unit only, one per unit, on the front beside the wordmark.  T01 rating plate: inside the service door or beside the terminal box, filled in at the factory.",
        "T04 hot water and B08 service: on the hot-water tank; T04 also at the machine's hot-water outlet.  B07: one on each cassette / fan-coil panel edge.",
        "Pipe markers P01–P08, applied on the insulation after it is finished (installation pack): at the machine, at every valve and junction, both sides of every wall and floor,",
        "at each change of direction, and about every 6 m on long runs. Arrow = flow direction. Bands per IS 2379: chilled water = sea green + black + canary yellow (4 : 1);",
        "domestic hot water = sea green + light grey.  V01–V03 at drain points, air vents and isolation valves.  E01 at every earthing terminal.",
    ]
    y = fy - 16
    for n in notes: T(c, n, "Inter-500", 3.0, 15, y, INK); y -= 6.5
    c.showPage()

# ------------------------------------------------------------------ fonts for the brand
FONTS = [
 ("Archivo", "Archivo-800-w125", "Grotesk with a width axis; expanded cuts echo the wordmark", "Headlines, signage, the sticker system", "Archivo-400"),
 ("Inter", "Inter-700", "Neutral grotesk built for screens and small text", "Body text, labels, forms, safety messages", "Inter-400"),
 ("Fraunces", "Fraunces-600", "Soft, characterful serif", "Warm moments: brochures, invitations, quotes", "Fraunces-400"),
 ("Manrope", "Manrope-800", "Geometric-grotesk hybrid, very clean", "Website and app headlines", "Manrope-400"),
 ("Plus Jakarta Sans", "PlusJakartaSans-800", "Modern geometric sans with open forms", "Marketing, social, ads", "PlusJakartaSans-400"),
 ("IBM Plex Sans", "IBMPlexSans-700", "Engineered corporate sans", "Technical documents, spec sheets, proposals", "IBMPlexSans-400"),
 ("Space Grotesk", "SpaceGrotesk-700", "Grotesk with technical quirks", "Product and technology pages", "SpaceGrotesk-400"),
 ("Sora", "Sora-700", "Wide, friendly geometric", "Digital product, dashboards", "Sora-400"),
 ("Red Hat Display", "RedHatDisplay-900", "Confident display sans", "Big statements, event graphics", "RedHatDisplay-400"),
 ("Lexend", "Lexend-800", "Sans designed around reading ease", "Customer manuals, easy-read material", "Lexend-400"),
 ("Outfit", "Outfit-800", "Geometric sans, crisp and modern", "Packaging, merchandise", "Outfit-400"),
 ("Unbounded", "Unbounded-900", "Extra-wide rounded display", "Experimental headlines (used in F8)", "Unbounded-400"),
 ("Michroma", "Michroma-400", "Wide technical display", "Model names, labels on hardware", "Michroma-400"),
 ("DM Sans", "DMSans-700", "Low-contrast geometric sans", "Presentations, decks", "DMSans-400"),
 ("Instrument Serif", "InstrumentSerif-400", "Condensed editorial serif", "Editorial headlines, magazine ads", "InstrumentSerif-400-italic"),
 ("Source Serif 4", "SourceSerif4-700", "Readable text serif", "Long-form reading, reports, letters", "SourceSerif4-400"),
 ("JetBrains Mono", "JetBrainsMono-700", "Monospace with clear numerals", "Data plates, serial numbers, tables", "JetBrainsMono-400"),
 ("Anek Latin", "AnekLatin-800-w125", "Indian-made (Ek Type, Mumbai); width axis", "Indian-market campaigns", "AnekLatin-400"),
 ("Mukta", "Mukta-800", "Indian-made (Ek Type, Mumbai); Latin + Devanagari", "Bilingual English–Hindi material", "Mukta-400"),
 ("Noto Sans Devanagari", "NotoSansDevanagari-700", "Clear Devanagari for any size", "Hindi on safety labels and manuals", "NotoSansDevanagari-400"),
]
SAMPLE_HEAD = "Cooling and hot water, at the same time."
SAMPLE_BODY = "Only water inside your home. Up to 40% less power than a separate AC and geyser. Seven models, 3 to 20 TR."
SAMPLE_NUM = "16 °C  30 °C  7 °C  55 °C  ·  3-year comprehensive warranty"
HINDI = "ठंडक और गर्म पानी, एक ही मशीन से।"

def fonts_intro(c):
    page(c, A4L); W, H = A4L
    header(c, A4L, "Fonts for the brand", "Twenty open-licence typefaces (SIL Open Font License: free for print, web, apps and signage). Files in fonts/.")
    rec = [("Recommended core", "Archivo (expanded) for headlines  ·  Inter for text  ·  JetBrains Mono for data  ·  Noto Sans Devanagari for Hindi"),
           ("For warmth", "Fraunces (serif) for brochures and invitations; Mukta for bilingual English–Hindi pieces"),
           ("Why these", "Wide, engineered headlines match the AVITOR wordmark; Inter stays clear at small sizes; a proper Devanagari face "
                         "means Hindi lines are typeset, not substituted. Four families cover everything; the rest are tested alternatives.")]
    y = H - 46
    for t, b in rec:
        T(c, t, "Inter-700", 3.8, 15, y, INK); y = para(c, b, "Inter-500", 3.6, 15, y - 4.5, W - 30, INK) - 10
    T(c, SAMPLE_HEAD, "Archivo-800-w125", kit.fit(SAMPLE_HEAD, "Archivo-800-w125", 9.0, W - 30), 15, y - 12, INK)
    T(c, SAMPLE_BODY, "Inter-500", kit.fit(SAMPLE_BODY, "Inter-500", 4.0, W - 30), 15, y - 25, INK)
    T(c, SAMPLE_NUM, "JetBrainsMono-700", 4.5, 15, y - 36, INK)
    T(c, HINDI, "NotoSansDevanagari-700", 6.0, 15, y - 50, INK)
    c.showPage()

def fonts_pages(c):
    W, H = A4L
    for p in range(0, len(FONTS), 4):
        page(c, A4L)
        header(c, A4L, "Fonts for the brand", f"{p + 1}–{min(p + 4, len(FONTS))} of {len(FONTS)}")
        for i, (name, fh, desc, role, fb) in enumerate(FONTS[p:p + 4]):
            y = H - 40 - i * 41.5
            T(c, f"{p + i + 1:02d}", "JetBrainsMono-700", 3.0, 15, y - 6, MUT)
            T(c, name, fh, 6.0, 27, y - 6, INK)
            T(c, f"{desc}  ·  {role}", "Inter-500", 2.8, 27, y - 12.5, MUT)
            T(c, SAMPLE_HEAD, fh, kit.fit(SAMPLE_HEAD, fh, 5.0, W - 42), 27, y - 21.5, INK)
            T(c, SAMPLE_BODY, fb, kit.fit(SAMPLE_BODY, fb, 3.0, W - 42), 27, y - 28.5, INK)
            if name in ("Mukta", "Noto Sans Devanagari"): T(c, HINDI, fh, 3.6, 27, y - 35, INK)
            else: T(c, SAMPLE_NUM, fb, 3.0, 27, y - 34.5, INK)
            if i < 3: line(c, 15, y - 38.3, W - 15, y - 38.3, cmyk(15, 10, 8, 0), 0.25)
        c.showPage()

# ------------------------------------------------------------------ main
def build():
    os.makedirs(os.path.join(OUT, "families"), exist_ok=True)
    # 1) render every family's stickers once to collect the legibility log (this is also the test)
    master = canvas.Canvas(os.path.join(OUT, "AVITOR_stickers_v2_master.pdf"))
    master.setTitle("AVITOR sticker system v2"); master.setAuthor("AVITOR")
    fam_files = []
    for S in FAMILIES:
        fn = os.path.join(OUT, "families", f"{S['code']}_{S['key']}.pdf")
        fc = canvas.Canvas(fn); fc.setTitle(f"AVITOR stickers v2 - {S['code']} {S['name']}")
        family_overview(fc, S, 0)
        for st in ST.STICKERS: sticker_page(fc, S, st)
        fc.save(); fam_files.append(fn)
    log = list(kit.LOG)
    # spec table from family F1 (sizes and distances are the same in every family)
    rows = []
    for st in ST.STICKERS:
        mine = [r for r in log if r[0] == FAMILIES[0]["key"] and r[1] == st[0]]
        short = label(st).replace("Pipe marker: chilled water", "Pipe: chilled water").replace("Pipe marker: hot water", "Pipe: hot water").replace(", flow left", " ←").replace(", flow right", " →")
        rows.append((st[0], short, f"{st[2]} × {st[3]}", st[6], max(r[3] for r in mine), min(r[3] for r in mine)))
    # 2) master: front matter + every family + fonts
    cover(master); master.showPage() if False else None
    master.showPage()
    spec_page(master, rows); placement_page(master)
    for S in FAMILIES:
        family_overview(master, S, 0)
        for st in ST.STICKERS: sticker_page(master, S, st)
    fonts_intro(master); fonts_pages(master)
    master.save()
    with open(os.path.join(OUT, "legibility.csv"), "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(["family", "sticker", "text", "cap_mm", "read_at_m", "required_mm", "pass"])
        for r in log: wr.writerow(list(r) + ["yes" if r[3] + 1e-6 >= r[5] else "NO"])
    fails = [r for r in log if r[3] + 1e-6 < r[5]]
    print(f"text lines checked: {len(log)}, failures: {len(fails)}, smallest cap: {min(r[3] for r in log):.2f} mm")
    return fam_files

def corel_packages(fam_files):
    """CorelDRAW-ready package per family: the PDF (vector, outlined text, CMYK, CutContour) plus one EPS and one SVG per sticker."""
    import pymupdf
    root = os.path.join(OUT, "corel")
    if os.path.isdir(root): shutil.rmtree(root)
    for fn in fam_files:
        name = os.path.splitext(os.path.basename(fn))[0]
        d = os.path.join(root, name); os.makedirs(os.path.join(d, "eps"), exist_ok=True); os.makedirs(os.path.join(d, "svg"), exist_ok=True)
        shutil.copy(fn, os.path.join(d, name + ".pdf"))
        doc = pymupdf.open(fn)
        for i in range(1, doc.page_count):
            code = ST.STICKERS[i - 1][0]
            subprocess.run(["pdftops", "-eps", "-f", str(i + 1), "-l", str(i + 1), fn, os.path.join(d, "eps", f"{code}.eps")], check=True)
            open(os.path.join(d, "svg", f"{code}.svg"), "w").write(doc[i].get_svg_image(text_as_path=True))
        shutil.make_archive(d, "zip", root, name)
    print("corel packages:", sorted(f for f in os.listdir(root) if f.endswith(".zip")))

if __name__ == "__main__":
    files = build()
    corel_packages(files)
