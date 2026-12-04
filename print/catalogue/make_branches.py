"""Kunwar Info India (AVITOR distributor, North East): one Excel sheet that is both the download and the map's data
(site/branches.xlsx), plus site/branches.json as the page's fallback.
Dev, 3 Dec: Kunwar are partners, not a brand we promote. Dev, 4 Dec: the map shows every location as a pin with city and
state only (Call and Open in Google Maps); no notes, no "projects", no street address on the page. The head office's
street address stays in this sheet only (Address column) and is left out of the JSON.
To add a location: add a row to LOCATIONS (city, state, lat, lon), run the script, redeploy the site.
  python3 print/catalogue/make_branches.py
"""
import json
import os
from urllib.parse import quote_plus

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = "Kunwar Info India Pvt. Ltd."
PHONE, ALT, EMAIL = "+91 93203 07773", "+91 89767 41171", "info@kunwarinfoindia.com"
HO = ("Navi Mumbai", "Maharashtra", 19.02815, 73.01384, "https://maps.app.goo.gl/JB18YDa22oeLB4467",
      "Shop No. A-3, Nirmal CHS, Plot No. 37, Sector 40, Near Garden, Seawoods (W)")
LOCATIONS = [  # city, state, lat, lon (the head office comes first; the rest by city)
    ("Ahmedabad", "Gujarat", 23.0225, 72.5714),
    ("Bengaluru", "Karnataka", 12.9716, 77.5946),
    ("Bhopal", "Madhya Pradesh", 23.2599, 77.4126),
    ("Dehradun", "Uttarakhand", 30.3165, 78.0322),
    ("Goa", "Goa", 15.4909, 73.8278),
    ("Jaipur", "Rajasthan", 26.9124, 75.7873),
    ("Lucknow", "Uttar Pradesh", 26.8467, 80.9462),
    ("Pune", "Maharashtra", 18.5204, 73.8567),
    ("Vadodara", "Gujarat", 22.3072, 73.1812),
]


def maps_link(city, state):
    """Google Maps search link for a city; Goa is both city and state, so it is named once."""
    q = city if city == state else f"{city}, {state}"
    return "https://www.google.com/maps/search/?api=1&query=" + quote_plus(q, safe=",")


HEAD = ["Type", "Name", "City", "State", "Phone", "Alt phone", "Email", "Google Maps link", "Latitude", "Longitude",
        "Address"]
ROWS = [("Head office", NAME, HO[0], HO[1], PHONE, ALT, EMAIL, HO[4], HO[2], HO[3], HO[5])]
ROWS += [("Location", NAME, c, s, PHONE, ALT, EMAIL, maps_link(c, s), lat, lon, None)
         for c, s, lat, lon in sorted(LOCATIONS)]

wb = Workbook()
ws = wb.active
ws.title = "Locations"
ws.append(HEAD)
for r in ROWS:
    ws.append(list(r))
for i, w in enumerate((13, 28, 14, 16, 17, 17, 26, 62, 10, 10, 58), start=1):
    ws.column_dimensions[ws.cell(1, i).column_letter].width = w
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor="0A1224")
    c.alignment = Alignment(vertical="center")
for row in ws.iter_rows(min_row=2):
    for c in row:
        c.alignment = Alignment(vertical="top", wrap_text=c.column == 11)
    row[7].hyperlink = row[7].value
    row[7].font = Font(color="1E5AA8", underline="single")
    row[8].number_format = row[9].number_format = "0.0000"
ws.freeze_panes = "A2"
t = Table(displayName="Locations", ref=f"A1:K{len(ROWS) + 1}")
t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
ws.add_table(t)
info = wb.create_sheet("About")
for line in (f"{NAME}: locations", "Authorised AVITOR distributor, North East. AVITOR is designed and made by Jivo Smart Climtech.",
             f"Udham Singh {PHONE}. Business Head {ALT}. {EMAIL}",
             "To add a location: add a row with Type 'Location', city, state, Google Maps link, latitude and longitude.",
             "The map at the QR link reads this sheet."):
    info.append([line])
info.column_dimensions["A"].width = 110
info["A1"].font = Font(bold=True, size=13)
out = os.path.join(HERE, "site")
wb.save(os.path.join(out, "branches.xlsx"))
page = [{k: v for k, v in zip(HEAD, r) if k != "Address"} for r in ROWS]  # no street address in the page's data
with open(os.path.join(out, "branches.json"), "w") as f:
    json.dump(page, f, indent=1, ensure_ascii=False)
print(len(ROWS), "rows")
