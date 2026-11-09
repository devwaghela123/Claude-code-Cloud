"""AVITOR indoor-units report: builds AVITOR_indoor_units_report.xlsx from our own documents only.
   python build_indoor_units_report.py <out.xlsx>
Every number is either typed from a named document (blue) or a formula built on those numbers (black)."""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.comments import Comment
from openpyxl.worksheet.table import Table, TableStyleInfo

OUT = sys.argv[1] if len(sys.argv) > 1 else "AVITOR_indoor_units_report.xlsx"
F = "Arial"
NAVY, INK, MUTED = "0F1B2D", "1F2937", "6B7280"
COOL, COOL_L, WARM, WARM_L = "0E7490", "E0F2FE", "C2410C", "FFEDD5"
GREY, LINE, WHITE, GOLD_L = "F3F4F6", "D1D5DB", "FFFFFF", "FEF3C7"
BLUE = "0000FF"

def fill(c): return PatternFill("solid", start_color=c, end_color=c)
thin = Side(style="thin", color=LINE)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
BOTTOM = Border(bottom=thin)

def font(size=10, bold=False, color=INK, italic=False): return Font(name=F, size=size, bold=bold, color=color, italic=italic)
def put(ws, ref, v, size=10, bold=False, color=INK, bg=None, h="left", v_="center", wrap=False, italic=False, fmt=None, border=None):
    c = ws[ref]; c.value = v; c.font = font(size, bold, color, italic)
    c.alignment = Alignment(horizontal=h, vertical=v_, wrap_text=wrap)
    if bg: c.fill = fill(bg)
    if fmt: c.number_format = fmt
    if border: c.border = border
    return c

def banner(ws, title, sub, width_cols):
    last = chr(64 + width_cols)
    ws.sheet_view.showGridLines = False
    for r in (1, 2, 3):
        for col in range(1, width_cols + 1): ws.cell(r, col).fill = fill(NAVY)
    ws.row_dimensions[1].height = 10; ws.row_dimensions[2].height = 34; ws.row_dimensions[3].height = 22
    put(ws, "A2", title, 18, True, WHITE, NAVY)
    put(ws, "A3", sub, 10, False, "CBD5E1", NAVY)
    ws.merge_cells(f"A2:{last}2"); ws.merge_cells(f"A3:{last}3")
    for col in range(1, width_cols + 1): ws.cell(4, col).fill = fill(COOL)
    ws.row_dimensions[4].height = 4

def header(ws, row, labels, bg=NAVY, fg=WHITE, height=34):
    for i, t in enumerate(labels, 1):
        if t is None: continue
        c = ws.cell(row, i, t); c.font = font(9, True, fg); c.fill = fill(bg); c.border = BOX
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = height

def cellstyle(c, color=INK, bold=False, h="center", bg=None, fmt=None, wrap=False, size=10):
    c.font = font(size, bold, color); c.border = BOX
    c.alignment = Alignment(horizontal=h, vertical="center", wrap_text=wrap)
    if bg: c.fill = fill(bg)
    if fmt: c.number_format = fmt

wb = Workbook()

# ---------------------------------------------------------------- sources (used everywhere)
SRC = {
    "S1": ("Tech sheet (rough)", "materials/01_decks/AVITOR_tech_sheet_rough.pptx"),
    "S2": ("Pitch deck 9 Oct, technical slides 11-17", "materials/01_decks/AVITOR_Pitch_9_October_OLD.pptx"),
    "S3": ("Pitch deck 12 Oct (final)", "materials/01_decks/AVITOR_Pitch_12_October.pptx"),
    "S4": ("Patent complete specification", "materials/04_patent/COMPLETE_SPEC_JIVO_SMART_CLIMETECH.docx"),
    "S5": ("BOM 5 TR, 3 Apr 2026", "materials/09_bom_and_loads/BOM_5TR_heating_cooling_2026-04-03.xlsx"),
    "S6": ("BOM 5 TR, 30 Apr 2026", "materials/09_bom_and_loads/BOM_5TR_heating_cooling_2026-04-30.xlsx"),
    "S7": ("HVAC layout, chiller option, Mumbai duplex, 22 Jul 2026", "docs/reference/hvac_layouts/chiller_option_lower_upper_2026-07-22.pdf"),
    "S8": ("4BHK electrical load sheet", "materials/09_bom_and_loads/4BHK_electrical_load.xlsx"),
    "S9": ("Dev's instructions, logged", "docs/MACHINE.md sections 6-7, HANDOFF.md, docs/DECISIONS.md"),
    "S10": ("Installation method statements", "installation/ (piping, insulation, pumps, testing and commissioning)"),
    "S11": ("Context transfer note, 13 Oct", "context/Archive 2.zip > AVITOR_CONTEXT_TRANSFER.md"),
}

# ================================================================ 1. Reference design (8 TR, the only real sizing)
rd = wb.active; rd.title = "8 TR Reference Design"
banner(rd, "The one real AVITOR sizing in our documents", "HVAC layout, chiller option, 22 Jul 2026 (S7): a Mumbai duplex, two 8 TR AVITOR outdoor units, one per level", 10)
put(rd, "A6", "Every indoor unit each outdoor unit feeds, as drawn. Room sizes are as printed on the drawing.", 10, False, MUTED, italic=True)
H = ["#", "Level", "Outdoor unit", "Room served", "Room size (as drawn)", "Room area (sq ft)", "Indoor unit type", "Indoor unit (TR)", "Airflow (CFM)", "Unit size W x H x D (mm)"]
header(rd, 8, H)
rows = [
    (1, "Lower (90th floor)", "Chiller-1 · 8.0 TR", "Master bedroom", "13'6\" x 17'11\"", 260, "1-way cassette", 2.5, None, "1600 x 235 x 600"),
    (2, "Lower (90th floor)", "Chiller-1 · 8.0 TR", "Bedroom 2", "10'0\" x 14'8\"", 145, "1-way cassette", 1.5, None, "1054 x 169 x 425"),
    (3, "Lower (90th floor)", "Chiller-1 · 8.0 TR", "Kitchen", "15'4\" x 16'6\"", 270, "1-way cassette", 2.5, None, "1600 x 235 x 600"),
    (4, "Lower (90th floor)", "Chiller-1 · 8.0 TR", "Living room", "22'8\" x 14'4\"", 565, "Ducted fan-coil (FCU), slot grille", 4.0, 1400, "2160 x 233 x 541"),
    (5, "Lower (90th floor)", "Chiller-1 · 8.0 TR", "Dining area", "13'5\" x 9'1\"", 122, "Ducted fan-coil (FCU), slot grille", 3.0, 1200, "1910 x 233 x 541"),
    (6, "Upper (91st floor)", "Chiller-2 · 8.0 TR", "Guest room", "15'4\" x 17'10\"", 230, "1-way cassette", 2.0, None, "1600 x 235 x 600"),
    (7, "Upper (91st floor)", "Chiller-2 · 8.0 TR", "Large bedroom", "25'2\" x 14'5\"", 410, "Ducted fan-coil (FCU)", 3.0, 1200, "1910 x 233 x 541"),
    (8, "Upper (91st floor)", "Chiller-2 · 8.0 TR", "Family living room", "30'10\" x 14'5\"", 365, "Ducted fan-coil (FCU)", 3.0, 1200, "1910 x 233 x 541"),
]
for i, r in enumerate(rows):
    R = 9 + i
    bg = COOL_L if r[1].startswith("Lower") else WHITE
    for j, v in enumerate(r, 1):
        c = rd.cell(R, j, v)
        num = j in (1, 6, 8, 9)
        cellstyle(c, BLUE if j in (6, 8, 9) else INK, h="center" if num or j == 2 else "left", bg=bg,
                  fmt="0.0" if j == 8 else ("#,##0" if j in (6, 9) else None))
        if j == 9 and v is None: c.value = "—"; c.font = font(10, False, MUTED)
    rd.row_dimensions[R].height = 20
rd["F13"].comment = Comment("Not printed on the drawing as an area: 13'5\" x 9'1\" = 121.9 sq ft, rounded to 122.", "Report")
# level summary (formulas)
put(rd, "A19", "Per outdoor unit", 12, True, NAVY)
header(rd, 20, ["", "Level", "Outdoor unit (TR)", "Indoor units", "Indoor TR connected", "Connected ÷ outdoor", "Avg indoor unit (TR)", "Room area served (sq ft)", "Sq ft per outdoor TR", "Toilets with hot water"])
lv = [("Lower (90th floor)", 8.0, 4), ("Upper (91st floor)", 8.0, 2)]
for i, (name, odu, toil) in enumerate(lv):
    R = 21 + i
    vals = [None, name, odu, f'=COUNTIF($B$9:$B$16,B{R})', f'=SUMIF($B$9:$B$16,B{R},$H$9:$H$16)', f'=E{R}/C{R}',
            f'=E{R}/D{R}', f'=SUMIF($B$9:$B$16,B{R},$F$9:$F$16)', f'=H{R}/C{R}', toil]
    for j, v in enumerate(vals, 1):
        c = rd.cell(R, j, v)
        cellstyle(c, BLUE if j in (3, 10) else INK, bold=j == 2, h="left" if j == 2 else "center",
                  fmt={3: "0.0", 5: "0.0", 6: "0.00\"x\"", 7: "0.00", 8: "#,##0", 9: "#,##0"}.get(j))
    rd.row_dimensions[R].height = 20
R = 23
tot = [None, "Whole home (both)", "=SUM(C21:C22)", "=SUM(D21:D22)", "=SUM(E21:E22)", "=E23/C23", "=E23/D23", "=SUM(H21:H22)", "=H23/C23", "=SUM(J21:J22)"]
for j, v in enumerate(tot, 1):
    c = rd.cell(R, j, v)
    cellstyle(c, WHITE, True, "left" if j == 2 else "center", NAVY, {3: "0.0", 5: "0.0", 6: "0.00\"x\"", 7: "0.00", 8: "#,##0", 9: "#,##0"}.get(j))
rd.row_dimensions[R].height = 22
notes = [
    "What the drawing shows, in plain words:",
    "•  Lower level: one 8 TR AVITOR feeds 5 indoor units (13.5 TR of indoor units: 1.69 x its own size). Not every room runs flat-out at once, so the designer connected more indoor TR than the machine's rating.",
    "•  Upper level: one 8 TR AVITOR feeds 3 indoor units (8.0 TR: exactly 1.00 x). Fewer, larger rooms, so fewer, larger units.",
    "•  Hot water: a 200 L tank beside the lower-level machine; hot-water supply + return lines run to the toilets (T-1 to T-4 lower, T-5 and T-6 upper).",
    "•  Four pipes leave each machine: chilled-water supply + return, hot-water supply + return. The drawing also shows a chilled-water pipe running between the two floors' outdoor units.",
    "•  Indoor unit sizes on this drawing: 1.0 & 1.5 TR 1-way cassette (1054 x 169 x 425 mm, trap door 600 x 450); 2.0 & 2.5 TR 1-way cassette (1600 x 235 x 600, trap door 600 x 600); ducted FCU 3.0 TR / 1200 CFM (1910 x 233 x 541) and 4.0 TR / 1400 CFM (2160 x 233 x 541).",
]
for i, t in enumerate(notes):
    put(rd, f"A{26 + i}", t, 10, i == 0, NAVY if i == 0 else INK, wrap=True, v_="top")
    rd.merge_cells(f"A{26 + i}:J{26 + i}"); rd.row_dimensions[26 + i].height = 16 if i == 0 else 30
for col, w in zip("ABCDEFGHIJ", [5, 19, 18, 20, 17, 13, 30, 12, 12, 19]): rd.column_dimensions[col].width = w
rd.freeze_panes = "A9"

# ================================================================ 2. Inputs & method
ip = wb.create_sheet("Method & Inputs")
banner(ip, "How the numbers are worked out", "Blue = typed from a document (source named). Black = formula. Change a blue cell and every sheet updates.", 5)
header(ip, 6, ["Input", "Value", "Unit", "How it is got", "Source"])
inputs = [
    ("Fewest indoor units per outdoor TR (as designed)", "='8 TR Reference Design'!D22/'8 TR Reference Design'!C22", "units / TR", "Upper level: 3 indoor units on 8 TR", "S7"),
    ("Most indoor units per outdoor TR (as designed)", "='8 TR Reference Design'!D21/'8 TR Reference Design'!C21", "units / TR", "Lower level: 5 indoor units on 8 TR", "S7"),
    ("Average indoor units per outdoor TR (as designed)", "='8 TR Reference Design'!D23/'8 TR Reference Design'!C23", "units / TR", "Whole home: 8 indoor units on 16 TR", "S7"),
    ("Lowest connected ratio (indoor TR ÷ outdoor TR)", "='8 TR Reference Design'!F22", "x", "Upper level: 8.0 TR indoor on 8.0 TR", "S7"),
    ("Highest connected ratio (indoor TR ÷ outdoor TR)", "='8 TR Reference Design'!F21", "x", "Lower level: 13.5 TR indoor on 8.0 TR", "S7"),
    ("Smallest indoor unit in our documents", 1.0, "TR", "1.0 TR 1-way cassette (drawing legend)", "S7"),
    ("Largest indoor unit in our documents", 4.0, "TR", "4.0 TR ducted FCU, 1400 CFM", "S7"),
    ("Room area per outdoor TR, low (as designed)", "='8 TR Reference Design'!I22", "sq ft / TR", "Upper level: 1,005 sq ft of rooms on 8 TR", "S7"),
    ("Room area per outdoor TR, high (as designed)", "='8 TR Reference Design'!I21", "sq ft / TR", "Lower level: 1,362 sq ft of rooms on 8 TR", "S7"),
    ("kW per TR (unit conversion)", 3.517, "kW / TR", "1 ton of refrigeration = 3.517 kW (standard definition)", "Unit definition"),
]
for i, (a, b, u, how, s) in enumerate(inputs):
    R = 7 + i
    for j, v in enumerate([a, b, u, how, s], 1):
        c = ip.cell(R, j, v)
        cellstyle(c, (BLUE if not str(b).startswith("=") else "008000") if j == 2 else INK, j == 1, "left" if j in (1, 4) else "center",
                  GREY if i % 2 else WHITE, "0.000" if j == 2 else None, wrap=True)
    ip.row_dimensions[R].height = 22
put(ip, "A18", "Green = pulled from the 8 TR Reference Design sheet. Blue = typed from the named document.", 9, False, MUTED, italic=True)
method = [
    "The method, step by step",
    "1.  Our documents contain exactly one real indoor-unit design for an AVITOR: two 8 TR outdoor units in a Mumbai duplex (S7). Nothing else in our files lists indoor units per machine.",
    "2.  From it we read three facts: how many indoor units sit on each TR of outdoor capacity (0.375 to 0.625), how much indoor TR was connected per outdoor TR (1.00x to 1.69x), and the smallest and largest indoor units used (1.0 TR and 4.0 TR).",
    "3.  Each model's nominal TR x those facts gives its indoor-unit count. 'As designed' = the same density our engineers drew. 'Fewest' = every room big enough for a 4.0 TR ducted unit, at 1.00x. 'Most' = every room small enough for a 1.0 TR cassette, at 1.69x.",
    "4.  Counts are rounded to whole units (ROUND for the designed range, ROUNDUP for fewest, ROUNDDOWN for most so the 1.69x ceiling is never exceeded).",
    "5.  Only the 8 TR numbers are observed directly. 3, 5, 10, 12, 16 and 20 TR are the same rules applied to their size; no document shows an indoor layout for them.",
    "6.  Final room-by-room sizing is done per home with our own sizing calculator (S9); this report gives the planning range, not a quote.",
]
for i, t in enumerate(method):
    R = 20 + i
    put(ip, f"A{R}", t, 11 if i == 0 else 10, i == 0, NAVY if i == 0 else INK, wrap=True, v_="top")
    ip.merge_cells(f"A{R}:E{R}"); ip.row_dimensions[R].height = 18 if i == 0 else 32
put(ip, "A28", "Sources", 11, True, NAVY)
header(ip, 29, ["Code", "Document", "Where it is", "", ""], height=20)
ip.merge_cells("C29:E29")
for i, (k, (name, path)) in enumerate(SRC.items()):
    R = 30 + i
    for j, v in enumerate([k, name, path], 1):
        c = ip.cell(R, j, v); cellstyle(c, INK, j == 1, "center" if j == 1 else "left", GREY if i % 2 else WHITE, wrap=True)
    ip.merge_cells(f"C{R}:E{R}")
for col, w in zip("ABCDE", [46, 14, 13, 46, 16]): ip.column_dimensions[col].width = w
ip.column_dimensions["B"].width = 34
INP = "'Method & Inputs'!"
D_LO, D_HI, D_AVG, R_LO, R_HI, U_MIN, U_MAX, A_LO, A_HI, KWTR = [f"{INP}$B${7 + i}" for i in range(10)]

# ================================================================ 3. Indoor units by model (the report)
m = wb.create_sheet("Indoor Units by Model", 0)
banner(m, "Indoor units per AVITOR outdoor unit · all seven models", "Worked from our own 8 TR design (S7) and tech sheet (S1). Change any blue cell on 'Method & Inputs' and this table updates.", 13)
grp = [("A6:C6", "THE MACHINE", NAVY), ("D6:E6", "INDOOR TR IT CAN CARRY", COOL), ("F6:J6", "HOW MANY INDOOR UNITS", WARM), ("K6:L6", "ROOM AREA IT SERVES", COOL), ("M6:M6", "", NAVY)]
for rng, t, bg in grp:
    a = rng.split(":")[0]; put(m, a, t, 9, True, WHITE, bg, "center")
    if ":" in rng and rng.split(":")[0] != rng.split(":")[1]: m.merge_cells(rng)
    for col in range(ord(rng[0]) - 64, ord(rng.split(":")[1][0]) - 63): m.cell(6, col).fill = fill(bg)
m.row_dimensions[6].height = 20
header(m, 7, ["Model\n(nominal TR)", "Rated cooling\n(kW, tech sheet)", "Rated cooling\n(TR equivalent)",
              "Indoor TR,\nlow (1.00x)", "Indoor TR,\nhigh (1.69x)",
              "Fewest units\n(big rooms,\n4.0 TR ducted)", "As designed:\nlow", "As designed:\nTYPICAL", "As designed:\nhigh",
              "Most units\n(small rooms,\n1.0 TR cassettes)", "Room area,\nlow (sq ft)", "Room area,\nhigh (sq ft)", "Basis"], height=58)
models = [
    (3, 12.2, "Scaled from the 8 TR design. Tech sheet: 12.2 kW cooling, 16.0 kW hot water."),
    (5, 20.0, "Scaled from the 8 TR design. The 570 L/hr hot-water model."),
    (8, 30.0, "OBSERVED: 3 units (upper level) and 5 units (lower level) in our real layout. A typical 4BHK load sheet (S8) also lists 5 ACs, 8.5 TR."),
    (10, None, "Scaled. No spec sheet for 10 TR in our documents (model added by Dev, 2 Nov)."),
    (12, 50.0, "Scaled from the 8 TR design. Tech sheet rates it 50 kW (= 14.2 TR), above its name."),
    (16, 55.0, "Scaled from the 8 TR design. Two compressors. Tech sheet rates it 55 kW (= 15.6 TR)."),
    (20, None, "Scaled. No spec sheet for 20 TR in our documents (model added by Dev, 2 Nov)."),
]
FIRST = 8
for i, (tr, kw, basis) in enumerate(models):
    R = FIRST + i
    is8 = tr == 8
    row = [tr, kw if kw is not None else "Not in docs", f'=IF(ISNUMBER(B{R}),B{R}/{KWTR},"—")',
           f"=A{R}*{R_LO}", f"=A{R}*{R_HI}",
           f"=MAX(1,ROUNDUP(D{R}/{U_MAX},0))", f"=MAX(1,ROUND(A{R}*{D_LO},0))", f"=MAX(1,ROUND(A{R}*{D_AVG},0))", f"=MAX(1,ROUND(A{R}*{D_HI},0))",
           f"=ROUNDDOWN(E{R}/{U_MIN},0)", f"=A{R}*{A_LO}", f"=A{R}*{A_HI}", basis]
    for j, v in enumerate(row, 1):
        c = m.cell(R, j, v)
        bg = GOLD_L if is8 else (GREY if i % 2 else WHITE)
        if j == 8: bg = WARM_L if not is8 else "FDE68A"
        color = BLUE if j in (1, 2) and not (j == 2 and kw is None) else (MUTED if j == 2 else INK)
        cellstyle(c, color, j in (1, 8), "left" if j == 13 else "center", bg,
                  {1: '0" TR"', 2: "0.0", 3: "0.0", 4: "0.0", 5: "0.0", 11: "#,##0", 12: "#,##0"}.get(j), wrap=j == 13, size=12 if j == 8 else 10)
    m.row_dimensions[R].height = 34
m["A10"].comment = Comment("The only model with a real indoor-unit layout in our documents (S7).", "Report")
m["B8"].comment = Comment("Tech sheet S1 and pitch deck 9 Oct S2, slide 11.", "Report")
LAST = FIRST + len(models) - 1
put(m, f"A{LAST + 2}", "How to read it", 11, True, NAVY)
howto = [
    "TYPICAL = how our engineers actually sized it: about 1 indoor unit for every 2 TR of outdoor unit (8 units on 16 TR in the real layout).",
    "Fewest / Most = the honest outer limits. Big open rooms with 4.0 TR ducted units give the fewest; many small rooms with 1.0 TR cassettes give the most, without connecting more than 1.69x the machine's size (the most our design ever did).",
    "Room area = the area of the rooms being cooled (bedrooms, living, kitchen), not the flat's built-up area. Our real layout cooled 126-170 sq ft of room per outdoor TR.",
    "Yellow row (8 TR) is observed in a real design. Every other row applies the same rules to that model's size.",
]
for i, t in enumerate(howto):
    R = LAST + 3 + i
    put(m, f"A{R}", "•  " + t, 10, wrap=True, v_="top"); m.merge_cells(f"A{R}:M{R}"); m.row_dimensions[R].height = 28
for col, w in zip("ABCDEFGHIJKLM", [11, 12, 12, 11, 11, 13, 11, 12, 11, 14, 11, 11, 48]): m.column_dimensions[col].width = w
m.freeze_panes = "B8"

# chart: typical vs most
ch = BarChart(); ch.type = "col"; ch.grouping = "clustered"; ch.overlap = -10
ch.title = "Indoor units per outdoor unit"; ch.y_axis.title = "Indoor units"; ch.x_axis.title = "AVITOR model (TR)"
for col, color in ((7, "93C5FD"), (8, WARM), (10, NAVY)):
    s = Reference(m, min_col=col, min_row=7, max_row=LAST); ch.add_data(s, titles_from_data=True)
    ch.series[-1].graphicalProperties.solidFill = color; ch.series[-1].graphicalProperties.line.solidFill = color
ch.set_categories(Reference(m, min_col=1, min_row=FIRST, max_row=LAST))
ch.series[1].dLbls = DataLabelList(); d = ch.series[1].dLbls
d.showVal = True; d.showSerName = False; d.showCatName = False; d.showLegendKey = False; d.showPercent = False
ch.height, ch.width = 9.5, 24; ch.legend.position = "b"
ch.y_axis.scaling.min = 0; ch.y_axis.majorUnit = 5; ch.y_axis.majorGridlines = None; ch.y_axis.delete = False; ch.x_axis.delete = False
m.add_chart(ch, f"A{LAST + 8}")

# ================================================================ 4. Summary (cover)
s = wb.create_sheet("Summary", 0)
banner(s, "AVITOR · Outdoor-to-indoor unit report", "All seven models, 3 to 20 TR · from our own documents only · prepared 9 Nov 2026", 8)
MS = "'Indoor Units by Model'!"
tiles = [("B6", "7", "models: 3, 5, 8, 10, 12, 16, 20 TR"),
         ("D6", f"=TEXT('8 TR Reference Design'!D22,\"0\")&\"–\"&TEXT('8 TR Reference Design'!D21,\"0\")", "indoor units on one 8 TR, in our real layout"),
         ("F6", f"=\"1 per \"&TEXT(1/{D_AVG},\"0\")&\" TR\"", "indoor units per outdoor TR, as designed"),
         ("H6", f"=TEXT({R_HI},\"0.00\")&\"x\"", "most indoor TR ever put on one machine")]
for ref, big, small in tiles:
    col = ref[0]; nxt = chr(ord(col) + 0)
    c = s[ref]; c.value = big; c.font = font(24, True, WARM); c.alignment = Alignment(horizontal="center", vertical="center"); c.fill = fill(GREY)
    c2 = s[f"{col}7"]; c2.value = small; c2.font = font(9, False, MUTED); c2.alignment = Alignment(horizontal="center", vertical="top", wrap_text=True); c2.fill = fill(GREY)
s.row_dimensions[6].height = 44; s.row_dimensions[7].height = 30
put(s, "B9", "The answer, per model", 13, True, NAVY)
header(s, 10, [None, "Model", "Typical indoor units\n(as designed)", "Designed range", "Most\n(1.0 TR units)", "Fewest\n(4.0 TR units)", "Rooms it cools\n(sq ft)", "Evidence"], height=40)
for i in range(len(models)):
    R, MR = 11 + i, FIRST + i
    is8 = models[i][0] == 8
    vals = [None, f"={MS}A{MR}", f"={MS}H{MR}", f'={MS}G{MR}&" – "&{MS}I{MR}', f"={MS}J{MR}", f"={MS}F{MR}",
            f'=TEXT({MS}K{MR},"#,##0")&" – "&TEXT({MS}L{MR},"#,##0")', "Observed in a real layout" if is8 else "Scaled from the 8 TR design"]
    for j, v in enumerate(vals, 1):
        if j == 1: continue
        c = s.cell(R, j, v)
        cellstyle(c, "008000" if j < 8 else (COOL if is8 else MUTED), j in (2, 3), "center", GOLD_L if is8 else (GREY if i % 2 else WHITE),
                  '0" TR"' if j == 2 else None, size=14 if j == 3 else 10)
    s.row_dimensions[R].height = 26
put(s, "B19", "What this means", 13, True, NAVY)
means = [
    "Our engineers sized one indoor unit for roughly every 2 TR of AVITOR. So a 3 TR typically runs 2 indoor units, a 5 TR runs 3, an 8 TR runs 4 (3 to 5 in the real layout), a 20 TR runs 10.",
    "Small rooms change everything. With 1.0 TR cassettes and the same 1.69x load our design already used, a 3 TR can run up to 5 indoor units and a 5 TR up to 8. That is the ceiling, not the average.",
    "Because only water goes to the rooms, each indoor unit just needs a chilled-water branch and a valve. The limit is the machine's total capacity, not a fixed port count. No document gives a fixed maximum per model.",
    "Only the 8 TR count is proven on a real drawing. Before quoting other sizes, size the rooms with our calculator, and get a spec sheet for 10 and 20 TR (none exists in our files).",
]
for i, t in enumerate(means):
    R = 20 + i
    put(s, f"B{R}", f"{i + 1}.  " + t, 10, wrap=True, v_="top"); s.merge_cells(f"B{R}:H{R}"); s.row_dimensions[R].height = 32
put(s, "B25", "Inside this workbook", 11, True, NAVY)
tabs = [("Indoor Units by Model", "the full table with every limit and the chart"), ("8 TR Reference Design", "the real layout, room by room"),
        ("Model Specs", "capacity, power, efficiency, size, compressor, water flow"), ("Technicals", "every technology and part in AVITOR, with its source"),
        ("Indoor Unit Types", "which indoor units AVITOR runs, with sizes"), ("Method & Inputs", "how every number is worked out, and the sources"),
        ("Flags & Gaps", "conflicts in our own documents to fix before printing anything")]
for i, (t, d) in enumerate(tabs):
    R = 26 + i
    put(s, f"B{R}", t, 10, True, COOL); put(s, f"D{R}", d, 10, False, INK); s.merge_cells(f"D{R}:H{R}")
put(s, "B34", "Legend: blue = typed from a named document · black/green = formula · yellow row = observed in a real design.", 9, False, MUTED, italic=True)
s.merge_cells("B34:H34")
for col, w in zip("ABCDEFGH", [2, 18, 20, 18, 16, 16, 19, 26]): s.column_dimensions[col].width = w

# ================================================================ 5. Model specs
sp = wb.create_sheet("Model Specs")
banner(sp, "Model specifications", "Tech sheet (S1) and the 9 Oct technical slides (S2). 10 and 20 TR: no specification in our documents.", 13)
header(sp, 6, ["Model", "Cooling\n(kW)", "Hot water\n(kW)", "Power in\n(kW)", "COP cool\n(formula)", "COP heat\n(formula)", "TER both\n(formula)",
               "TER\n(as printed)", "Compressor\n(model)", "Chilled water\nflow (LPM)", "Hot water\nflow (LPM)", "Size L x D x H\n(mm)", "Refrigerant"], height=44)
specs = [(3, 12.2, 16.0, 3.8, 7.4, "ZPV030DE-4X9", 35, 46, "990 x 460 x 965"),
         (5, 20.0, 26.4, 6.4, 7.3, "ZPV046DE-4X9", 57, 76, "990 x 460 x 1270"),
         (8, 30.0, 39.0, 9.0, 7.7, "ZPV0662E-4X9", 86, 112, "1250 x 460 x 1600"),
         (10, None, None, None, None, "Not in docs", None, None, "Not in docs"),
         (12, 50.0, 65.5, 15.5, 7.5, "ZPV0802E-4X9", 143, 188, "On request"),
         (16, 55.0, 71.8, 16.8, 7.5, "ZPV0662E-4X9 x 2", 157.6, 206, "On request"),
         (20, None, None, None, None, "Not in docs", None, None, "Not in docs")]
for i, (tr, c_, h_, p_, ter, comp, cl, hl, size) in enumerate(specs):
    R = 7 + i
    has = c_ is not None
    vals = [tr, c_, h_, p_, f"=IF(ISNUMBER(D{R}),B{R}/D{R},\"—\")", f"=IF(ISNUMBER(D{R}),C{R}/D{R},\"—\")", f"=IF(ISNUMBER(D{R}),(B{R}+C{R})/D{R},\"—\")",
            ter, comp, cl, hl, size, "R410A" if has else "—"]
    for j, v in enumerate(vals, 1):
        if v is None: v = "—"
        c = sp.cell(R, j, v)
        typed = j in (1, 2, 3, 4, 8, 9, 10, 11, 12, 13) and v not in ("—", "Not in docs")
        cellstyle(c, BLUE if typed else (MUTED if v in ("—", "Not in docs") else INK), j == 1, "center", GREY if i % 2 else WHITE,
                  {1: '0" TR"', 2: "0.0", 3: "0.0", 4: "0.0", 5: "0.00", 6: "0.00", 7: "0.0", 8: "0.0"}.get(j))
    sp.row_dimensions[R].height = 22
sp["L9"].comment = Comment("Tech sheet (rough) prints 1270 mm; the 9 Oct deck and the 13 Oct context note give 1600 mm, which Dev confirmed (S11).", "Report")
common = [
    "Same for every model (S2): chilled water 12 °C in, 7 °C out (5 °C difference) · hot water 55 °C in, 60 °C out (5 °C difference) · evaporating 7 °C · condensing 55 °C · flows quoted at 27 °C ambient.",
    "Marketing figures (S3): down to 7 °C chilled water, up to 55 °C hot water, down to 16 °C cool air, up to 30 °C warm air, 570 L of hot water per hour from the 5 TR, up to 40% less power than a separate AC + geyser, 3-year comprehensive warranty.",
    "TER = (cooling + hot water) ÷ power in, both made at once. The deck rounds it to 'every 1 kW of power returns over 7 kW'.",
]
for i, t in enumerate(common):
    R = 15 + i
    put(sp, f"A{R}", "•  " + t, 10, wrap=True, v_="top"); sp.merge_cells(f"A{R}:M{R}"); sp.row_dimensions[R].height = 30
for col, w in zip("ABCDEFGHIJKLM", [9, 10, 10, 10, 10, 10, 10, 10, 18, 12, 12, 17, 12]): sp.column_dimensions[col].width = w

# ================================================================ 6. Technicals
tk = wb.create_sheet("Technicals")
banner(tk, "Every technology inside AVITOR", "What we use, in plain words, and where it is written. Our documents only.", 4)
header(tk, 6, ["Area", "What we use", "In plain words / detail", "Source"], height=24)
T = [
 ("Core idea", "Hydronic heat-recovery chiller + heat pump", "One outdoor machine makes chilled water for cooling and hot water at the same time; the heat taken out of the rooms becomes the hot water.", "S4, S3"),
 ("Core idea", "Vapour-compression cycle, one common refrigerant circuit", "Compressor, condenser, expansion valve, evaporator, all in one sealed circuit inside the outdoor unit.", "S4"),
 ("Core idea", "Air-source load balancing (the patented part)", "Outside air is used as a spare heat sink or heat source whenever cooling and hot-water demand don't match, so the machine never has to stop.", "S4"),
 ("Core idea", "Three loops that never mix", "Gas loop (sealed in the box) · chilled-water loop to the indoor units · hot-water loop to the tank.", "S4, S9"),
 ("Core idea", "Only water inside the home", "The refrigerant never leaves the outdoor unit; indoor units and pipes carry water. A leak is a wet patch you can see.", "S3, S9"),
 ("Modes", "Simultaneous heating + cooling", "Evaporator makes chilled water while the condenser makes hot water. SV1 open, SV2 closed.", "S4"),
 ("Modes", "Cooling continuation", "Hot tank full first: the finned air coil + fans become the condenser and spare heat goes outside, like a normal AC.", "S4"),
 ("Modes", "Heating continuation", "Rooms cool first: the air coil becomes the evaporator and pulls heat from outside air (heat-pump mode).", "S4"),
 ("Modes", "Winter warm air", "Hot water warms the rooms through the same indoor units, up to 30 °C warm air.", "S2, S3"),
 ("Modes", "Automatic mode choice", "The controller compares hot-side and cold-side temperatures with their setpoints and picks the mode by itself, holding water within ±1 °C of setpoint.", "S4"),
 ("Compressor", "Inverter scroll compressor", "3 TR ZPV030DE-4X9 · 5 TR ZPV046DE-4X9 · 8 TR ZPV0662E-4X9 · 12 TR ZPV0802E-4X9 · 16 TR two ZPV0662E-4X9. The patent also allows fixed-speed or multi-compressor.", "S2, S4"),
 ("Compressor", "5 TR build options in the BOMs", "GMCC/Mitsubishi inverter or Emerson ZBW-38 (3 Apr) · Copeland ZW-61 (30 Apr).", "S5, S6"),
 ("Heat exchangers", "Shell & tube evaporator", "Makes the chilled water. Plate type allowed in other versions.", "S4, S5, S6"),
 ("Heat exchangers", "Shell & tube condenser", "Makes the hot water.", "S4, S5, S6"),
 ("Heat exchangers", "Air-cooled finned coil (reversible)", "Copper tube, aluminium fins, vertical on one side. 30 x 30 in, 4 rows, 7 mm inner-grooved, 10-12 FPI (3 Apr) · 35 x 40 in, 3 rows (30 Apr). Anti-corrosive coil.", "S4, S5, S6, S3"),
 ("Air side", "Axial fans x 2", "Hicool 4D-450, 9,000 m³/h at 50 Pa (3 Apr) · Hicool 400S three-phase (30 Apr). EC variable-speed fan allowed by the patent.", "S4, S5, S6"),
 ("Refrigerant control", "Electronic expansion valve (EEV)", "Danfoss ETS 6-25 with EKE1A superheat controller and AKS 32R pressure sensor (3 Apr). 30 Apr build uses a TX-02 valve + orifice no. 6.", "S4, S5, S6"),
 ("Refrigerant control", "Solenoid valves SV-1 to SV-6", "Danfoss EVR10 x 5 + one larger EVR (1-1/8\" or EVR16 5/8\"), 6 coils. They switch which exchanger is the condenser and which the evaporator.", "S4, S5, S6"),
 ("Refrigerant control", "4-way reversing valve", "In the patent's valve manifold for heating continuation. Not in either BOM (see Flags).", "S4"),
 ("Refrigerant control", "Liquid receiver", "6 L. Stores the spare refrigerant when the machine switches between small water exchangers and the big air coil, preventing high-pressure trips.", "S4, S5"),
 ("Refrigerant control", "Filter drier, non-return valves, vibration eliminator", "Standard refrigeration line parts.", "S6"),
 ("Refrigerant", "R410A", "Tech sheet and 3 Apr BOM (4 kg for 5 TR). The 30 Apr BOM uses R407C, 5 kg.", "S1, S2, S5, S6"),
 ("Water side", "Twin built-in pumps", "One for chilled water (P1), one for hot water (P2). Adeleno AW-4-3 x 2.", "S3, S4, S6"),
 ("Water side", "Expansion tanks", "FKR-618, 9 L x 3.", "S5"),
 ("Water side", "Hot-water storage tank", "200 L in the real layout; SS 30 L in the 30 Apr build. One big tank or several, sized per owner with our sizing calculator.", "S7, S6, S9"),
 ("Water side", "Temperatures", "Chilled water 12 → 7 °C · hot water up to 55 °C (tech slides: 55 → 60 °C) · cool air down to 16 °C · warm air up to 30 °C.", "S2, S3"),
 ("Controls", "PLC controller + display (HMI)", "ANIO 30D. Inputs: hot and cold water temperature (T1, T2), pressures, current, protection states.", "S4, S5, S6"),
 ("Controls", "Contactors and sensors", "K1 compressor · K2 cold-water pump · K3 fan · K4 hot-water pump · current sensors CT-1 to CT-3 · threaded temperature sensors.", "S4, S6"),
 ("Protection", "High / low pressure switches", "KP15 (HP manual reset, LP auto). A high-pressure fault needs a manual reset.", "S4, S6"),
 ("Protection", "Full protection set", "Antifreeze, overload, current sensing, short-circuit, sensor-fault handling.", "S4"),
 ("Protection", "Self-check and safe mode", "Checks sensors, relays and wiring at start; shows the fault and waits if a check fails. 'Safe mode, not breakdown: one fault never shuts the house.'", "S4, S3"),
 ("Smart", "Alerts and remote monitoring (IoT)", "Outdoor unit is IoT-connected; alerts on the phone; technicians see faults before the customer calls.", "S4, S3, S2"),
 ("Smart", "Air-quality monitoring (smart AI)", "Air quality index tracked and shown in a mobile app.", "S4"),
 ("Smart", "Indoor-unit extras (patent embodiments)", "Built-in air purifier, dehumidifier function, self-cleaning, all run by the system.", "S4"),
 ("Indoor side", "Hydronic indoor units", "Fan-coil units, 1-way cassettes, round cassettes, hi-wall units, air-handling units, underfloor heating/cooling. Copper coil with aluminium fins, water inside. A valve per unit shuts a room off.", "S4, S3, S9"),
 ("Indoor side", "Pool heating / cooling", "Listed as an AVITOR output on the final deck.", "S3"),
 ("Electrical", "Three-phase supply", "Three-phase fans, 25 A 4-pole MCB, 4 A control MCB, S-T 10 / S-T 20 contactors, relays.", "S6"),
 ("Body", "Packaged outdoor unit", "Fabricated body, three base legs, upright frame; coil on the side, fans on top. White powder coat.", "S4, S6"),
 ("Installation", "Four pipes out of the machine", "Chilled-water supply + return, hot-water supply + return; hot water runs as a return loop. Concealed pipes in the home; condensate drain at every indoor unit.", "S7, S9"),
 ("Installation", "Pipe material", "UPVC in the home (Dev). Hot-water lines: confirm CPVC or PPR (UPVC is a cold-water pipe). UPVC fittings 3/4\"-1 1/4\" at the machine.", "S9, S6"),
 ("Installation", "Gas handled at the machine only", "Refrigerant is charged on site at the outdoor unit, and never leaves it.", "S9"),
 ("Installation", "Where the machine goes", "Shaft area in flats; utility corner of the outdoor deck in the real layout.", "S9, S7"),
 ("Installation", "Method statements we follow", "Piping, insulation, pumps, expansion tank, air & dirt separator, electrical, fans, ducting, testing & commissioning.", "S10"),
 ("Product", "Seven models", "3, 5, 8, 10, 12, 16, 20 TR. Several machines can run side by side; the 16 and 20 TR exist so fewer are needed.", "S9"),
 ("Product", "Warranty and patent", "3-year comprehensive warranty on the outdoor unit. Patent applied: 'Hydronic chiller system and control method for simultaneous heating and cooling'.", "S3, S4"),
 ("Product", "Who it's for", "Homes 1,500 sq ft and up, hotels, resorts, spas, restaurants, hospitals, offices, pharma, dairy, process plants, defence.", "S3"),
]
cat_bg = {}
palette = [WHITE, GREY]
prev = None; k = -1
for i, (a, b, d, src) in enumerate(T):
    R = 7 + i
    if a != prev: k += 1; prev = a
    bg = palette[k % 2]
    for j, v in enumerate([a, b, d, src], 1):
        c = tk.cell(R, j, v); cellstyle(c, COOL if j == 1 else (NAVY if j == 2 else (MUTED if j == 4 else INK)), j in (1, 2), "left" if j < 4 else "center", bg, wrap=True)
    tk.row_dimensions[R].height = 32 if len(d) > 95 else 22
for col, w in zip("ABCD", [17, 36, 92, 14]): tk.column_dimensions[col].width = w
tk.freeze_panes = "A7"

# ================================================================ 7. Indoor unit types
iu = wb.create_sheet("Indoor Unit Types")
banner(iu, "Indoor units an AVITOR runs", "Sizes from the real layout's legend (S7); types from the patent (S4).", 7)
header(iu, 6, ["Type", "Sizes (TR)", "Airflow (CFM)", "Body W x H x D (mm)", "Panel (mm)", "Ceiling cut-out / trap door (mm)", "Where it went in our layout"], height=34)
units = [("1-way cassette (small)", "1.0 & 1.5", "—", "1054 x 169 x 425", "1180 x 25 x 465", "Trap door 600 x 450", "Small bedroom (1.5 TR)"),
         ("1-way cassette (large)", "2.0 & 2.5", "—", "1600 x 235 x 600", "1780 x 42 x 660", "Cut-out 1730 x 630 · trap door 600 x 600", "Master bedroom, kitchen, guest room"),
         ("Ducted fan-coil (FCU)", "3.0", "1200", "1910 x 233 x 541", "Linear slot grille", "—", "Dining, large bedroom, family living"),
         ("Ducted fan-coil (FCU)", "4.0", "1400", "2160 x 233 x 541", "Linear slot grille", "—", "Living room (565 sq ft)"),
         ("Round cassette", "—", "—", "—", "—", "—", "Allowed by the patent; not in the layout"),
         ("Hi-wall unit", "—", "—", "—", "—", "—", "Allowed by the patent; not in the layout"),
         ("Air-handling unit (AHU)", "—", "—", "—", "—", "—", "Allowed by the patent; for big buildings"),
         ("Underfloor heating / cooling", "—", "—", "—", "—", "—", "Allowed by the patent and the final deck")]
for i, r in enumerate(units):
    R = 7 + i
    for j, v in enumerate(r, 1):
        c = iu.cell(R, j, v); cellstyle(c, MUTED if v == "—" else (BLUE if j in (2, 3, 4, 5, 6) else INK), j == 1, "left" if j in (1, 7) else "center", GREY if i % 2 else WHITE, wrap=True)
    iu.row_dimensions[R].height = 24
put(iu, "A16", "Every indoor unit carries water, not gas: copper tubes with aluminium fins, a valve to shut the room off, and a condensate drain.", 10, False, INK, wrap=True)
iu.merge_cells("A16:G16"); iu.row_dimensions[16].height = 28
for col, w in zip("ABCDEFG", [26, 11, 11, 19, 19, 30, 38]): iu.column_dimensions[col].width = w

# ================================================================ 8. Flags & gaps
fg = wb.create_sheet("Flags & Gaps")
banner(fg, "Flags and gaps in our own documents", "Fix these before any number from this report goes on a brochure or quote.", 4)
header(fg, 6, ["#", "What", "Why it matters", "Fix"], height=24)
flags = [
 ("Only one real indoor-unit design exists (8 TR).", "Every other model's indoor-unit count is scaled from it, not observed.", "Get one real layout each for a 3 TR / 5 TR home and a 16 / 20 TR building."),
 ("No spec sheet for 10 TR and 20 TR.", "We sell seven models but the tech sheet and decks show five (3-16 TR).", "Get cooling kW, hot-water kW, power, size and compressor for 10 and 20 TR."),
 ("12 TR is rated 50 kW (14.2 TR); 16 TR only 55 kW (15.6 TR).", "The 16 TR gives just 10% more cooling than the 12 TR. One of the two rows is likely wrong.", "Confirm both ratings with engineering."),
 ("Tech slides say hot water leaves at 60 °C while condensing at 55 °C.", "Water can't leave hotter than the gas condensing it. Marketing says 'up to 55 °C'.", "Keep 55 °C everywhere; correct the slides."),
 ("8 TR height: 1270 mm (tech sheet) vs 1600 mm (deck).", "Two heights for one model.", "Use 1600 mm (Dev confirmed); fix the tech sheet."),
 ("Refrigerant: R410A (tech sheet, 3 Apr BOM) vs R407C (30 Apr BOM).", "Two refrigerants for the 5 TR.", "Confirm the production refrigerant."),
 ("4-way reversing valve in the patent, in neither BOM.", "Heating-continuation mode depends on it in the patent.", "Check if the BOM is missing it or the build uses solenoids only."),
 ("16 TR COP: 3.2 / 4.2 (detail slide) vs 3.27 / 4.27 (summary).", "Rounding only, but two numbers for one spec.", "Use the summary figures (they match 55 ÷ 16.8)."),
 ("570 L/hr hot water is documented for the 5 TR only.", "No hot-water L/hr for the other six models.", "Get L/hr per model from the sizing calculator."),
 ("Lower level connects 13.5 TR of indoor units to an 8 TR machine (1.69x).", "Works only because not all rooms peak together. A home where all rooms run flat-out needs fewer units per TR.", "Ask the sizing calculator for the allowed maximum per model."),
 ("Hot-water pipe material.", "UPVC is a cold-water pipe (~45-60 °C); 55 °C lines are normally CPVC or PPR.", "Confirm hot-water lines are CPVC/PPR."),
]
for i, (a, b, c_) in enumerate(flags):
    R = 7 + i
    for j, v in enumerate([i + 1, a, b, c_], 1):
        c = fg.cell(R, j, v); cellstyle(c, WARM if j == 1 else (NAVY if j == 2 else INK), j in (1, 2), "center" if j == 1 else "left", WARM_L if i < 3 else (GREY if i % 2 else WHITE), wrap=True)
    fg.row_dimensions[R].height = 34
put(fg, "A19", "Orange rows = most important for this report.", 9, False, MUTED, italic=True)
for col, w in zip("ABCD", [5, 46, 56, 46]): fg.column_dimensions[col].width = w

# order + print setup
order = ["Summary", "Indoor Units by Model", "8 TR Reference Design", "Model Specs", "Technicals", "Indoor Unit Types", "Method & Inputs", "Flags & Gaps"]
wb._sheets = [wb[n] for n in order]
tabc = {"Summary": NAVY, "Indoor Units by Model": WARM, "8 TR Reference Design": "D97706", "Model Specs": COOL, "Technicals": COOL, "Indoor Unit Types": COOL, "Method & Inputs": MUTED, "Flags & Gaps": "B91C1C"}
for ws in wb.worksheets:
    ws.sheet_properties.tabColor = tabc[ws.title]
    ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.active = 0
wb.save(OUT)
print("saved", OUT)
