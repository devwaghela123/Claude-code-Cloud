"""Kunwar Info India locations: one Excel sheet that is both the download and the map's data (site/branches.xlsx).
Sources (kunwarinfoindia.com, 2 Dec 2026): the head office address, phone and Google Maps pin; the corporate profile's
"Market overview" regions. Only the head office is a confirmed branch address. The regions are marked "Project region",
and their calls go to the head office. To add a real branch: add a row (Type "Branch") with its address, phone,
Google Maps link and lat/lon; the map reads the sheet live.
  python3 print/catalogue/make_branches.py
"""
import json
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo

HERE = os.path.dirname(os.path.abspath(__file__))
HO_PHONE, HO_ALT = "+91 89767 41171", "+91 93203 07773"
ROWS = [
    # Type, Name, Address, City, State, Phone, Alt phone, Email, Google Maps link, Lat, Lon, Note
    ("Head office", "Kunwar Info India Pvt. Ltd.",
     "Shop No. A-3, Nirmal CHS, Plot No. 37, Sector 40, Near Garden, Seawoods (W)", "Navi Mumbai", "Maharashtra",
     HO_PHONE, HO_ALT, "info@kunwarinfoindia.com", "https://maps.app.goo.gl/JB18YDa22oeLB4467", 19.02815, 73.01384,
     "Sales, service and projects. Business Head: +91 89767 41171. Udham Singh: +91 93203 07773."),
]
REGIONS = [("Pune", "Maharashtra", 18.5204, 73.8567),
           ("Goa", "Goa", 15.4909, 73.8278), ("Vadodara", "Gujarat", 22.3072, 73.1812),
           ("Ahmedabad", "Gujarat", 23.0225, 72.5714), ("Bhopal", "Madhya Pradesh", 23.2599, 77.4126),
           ("Jaipur", "Rajasthan", 26.9124, 75.7873), ("Lucknow", "Uttar Pradesh", 26.8467, 80.9462),
           ("Dehradun", "Uttarakhand", 30.3165, 78.0322), ("Bengaluru", "Karnataka", 12.9716, 77.5946)]
for city, state, lat, lon in REGIONS:
    ROWS.append(("Project region", f"Projects in {city}" if city not in ("Bhopal", "Jaipur", "Dehradun")
                 else f"Projects across {state}", "", city, state, HO_PHONE, HO_ALT, "info@kunwarinfoindia.com",
                 f"https://www.google.com/maps/search/?api=1&query=Kunwar+Info+India+{city.replace(' ', '+')}", lat, lon,
                 "Project region (from Kunwar's corporate profile). Calls go to the head office."))
HEAD = ["Type", "Name", "Address", "City", "State", "Phone", "Alt phone", "Email", "Google Maps link", "Latitude",
        "Longitude", "Note"]

wb = Workbook()
ws = wb.active
ws.title = "Locations"
ws.append(HEAD)
for r in ROWS:
    ws.append(list(r))
for i, w in enumerate((15, 40, 58, 14, 16, 17, 17, 26, 48, 10, 10, 60), start=1):
    ws.column_dimensions[ws.cell(1, i).column_letter].width = w
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor="0C1D42")
    c.alignment = Alignment(vertical="center")
for row in ws.iter_rows(min_row=2):
    for c in row:
        c.alignment = Alignment(vertical="top", wrap_text=c.column in (2, 3, 12))
    row[8].hyperlink = row[8].value
    row[8].font = Font(color="1E5AA8", underline="single")
ws.freeze_panes = "A2"
t = Table(displayName="Locations", ref=f"A1:L{len(ROWS) + 1}")
t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
ws.add_table(t)
info = wb.create_sheet("About")
for line in ("Kunwar Info India Pvt. Ltd.: locations", "Authorised distributor for AVITOR (Jivo Smart Climtech).",
             "Head office: confirmed address and Google Maps pin.",
             "Project regions: where Kunwar has delivered projects (corporate profile); calls go to the head office.",
             "To add a branch: add a row with Type 'Branch', its address, phone, Google Maps link, latitude and longitude.",
             "The map at the QR link reads this sheet."):
    info.append([line])
info.column_dimensions["A"].width = 110
info["A1"].font = Font(bold=True, size=13)
out = os.path.join(HERE, "site")
wb.save(os.path.join(out, "branches.xlsx"))
json.dump([dict(zip(HEAD, r)) for r in ROWS], open(os.path.join(out, "branches.json"), "w"), indent=1, ensure_ascii=False)
print(len(ROWS), "rows")
