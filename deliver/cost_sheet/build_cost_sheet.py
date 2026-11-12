"""AVITOR cost sheet for a home customer: what the cost is made of, in plain words. No prices, no currency."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
F = "Arial"; NAVY, GREY, LINE, BLUE = "0F1B2D", "F2F4F7", "D0D5DD", "0000FF"
fill = lambda c: PatternFill("solid", start_color=c, end_color=c)
thin = Side(style="thin", color=LINE); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
wb = Workbook(); ws = wb.active; ws.title = "Cost sheet"; ws.sheet_view.showGridLines = False
def put(ref, v, size=10, bold=False, color="1F2937", bg=None, h="left", wrap=False):
    c = ws[ref]; c.value = v; c.font = Font(name=F, size=size, bold=bold, color=color)
    c.alignment = Alignment(horizontal=h, vertical="center", wrap_text=wrap)
    if bg: c.fill = fill(bg)
    return c
for col in "ABCDEFG":
    for r in (1, 2, 3): ws[f"{col}{r}"].fill = fill(NAVY)
put("A1", "AVITOR  ·  Cost sheet", 18, True, "FFFFFF", NAVY); ws.merge_cells("A1:G1"); ws.row_dimensions[1].height = 32
put("A2", "What your AVITOR system is made of: one machine for cooling and hot water at the same time.", 10, False, "CBD5E1", NAVY); ws.merge_cells("A2:G2")
put("A3", "This sheet lists every part of the cost. Quantities and costs are filled in after we see your home.", 10, False, "CBD5E1", NAVY); ws.merge_cells("A3:G3")
r = 5
for lab, val in (("Customer", ""), ("Site address", ""), ("Date", ""), ("AVITOR model (3, 5, 8, 10, 12, 16 or 20 TR)", ""), ("Rooms to cool", ""), ("Bathrooms / kitchen taps for hot water", "")):
    put(f"A{r}", lab, 10, True); ws.merge_cells(f"A{r}:C{r}")
    c = put(f"D{r}", val); ws.merge_cells(f"D{r}:G{r}")
    for col in "DEFG": ws[f"{col}{r}"].border = Border(bottom=thin)
    r += 1
r += 1
HEAD = ["No.", "What you pay for", "In simple words", "How it is counted", "Quantity", "Cost", "Who provides"]
for i, t in enumerate(HEAD):
    c = ws.cell(r, i + 1, t); c.font = Font(name=F, size=10, bold=True, color="FFFFFF"); c.fill = fill(NAVY); c.border = BOX
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
ws.row_dimensions[r].height = 22; head_row = r; r += 1
SECTIONS = [
 ("A.  The machine", [
  ("AVITOR outdoor unit", "The one machine that cools your rooms and heats your water at the same time. It stays outside.", "Number of machines", "AVITOR"),
  ("Hot-water storage tank", "Keeps the hot water ready, like a big flask. Sized for how much hot water your family uses.", "Litres / number of tanks", "AVITOR"),
  ("Machine stand and pads", "A firm base for the machine, with rubber pads so it runs quietly.", "Per machine", "AVITOR"),
 ]),
 ("B.  Inside your home", [
  ("Indoor units", "The units in the ceiling of each room that give cool air (and warm air in winter).", "One per room", "AVITOR"),
  ("Room controls", "A remote or wall control for each indoor unit; alerts on your phone.", "One per indoor unit", "AVITOR"),
 ]),
 ("C.  Pipes (only water goes inside your home)", [
  ("Cold-water pipes", "Carry chilled water from the machine to every indoor unit and back.", "Running metres", "AVITOR"),
  ("Hot-water pipes", "Carry hot water from the tank to bathrooms and kitchen, and back.", "Running metres", "AVITOR"),
  ("Pipe insulation", "A thick cover on the pipes so they don't drip or lose heat.", "Running metres", "AVITOR"),
  ("Valves and fittings", "Taps to shut off each unit, drain points and air vents.", "Lump sum", "AVITOR"),
  ("Drain pipes", "Small pipes that take water drops away from each indoor unit.", "Running metres", "AVITOR"),
 ]),
 ("D.  Electrical", [
  ("Power cable to the machine", "Cable from your electrical panel to the machine, with a switch and breaker.", "Running metres", "To confirm"),
  ("Control wiring", "Thin cables that connect the indoor units and controls to the machine.", "Running metres", "AVITOR"),
  ("Earthing", "Safety earth connection for the machine.", "Lump sum", "To confirm"),
 ]),
 ("E.  Work at your home", [
  ("Transport and lifting", "Bringing the machine and tank to the terrace, shaft or balcony.", "Lump sum", "To confirm"),
  ("Installation", "Fixing the machine, tank, indoor units and all the pipes.", "Lump sum", "AVITOR"),
  ("Testing and start-up", "Pressure-testing the pipes, flushing and filling them, then starting and checking the system.", "Lump sum", "AVITOR"),
  ("Civil work", "Holes through walls, false-ceiling openings and patch-up after the work.", "Lump sum", "Customer / interior team"),
 ]),
 ("F.  Included with your system", [
  ("3-year comprehensive warranty", "On the outdoor unit.*", "Included", "AVITOR"),
  ("Labels and pipe markings", "Clear labels on the machine and pipes, so anyone can find the right valve later.", "Included", "AVITOR"),
 ]),
]
first_item = r; n = 0
for title, items in SECTIONS:
    put(f"A{r}", title, 10, True, "0F1B2D", "E6ECF5"); ws.merge_cells(f"A{r}:G{r}"); ws.row_dimensions[r].height = 20; r += 1
    for it, simple, basis, who in items:
        n += 1
        vals = [n, it, simple, basis, None, None, who]
        for i, v in enumerate(vals):
            c = ws.cell(r, i + 1, v); c.font = Font(name=F, size=10, bold=(i == 1), color=BLUE if i in (4, 5) else "1F2937"); c.border = BOX
            c.alignment = Alignment(horizontal="center" if i in (0, 4, 6) else "left", vertical="center", wrap_text=True)
            if n % 2 == 0: c.fill = fill(GREY)
            if i in (4, 5): c.fill = fill("FFFBEA")
        if basis == "Included": ws.cell(r, 6).value = "Included"; ws.cell(r, 6).alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[r].height = 34; r += 1
last_item = r - 1
put(f"A{r}", "Total", 11, True, "FFFFFF", NAVY); ws.merge_cells(f"A{r}:E{r}")
c = ws.cell(r, 6, f"=SUM(F{first_item}:F{last_item})"); c.font = Font(name=F, size=11, bold=True, color="FFFFFF"); c.fill = fill(NAVY); c.number_format = '#,##0;-#,##0;"—"'
c.alignment = Alignment(horizontal="center"); ws.cell(r, 7).fill = fill(NAVY); ws.row_dimensions[r].height = 24; r += 1
put(f"A{r}", "Taxes as applicable.", 9, False, "6B7280"); ws.merge_cells(f"A{r}:G{r}"); r += 2
notes = ["How to read this sheet",
         "•  Quantity and Cost (yellow) are filled in after a site visit. Your home's rooms, bathrooms and pipe lengths decide them.",
         "•  'Who provides' shows the usual split; anything marked 'To confirm' is agreed with you in the quotation.",
         "•  One AVITOR replaces separate ACs and geysers: cool air down to 16 °C, warm air up to 30 °C, hot water up to 55 °C.",
         "•  Only water goes inside your home. The gas never leaves the machine.",
         "*  3-year comprehensive warranty on the outdoor unit. Terms and conditions apply.",
         "Questions:  +91 98201 12340  ·  +91 91526 13999  ·  jivoscs.com"]
for i, t in enumerate(notes):
    put(f"A{r}", t, 11 if i == 0 else 10, i == 0 or i == len(notes) - 1, "0F1B2D" if i in (0, len(notes) - 1) else "1F2937", wrap=True); ws.merge_cells(f"A{r}:G{r}")
    ws.row_dimensions[r].height = 18 if i == 0 else 20; r += 1
for col, w in zip("ABCDEFG", [6, 26, 52, 20, 11, 13, 17]): ws.column_dimensions[col].width = w
ws.freeze_panes = ws.cell(head_row + 1, 1)
ws.page_setup.orientation = "portrait"; ws.page_setup.paperSize = ws.PAPERSIZE_A4
ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.print_title_rows = f"{head_row}:{head_row}"; ws.page_margins.left = ws.page_margins.right = 0.4
wb.save("AVITOR_cost_sheet.xlsx"); print("saved", n, "items")
