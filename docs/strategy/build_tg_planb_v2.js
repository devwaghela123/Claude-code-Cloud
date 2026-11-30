const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle,
  AlignmentType, LevelFormat, Footer, PageNumber, HeadingLevel, TableLayoutType,
} = require("docx");

const NAVY = "1F2A44", BLUE = "1E5AA8", RED = "B3261E", GREY = "5F6368", HEAD = "E9EEF6", LINE = "C9D3E3";
const FONT = "Arial";
const PAGE_W = 11906, MARGIN = 1134;            // A4, 2 cm margins
const TW = PAGE_W - 2 * MARGIN;                 // text width in DXA

const styles = {
  default: { document: { run: { font: FONT, size: 21, color: "222222" }, paragraph: { spacing: { after: 100, line: 276 } } } },
  paragraphStyles: [
    { id: "Title", name: "Title", basedOn: "Normal", next: "Normal",
      run: { font: FONT, size: 36, bold: true, color: NAVY }, paragraph: { spacing: { before: 0, after: 80, line: 440, lineRule: "atLeast" }, keepNext: true } },
    { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: FONT, size: 28, bold: true, color: NAVY },
      paragraph: { spacing: { before: 320, after: 120 }, keepNext: true, outlineLevel: 0,
                   border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: LINE, space: 4 } } } },
    { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: FONT, size: 23, bold: true, color: BLUE }, paragraph: { spacing: { before: 220, after: 80 }, keepNext: true, outlineLevel: 1 } },
  ],
};
const numbering = { config: [
  { reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 360, hanging: 240 } } } }] },
  { reference: "num", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 360, hanging: 300 } } } }] },
] };

// "**bold** rest" mini-markup inside a string
function runs(s, base = {}) {
  const out = [];
  s.split(/(\*\*[^*]+\*\*)/).forEach(part => {
    if (!part) return;
    if (part.startsWith("**")) out.push(new TextRun({ text: part.slice(2, -2), bold: true, ...base }));
    else out.push(new TextRun({ text: part, ...base }));
  });
  return out;
}
const P = (s, o = {}) => new Paragraph({ children: runs(s, o.run || {}), ...o.p });
const H1 = s => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(s)] });
const H2 = s => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(s)] });
const B = s => new Paragraph({ numbering: { reference: "bul", level: 0 }, children: runs(s), spacing: { after: 60 } });
const N = (s, ref = "num") => new Paragraph({ numbering: { reference: ref, level: 0 }, children: runs(s), spacing: { after: 60 } });
const NOTE = s => new Paragraph({ children: runs(s, { size: 17, color: GREY }), spacing: { before: 60, after: 120 } });
const TITLE = (t, sub) => [
  new Paragraph({ style: "Title", children: [new TextRun(t)] }),
  new Paragraph({ children: [new TextRun({ text: sub, color: GREY, size: 19 })], spacing: { after: 200 },
                  border: { bottom: { style: BorderStyle.SINGLE, size: 12, color: RED, space: 6 } } }),
];
const LEAD = s => new Paragraph({ children: runs(s, { size: 22 }), spacing: { before: 120, after: 160 },
  shading: { type: ShadingType.CLEAR, fill: "F3F6FB" }, border: { left: { style: BorderStyle.SINGLE, size: 18, color: BLUE, space: 8 } },
  indent: { left: 120 } });

function table(headers, rows, fracs) {
  const widths = fracs.map(f => Math.round(f * TW));
  widths[widths.length - 1] = TW - widths.slice(0, -1).reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: LINE };
  const borders = { top: border, bottom: border, left: border, right: border };
  const cell = (txt, w, head, shade) => new TableCell({
    width: { size: w, type: WidthType.DXA }, borders,
    shading: { type: ShadingType.CLEAR, fill: head ? HEAD : (shade ? "FAFBFD" : "FFFFFF") },
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: String(txt).split("\n").map(line => new Paragraph({ spacing: { after: 0 },
      children: runs(line, head ? { bold: true, color: NAVY, size: 19 } : { size: 19 }) })),
  });
  return new Table({
    width: { size: TW, type: WidthType.DXA }, columnWidths: widths, layout: TableLayoutType.FIXED,
    rows: [new TableRow({ tableHeader: true, children: headers.map((h, i) => cell(h, widths[i], true)) }),
           ...rows.map((r, k) => new TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, widths[i], false, k % 2)) }))],
  });
}
const gap = () => new Paragraph({ spacing: { after: 60 }, children: [] });

function doc(children, footerText) {
  return new Document({
    creator: "Jivo Smart Climtech", styles, numbering,
    sections: [{
      properties: { page: { size: { width: PAGE_W, height: 16838 }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } },
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [
        new TextRun({ text: footerText + "   ·   ", color: GREY, size: 16 }),
        new TextRun({ children: [PageNumber.CURRENT], color: GREY, size: 16 })] })] }) },
      children,
    }],
  });
}

// ============================================================== 1. TG and TMS v2
const tg = [
  ...TITLE("Avitor: Target Group (TG) and Target Market Segmentation (TMS) v2", "Jivo Smart Climtech · AVITOR Smart Hydronic System · updated 30 Nov 2026"),
  LEAD("**Core value to lead with:** AVITOR cools and makes hot water **at the same time**, from one outdoor unit. The heat it takes out of the rooms becomes the hot water, instead of being thrown outside. Every segment below needs both, for many hours a day, so the more they use, the more they save: **up to 40% less power*** than a separate AC and water heater."),
  H1("The facts to use (and only these)"),
  table(["What", "AVITOR"], [
    ["Outputs", "Cool air down to 16 °C · chilled water at 7 °C · hot water up to 55 °C · warm air up to 30 °C in winter · warms floors and pools"],
    ["Hot water", "About 570 litres an hour from a 5 TR unit"],
    ["Savings", "Up to 40% less power* than a separate AC and water heater (depends on how much cooling and hot water are used together)"],
    ["Range", "Seven models: 3, 5, 8, 10, 12, 16 and 20 TR. Bigger sites run several units side by side; one large tank or several smaller (Jivo's sizing software)"],
    ["Inside the building", "Only water. The refrigerant (R134a) stays sealed in the outdoor unit"],
    ["Peace of mind", "Safe mode, alerts on the phone (AVITOR app), our team always ready. Built from standard, proven parts, so any trained technician can work on it"],
    ["Warranty", "3-year warranty on the outdoor unit* (never say \"comprehensive\")"],
    ["Quick sizing", "8.75 TR per 1,000 sq ft of air-conditioned area; indoor units total 120–140% of the outdoor TR"],
  ], [0.22, 0.78]),
  NOTE("*Compared with a separate air conditioner and water heater doing the same work; savings depend on use. Terms and conditions apply."),

  H1("Part 1: Target Group (TG)"),
  H2("Who we sell to"),
  table(["Role", "What they care about", "AVITOR message"], [
    ["Owner / MD", "Return on investment, running cost, long-term value", "One system, two outputs: up to 40% less power* and a clear payback story"],
    ["Hotel GM / Chief engineer", "Guest comfort, uptime, the 7–10 am shower peak, complaints", "Rooms cool and showers hot at the same time; safe mode keeps the rest running if one unit needs attention; alerts on the phone"],
    ["Facility / Plant head", "Reliability, easy maintenance", "Units side by side: add or service capacity step by step; standard, proven parts"],
    ["Project consultant / MEP designer", "Specification fit, sizing, efficiency", "Seven models, 3 to 20 TR; only water pipes in the building (no brazing or gas charging indoors); Jivo sizes the system"],
    ["Architect / Interior designer", "Clean facades and ceilings, no clutter", "No split units on the facade; slim cassettes or concealed units indoors; the AVITOR sits in a yard, terrace or shaft"],
    ["Developer / Builder", "Saleable features, fast handover", "A selling point for buyers: one quiet outdoor system, hot water and cooling for the whole home"],
    ["Homeowner (villas, HNI homes)", "Comfort, safety, a clean look", "Chilled bedrooms, hot showers, warm floors and pool together; no gas inside the home"],
    ["Purchase / Procurement", "Price, warranty, service", "Total cost of ownership, not just the unit price; 3-year warranty on the outdoor unit*"],
    ["Sustainability / Energy manager", "Carbon and energy targets", "Heat that would be thrown away is reused as hot water"],
  ], [0.24, 0.33, 0.43]),
  H2("Buying triggers (the moments to reach out)"),
  B("**New building or plant under design** (the best time to influence the specification)"),
  B("**Expansion or renovation** of rooms, a wing or a floor"),
  B("**Replacement** of an ageing chiller, a boiler or a bank of geysers"),
  B("**Rising power or fuel bills**, especially where hot water comes from a boiler"),
  B("**Green certification or an energy audit**"),
  B("**A new villa or a full fit-out** (homeowner and architect decide together)"),

  H1("Part 2: Target Market Segmentation (TMS)"),
  P("Ranked by **how many hours a day cooling and hot water are needed together**, because that is where the saving is largest."),
  H2("Priority 1: Strongest fit (both, all day)"),
  table(["Segment", "Cooling", "Hot water (up to 55 °C)", "Suggested size"], [
    ["Hotels and resorts", "Rooms, lobby, restaurants, banquet halls (7 °C chilled water for large halls)", "Guest showers, kitchen, laundry pre-heat, spa, pool", "Several 16–20 TR, side by side"],
    ["Hospitals", "Wards, rooms, OPD, corridors", "Bathing, kitchen, laundry pre-heat (not sterilisation)", "Several 16–20 TR"],
    ["Restaurants and commercial kitchens", "Dining and the hot kitchen itself", "Pot-wash and dishwash pre-heat", "5–12 TR"],
    ["Spas, salons and gyms", "Treatment rooms, floor, lounges", "Showers, basins, jacuzzi, pool", "3–8 TR"],
  ], [0.22, 0.30, 0.30, 0.18]),
  H2("Priority 2: Strong fit"),
  table(["Segment", "Use", "Suggested size"], [
    ["Villas, HNI homes and gated communities", "Every room cooled, warm floors; bathrooms, kitchen, pool. One AVITOR per home (homes from about 1,500 sq ft); a separate one for the clubhouse", "5–20 TR"],
    ["Hostels, campuses and defence", "Dorms and messes cooled; many showers at the same hour", "Several 10–20 TR"],
    ["Dairy, food and pharma plants", "Process cooling with 7 °C water (pre-cooling, not cold storage); wash-down and CIP pre-heat", "8–20 TR"],
    ["Corporate campuses and offices", "Office cooling; pantries and washrooms (lower hot-water use)", "8–20 TR"],
  ], [0.28, 0.54, 0.18]),
  H2("Priority 3: Growth opportunities"),
  B("Cloud kitchens and small restaurants (3–5 TR)"),
  B("Clinics (3–5 TR)"),
  B("Commercial laundries and textile/dyeing units: water pre-heat only, since wash temperatures run above 55 °C"),
  B("Breweries and beverage units: only where 7 °C process water is enough"),

  H1("Honest limits (say them before the customer asks)"),
  B("**Hot water tops out at 55 °C.** No steam rooms, saunas, sterilisation or pasteurising; laundries and dishwashers get pre-heat."),
  B("**Chilled water bottoms out at 7 °C.** Comfort and process cooling, not cold rooms."),
  B("**The largest unit is 20 TR.** Big buildings run several side by side."),
  B("**Hotels and hospitals** usually store hot water at 60 °C or more (Legionella control). Engineering answer needed (booster or periodic heat disinfection) before quoting these sites."),
  B("**Existing VRF indoor units can't be reused yet.** Existing homes can feed their old geyser lines."),

  H1("Segment priority logic"),
  P("Rank by (1) **hours a day both outputs are needed**, (2) **size of the current energy bill**, and (3) **how soon the buyer decides** (spas, salons and villa owners decide fast; hotels and hospitals slowly but in volume). Start with Priority 1 in the key cities, where the payback story is easiest to tell."),
  H1("Suggested next steps"),
  N("Launch with 2–3 segments: **hotels, spas/salons and villas** (films ready or in production: the salon film, the hotels film, the home keynote)."),
  N("One short pitch per segment, using the sizes above and the facts table only."),
  N("Close the engineering answers first: Legionella for hotels and hospitals, units in parallel for big sites, and full specs for 10 and 20 TR."),
  N("Collect 2–3 customer examples per segment once installations are running."),
];

// ============================================================== 2. Plan B v2
const pb = [
  ...TITLE("Plan B: Avitor Chilled Water Indoor Units v2", "Jivo Smart Climtech · AVITOR Smart Hydronic System · updated 30 Nov 2026"),
  LEAD("Plan B adds a full range of chilled-water indoor units to the AVITOR, so **one supplier delivers the outdoor unit and every indoor unit** a building needs, in all sizes. The same AVITOR also makes the building's **hot water**, so one conversation covers cooling, hot water and every room."),
  H1("How the indoor units work"),
  B("Every unit is a **hydronic fan coil**: a copper coil carrying **water, never refrigerant**, and a fan. The refrigerant (R134a) stays sealed in the AVITOR outside."),
  B("Chilled water at **7 °C** in; cool air down to **16 °C** out. In winter, **warm air up to 30 °C**."),
  B("Each unit has its **own control and valve**, so every room sets its own temperature and can be switched off on its own."),
  B("Every unit needs a **condensate drain** (as with any AC). Pipes are insulated, pressure-tested with water (about 7–10 bar for 24 hours) and flushed: plumbing only, no brazing or gas charging indoors."),

  H1("The range"),
  table(["Indoor unit", "Best used in", "Key advantage"], [
    ["FCU (concealed / ducted)", "Hotel rooms, suites, hospitals, offices, malls", "Hidden above the ceiling; one unit can serve a room through grilles"],
    ["One-way cassette", "Narrow rooms, corridors, cabins, small shops, clinics", "Slim ceiling unit that throws air along one side"],
    ["Four-way cassette", "Open offices, showrooms, restaurants, banquet halls, retail", "Even air in every direction from the centre of the ceiling"],
    ["Hi-wall", "Hotel rooms, bedrooms, hostels, small offices, salons", "Quick to install and service; no ceiling work"],
    ["Floor standing (tower)", "Lobbies, showrooms, large halls, labs, places without a false ceiling", "Strong airflow, no ceiling work; ideal for retrofits"],
  ], [0.22, 0.42, 0.36]),

  H1("Matching indoor units to each AVITOR"),
  P("Total indoor-unit capacity is normally **120–140% of the AVITOR's cooling** (not every room peaks at once; 1.25 is the usual planning figure). For a typical home with average 1.7 TR units:"),
  table(["AVITOR model", "Cooling (TR)", "Indoor units, typical", "Range (large rooms – small rooms)"], [
    ["3 TR", "3.5", "3", "2–4"], ["5 TR", "5.7", "4", "3–7"], ["8 TR", "8.5", "6", "4–10"],
    ["10 TR", "10.0*", "7", "5–12"], ["12 TR", "14.2", "10", "7–17"], ["16 TR", "15.6", "11", "7–19"], ["20 TR", "20.0*", "15", "9–25"],
  ], [0.22, 0.18, 0.25, 0.35]),
  NOTE("Cooling TR = tech-sheet kW ÷ 3.517. *10 and 20 TR use industry nominal figures until Jivo publishes their specs. Final selection always follows a room-by-room load (8.75 TR per 1,000 sq ft as a first check)."),

  H1("Full range, sizes and basic prices"),
  P("Capacity in kW and TR, basic price per unit in ₹, from the price sheet dated **06-11-2026**. Confirm taxes and other charges before quoting."),
  H2("4-way cassette (0.75 to 3.5 TR)"),
  table(["Model", "Cooling kW", "TR", "Basic price (₹)", "Where it can be used"], [
    ["FP-51", "2.7", "0.75", "22,250", "Small shops, cabins, counters, clinic rooms"],
    ["FP-68", "3.6", "1", "22,500", "Small offices, salons, consulting rooms"],
    ["FP-85", "4.5", "1.25", "22,750", "Compact meeting rooms, cafes, boutiques"],
    ["FP-102", "5.4", "1.5", "28,250", "Open office bays, restaurants, banks"],
    ["FP-136", "7.2", "2", "28,750", "Showrooms, dining halls, conference rooms"],
    ["FP-170", "9.1", "2.5", "33,250", "Larger showrooms, training rooms, retail floors"],
    ["FP-204", "10.8", "3", "34,000", "Banquet areas, large open offices, lobbies"],
    ["FP-238", "12.6", "3.5", "34,750", "Big halls, large retail spaces, hospital waiting areas"],
  ], [0.12, 0.13, 0.08, 0.17, 0.50]),
  H2("1-way cassette (0.75 to 3.7 TR)"),
  table(["Model", "Cooling kW", "TR", "Basic price (₹)", "Where it can be used"], [
    ["FP-51", "2.7", "0.75", "28,500", "Narrow rooms, small cabins, store rooms"],
    ["FP-68", "3.6", "1", "29,500", "Corridors, small shops, clinic rooms"],
    ["FP-85", "4.5", "1.3", "29,750", "Hotel corridors, cabins, small offices"],
    ["FP-102", "5.4", "1.5", "36,250", "Long rooms, wards, retail counters"],
    ["On request", "6.3", "1.8", "36,500", "Medium offices, consulting rooms"],
    ["FP-136", "7.2", "2", "36,750", "Cabins, restaurants, lounge areas"],
    ["FP-170", "9.1", "2.5", "42,250", "Larger rooms with false ceilings, classrooms"],
    ["FP-204", "10.8", "3", "43,000", "Large offices, training halls"],
    ["FP-238", "12.6", "3.7†", "43,750", "Large rooms and halls with one-side air throw"],
  ], [0.12, 0.13, 0.08, 0.17, 0.50]),
  NOTE("†12.6 kW is about 3.6 TR (the 4-way FP-238 lists 3.5 TR for the same 12.6 kW). Confirm with the supplier before quoting."),
  H2("Hi-wall (0.8 to 2 TR)"),
  table(["Capacity", "Cooling kW", "Basic price (₹)", "Where it can be used"], [
    ["0.8 TR", "2.7", "On request", "Small bedrooms, hostel rooms, cabins"],
    ["1.0 TR", "3.6", "12,500", "Hotel rooms, bedrooms, salons"],
    ["1.5 TR", "5.2", "15,000", "Larger guest rooms, hostel rooms, small offices"],
    ["2.0 TR", "7.0", "17,500", "Master bedrooms, small halls, shops"],
  ], [0.15, 0.15, 0.20, 0.50]),
  H2("Concealed / ducted FCU (1 to 5 TR)"),
  table(["Capacity", "Cooling kW", "Basic price (₹)", "Where it can be used"], [
    ["1.0 TR", "3.65", "20,399", "Hotel rooms, small offices, clinic rooms"],
    ["1.25 TR", "4.54", "21,070", "Suites, cabins, consulting rooms"],
    ["1.5 TR", "5.46", "21,070", "Guest rooms, bedrooms with false ceilings"],
    ["2.0 TR", "7.27", "26,169", "Conference rooms, restaurants, wards"],
    ["2.5 TR", "9.08", "36,234", "Showrooms, classrooms, dining areas"],
    ["3.0 TR", "10.85", "36,905", "Banks, large offices, lobbies"],
    ["3.5 TR", "12.6", "38,247", "Large halls, retail floors"],
    ["4.0 TR", "14.0", "38,247", "Banquet halls, malls, gyms"],
    ["5.0 TR", "17.6", "44,018", "Big halls, auditoriums, large commercial spaces"],
  ], [0.15, 0.15, 0.20, 0.50]),
  H2("Floor standing (tower)"),
  P("Not in the 06-11-2026 price sheet: **price and sizes on request.**"),
  NOTE("The \"where it can be used\" column is a guide. The right unit also depends on room size, ceiling height and sun exposure; share the room details for a firm recommendation."),

  H1("Where the system can be used"),
  B("**Hotels and resorts:** ducted FCUs or hi-walls in guest rooms, one-way cassettes in corridors, four-way cassettes in lobbies and restaurants, floor standing at reception. Large banquet halls can use an air-handling unit on AVITOR chilled water (sourced per project). Hot water from the same AVITOR goes to rooms, kitchen and laundry pre-heat."),
  B("**Hospitals and clinics:** FCUs and one-way cassettes for wards, consulting rooms and corridors. Only water runs above patient rooms."),
  B("**Offices and corporate campuses:** four-way cassettes on open floors, one-way cassettes in cabins and corridors."),
  B("**Restaurants, cafes and retail:** four-way cassettes and floor-standing units; hot water for the kitchen from the same system."),
  B("**Homes and villas:** cassettes or concealed units in every room, warm floors, hot water to every bathroom."),
  B("**Hostels, schools and colleges:** hi-walls and FCUs in rooms and classrooms."),
  B("**Showrooms, banks and salons:** cassettes and floor-standing units for a clean, uncluttered look."),

  H1("Advantages of our system"),
  B("**One supplier, one system.** Outdoor unit and indoor units chosen together, from design to commissioning and service."),
  B("**Full range in every format,** so each room gets the right unit."),
  B("**Comfort room by room.** Each unit has its own control."),
  B("**Quiet indoors.** No compressor inside the building; only the fan runs in the room."),
  B("**Only water indoors.** No refrigerant pipes to every room; a leak is a wet patch you can see, not gas."),
  B("**Cooling and hot water together,** up to 40% less power* than a separate AC and water heater."),
  B("**Room to grow.** Extend the water network and add AVITOR units side by side as demand grows."),
  B("**If one unit needs attention,** safe mode and phone alerts; the rest of the building keeps running."),
  B("**Simple servicing.** Standard, proven parts, so any trained technician can work on it; 3-year warranty on the outdoor unit*."),
  B("**New buildings and retrofits.** Floor-standing and hi-wall units need no ceiling work. A retrofit needs new water pipes: existing VRF indoor units can't be reused yet."),
  NOTE("*Compared with a separate air conditioner and water heater doing the same work; savings depend on use. Terms and conditions apply."),

  H1("Why Plan B"),
  P("Plan B gives the customer a complete answer: **AVITOR makes the chilled water and the hot water, and our indoor units deliver comfort to every room.** It turns a unit sale into a full-building project, from the plant to every space it serves."),
];

(async () => {
  fs.writeFileSync("/tmp/docs/build/Avitor_Target_Group_TG_and_Target_Market_Segmentation_TMS_v2.docx",
    await Packer.toBuffer(doc(tg, "AVITOR · TG and TMS v2")));
  fs.writeFileSync("/tmp/docs/build/Plan_B_Avitor_Chilled_Water_Indoor_Units_v2.docx",
    await Packer.toBuffer(doc(pb, "AVITOR · Plan B v2")));
  console.log("written");
})();
