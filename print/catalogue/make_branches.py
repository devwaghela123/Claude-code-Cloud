"""Kunwar Info India (AVITOR distributor, North East): one Excel sheet that is both the download and the map's data
(site/branches.xlsx), plus site/branches.json as the page's fallback.
Dev, 3 Dec: Kunwar are partners, not a brand we promote. Dev, 4 Dec (later): the map shows each location with its full
address, Call and Open in Google Maps (a link built from checked coordinates); no notes, no "projects".
Places named without a city or address are listed under "Also in", not pinned.
To add a location: add a row to LOCATIONS, run the script, then VERCEL_TOKEN=... python3 print/catalogue/deploy_site.py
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
# Locations from Kunwar (Smeet, 4 Dec), replacing the stand-in cities taken from the project regions on Kunwar's website.
# Coordinates checked against Google Maps on 4 Dec; "pin" says what each pin stands on. Maps links are built from them.
LOCATIONS = [  # (type, city, state, address, lat, lon, pin)
    ("Head office", "Navi Mumbai", "Maharashtra",
     "Shop No. A-03, Nirmal CHS, Plot No. 37, Sector 40, Seawoods (W), Navi Mumbai, Maharashtra 400706",
     19.019973, 73.015851, "Kunwar's own Google Maps listing"),
    ("Location", "Bengaluru", "Karnataka", "No. 271, 5th Main, Further Extension, Viveknagar, Bengaluru, Karnataka 560047",
     12.953660, 77.623203, "The address itself (Google: 271, 5th Main Rd, Vivek Nagar)"),
    ("Location", "Dehradun", "Uttarakhand", "", 30.316495, 78.032192, "City centre: no address yet"),
    ("Location", "Goa", "Goa",
     "Shop No. 2, Lalawada Super Market, Chichant, Bardez, Major Bakery Road, Salona Super Market, North Goa, Goa 403502",
     15.618249, 73.845296, "Major Bakery, Tivim (Major Bakery Road, 403502)"),
    ("Location", "Jaunpur", "Uttar Pradesh",
     "Shop No. 1 & 2, Prayagraj–Jaunpur Road, in front of 220 kV Power House, Turatipur (Nayaganj), Jaunpur, Uttar Pradesh 222002",
     25.738891, 82.660243, "The 220 kV UPPTCL substation, Naiganj (the shop is in front of it)"),
    ("Location", "Nagpur", "Maharashtra", "", 21.145800, 79.088155, "City centre: no address yet"),
    ("Location", "Pune", "Maharashtra",
     "Shop No. 4, S. No. 28/1, Madhuban Colony, Vishal Nagar, opp. Savitribai Phule BRT Bus Stop, Pimple Nilakh, Pune, Maharashtra 411057",
     18.591407, 73.782719, "Madhuban Colony, by Savitribai Phule Udyan (411057)"),
    ("Location", "Vadodara", "Gujarat",
     "Shop No. 4, Navlakha Compound, Jetalpur, Alkapuri, R. C. Dutt Road, Vadodara, Gujarat 390007 (near Agrawal Bhavan Guest House)",
     22.308645, 73.178756, "Agrawal Bhavan Guest House, Jetalpur (the shop is near it)"),
]
ALSO = ["Karnataka", "Kerala", "Rajasthan"]  # named by Kunwar without a city or address: listed, not pinned


def maps_link(city, state, address, lat, lon):
    """A pin at the coordinates when there is an address; a city search when there is only a city."""
    if address:
        return f"https://www.google.com/maps/search/?api=1&query={lat:.6f},{lon:.6f}"
    q = city if city == state else f"{city}, {state}"
    return "https://www.google.com/maps/search/?api=1&query=" + quote_plus(q, safe=",")


HEAD = ["Type", "Name", "City", "State", "Address", "Phone", "Alt phone", "Email", "Google Maps link", "Latitude", "Longitude",
        "Pin"]
ROWS = [(t, NAME, c, s, a, PHONE, ALT, EMAIL, maps_link(c, s, a, la, lo), la, lo, pin) for t, c, s, a, la, lo, pin in LOCATIONS]
ROWS += [("Also in", NAME, None, st, None, PHONE, ALT, EMAIL, None, None, None, "No city or address yet") for st in ALSO]

wb = Workbook()
ws = wb.active
ws.title = "Locations"
ws.append(HEAD)
for r in ROWS:
    ws.append(list(r))
for i, w in enumerate((12, 26, 13, 15, 64, 17, 17, 26, 56, 11, 11, 44), start=1):
    ws.column_dimensions[ws.cell(1, i).column_letter].width = w
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor="0A1224")
    c.alignment = Alignment(vertical="center")
for row in ws.iter_rows(min_row=2):
    for c in row:
        c.alignment = Alignment(vertical="top", wrap_text=c.column in (5, 12))
    if row[8].value:
        row[8].hyperlink = row[8].value
        row[8].font = Font(color="1E5AA8", underline="single")
ws.freeze_panes = "A2"
t = Table(displayName="Locations", ref=f"A1:L{len(ROWS) + 1}")
t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
ws.add_table(t)
info = wb.create_sheet("About")
for line in (f"{NAME}: locations", "Authorised AVITOR distributor, North East. AVITOR is designed and made by Jivo Smart Climtech.",
             f"Udham Singh {PHONE}. Business Head {ALT}. {EMAIL}",
             "To add a location: add a row with Type 'Location', city, state, address, latitude and longitude (from Google Maps) and the Maps link.",
             "The map at the QR link reads this sheet."):
    info.append([line])
info.column_dimensions["A"].width = 110
info["A1"].font = Font(bold=True, size=13)
out = os.path.join(HERE, "site")
wb.save(os.path.join(out, "branches.xlsx"))
page = [{k: v for k, v in zip(HEAD, r) if k != "Pin" and v is not None} for r in ROWS]  # addresses shown on the page (Dev, 4 Dec)
with open(os.path.join(out, "branches.json"), "w") as f:
    json.dump(page, f, indent=1, ensure_ascii=False)
print(len(ROWS), "rows")
