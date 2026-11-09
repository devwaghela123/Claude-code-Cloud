"""AVITOR: indoor units per outdoor unit, models 3-20 TR. Three printed pages.
   python build_indoor_units_report.py <out.xlsx>
Plain cells = our own documents (or a formula on them). Yellow cells = Daikin India / Daikin published data (or a formula on it).
Blue text = typed value; black = formula."""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList

OUT = sys.argv[1] if len(sys.argv) > 1 else "AVITOR_indoor_units_report.xlsx"
F = "Arial"
NAVY, INK, MUTED, TEAL, LINE, WHITE, BAND = "0F1B2D", "1F2937", "6B7280", "0E7490", "CBD5E1", "FFFFFF", "F1F5F9"
YEL, BLUE = "FEF08A", "0000FF"
thin = Side(style="thin", color=LINE)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
fill = lambda c: PatternFill("solid", start_color=c, end_color=c)

def cell(ws, ref, v, size=9, bold=False, color=INK, bg=None, h="center", wrap=False, fmt=None, box=True, italic=False):
    c = ws[ref]; c.value = v
    c.font = Font(name=F, size=size, bold=bold, color=color, italic=italic)
    c.alignment = Alignment(horizontal=h, vertical="center", wrap_text=wrap)
    if bg: c.fill = fill(bg)
    if fmt: c.number_format = fmt
    if box: c.border = BOX
    return c

def title(ws, text, sub, last_col):
    ws.sheet_view.showGridLines = False
    for col in range(1, last_col + 1):
        for r in (1, 2): ws.cell(r, col).fill = fill(NAVY)
        ws.cell(3, col).fill = fill(TEAL)
    cell(ws, "A1", text, 14, True, WHITE, NAVY, "left", box=False)
    cell(ws, "A2", sub, 9, False, "CBD5E1", NAVY, "left", box=False)
    ws.row_dimensions[1].height = 26; ws.row_dimensions[2].height = 16; ws.row_dimensions[3].height = 3

def head(ws, row, labels, start=1, height=30):
    for i, t in enumerate(labels):
        c = ws.cell(row, start + i, t)
        c.font = Font(name=F, size=8, bold=True, color=WHITE); c.fill = fill(NAVY); c.border = BOX
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = height

def section(ws, ref, text): cell(ws, ref, text, 10, True, NAVY, h="left", box=False)

def note(ws, row, text, last="I", height=24):
    cell(ws, f"A{row}", text, 8, False, INK, h="left", wrap=True, box=False)
    ws.cell(row, 1).alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    ws.merge_cells(f"A{row}:{last}{row}"); ws.row_dimensions[row].height = height

wb = Workbook()

# =============================================================== Page 3: Workings (built first; the others read from it)
w = wb.active; w.title = "Workings"
title(w, "Workings and sources", "A: our only AVITOR indoor-unit layout.  B-D: Daikin published data, checked against Daikin's own documents on 9 Nov 2026 (yellow).", 11)
section(w, "A5", "A.  Our reference layout: Mumbai duplex, HVAC layout dated 22 Jul 2026")
head(w, 6, ["Level", "Outdoor unit (TR)", "Room", "Indoor unit", "Unit (TR)"])
layout = [("Lower", 8, "Master bedroom", "1-way cassette", 2.5), ("Lower", 8, "Bedroom 2", "1-way cassette", 1.5),
          ("Lower", 8, "Kitchen", "1-way cassette", 2.5), ("Lower", 8, "Living room", "Ducted FCU, 1400 CFM", 4.0),
          ("Lower", 8, "Dining area", "Ducted FCU, 1200 CFM", 3.0), ("Upper", 8, "Guest room", "1-way cassette", 2.0),
          ("Upper", 8, "Large bedroom", "Ducted FCU, 1200 CFM", 3.0), ("Upper", 8, "Family living room", "Ducted FCU, 1200 CFM", 3.0)]
for i, row in enumerate(layout):
    R = 7 + i
    for j, v in enumerate(row):
        cell(w, f"{'ABCDE'[j]}{R}", v, 9, False, BLUE if j in (1, 4) else INK, BAND if i % 2 else WHITE, "left" if j in (2, 3) else "center", fmt="0.0" if j == 4 else None)
head(w, 16, ["Level", "Outdoor (TR)", "Indoor units", "Indoor TR", "Indoor ÷ outdoor", "Units per outdoor TR"], height=26)
for i, lv in enumerate(["Lower", "Upper"]):
    R = 17 + i
    vals = [lv, f'=AVERAGEIF($A$7:$A$14,A{R},$B$7:$B$14)', f"=COUNTIF($A$7:$A$14,A{R})", f"=SUMIF($A$7:$A$14,A{R},$E$7:$E$14)", f"=D{R}/B{R}", f"=C{R}/B{R}"]
    for j, v in enumerate(vals):
        cell(w, f"{'ABCDEF'[j]}{R}", v, 9, False, INK, WHITE, fmt={1: "0.0", 3: "0.0", 4: '0.00"x"', 5: "0.000"}.get(j))
for j, v in enumerate(["Both", "=B17+B18", "=C17+C18", "=D17+D18", "=D19/B19", "=C19/B19"]):
    cell(w, f"{'ABCDEF'[j]}19", v, 9, True, INK, BAND, fmt={1: "0.0", 3: "0.0", 4: '0.00"x"', 5: "0.000"}.get(j))
# B. Daikin India VRF
section(w, "H5", "B.  Daikin India VRF: max indoor units per outdoor unit")
head(w, 6, ["Daikin outdoor unit", "Cooling (kW)", "Max indoor units", "Indoor capacity allowed"], start=8)
vrv = [("VRV Home 4 HP", 11.2, 8, "up to 8 units"), ("VRV-X 6 HP", 16.0, 9, "50-130%"), ("VRV-X 8 HP", 22.4, 13, "50-130%"),
       ("VRV-X 10 HP", 28.0, 16, "50-130%"), ("VRV-X 12 HP", 33.5, 19, "50-130%"), ("VRV-X 14 HP", 40.0, 22, "50-130%"),
       ("VRV-X 16 HP", 45.0, 26, "50-130%"), ("VRV-X 18 HP", 50.0, 29, "50-130%"), ("VRV-X 20 HP", 56.0, 32, "50-130%"),
       ("VRV-X 24 HP", 67.0, 39, "50-130%"), ("VRV-X 26 HP", 73.5, 42, "50-130%")]
for i, row in enumerate(vrv):
    R = 7 + i
    for j, v in enumerate(row):
        cell(w, f"{'HIJK'[j]}{R}", v, 9, False, BLUE if j in (1, 2) else INK, YEL, "left" if j in (0, 3) else "center", fmt="0.0" if j == 1 else None)
VRV_KEYS, VRV_KW, VRV_MAX = "Workings!$H$7:$H$17", "Workings!$I$7:$I$17", "Workings!$J$7:$J$17"
# C. Daikin India chilled-water FCUs
section(w, "H20", "C.  Daikin India chilled-water fan-coils (MCW-C)")
head(w, 21, ["Model", "Cooling (TR)", "Airflow, high (CFM)", "Size L×W×H (mm)"], start=8, height=26)
fcu = [("MCW 200C", 0.63, 229, "714×490×251"), ("MCW 300C", 0.91, 312, "884×490×251"), ("MCW 400C", 1.25, 447, "1014×490×251"),
       ("MCW 600C", 1.75, 612, "1214×490×251"), ("MCW 800C", 2.22, 835, "1464×490×251"), ("MCW 1000C", 2.51, 953, "1564×490×251"),
       ("MCW 1200C", 3.0, 1200, "1824×490×251")]
for i, row in enumerate(fcu):
    R = 22 + i
    for j, v in enumerate(row):
        cell(w, f"{'HIJK'[j]}{R}", v, 9, False, BLUE if j in (1, 2) else INK, YEL, "left" if j == 0 else "center", fmt="0.00" if j == 1 else None)
# D. Daikin modular chillers
section(w, "A21", "D.  Daikin UAL modular air-cooled chillers (Daikin India range: 17-37 TR)")
head(w, 22, ["Model", "Cooling (kW)", "Power in (kW)", "Cooling COP", "Water flow (m³/h)", "Flow per kW (m³/h)"], height=26)
ual = [("UAL210D5", 60, 18.8, 10.3), ("UAL230D5", 65, 19.2, 11.2), ("UAL230DR5 (heat pump)", 68, 21.0, 11.7)]
for i, (mname, kw, pin, flow) in enumerate(ual):
    R = 23 + i
    for j, v in enumerate([mname, kw, pin, f"=B{R}/C{R}", flow, f"=E{R}/B{R}"]):
        cell(w, f"{'ABCDEF'[j]}{R}", v, 9, False, BLUE if j in (1, 2, 4) else INK, YEL, "left" if j == 0 else "center",
             fmt={1: "0.0", 2: "0.0", 3: "0.00", 4: "0.0", 5: "0.000"}.get(j))
cell(w, "A26", "Rated at 7 °C leaving water, 35 °C outdoor, 0.172 m³/h per kW. Unit 1990 × 840 × 1840 mm, R410A.", 8, False, MUTED, h="left", box=False, italic=True)
w.merge_cells("A26:F26")
COP_REF = "Workings!$D$25"
section(w, "A30", "Sources")
srcs = ["Our documents: HVAC layout, chiller option, 22 Jul 2026 (docs/reference/hvac_layouts); AVITOR tech sheet and 9 Oct technical slides (materials/01_decks); pitch deck 12 Oct (570 L/hr).",
        "Daikin India VRV-X catalogue: outdoor unit combination table and specifications (daikinindia.com/pdf/catalogues/VRV-X.pdf). Daikin India VRV Home page: 4-6 HP, up to 8 indoor units.",
        "Daikin India MCW-C fan-coil specification sheet (daikinindia.com, fcu-specification.pdf). Daikin India chiller range page (air-cooled scroll): UAL Modular 17-37 TR.",
        "Daikin UAL R410A engineering data ED-UAL-D-201401A, specifications table (daikinapplied.co.id)."]
for i, t in enumerate(srcs): note(w, 31 + i, f"{i + 1}.  {t}", "K", 22)
for col, wd in zip("ABCDEFGHIJK", [20, 12, 18, 21, 11, 14, 3, 18, 12, 14, 18]): w.column_dimensions[col].width = wd

# =============================================================== Page 2: Model data
d = wb.create_sheet("Model Data")
title(d, "AVITOR model data, 3 to 20 TR", "Plain: AVITOR tech sheet and technical slides.  Yellow: no AVITOR rating exists; built from Daikin published data (note 3).", 11)
head(d, 5, ["Model", "Cooling (kW)", "Hot water (kW)", "Power in (kW)", "COP cooling", "COP heating", "Chilled-water flow (L/min)",
            "Hot-water flow (L/min)", "Hot water per hour (L)", "Size L × D × H (mm)", "Refrigerant"], height=34)
specs = [(3, 12.2, 16.0, 3.8, 35, 46, "990 × 460 × 965"), (5, 20.0, 26.4, 6.4, 57, 76, "990 × 460 × 1270"),
         (8, 30.0, 39.0, 9.0, 86, 112, "1250 × 460 × 1600"), (10, None, None, None, None, None, None),
         (12, 50.0, 65.5, 15.5, 143, 188, "On request"), (16, 55.0, 71.8, 16.8, 157.6, 206, "On request"), (20, None, None, None, None, None, None)]
for i, (tr, c_, h_, p_, cf, hf, size) in enumerate(specs):
    R = 6 + i
    ours = c_ is not None
    if ours:
        vals = [tr, c_, h_, p_, f"=B{R}/D{R}", f"=C{R}/D{R}", cf, hf, f"=C{R}*570/$C$7", size, "R410A"]
        yel = set()
    else:
        vals = [tr, f"=A{R}*3.517", f"=B{R}+D{R}", f"=B{R}/{COP_REF}", f"=B{R}/D{R}", f"=C{R}/D{R}", f"=B{R}*0.172*1000/60",
                f"=C{R}*0.172*1000/60", f"=C{R}*570/$C$7", "Not published", "R410A"]
        yel = {1, 2, 3, 4, 5, 6, 7, 8, 10}
    for j, v in enumerate(vals):
        typed = j == 0 or (ours and j in (1, 2, 3, 6, 7, 9, 10))
        cell(d, f"{'ABCDEFGHIJK'[j]}{R}", v, 10 if j == 0 else 9, j == 0, BLUE if typed else (MUTED if v == "Not published" else INK),
             YEL if j in yel else (BAND if i % 2 else WHITE), fmt={0: '0" TR"', 1: "0.0", 2: "0.0", 3: "0.0", 4: "0.00", 5: "0.00", 6: "0", 7: "0", 8: "#,##0"}.get(j))
    d.row_dimensions[R].height = 20
section(d, "A14", "Notes")
dnotes = [
    "1.  Chilled water leaves at 7 °C and returns at 12 °C; hot water up to 55 °C. Power, COP and flows for 3, 5, 8, 12 and 16 TR are as printed on our tech sheet.",
    "2.  Hot water per hour scales our 5 TR figure (570 L/hr from 26.4 kW) by each model's hot-water kW. Only the 5 TR figure is a published claim.",
    "3.  10 and 20 TR (yellow): cooling = TR × 3.517 kW. Power = cooling ÷ 3.24, the cooling COP of Daikin's UAL230DR5 heat-pump chiller (68 kW for 21 kW). "
    "Hot water = cooling + power, the balance all five of our ratings follow. Flows use Daikin's rating basis of 0.172 m³/h per kW, which reproduces our own tech-sheet flows within 1 L/min.",
    "4.  Open with engineering: 12 TR is rated 50 kW and 16 TR only 55 kW; 10 and 20 TR need their own ratings, size and compressor.",
]
for i, t in enumerate(dnotes): note(d, 15 + i, t, "K", 34 if i == 2 else 22)
for col, wd in zip("ABCDEFGHIJK", [10, 11, 11, 11, 10, 10, 13, 13, 13, 19, 11]): d.column_dimensions[col].width = wd

# =============================================================== Page 1: Report
r = wb.create_sheet("Report", 0)
title(r, "AVITOR: indoor units per outdoor unit", "Models 3 to 20 TR.  Plain: worked from our own documents.  Yellow: Daikin India published data for the same capacity.  9 Nov 2026.", 9)
head(r, 5, ["Model", "Cooling (kW)", "Our design: typical units", "Our design: range", "Our design: maximum",
            "Daikin VRF of the same capacity", "Daikin unit (kW)", "Daikin max indoor units", "Basis"], height=36)
WK = "Workings!"
LO, HI, AVG, RAT = f"{WK}$F$18", f"{WK}$F$17", f"{WK}$F$19", f"{WK}$E$17"
rows = [(3, "VRV Home 4 HP", "Scaled from our 8 TR layout"), (5, "VRV-X 8 HP", "Scaled from our 8 TR layout"),
        (8, "VRV-X 10 HP", "Observed: 3 and 5 units on our two 8 TR machines"), (10, "VRV-X 12 HP", "Scaled; capacity from Daikin data"),
        (12, "VRV-X 18 HP", "Scaled from our 8 TR layout"), (16, "VRV-X 20 HP", "Scaled from our 8 TR layout"), (20, "VRV-X 26 HP", "Scaled; capacity from Daikin data")]
for i, (tr, key, basis) in enumerate(rows):
    R = 6 + i
    no_spec = tr in (10, 20)
    vals = [tr, f"='Model Data'!B{R}", f"=MAX(1,ROUND(A{R}*{AVG},0))", f'=MAX(1,ROUND(A{R}*{LO},0))&" – "&ROUND(A{R}*{HI},0)',
            f"=ROUNDDOWN(A{R}*{RAT},0)", key, f"=INDEX({VRV_KW},MATCH(F{R},{VRV_KEYS},0))", f"=INDEX({VRV_MAX},MATCH(F{R},{VRV_KEYS},0))", basis]
    for j, v in enumerate(vals):
        yel = j in (5, 6, 7) or (j == 1 and no_spec)
        cell(r, f"{'ABCDEFGHI'[j]}{R}", v, 12 if j == 2 else (10 if j == 0 else 9), j in (0, 2, 7), BLUE if j == 0 else INK,
             YEL if yel else (BAND if i % 2 else WHITE), "left" if j in (5, 8) else "center", wrap=j == 8,
             fmt={0: '0" TR"', 1: "0.0", 6: "0.0"}.get(j))
    r.row_dimensions[R].height = 22
section(r, "A14", "How the numbers are worked out")
rnotes = [
    "1.  Our design: our only AVITOR indoor-unit layout has two 8 TR outdoor units. The lower one serves 5 indoor units (13.5 TR), the upper one 3 (8.0 TR). "
    "That is 0.375 to 0.625 indoor units per outdoor TR, 0.5 on average. Typical and range apply those figures to each model.",
    "2.  Our maximum: every room on a 1.0 TR unit (the smallest in our layout), loaded to the 1.69× indoor-to-outdoor capacity the lower level already uses.",
    "3.  Daikin: the maximum indoor units Daikin India publishes for its VRF outdoor unit nearest in cooling capacity (VRV-X catalogue; VRV Home for 3 TR). "
    "Daikin allows 50-130% indoor capacity and counts its smallest indoor unit, so it is a ceiling, not a typical layout.",
    "4.  Only the 8 TR row is observed on a drawing. The others apply the same figures to their size. Final sizing is room by room, per site.",
]
for i, t in enumerate(rnotes): note(r, 15 + i, t, "I", 30 if i in (0, 2) else 20)
ch = BarChart(); ch.type = "col"; ch.grouping = "clustered"; ch.overlap = -5; ch.gapWidth = 60
ch.title = "Indoor units per outdoor unit"; ch.y_axis.title = "Indoor units"
for col, colr in ((3, TEAL), (5, NAVY), (8, "CA8A04")):
    ch.add_data(Reference(r, min_col=col, min_row=5, max_row=12), titles_from_data=True)
    ch.series[-1].graphicalProperties.solidFill = colr; ch.series[-1].graphicalProperties.line.solidFill = colr
ch.set_categories(Reference(r, min_col=1, min_row=6, max_row=12))
dl = DataLabelList(); dl.showVal = True; dl.showSerName = False; dl.showCatName = False; dl.showLegendKey = False; dl.showPercent = False
ch.series[0].dLbls = dl
ch.y_axis.scaling.min = 0; ch.y_axis.majorUnit = 10; ch.y_axis.majorGridlines = None; ch.y_axis.delete = False; ch.x_axis.delete = False
ch.legend.position = "b"; ch.height, ch.width = 7.2, 22
r.add_chart(ch, "A20")
for col, wd in zip("ABCDEFGHI", [9, 10, 13, 12, 12, 19, 11, 12, 30]): r.column_dimensions[col].width = wd

# one landscape A4 page per sheet
wb._sheets = [wb["Report"], wb["Model Data"], wb["Workings"]]
for ws, tab in zip(wb.worksheets, (NAVY, TEAL, MUTED)):
    ws.sheet_properties.tabColor = tab
    ws.page_setup.orientation = "landscape"; ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 1; ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_options.horizontalCentered = True
    ws.page_margins.left = ws.page_margins.right = 0.4; ws.page_margins.top = ws.page_margins.bottom = 0.5
wb.active = 0
wb.save(OUT)
print("saved", OUT)
