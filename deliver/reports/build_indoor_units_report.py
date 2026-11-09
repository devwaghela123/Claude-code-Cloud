"""AVITOR indoor-units report: builds AVITOR_indoor_units_report.xlsx.
   python build_indoor_units_report.py <out.xlsx>
No tint = from our own documents (or our formula on them). Yellow tint = outsourced from Indian HVAC brands' published data
(or a formula using it). Blue text = typed value, black/green = formula."""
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
GREY, LINE, WHITE, YEL = "F3F4F6", "D1D5DB", "FFFFFF", "FEF08A"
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
banner(ip, "How the numbers are worked out", "No tint = from our own documents (or our formula on them). YELLOW = from Indian HVAC brands' published data online (or a formula using it).", 5)
header(ip, 6, ["Our input", "Value", "Unit", "How it is got", "Source"])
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
    ("Hot water from the 5 TR", 570, "L / hr", "Our locked claim, 5 TR model only", "S3"),
]
for i, (a, b, u, how, src) in enumerate(inputs):
    R = 7 + i
    for j, v in enumerate([a, b, u, how, src], 1):
        c = ip.cell(R, j, v)
        cellstyle(c, (BLUE if not str(b).startswith("=") else "008000") if j == 2 else INK, j == 1, "left" if j in (1, 4) else "center",
                  GREY if i % 2 else WHITE, ("0" if b == 570 else "0.000") if j == 2 else None, wrap=True)
    ip.row_dimensions[R].height = 22
INP = "'Method & Inputs'!"
D_LO, D_HI, D_AVG, R_LO, R_HI, U_MIN, U_MAX, A_LO, A_HI, KWTR, HW570 = [f"{INP}$B${7 + i}" for i in range(11)]
# industry inputs (yellow)
header(ip, 19, ["Industry input (outsourced)", "Value", "Unit", "What it is", "Who publishes it"], bg="A16207")
ind = [
    ("Smallest indoor unit the industry counts on", 2.2, "kW", "LG sizes its 'max indoor units' assuming every unit is 2.2 kW; Daikin India's smallest chilled-water FCU (MCW 200C) is 0.63 TR = 2.2 kW", "LG, Daikin India"),
    ("Highest connection ratio allowed (standard)", 1.30, "x", "Total indoor capacity may be 50-130% of the outdoor unit", "Daikin VRV"),
    ("Lowest connection ratio allowed", 0.50, "x", "Below 50% the outdoor unit is oversized for the rooms", "Daikin VRV"),
    ("Typical Indian room unit", 1.5, "TR", "1.5 TR for a 130-250 sq ft room (Voltas: 130-150 sq ft; Haier: 151-250 sq ft)", "Voltas, Haier India"),
    ("COP of a comparable air-cooled scroll chiller", 3.30, "kW/kW", "Daikin modular air-cooled scroll chiller: 66 kW cooling for 20 kW power in", "Daikin"),
    ("Chilled-water flow per kW of cooling", 0.172, "m³/h per kW", "Daikin's nominal rating basis (equals a 5 °C water temperature difference)", "Daikin"),
    ("Largest chilled-water FCU in the Indian catalogue", 3.0, "TR", "Daikin India MCW 1200C: 3.0 TR, 1200 CFM", "Daikin India"),
]
for i, (a, b, u, how, src) in enumerate(ind):
    R = 20 + i
    for j, v in enumerate([a, b, u, how, src], 1):
        c = ip.cell(R, j, v)
        cellstyle(c, BLUE if j == 2 else INK, j == 1, "left" if j in (1, 4) else "center", YEL, "0.000" if j == 2 else None, wrap=True)
    ip.row_dimensions[R].height = 30
I_SMALL, I_RHI, I_RLO, I_ROOM, I_COP, I_FLOW, I_FCU = [f"{INP}$B${20 + i}" for i in range(7)]
put(ip, "A27", "Links for every yellow figure are on the 'Industry Benchmarks' sheet. Green = pulled from the 8 TR Reference Design sheet.", 9, False, MUTED, italic=True)
method = [
    "The process, step by step",
    "1.  Read every company document we hold (decks, tech sheet, patent, both BOMs, the HVAC layouts, the load sheet, installation method statements, Dev's logged rules). Only one gives indoor units per machine: the duplex layout with two 8 TR AVITORs (S7).",
    "2.  From that layout: 0.375-0.625 indoor units per outdoor TR (average 0.5), 1.00x-1.69x indoor TR per outdoor TR, smallest unit 1.0 TR, largest 4.0 TR, 126-170 sq ft of room per outdoor TR.",
    "3.  OUR METHOD: each model's TR x those layout figures. 'As designed' = same density our engineers drew. 'Fewest' = big rooms on 4.0 TR ducted units at 1.00x. 'Most' = small rooms on 1.0 TR cassettes at 1.69x.",
    "4.  INDUSTRY METHOD (yellow): the rule Daikin, LG and Mitsubishi use to publish 'max indoor units' = outdoor kW x 1.30 ÷ 2.2 kW. It reproduces their published counts (e.g. LG 28 kW -> 16, Daikin 11.2 kW -> 6), so we apply it to AVITOR's kW. Industry typical = model TR ÷ 1.5 TR per room (Voltas/Haier room charts).",
    "5.  10 and 20 TR specs (yellow): no AVITOR data exists, so cooling = nominal TR x 3.517 kW, power = cooling ÷ Daikin's chiller COP 3.30, hot water = cooling + power (the same heat balance our own tech sheet follows exactly), water flow from Daikin's 0.172 m³/h per kW (which matches our own tech sheet flows to the litre).",
    "6.  Rounding: ROUND for typical counts, ROUNDUP for fewest, ROUNDDOWN for every maximum so a limit is never exceeded.",
    "7.  This is a planning range, not a quote. Final room-by-room sizing is done per home with our own sizing calculator (S9).",
]
for i, t in enumerate(method):
    R = 29 + i
    put(ip, f"A{R}", t, 11 if i == 0 else 10, i == 0, NAVY if i == 0 else INK, wrap=True, v_="top")
    ip.merge_cells(f"A{R}:E{R}"); ip.row_dimensions[R].height = 18 if i == 0 else 34
put(ip, "A38", "Our documents (no tint)", 11, True, NAVY)
header(ip, 39, ["Code", "Document", "Where it is", "", ""], height=20)
ip.merge_cells("C39:E39")
for i, (k, (name, path)) in enumerate(SRC.items()):
    R = 40 + i
    for j, v in enumerate([k, name, path], 1):
        c = ip.cell(R, j, v); cellstyle(c, INK, j == 1, "center" if j == 1 else "left", GREY if i % 2 else WHITE, wrap=True)
    ip.merge_cells(f"C{R}:E{R}")
for col, w in zip("ABCDE", [44, 12, 12, 60, 18]): ip.column_dimensions[col].width = w

# ================================================================ 3. Indoor units by model (the report)
m = wb.create_sheet("Indoor Units by Model", 0)
banner(m, "Indoor units per AVITOR outdoor unit · all seven models", "No tint = our own documents and our method. YELLOW = Indian HVAC brands' published data and their method.", 17)
grp = [("A6:C6", "THE MACHINE", NAVY), ("D6:E6", "INDOOR TR IT CAN CARRY", COOL), ("F6:J6", "OUR METHOD: HOW MANY INDOOR UNITS", WARM),
       ("K6:L6", "ROOM AREA IT SERVES", COOL), ("M6:P6", "INDUSTRY METHOD (Daikin · LG · Mitsubishi · Voltas)", "A16207"), ("Q6:Q6", "", NAVY)]
for rng, t, bg in grp:
    a, b = rng.split(":"); put(m, a, t, 9, True, WHITE, bg, "center")
    if a != b: m.merge_cells(rng)
    for col in range(ord(a[0]) - 64, ord(b[0]) - 63): m.cell(6, col).fill = fill(bg)
m.row_dimensions[6].height = 20
header(m, 7, ["Model\n(nominal TR)", "Rated cooling\n(kW)", "Rated cooling\n(TR equivalent)",
              "Indoor TR,\nlow (1.00x)", "Indoor TR,\nhigh (1.69x)",
              "Fewest units\n(big rooms,\n4.0 TR ducted)", "As designed:\nlow", "As designed:\nTYPICAL", "As designed:\nhigh",
              "Most units\n(small rooms,\n1.0 TR cassettes)", "Room area,\nlow (sq ft)", "Room area,\nhigh (sq ft)",
              "Industry MAX\nunits\n(kW x 1.30 ÷ 2.2)", "Industry typical\n(1.5 TR rooms)", "Industry up to\n(1.5 TR rooms\nat 1.30x)", "Same-size VRF:\npublished limit", "Basis"], height=62)
for col in range(13, 17): m.cell(7, col).fill = fill("A16207")
models = [
    (3, 12.2, "Daikin VRV IV-S 4 HP (11.2 kW): max 6", "Scaled from our 8 TR design. Tech sheet: 12.2 kW cooling, 16.0 kW hot water."),
    (5, 20.0, "LG Multi V 5 8 HP (22.4 kW): 13 · Mitsubishi P200: 13", "Scaled from our 8 TR design. The 570 L/hr hot-water model."),
    (8, 30.0, "LG 10 HP (28.0 kW): 16 · Mitsubishi P250: 16", "OBSERVED in our real layout: 3 units (upper level) and 5 units (lower level). Our 4BHK load sheet (S8) also lists 5 ACs, 8.5 TR."),
    (10, None, "LG 12 HP (33.6 kW): 20 · Mitsubishi P300: 19", "No AVITOR spec for 10 TR: rated cooling is the industry nominal (10 x 3.517 kW). Counts scaled from our 8 TR design."),
    (12, 50.0, "LG 16 HP (44.8 kW): 26 (nearest published)", "Scaled from our 8 TR design. Tech sheet rates it 50 kW (= 14.2 TR), above its name."),
    (16, 55.0, "LG 16 HP (44.8 kW): 26; larger LG sizes list 29-32", "Scaled from our 8 TR design. Two compressors. Tech sheet rates it 55 kW (= 15.6 TR)."),
    (20, None, "No single unit this size found; formula only", "No AVITOR spec for 20 TR: rated cooling is the industry nominal (20 x 3.517 kW). Counts scaled from our 8 TR design."),
]
FIRST = 8
for i, (tr, kw, vrf, basis) in enumerate(models):
    R = FIRST + i
    row = [tr, kw if kw is not None else f"=A{R}*{KWTR}", f"=B{R}/{KWTR}",
           f"=A{R}*{R_LO}", f"=A{R}*{R_HI}",
           f"=MAX(1,ROUNDUP(D{R}/{U_MAX},0))", f"=MAX(1,ROUND(A{R}*{D_LO},0))", f"=MAX(1,ROUND(A{R}*{D_AVG},0))", f"=MAX(1,ROUND(A{R}*{D_HI},0))",
           f"=ROUNDDOWN(E{R}/{U_MIN},0)", f"=A{R}*{A_LO}", f"=A{R}*{A_HI}",
           f"=ROUNDDOWN(B{R}*{I_RHI}/{I_SMALL},0)", f"=MAX(1,ROUND(A{R}/{I_ROOM},0))", f"=ROUNDDOWN(A{R}*{I_RHI}/{I_ROOM},0)", vrf, basis]
    outsourced = {13, 14, 15, 16} | ({2, 3} if kw is None else set())
    for j, v in enumerate(row, 1):
        c = m.cell(R, j, v)
        bg = YEL if j in outsourced else (COOL_L if j == 8 else (GREY if i % 2 else WHITE))
        color = BLUE if (j == 1 or (j == 2 and kw is not None)) else INK
        cellstyle(c, color, j in (1, 8, 13), "left" if j in (16, 17) else "center", bg,
                  {1: '0" TR"', 2: "0.0", 3: "0.0", 4: "0.0", 5: "0.0", 11: "#,##0", 12: "#,##0"}.get(j), wrap=j in (16, 17), size=12 if j in (8, 13) else 10)
    m.row_dimensions[R].height = 36
m["A10"].comment = Comment("The only model with a real indoor-unit layout in our documents (S7).", "Report")
m["B11"].comment = Comment("Outsourced: no AVITOR rating exists. 10 TR x 3.517 kW, the nominal used by every Indian brand.", "Report")
m["B14"].comment = Comment("Outsourced: no AVITOR rating exists. 20 TR x 3.517 kW, the nominal used by every Indian brand.", "Report")
LAST = FIRST + len(models) - 1
put(m, f"A{LAST + 2}", "How to read it", 11, True, NAVY)
howto = [
    "OUR TYPICAL (blue column) = how our own engineers sized a real AVITOR job: about 1 indoor unit for every 2 TR (8 units on 16 TR).",
    "OUR FEWEST / MOST = the outer limits from our own layout: big rooms on 4.0 TR ducted units give the fewest; small rooms on 1.0 TR cassettes, loaded to the 1.69x our design already used, give the most.",
    "INDUSTRY MAX (yellow) = the rule Daikin, LG and Mitsubishi use for 'maximum indoor units': outdoor kW x 1.30 ÷ 2.2 kW. It allows more than our 'most' because it assumes every room gets the smallest 0.63 TR unit.",
    "INDUSTRY TYPICAL (yellow) = model size ÷ 1.5 TR, the standard Indian bedroom unit (Voltas, Haier room charts). It runs higher than ours on big models because our layout used large ducted units in big rooms.",
    "Room area = area of the rooms being cooled, not the flat's built-up area. Our real layout cooled 126-170 sq ft of room per outdoor TR.",
]
for i, t in enumerate(howto):
    R = LAST + 3 + i
    put(m, f"A{R}", "•  " + t, 10, wrap=True, v_="top"); m.merge_cells(f"A{R}:Q{R}"); m.row_dimensions[R].height = 28
for col, w in zip("ABCDEFGHIJKLMNOPQ", [11, 11, 11, 10, 10, 12, 10, 12, 10, 13, 10, 10, 13, 13, 13, 30, 46]): m.column_dimensions[col].width = w
m.freeze_panes = "B8"
ch = BarChart(); ch.type = "col"; ch.grouping = "clustered"; ch.overlap = -10
ch.title = "Indoor units per outdoor unit"; ch.y_axis.title = "Indoor units"; ch.x_axis.title = "AVITOR model (TR)"
for col, color in ((8, COOL), (10, NAVY), (13, "EAB308")):
    sref = Reference(m, min_col=col, min_row=7, max_row=LAST); ch.add_data(sref, titles_from_data=True)
    ch.series[-1].graphicalProperties.solidFill = color; ch.series[-1].graphicalProperties.line.solidFill = color
ch.set_categories(Reference(m, min_col=1, min_row=FIRST, max_row=LAST))
ch.series[0].dLbls = DataLabelList(); d = ch.series[0].dLbls
d.showVal = True; d.showSerName = False; d.showCatName = False; d.showLegendKey = False; d.showPercent = False
ch.height, ch.width = 9.5, 26; ch.legend.position = "b"
ch.y_axis.scaling.min = 0; ch.y_axis.majorUnit = 5; ch.y_axis.majorGridlines = None; ch.y_axis.delete = False; ch.x_axis.delete = False
m.add_chart(ch, f"A{LAST + 9}")

# ================================================================ 4. Summary (cover)
s = wb.create_sheet("Summary", 0)
banner(s, "AVITOR · Outdoor-to-indoor unit report", "All seven models, 3 to 20 TR · no tint = our own documents · YELLOW = Indian HVAC brands' published data · 9 Nov 2026", 9)
MS = "'Indoor Units by Model'!"
tiles = [("B6", "7", "models: 3, 5, 8, 10, 12, 16, 20 TR"),
         ("D6", f"=TEXT('8 TR Reference Design'!D22,\"0\")&\"–\"&TEXT('8 TR Reference Design'!D21,\"0\")", "indoor units on one 8 TR, in our real layout"),
         ("F6", f"=\"1 per \"&TEXT(1/{D_AVG},\"0\")&\" TR\"", "our engineers' sizing density"),
         ("H6", f"=TEXT({R_HI},\"0.00\")&\"x\"", "most indoor TR we ever put on one machine")]
for ref, big, small in tiles:
    col = ref[0]
    c = s[ref]; c.value = big; c.font = font(24, True, WARM); c.alignment = Alignment(horizontal="center", vertical="center"); c.fill = fill(GREY)
    c2 = s[f"{col}7"]; c2.value = small; c2.font = font(9, False, MUTED); c2.alignment = Alignment(horizontal="center", vertical="top", wrap_text=True); c2.fill = fill(GREY)
s.row_dimensions[6].height = 44; s.row_dimensions[7].height = 30
put(s, "B9", "The answer, per model", 13, True, NAVY)
header(s, 10, [None, "Model", "OUR typical\nindoor units", "OUR range\n(real layout)", "OUR most\n(1.0 TR units)", "INDUSTRY\ntypical\n(1.5 TR rooms)", "INDUSTRY\nmax", "Rooms it cools\n(sq ft, ours)", "Evidence"], height=48)
for col in (6, 7): s.cell(10, col).fill = fill("A16207")
for i in range(len(models)):
    R, MR = 11 + i, FIRST + i
    is8 = models[i][0] == 8
    no_spec = models[i][1] is None
    vals = [None, f"={MS}A{MR}", f"={MS}H{MR}", f'={MS}G{MR}&" – "&{MS}I{MR}', f"={MS}J{MR}", f"={MS}N{MR}", f"={MS}M{MR}",
            f'=TEXT({MS}K{MR},"#,##0")&" – "&TEXT({MS}L{MR},"#,##0")',
            "Observed in our real layout" if is8 else ("Scaled from our 8 TR · capacity from industry" if no_spec else "Scaled from our 8 TR design")]
    for j, v in enumerate(vals, 1):
        if j == 1: continue
        c = s.cell(R, j, v)
        bg = YEL if j in (6, 7) else (COOL_L if j == 3 else (GREY if i % 2 else WHITE))
        cellstyle(c, (COOL if is8 else MUTED) if j == 9 else INK, j in (2, 3) or (j == 9 and is8), "center", bg,
                  '0" TR"' if j == 2 else None, size=14 if j == 3 else 10)
    s.row_dimensions[R].height = 26
put(s, "B19", "What this means", 13, True, NAVY)
means = [
    "Our own engineers sized one indoor unit for roughly every 2 TR of AVITOR: a 3 TR runs about 2 indoor units, a 5 TR 3, an 8 TR 4 (3 to 5 in the real layout), a 20 TR 10.",
    "The big brands' rule (yellow) gives the absolute ceiling: outdoor kW x 1.30 ÷ 2.2 kW. On that rule a 3 TR AVITOR could take 7 indoor units, a 5 TR 11, an 8 TR 17, a 20 TR 41, but only if every room is tiny.",
    "Indian practice of one 1.5 TR unit per bedroom (yellow) lands close to ours on small models (3 TR: 2, 5 TR: 3) and higher on big ones (20 TR: 13), because our real job used large ducted units in big rooms.",
    "Only water goes to the rooms, so each indoor unit needs just a chilled-water branch and a valve. The limit is total capacity, not a fixed port count.",
    "Only the 8 TR count is proven on a real AVITOR drawing; 10 and 20 TR capacity is industry nominal until engineering issues a spec sheet.",
]
for i, t in enumerate(means):
    R = 20 + i
    put(s, f"B{R}", f"{i + 1}.  " + t, 10, wrap=True, v_="top"); s.merge_cells(f"B{R}:I{R}"); s.row_dimensions[R].height = 30
put(s, "B26", "Inside this workbook", 11, True, NAVY)
tabs = [("Indoor Units by Model", "full table: our method + the industry method, and the chart"), ("8 TR Reference Design", "our real layout, room by room"),
        ("Model Specs", "capacity, power, efficiency, flows, hot water per model (10 & 20 TR from industry, yellow)"),
        ("Industry Benchmarks", "every outsourced figure, with brand and link (all yellow)"),
        ("Technicals", "every technology and part in AVITOR, with its source"),
        ("Indoor Unit Types", "which indoor units AVITOR runs, with sizes"), ("Method & Inputs", "the process step by step, every input and source"),
        ("Flags & Gaps", "conflicts in our own documents to fix before printing anything")]
for i, (t, d_) in enumerate(tabs):
    R = 27 + i
    put(s, f"B{R}", t, 10, True, COOL); put(s, f"D{R}", d_, 10, False, INK); s.merge_cells(f"D{R}:I{R}")
put(s, "B36", "Legend", 10, True, NAVY)
put(s, "C36", "Our documents", 9, False, INK, WHITE, "center", border=BOX)
put(s, "D36", "Outsourced (Indian HVAC brands)", 9, True, INK, YEL, "center", border=BOX)
put(s, "E36", "Our typical", 9, False, INK, COOL_L, "center", border=BOX)
put(s, "F36", "blue text = typed from a document · black/green = formula", 9, False, MUTED, italic=True); s.merge_cells("F36:I36")
for col, w in zip("ABCDEFGHI", [2, 12, 14, 16, 14, 15, 12, 17, 42]): s.column_dimensions[col].width = w

# ================================================================ 5. Model specs
sp = wb.create_sheet("Model Specs")
banner(sp, "Model specifications", "No tint = our tech sheet (S1) and technical slides (S2). YELLOW = outsourced: 10 and 20 TR built from industry figures; check column uses Daikin's flow basis.", 15)
header(sp, 6, ["Model", "Cooling\n(kW)", "Hot water\n(kW)", "Power in\n(kW)", "COP cool", "COP heat", "TER both", "TER\n(as printed)", "Compressor\n(model)",
               "Chilled water\nflow (LPM)", "Hot water\nflow (LPM)", "Size L x D x H\n(mm)", "Refrigerant", "Hot water\n(L/hr, scaled\nfrom 570 @ 5 TR)", "Flow check:\nDaikin basis\n(LPM)"], height=50)
sp.cell(6, 15).fill = fill("A16207")
specs = [(3, 12.2, 16.0, 3.8, 7.4, "ZPV030DE-4X9", 35, 46, "990 x 460 x 965"),
         (5, 20.0, 26.4, 6.4, 7.3, "ZPV046DE-4X9", 57, 76, "990 x 460 x 1270"),
         (8, 30.0, 39.0, 9.0, 7.7, "ZPV0662E-4X9", 86, 112, "1250 x 460 x 1600"),
         (10, None, None, None, None, None, None, None, None),
         (12, 50.0, 65.5, 15.5, 7.5, "ZPV0802E-4X9", 143, 188, "On request"),
         (16, 55.0, 71.8, 16.8, 7.5, "ZPV0662E-4X9 x 2", 157.6, 206, "On request"),
         (20, None, None, None, None, None, None, None, None)]
for i, (tr, c_, h_, p_, ter, comp, cl, hl, size) in enumerate(specs):
    R = 7 + i
    ours = c_ is not None
    if ours:
        vals = [tr, c_, h_, p_, f"=B{R}/D{R}", f"=C{R}/D{R}", f"=(B{R}+C{R})/D{R}", ter, comp, cl, hl, size, "R410A",
                f"=C{R}*{HW570}/$C$8", f"=B{R}*{I_FLOW}*1000/60"]
        yel = {15}
    else:
        vals = [tr, f"=A{R}*{KWTR}", f"=B{R}+D{R}", f"=B{R}/{I_COP}", f"=B{R}/D{R}", f"=C{R}/D{R}", f"=(B{R}+C{R})/D{R}", "—", "Not found online",
                f"=B{R}*{I_FLOW}*1000/60", f"=C{R}*{I_FLOW}*1000/60", "Not found online", "R410A (Daikin & Carrier modular chillers)",
                f"=C{R}*{HW570}/$C$8", f"=B{R}*{I_FLOW}*1000/60"]
        yel = {2, 3, 4, 5, 6, 7, 10, 11, 13, 14, 15}
    for j, v in enumerate(vals, 1):
        c = sp.cell(R, j, v)
        typed = ours and j in (1, 2, 3, 4, 8, 9, 10, 11, 12, 13)
        muted = v in ("—", "Not found online")
        cellstyle(c, BLUE if typed or (j == 1) else (MUTED if muted else INK), j == 1, "center", YEL if j in yel else (GREY if i % 2 else WHITE),
                  {1: '0" TR"', 2: "0.0", 3: "0.0", 4: "0.0", 5: "0.00", 6: "0.00", 7: "0.0", 8: "0.0", 10: "0", 11: "0", 14: "#,##0", 15: "0"}.get(j), wrap=j == 13)
    sp.row_dimensions[R].height = 26
sp["L9"].comment = Comment("Tech sheet (rough) prints 1270 mm; the 9 Oct deck and the 13 Oct context note give 1600 mm, which Dev confirmed (S11).", "Report")
sp["D10"].comment = Comment("Outsourced: cooling ÷ COP 3.30 of Daikin's modular air-cooled scroll chiller (66 kW / 20 kW).", "Report")
sp["C10"].comment = Comment("Cooling + power in. Our own tech sheet follows this heat balance exactly for all five models.", "Report")
common = [
    "The flow check (yellow) uses Daikin's published 0.172 m³/h per kW. It matches our own tech-sheet chilled-water flows (35, 57, 86, 143, 158 LPM), so the same basis is safe for 10 and 20 TR.",
    "Hot water L/hr scales our one locked figure (570 L/hr from the 5 TR's 26.4 kW) by each model's hot-water kW. Only the 5 TR figure is a published claim; the rest are planning numbers.",
    "Same for every model (S2): chilled water 12 °C in, 7 °C out · hot water 55 °C in, 60 °C out · evaporating 7 °C · condensing 55 °C · flows at 27 °C ambient.",
    "Marketing figures (S3): down to 7 °C chilled water, up to 55 °C hot water, down to 16 °C cool air, up to 30 °C warm air, up to 40% less power than a separate AC + geyser, 3-year warranty.",
    "10 and 20 TR size and compressor: not published by any Indian brand for an equivalent heat-recovery unit; Daikin India's modular air-cooled scroll chillers run 17-37 TR, Carrier India's 30RB starts at 63 kW (about 18 TR).",
]
for i, t in enumerate(common):
    R = 15 + i
    put(sp, f"A{R}", "•  " + t, 10, wrap=True, v_="top"); sp.merge_cells(f"A{R}:O{R}"); sp.row_dimensions[R].height = 28
for col, w in zip("ABCDEFGHIJKLMNO", [9, 10, 10, 10, 9, 9, 9, 10, 17, 12, 12, 17, 16, 14, 13]): sp.column_dimensions[col].width = w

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
RED_L = "FEE2E2"
flags = [
 ("Only one real indoor-unit design exists (8 TR).", "Every other model's indoor-unit count is scaled from it, not observed.", "Get one real layout each for a 3 TR / 5 TR home and a 16 / 20 TR building."),
 ("No spec sheet for 10 TR and 20 TR.", "We sell seven models but the tech sheet and decks show five (3-16 TR). This report fills them with industry figures (yellow).", "Get cooling kW, hot-water kW, power, size and compressor for 10 and 20 TR from engineering."),
 ("12 TR is rated 50 kW (14.2 TR); 16 TR only 55 kW (15.6 TR).", "The 16 TR gives just 10% more cooling than the 12 TR. One of the two rows is likely wrong.", "Confirm both ratings with engineering."),
 ("Tech slides say hot water leaves at 60 °C while condensing at 55 °C.", "Water can't leave hotter than the gas condensing it. Marketing says 'up to 55 °C'.", "Keep 55 °C everywhere; correct the slides."),
 ("8 TR height: 1270 mm (tech sheet) vs 1600 mm (deck).", "Two heights for one model.", "Use 1600 mm (Dev confirmed); fix the tech sheet."),
 ("Refrigerant: R410A (tech sheet, 3 Apr BOM) vs R407C (30 Apr BOM).", "Two refrigerants for the 5 TR.", "Confirm the production refrigerant."),
 ("4-way reversing valve in the patent, in neither BOM.", "Heating-continuation mode depends on it in the patent.", "Check if the BOM is missing it or the build uses solenoids only."),
 ("16 TR COP: 3.2 / 4.2 (detail slide) vs 3.27 / 4.27 (summary).", "Rounding only, but two numbers for one spec.", "Use the summary figures (they match 55 ÷ 16.8)."),
 ("570 L/hr hot water is documented for the 5 TR only.", "Other models' L/hr in this report are scaled from it.", "Get L/hr per model from the sizing calculator."),
 ("Lower level connects 13.5 TR of indoor units to an 8 TR machine (1.69x).", "Above the 1.30x the big VRF brands allow as standard. Works only because not all rooms peak together.", "Ask engineering for AVITOR's allowed maximum ratio per model."),
 ("Hot-water pipe material.", "UPVC is a cold-water pipe (~45-60 °C); 55 °C lines are normally CPVC or PPR.", "Confirm hot-water lines are CPVC/PPR."),
]
for i, (a, b, c_) in enumerate(flags):
    R = 7 + i
    for j, v in enumerate([i + 1, a, b, c_], 1):
        c = fg.cell(R, j, v); cellstyle(c, WARM if j == 1 else (NAVY if j == 2 else INK), j in (1, 2), "center" if j == 1 else "left", RED_L if i < 3 else (GREY if i % 2 else WHITE), wrap=True)
    fg.row_dimensions[R].height = 34
put(fg, "A19", "Pink rows = most important for this report.", 9, False, MUTED, italic=True)
for col, w in zip("ABCD", [5, 46, 56, 46]): fg.column_dimensions[col].width = w

# ================================================================ 9. Industry benchmarks (all outsourced -> yellow)
ib = wb.create_sheet("Industry Benchmarks")
banner(ib, "What India's big HVAC brands publish", "Every figure on this sheet is OUTSOURCED (yellow). Brand catalogues and spec sheets, found 9 Nov 2026. Links in the last column.", 7)
def block(title, row, head, rows_, fmts=None):
    put(ib, f"A{row}", title, 12, True, NAVY)
    header(ib, row + 1, head, bg="A16207")
    for i, r in enumerate(rows_):
        R = row + 2 + i
        for j, v in enumerate(r, 1):
            c = ib.cell(R, j, v)
            cellstyle(c, BLUE if isinstance(v, (int, float)) else INK, j == 1, "left" if j in (1, 6, 7) else "center", YEL,
                      (fmts or {}).get(j), wrap=True, size=9 if j == 7 else 10)
        ib.row_dimensions[R].height = 28
    return row + 2 + len(rows_) + 1
H1 = ["Brand", "Outdoor unit", "Size", "Cooling (kW)", "Max indoor units", "Rule / note", "Source"]
vrf = [
 ("Daikin", "VRV IV-S (mini VRV)", "3 HP", 9.0, 5, "Daikin Australia / Hong Kong data", "daikin.com.au/node/1766 · daikin.com.hk VRV IV-S brochure"),
 ("Daikin", "VRV IV-S (mini VRV)", "4 HP", 11.2, 6, "Daikin Australia / Hong Kong data", "daikin.com.au/node/1766 · daikin.com.hk VRV IV-S brochure"),
 ("Daikin", "VRV IV-S (mini VRV)", "5 HP", 14.0, 8, "Daikin Hong Kong brochure", "daikin.com.hk VRV IV-S brochure"),
 ("Daikin", "VRV IV-S (mini VRV)", "6 HP", 16.0, 9, "Daikin Australia / Hong Kong data", "daikin.com.au/node/1766"),
 ("LG", "Multi V 5 (ARUM080)", "8 HP", 22.4, 13, "LG: max counts assume every indoor unit is 2.2 kW", "cdn.shopify.com/.../Unitherm_LG_Spec_Multi_V_5.pdf · lg.com/fr Multi V 5 fiche"),
 ("LG", "Multi V 5 (ARUM100)", "10 HP", 28.0, 16, "same basis", "same"),
 ("LG", "Multi V 5 (ARUM120)", "12 HP", 33.6, 20, "same basis", "same"),
 ("LG", "Multi V 5 (ARUM140)", "14 HP", 39.2, 23, "same basis", "same"),
 ("LG", "Multi V 5 (ARUM160)", "16 HP", 44.8, 26, "same basis; larger LG sizes continue 29, 32", "same"),
 ("Mitsubishi Electric", "City Multi PUHY-P200", "8 HP", "—", 13, "Service handbook, per-model indoor limit", "Mitsubishi Electric PUHY-P_YJM-A service handbook"),
 ("Mitsubishi Electric", "City Multi PUHY-P250", "10 HP", "—", 16, "same", "same"),
 ("Mitsubishi Electric", "City Multi PUHY-P300", "12 HP", "—", 19, "same", "same"),
 ("General (Fujitsu) India", "V-III Tropical", "18 HP", "25.2-75.6 connectable", "2-34", "Up to 150% connectable capacity (VC-V series)", "general-hvac.com/in/products/vrf"),
 ("Daikin India", "VRV-X", "6-20 HP singles", "—", "16 (32*)", "*up to 200% connection on single outdoor units", "daikinindia.com/pdf/catalogues/VRV-X.pdf"),
 ("Daikin India", "VRV Home", "—", "—", 8, "Residential VRF: up to 8 indoor units per outdoor", "daikinindia.com VRV Home page"),
 ("Hitachi", "Set Free Mini", "3-12 HP", "—", "2-10", "Small VRF range", "hitachiaircon.com/lk Set Free mini"),
]
nxt = block("1. Maximum indoor units per outdoor unit (VRF brands)", 6, H1, vrf, {4: "0.0"})
put(ib, f"A{nxt}", "Check: kW x 1.30 ÷ 2.2 reproduces these published counts (e.g. 28.0 -> 16, 22.4 -> 13, 11.2 -> 6, 16.0 -> 9). That is the 'Industry MAX' rule used on the model sheet.", 10, True, "A16207", wrap=True)
ib.merge_cells(f"A{nxt}:G{nxt}"); ib.row_dimensions[nxt].height = 30
chk_row = nxt + 1
header(ib, chk_row, ["", "Published unit", "", "kW", "Published", "Rule: kW x 1.30 ÷ 2.2", "Match?"], bg="A16207", height=20)
for i, (name, kwv, pub) in enumerate([("Daikin 3 HP", 9.0, 5), ("Daikin 4 HP", 11.2, 6), ("Daikin 5 HP", 14.0, 8), ("Daikin 6 HP", 16.0, 9),
                                      ("LG 8 HP", 22.4, 13), ("LG 10 HP", 28.0, 16), ("LG 12 HP", 33.6, 20), ("LG 14 HP", 39.2, 23), ("LG 16 HP", 44.8, 26)]):
    R = chk_row + 1 + i
    for j, v in enumerate([None, name, None, kwv, pub, f"=ROUNDDOWN(D{R}*{I_RHI}/{I_SMALL},0)", f'=IF(F{R}=E{R},"exact",IF(ABS(F{R}-E{R})<=1,"within 1","off"))'], 1):
        if v is None: continue
        c = ib.cell(R, j, v); cellstyle(c, BLUE if j in (4, 5) else INK, False, "center", YEL, "0.0" if j == 4 else None)
nxt = chk_row + 11
H2 = ["Rule", "Value", "Applies to", "", "", "Note", "Source"]
ratio = [
 ("Connection ratio, standard", "50-130%", "Daikin VRV", "", "", "Total indoor capacity ÷ outdoor capacity", "daikin.it VRV 5 family brochure"),
 ("Connection ratio, with residential indoor units", "80-130%", "Daikin VRV", "", "", "Tighter floor for homes", "daikin.com.hk VRV IV-S brochure"),
 ("Connection ratio, AHUs mixed in", "50-110%", "Daikin VRV", "", "", "Air-handling units narrow the band", "daikin.es RXYSA piping-restriction sheets"),
 ("Connection ratio, maximum", "up to 150%", "General (Fujitsu) VC-V", "", "", "", "general-hvac.com/in VC-V series"),
 ("Connection ratio, maximum (single outdoor)", "up to 200%", "Daikin India VRV-X", "", "", "With reduced airflow above 130%", "daikinindia.com VRV-X catalogue"),
]
nxt = block("2. How much indoor capacity may hang on one outdoor unit", nxt, H2, ratio)
H3 = ["Brand", "Model", "Cooling (TR)", "Airflow (CFM, high)", "Cooling (kW)", "Note", "Source"]
fcu = [("Daikin India", "MCW 200C", 0.63, 229, "=C{R}*" + KWTR, "Smallest chilled-water FCU", "daikinindia.com chilled-water ceiling-concealed FCU · IndiaMART listing (CFM)"),
       ("Daikin India", "MCW 300C", 0.91, "—", "=C{R}*" + KWTR, "", "daikinindia.com"),
       ("Daikin India", "MCW 400C", 1.25, 447, "=C{R}*" + KWTR, "", "daikinindia.com · Shakedeal listing (CFM)"),
       ("Daikin India", "MCW 600C", 1.75, 612, "=C{R}*" + KWTR, "", "daikinindia.com · Shakedeal listing (CFM)"),
       ("Daikin India", "MCW 800C", 2.22, "—", "=C{R}*" + KWTR, "", "daikinindia.com"),
       ("Daikin India", "MCW 1000C", 2.51, "—", "=C{R}*" + KWTR, "", "daikinindia.com"),
       ("Daikin India", "MCW 1200C", 3.0, 1200, "=C{R}*" + KWTR, "Largest; about 400 CFM per TR", "daikinindia.com · IndiaMART listing (CFM)")]
start = nxt
fcu_rows = []
for i, r in enumerate(fcu):
    R = start + 2 + i
    fcu_rows.append(tuple(v.replace("{R}", str(R)) if isinstance(v, str) and "{R}" in v else v for v in r))
nxt = block("3. Chilled-water fan-coil units sold in India (what an AVITOR feeds)", start, H3, fcu_rows, {3: "0.00", 5: "0.0"})
H4 = ["Brand", "Product", "Range", "Cooling (kW)", "Power in (kW)", "Note", "Source"]
ch_ = [("Daikin", "UAL modular air-cooled scroll chiller (module)", "~18.8 TR", 66, 20, "COP 3.30 · chilled-water flow 11.4 m³/h · rated at 0.172 m³/h per kW · R410A", "daikinapplied.co.id UAL-D engineering data"),
       ("Daikin India", "UAL Modular air-cooled scroll", "17-37 TR", "—", "—", "Inverter UAL ER5: 2-12 TR", "daikinindia.com air-cooled scroll chillers"),
       ("Carrier India", "30RB modular scroll chiller (made in India)", "63-1952 kW", "—", "—", "R410A", "carrier.com/commercial/en/in 30RB India"),
       ("Blue Star", "Air-cooled scroll chillers", "10-200 TR", "—", "—", "Dealer listing, not a Blue Star datasheet", "IndiaMART / aajjo dealer listings"),
       ("ECBC (Govt of India)", "Minimum air-cooled chiller efficiency, < 530 kW", "—", "—", "—", "COP 2.90 min, IPLV 3.16 (older ECBC table)", "hareda.gov.in ECBC summary")]
nxt = block("4. Chillers of the same size (for 10 and 20 TR)", nxt, H4, ch_, {4: "0.0", 5: "0.0"})
H5 = ["Brand", "Room size", "AC size", "", "", "Note", "Source"]
room = [("Voltas", "up to 130 sq ft", "1.0 TR", "", "", "", "thenewsminute.com (Voltas sizing article)"),
        ("Voltas", "130-150 sq ft", "1.5 TR", "", "", "", "same"),
        ("Voltas", "above 150 sq ft", "2.0 TR", "", "", "", "same"),
        ("Haier India", "up to 150 sq ft", "1.0 TR", "", "", "Add capacity for top floor, west-facing, 5+ people", "haier.com/in AC tonnage guide"),
        ("Haier India", "151-250 sq ft", "1.5 TR", "", "", "", "same"),
        ("Haier India", "251-400 sq ft", "2.0 TR", "", "", "", "same")]
nxt = block("5. Room-size charts used in India", nxt, H5, room)
for col, w in zip("ABCDEFG", [24, 34, 14, 14, 14, 44, 52]): ib.column_dimensions[col].width = w
ib.freeze_panes = "A6"

# order + print setup
order = ["Summary", "Indoor Units by Model", "8 TR Reference Design", "Model Specs", "Industry Benchmarks", "Technicals", "Indoor Unit Types", "Method & Inputs", "Flags & Gaps"]
wb._sheets = [wb[n] for n in order]
tabc = {"Summary": NAVY, "Indoor Units by Model": WARM, "8 TR Reference Design": COOL, "Model Specs": COOL, "Industry Benchmarks": "EAB308", "Technicals": COOL, "Indoor Unit Types": COOL, "Method & Inputs": MUTED, "Flags & Gaps": "B91C1C"}
for ws in wb.worksheets:
    ws.sheet_properties.tabColor = tabc[ws.title]
    ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.active = 0
wb.save(OUT)
print("saved", OUT)
