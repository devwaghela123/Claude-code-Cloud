// AVITOR TG / TMS v3: consultant-style segment strategy. Run: node docs/strategy/build_tg_tms_v3.js <out.docx>
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle,
  AlignmentType, LevelFormat, Footer, PageNumber, HeadingLevel, TableLayoutType, PageOrientation, VerticalAlign,
} = require("docx");

const NAVY = "1F2A44", BLUE = "1E5AA8", RED = "B3261E", GREY = "5F6368", HEAD = "E9EEF6", LINE = "C9D3E3";
const FONT = "Arial";
const PAGE_W = 11906, PAGE_H = 16838, MARGIN = 1134;
const TW = PAGE_W - 2 * MARGIN, TWL = PAGE_H - 2 * MARGIN;   // portrait / landscape text width

const styles = {
  default: { document: { run: { font: FONT, size: 21, color: "222222" }, paragraph: { spacing: { after: 100, line: 276 } } } },
  paragraphStyles: [
    { id: "Title", name: "Title", basedOn: "Normal", next: "Normal",
      run: { font: FONT, size: 36, bold: true, color: NAVY }, paragraph: { spacing: { before: 0, after: 80, line: 440, lineRule: "atLeast" }, keepNext: true } },
    { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: FONT, size: 26, bold: true, color: NAVY },
      paragraph: { spacing: { before: 300, after: 120 }, keepNext: true, outlineLevel: 0,
                   border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: LINE, space: 4 } } } },
    { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: FONT, size: 22, bold: true, color: BLUE }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 1 } },
  ],
};
const numbering = { config: [
  { reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 360, hanging: 240 } } } }] },
  ...["n1", "n2", "n3"].map(r => ({ reference: r, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 360, hanging: 300 } } } }] })),
] };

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
const N = (s, ref) => new Paragraph({ numbering: { reference: ref, level: 0 }, children: runs(s), spacing: { after: 60 } });
const NOTE = s => new Paragraph({ children: runs(s, { size: 16, color: GREY }), spacing: { before: 60, after: 120 } });
const EXH = s => new Paragraph({ children: runs(s, { size: 18, color: GREY, bold: true }), spacing: { before: 120, after: 60 }, keepNext: true });
const TITLE = (t, sub) => [
  new Paragraph({ style: "Title", children: [new TextRun(t)] }),
  new Paragraph({ children: [new TextRun({ text: sub, color: GREY, size: 19 })], spacing: { after: 200 },
                  border: { bottom: { style: BorderStyle.SINGLE, size: 12, color: RED, space: 6 } } }),
];
const LEAD = s => new Paragraph({ children: runs(s, { size: 22 }), spacing: { before: 120, after: 160 },
  shading: { type: ShadingType.CLEAR, fill: "F3F6FB" }, border: { left: { style: BorderStyle.SINGLE, size: 18, color: BLUE, space: 8 } },
  indent: { left: 120 } });

const border = { style: BorderStyle.SINGLE, size: 4, color: LINE };
const borders = { top: border, bottom: border, left: border, right: border };
function table(headers, rows, fracs, width = TW, size = 18) {
  const widths = fracs.map(f => Math.round(f * width));
  widths[widths.length - 1] = width - widths.slice(0, -1).reduce((a, b) => a + b, 0);
  const cell = (txt, w, head, shade, first) => new TableCell({
    width: { size: w, type: WidthType.DXA }, borders,
    shading: { type: ShadingType.CLEAR, fill: head ? HEAD : (shade ? "FAFBFD" : "FFFFFF") },
    margins: { top: 50, bottom: 50, left: 90, right: 90 },
    children: String(txt).split("\n").map(line => new Paragraph({ spacing: { after: 0 },
      children: runs(line, head ? { bold: true, color: NAVY, size } : (first ? { bold: true, size } : { size })) })),
  });
  return new Table({
    width: { size: width, type: WidthType.DXA }, columnWidths: widths, layout: TableLayoutType.FIXED,
    rows: [new TableRow({ tableHeader: true, children: headers.map((h, i) => cell(h, widths[i], true)) }),
           ...rows.map((r, k) => new TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, widths[i], false, k % 2, i === 0)) }))],
  });
}
const gap = () => new Paragraph({ spacing: { after: 60 }, children: [] });
const dots = x => { const n = Math.round(x); return "●".repeat(n) + "○".repeat(5 - n); };
const FOOT40 = "*Compared with a separate air conditioner and water heater doing the same work; savings depend on use. Warranty: terms and conditions apply.";
const EST = "Illustrative sizes use the quick rule (8.75 TR per 1,000 sq ft of air-conditioned area, indoor total about 125% of the AVITOR's TR, so about 0.007 TR of AVITOR per sq ft). Homes use block load. Jivo sizes every real site.";

// ---------------------------------------------------------------- segment data (scores are working hypotheses, 1–5)
// attractiveness: simultaneity, hot-water intensity, size per site, repeatability
// ability to win now: decision speed, access to the decider, technical fit today, sales material ready
const SEG = [
  { k: "Hotels and resorts",              a: [5, 5, 5, 5], w: [2, 2, 3, 4] },
  { k: "Hospitals",                       a: [5, 4, 5, 4], w: [1, 2, 2, 1] },
  { k: "Hostels, campuses and defence",   a: [3, 5, 4, 4], w: [1, 2, 3, 1] },
  { k: "Restaurants and commercial kitchens", a: [4, 4, 2, 4], w: [4, 4, 4, 2] },
  { k: "Dairy, food and pharma plants",   a: [5, 3, 3, 3], w: [3, 3, 3, 2] },
  { k: "Spas, salons and gyms",           a: [4, 3, 1, 4], w: [5, 5, 4, 5] },
  { k: "Villas, HNI homes and gated communities", a: [3, 3, 2, 3], w: [4, 4, 5, 5] },
  { k: "Offices and corporate campuses",  a: [2, 1, 3, 3], w: [2, 2, 4, 2] },
];
const avg = v => v.reduce((s, x) => s + x, 0) / v.length;
SEG.forEach(s => { s.A = avg(s.a); s.W = avg(s.w); });
const CUT = 3.25;
const quad = s => s.W >= CUT ? (s.A >= CUT ? "Win now: core" : "Win now: references") : (s.A >= CUT ? "Build toward" : "Serve on demand");

// ---------------------------------------------------------------- 2x2 matrix
function matrix() {
  const W = TW, lab = 1500, col = Math.round((W - lab) / 2);
  const names = (hi, ah) => SEG.filter(s => (s.W >= CUT) === hi && (s.A >= CUT) === ah)
    .map(s => `${s.k} (${s.A.toFixed(1)} / ${s.W.toFixed(1)})`);
  const box = (title, fill, list, note) => new TableCell({
    width: { size: col, type: WidthType.DXA }, borders, shading: { type: ShadingType.CLEAR, fill },
    margins: { top: 100, bottom: 100, left: 140, right: 140 },
    children: [
      new Paragraph({ spacing: { after: 60 }, children: [new TextRun({ text: title, bold: true, color: NAVY, size: 19 })] }),
      ...list.map(t => new Paragraph({ spacing: { after: 20 }, children: runs("**" + t + "**", { size: 18 }) })),
      new Paragraph({ spacing: { before: 60, after: 0 }, children: runs(note, { size: 17, color: GREY }) }),
    ],
  });
  const side = t => new TableCell({ width: { size: lab, type: WidthType.DXA }, borders, verticalAlign: VerticalAlign.CENTER,
    shading: { type: ShadingType.CLEAR, fill: HEAD }, margins: { left: 90, right: 90 },
    children: [new Paragraph({ alignment: AlignmentType.CENTER, children: runs(t, { size: 17, bold: true, color: NAVY }) })] });
  const foot = t => new TableCell({ width: { size: col, type: WidthType.DXA }, borders, shading: { type: ShadingType.CLEAR, fill: HEAD },
    children: [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 }, children: runs(t, { size: 17, bold: true, color: NAVY }) })] });
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [lab, col, W - lab - col], layout: TableLayoutType.FIXED, rows: [
    new TableRow({ cantSplit: true, children: [side("Ability to win now:\nHIGH"),
      box("WIN NOW: references and speed", "E6F4EA", names(true, false), "Small sites, owner decides, weeks not quarters. Proof, case studies, cash."),
      box("WIN NOW: core", "D7EEDD", names(true, true), "Good saving and quick to win. Chains repeat one design.")] }),
    new TableRow({ cantSplit: true, children: [side("Ability to win now:\nLOW"),
      box("SERVE ON DEMAND", "F1F3F4", names(false, false), "Quote when asked; best fit only where there is a kitchen, gym or showers."),
      box("BUILD TOWARD: the big prize", "E8F0FB", names(false, true), "Large, repeatable sites. Gated by two engineering answers, references and longer buying cycles.")] }),
    new TableRow({ children: [new TableCell({ width: { size: lab, type: WidthType.DXA }, borders, children: [new Paragraph("")] }),
      foot("Attractiveness: LOWER"), foot("Attractiveness: HIGHER")] }),
  ] });
}

// ================================================================ PART A (portrait)
const partA = [
  ...TITLE("Avitor: Target Group (TG) and Target Market Segmentation (TMS) v3",
           "Jivo Smart Climtech · AVITOR Smart Hydronic System · segment strategy · 30 Nov 2026"),

  H1("Executive summary"),
  LEAD("**The answer:** AVITOR earns most where a building needs **cooling and hot water for many hours at the same time**. We should **win small sites now** (spas, salons, gyms, villas, restaurants), where the owner decides in weeks, and use those references and **two engineering answers** to **unlock the big prize: hotels**, followed by hospitals, hostels and food plants."),
  P("**Situation.** Most Indian buildings cool with one system and heat water with another (geysers, or boilers often on diesel). **Complication.** The heat taken out of the rooms is thrown away, and the building pays again to heat its water. **Question.** Where does AVITOR win first, at what scale, in what order?"),
  N("**Value follows simultaneity, not market size.** The saving (up to 40% less power*) grows with the hours both outputs are used together and with how much hot water the site uses. Hotels, hospitals and food plants top that list; offices are at the bottom.", "n1"),
  N("**Hotels are the biggest prize.** India has about **214,900 branded hotel keys** in about 2,400 hotels; about **14,200 new branded rooms opened in 2025** and about **64,100 keys were signed** across 586 hotels, led by Tier 2–4 cities. A 100-key full-service hotel needs about **18 AVITORs**.", "n1"),
  N("**Big sites are slow and gated.** Consultants and brand technical teams will ask how water stored at 55 °C is kept safe from Legionella (hotels and hospitals normally store at 60 °C or more) and how 15–20 units run together. Those two answers unlock hotels and hospitals.", "n1"),
  N("**Small sites are fast and owner-decided.** A 1,100 sq ft salon is one 8 TR unit; a villa is one unit. They generate **measured, real-site savings** and case studies within months: the evidence the big buyers will ask for.", "n1"),
  N("**Land and expand inside hotels.** Enter through a hotel’s **spa, kitchen or laundry block** (1–2 units) or a **mid-size Tier 2–4 hotel**; expand at the next renovation or the brand’s next property.", "n1"),
  N("**Say the limits first.** 55 °C ceiling (no steam, sauna, sterilisation), 7 °C floor (no cold rooms), 20 TR largest unit. Naming them early is what makes a consultant trust the rest.", "n1"),
  NOTE(FOOT40),

  H1("1. Value grows with the hours cooling and hot water run together"),
  P("Every hour a site needs **both** at once, the heat AVITOR takes out of the rooms is used, not thrown away. Four things decide the gain:"),
  table(["Value driver", "What to look for on a site visit", "Strong", "Weak"], [
    ["Simultaneity", "Hours a day cooling and hot water run together", "Hotels, hospitals, kitchens, process plants", "Offices (little hot water), homes in mild months"],
    ["Hot-water intensity", "Litres per TR; a 5 TR makes ~570 L/hr (~10 showers). Unused heat = smaller saving", "Hostels, hotels, spas with pools", "Offices, showrooms"],
    ["Current hot-water fuel", "Diesel or electric boilers, banks of geysers", "Diesel boilers, many geysers", "Solar or free waste heat already in place"],
    ["Temperature fit", "Needs within 7 °C (chilled) to 55 °C (hot)", "Showers, basins, pools, floors, pre-heat", "Steam, sterilisation, cold rooms"],
  ], [0.19, 0.33, 0.25, 0.23]),
];

// ================================================================ PART B (landscape scorecards)
const partB = [
  H1("2. Eight segments scored on twelve metrics: where the saving is, and how fast we can win it"),
  EXH("Exhibit 1. Value metrics: how much AVITOR is worth to the site"),
  table(["Segment", "Simultaneity\n(both at once)", "Hot-water uses (up to 55 °C)", "Hot-water intensity", "Scale per site", "AVITORs per site", "Repeatability"], [
    ["Hotels and resorts", "Very high: cooling 24×7; showers peak 6–9 am; kitchen, laundry all day", "Guest showers, kitchen, laundry pre-heat, spa, pool", "Very high", "Big", "Many: about 18 per 100 keys", "Very high: brands roll one standard across hotels"],
    ["Hospitals", "Very high: 24×7", "Bathing, kitchen, laundry pre-heat (not sterilisation)", "High", "Big", "Many", "High: hospital chains"],
    ["Hostels, campuses, defence", "Medium: sharp morning and evening shower peaks", "Hundreds of showers in the same hour; mess kitchen", "Very high", "Mid to big", "Several per block", "High: standard blocks, government designs"],
    ["Restaurants, commercial kitchens", "High: every service hour (the kitchen makes heat; the dishwash needs it)", "Dishwash and pot-wash pre-heat, hand-wash", "High", "Small to mid", "1–3", "High: chains, cloud-kitchen networks"],
    ["Dairy, food, pharma", "Very high during shifts", "Wash-down and CIP pre-heat, canteen, showers", "Medium (pre-heat only)", "Mid to big", "1 to several", "Medium: each plant differs"],
    ["Spas, salons, gyms", "High: all opening hours", "Basins, showers, jacuzzi, pool, warm floors", "Medium (high with a pool)", "Small", "1 (2–3 for a club)", "High: salon and gym chains"],
    ["Villas, HNI homes, gated communities", "Medium: mornings and evenings", "Bathrooms, kitchen, pool, warm floors", "Medium", "Small (one home); mid (community)", "1 per home + clubhouse", "Medium: a community repeats one design"],
    ["Offices, corporate campuses", "Low: day cooling, little hot water", "Pantries, washrooms (more with a cafeteria, gym, showers)", "Low", "Mid to big", "Several", "Medium"],
  ], [0.15, 0.17, 0.19, 0.10, 0.10, 0.12, 0.17], TWL, 17),
  EXH("Exhibit 2. Winnability metrics: how fast and how surely we can win it"),
  table(["Segment", "Who decides", "Who specifies (gatekeeper)", "Decision speed*", "New build vs retrofit", "Open technical questions", "Reference value of one win"], [
    ["Hotels and resorts", "Owner / developer; brand technical team; chief engineer has a veto on uptime", "MEP consultant to brand standards", "Slow: tied to new builds and renovations", "Both; full retrofit needs new water pipes", "Legionella at 55 °C; 15–20 units in parallel", "Very high: one brand approval travels"],
    ["Hospitals", "Promoter / board; biomedical and facility heads", "MEP consultant; infection-control team", "Slowest", "Mostly new build and new wings", "Legionella; redundancy for critical areas", "High within chains"],
    ["Hostels, campuses, defence", "Trust or government body", "Tender specification", "Slow: tender cycles", "Both", "Peak shower sizing (tanks vs units)", "High: one tender spec repeats"],
    ["Restaurants, commercial kitchens", "Owner or chain projects head", "Kitchen designer, often the owner", "Fast to medium", "Mostly fit-outs", "Few (pre-heat only)", "High in chains"],
    ["Dairy, food, pharma", "Plant head / owner", "Process engineer", "Medium: payback-led", "Both; often added to a running plant", "7 °C floor (pre-cooling only); 55 °C ceiling", "Medium"],
    ["Spas, salons, gyms", "Owner or franchise head", "Owner, interior designer", "Fast: weeks", "Mostly fit-outs", "Few (no steam or sauna)", "High: visible, word of mouth"],
    ["Villas, HNI homes, gated communities", "Homeowner with architect; developer for communities", "Architect", "Fast for homes; slower for developers", "New build best; old geyser lines can be fed", "Few", "High among HNI circles"],
    ["Offices, corporate campuses", "Facility head; landlord", "MEP consultant", "Slow", "Both", "Low hot-water use limits the saving", "Low"],
  ], [0.15, 0.18, 0.15, 0.12, 0.13, 0.14, 0.13], TWL, 17),
  NOTE("*Decision speed and all scores in this document are Jivo’s working hypotheses from our facts and the research in the appendix, not measured data. Test them in about 20 customer conversations (Section 8)."),
];

// ================================================================ PART C (portrait)
const partC = [
  H1("3. Three segments to win now, four to build toward, one to serve on demand"),
  P("Each segment scored 1–5 on four attractiveness metrics (simultaneity, hot-water intensity, size per site, repeatability) and four ability-to-win metrics (decision speed, access to the decider, technical fit today, sales material ready). Cut-off 3.25 on both axes."),
  EXH("Exhibit 3. Segment priority matrix (scores: attractiveness / ability to win now)"),
  matrix(),
  gap(),
  table(["Segment", "Attractiveness", "Ability to win now", "Move"], SEG.slice().sort((x, y) => (y.A + y.W) - (x.A + x.W)).map(s =>
    [s.k, `${dots(s.A)}  ${s.A.toFixed(1)}`, `${dots(s.W)}  ${s.W.toFixed(1)}`, quad(s)]), [0.40, 0.21, 0.21, 0.18]),
  P("**The instinct behind the matrix:** small-scale segments win fast; big-scale segments pay big. **Hotels sit just below the line**: one engineering answer (Legionella), one multi-unit reference and the hotel film move them into the top-right box. That is the single most valuable move in this plan."),

  H1("4. Every segment has a small and a big version, and they sell differently"),
  P("Small sites are one AVITOR, an owner who decides in weeks, and a fit-out. Big sites are several units side by side, a committee, a consultant and a new build or renovation. The product is the same; the sale is not."),
  EXH("Exhibit 4. Use cases by scale (illustrative sizes)"),
  table(["Segment", "Small-scale use case", "Big-scale use case", "What changes as it grows"], [
    ["Hotels and resorts", "Boutique or heritage hotel (~30 keys): about 5–6 × 20 TR. Or one block of a big hotel: the spa, or kitchen plus laundry, 1–2 units", "Full-service city or convention hotel: about 18 units per 100 keys (17 × 20 TR + 1 × 5 TR for 55,000 sq ft); banquets, all-day dining, spa, laundry", "Buyer moves from owner to brand + consultant; plant space and running 15–20 units together become the design question"],
    ["Hospitals", "Clinic or nursing-home floor (~5,000 sq ft, ~35 TR): 2 × 16 TR + 1 × 3 TR; bathing, pantry", "Multi-specialty hospital: many 20 TR units, or AVITOR sized to the hot-water load beside the main chiller plant (design option for Jivo to confirm)", "Uptime and infection control dominate; sterilisation stays on its own steam plant"],
    ["Hostels, campuses, defence", "Hostel block (~100 beds): ~50 showers in the peak hour ≈ 25 TR (1 × 20 + 1 × 5 TR) if met live; less with bigger tanks", "Campus or cantonment: many blocks plus mess kitchens; units per block, tanks sized by Jivo’s software", "Sale moves to tenders; the lifetime-cost case must be written into the tender specification"],
    ["Restaurants, commercial kitchens", "Café or cloud kitchen (~1,500 sq ft, ~10 TR): one 10 TR; dishwash pre-heat, hand-wash", "Central kitchen, banquet caterer or food court (~5,000 sq ft, ~35 TR): 2 × 16 TR + 1 × 3 TR; pot-wash, dishwash, staff showers", "Chains want one standard kit per outlet, repeated"],
    ["Dairy, food, pharma", "Milk chilling centre or small food unit: one 8–12 TR for 7 °C pre-cooling plus wash-water pre-heat", "Processing plant: several 20 TR as the pre-cooling stage ahead of the 4 °C chiller; CIP pre-heat, canteen, showers", "Process engineers buy on payback; design around the 7 °C and 55 °C limits"],
    ["Spas, salons, gyms", "Salon (1,100 sq ft): one 8 TR (the Enrich example); basins, showers", "Wellness club or hotel spa with pool (~5,000 sq ft, ~35 TR): 2 × 16 TR + 1 × 3 TR; heated pool, warm floors, many showers", "Pools and showers add hot-water use, so the saving improves with size. No steam rooms or saunas"],
    ["Villas, HNI homes, gated communities", "Home of 1,500–2,500 sq ft: one 5–10 TR (block load)", "Large villa with pool (5,000+ sq ft): one 16–20 TR. Gated community: one per villa plus clubhouse units (pool, gym)", "Buyer moves from homeowner and architect to developer; one design repeated across villas"],
    ["Offices, corporate campuses", "Office with pantry (~5,000 sq ft, ~35 TR): fits, but little hot water to use", "Campus with cafeteria, gym and showers: more hot water, better fit", "Fit improves only as kitchens, gyms or showers are added"],
  ], [0.17, 0.29, 0.30, 0.24], TW, 17),
  NOTE(EST + " Hostel peak: ~10 showers an hour per 5 TR (keynote estimate). Hotel per-key figure scaled from the 100-key example."),

  H2("Which segments lean small, which lean big"),
  table(["Leaning", "Segments", "Typical order", "Decides", "How we sell"], [
    ["Small (1 unit, 3–12 TR)", "Salons, day spas, clinics, cafés, cloud kitchens, single homes", "One unit + indoor units", "Owner, in weeks", "Direct; film + one site visit; installer network"],
    ["Mid (1–3 units, 8–20 TR)", "Restaurants, gyms and wellness clubs, large villas with pools, small food units, hotel spa or laundry blocks", "1–3 units + tank", "Owner with designer or engineer", "Direct plus architects and kitchen designers"],
    ["Big (several units side by side)", "Hotels, hospitals, hostels, campuses, defence, processing plants, gated communities", "5–20+ units, large or several tanks", "Committee, consultant, tender", "Key accounts; consultant specification; references"],
  ], [0.20, 0.32, 0.15, 0.15, 0.18], TW, 17),

  H1("5. Sizing ladder: from one salon to a 100-key hotel"),
  EXH("Exhibit 5. What each model typically serves"),
  table(["Model", "Cooling (TR)", "Area served (approx.)", "Indoor units, typical (range)", "Hot water (approx., L/hr)", "Typical first use"], [
    ["3 TR", "3.5", "~430 sq ft", "3 (2–4)", "~340", "Clinic room, small salon, add-on block"],
    ["5 TR", "5.7", "~710 sq ft", "4 (3–7)", "570", "Day spa, café, 2-bed home"],
    ["8 TR", "8.5", "~1,140 sq ft", "6 (4–10)", "~910", "Salon (Enrich), cloud kitchen"],
    ["10 TR", "10.0†", "~1,430 sq ft", "7 (5–12)", "~1,140", "Restaurant, villa"],
    ["12 TR", "14.2", "~1,710 sq ft", "10 (7–17)", "~1,370", "Large villa, gym"],
    ["16 TR", "15.6", "~2,290 sq ft", "11 (7–19)", "~1,820", "Wellness club, banquet kitchen"],
    ["20 TR", "20.0†", "~2,860 sq ft", "15 (9–25)", "~2,280", "Hotels, hospitals, hostels: the building block, side by side"],
  ], [0.10, 0.12, 0.17, 0.20, 0.17, 0.24], TW, 17),
  NOTE("Area = model TR ÷ 0.007 (quick rule). Hot water scaled from 570 L/hr per 5 TR; only the 5 TR figure is measured. †10 and 20 TR use industry nominal figures until Jivo publishes their specs. With Plan B, every site also takes its indoor units (about 15 per 20 TR), which raises the order per site."),
];

// ================================================================ PART D: hotels deep dive, GTM, risks, appendix
const partD = [
  H1("6. Hotels: the biggest prize, won in steps"),
  H2("The market is large and growing outside the metros"),
  B("About **214,900 branded keys** across about 2,400 hotels; about **14,200 branded rooms opened in 2025** (+5%); about **64,100 keys signed in 2025** across 586 hotels, growth led by Tier 2–4 cities (HVS ANAROCK)."),
  B("Large groups buy in volume: **IHCL** over 565 hotels and 57,000 keys; **Lemon Tree** 116 hotels and 10,661 keys."),
  B("**Order of magnitude, not a forecast:** at about 0.18 AVITORs per key, the rooms opening each year equal roughly **2,500 units** if every one used AVITOR."),
  B("Hot water in hotels goes mostly to **guest rooms, laundry and kitchen**; boilers often run on **diesel**; a premium Indian hotel (ITC Grand Chola) already runs a **heat pump for guest-room hot water**, so the idea is accepted."),
  B("**Competition:** VRF heat-recovery systems are sold to hotels. Our difference: **only water in guest rooms** (R134a stays sealed outside), one outdoor plant for chilled and hot water, standard proven parts."),
  H2("Use cases by hotel type"),
  table(["Hotel type", "Where AVITOR fits", "Scale", "Who decides"], [
    ["Boutique / heritage (20–40 keys)", "Whole hotel: rooms, kitchen, small spa", "About 4–7 units", "Owner, often with an architect"],
    ["Mid-size business hotel, Tier 2–4 (60–120 keys)", "Whole hotel; banquets on chilled water; laundry pre-heat", "About 11–22 units", "Owner-developer, brand technical team"],
    ["Full-service city / convention (150+ keys)", "Start with one block (spa, kitchen, laundry); whole plant at the next property or renovation", "1–2 units, then 27+", "Brand technical team, MEP consultant, chief engineer"],
    ["Resort (spread-out villas, pool, spa)", "One AVITOR per cluster or villa block; pool and spa", "Several mid-size units", "Owner, resort GM"],
  ], [0.26, 0.34, 0.17, 0.23], TW, 17),
  NOTE("Unit counts scaled from the 100-key example (~18 units); Jivo sizes every real hotel."),
  H2("The buying centre and what each person needs to hear"),
  table(["Role", "Their question", "Our answer"], [
    ["Owner / developer", "What does it cost me over ten years?", "One plant for cooling and hot water; up to 40% less power*; units added as the hotel grows"],
    ["Brand technical team", "Does it meet our standards at every hotel?", "One repeatable design; standard proven parts; the Legionella answer in writing"],
    ["MEP consultant", "Can I specify it safely?", "Seven models 3–20 TR; only water pipes indoors; Jivo’s sizing software; parallel units proven at a reference site"],
    ["Chief engineer", "What happens at 7 am if a unit trips?", "Safe mode; the other units keep running; app alerts; our team always ready; any trained technician can work on it"],
    ["General manager", "Will guests complain?", "Cool rooms and hot showers at the same time, every room"],
  ], [0.22, 0.30, 0.48], TW, 17),

  H1("7. Go to market in three waves, each unlocked by a gate"),
  table(["Wave", "Segments", "Why now", "Gate to the next wave"], [
    ["1. Prove (now)", "Spas, salons and gyms; villas and HNI homes; restaurants and kitchens", "Owner decides in weeks; films ready (salon, home keynote); low technical risk", "About 10 running sites with metered power, and 3 published case studies (suggested targets)"],
    ["2. Land hotels", "Hotel spa / kitchen / laundry blocks; boutique and Tier 2–4 mid-size hotels; then one brand standard", "Biggest, most repeatable prize; hotel film in production", "Legionella answer signed by Jivo engineering; one site running 5+ units together"],
    ["3. Scale", "Hospitals; hostels, campuses and defence; dairy, food and pharma; gated communities", "Large orders once references and engineering answers exist", "Tender-ready specification; service coverage outside the key cities"],
  ], [0.14, 0.30, 0.28, 0.28], TW, 17),
  H2("Metrics to track (monthly)"),
  B("**Pipeline by segment and scale** (small / mid / big), and **win rate** per segment."),
  B("**Units per site** and **indoor units per site** (Plan B attach)."),
  B("**Measured power saving per site** against the old system: the number that replaces “up to 40%*” in every big-site pitch."),
  B("**Time from first meeting to order**, by segment (tests our decision-speed hypotheses)."),
  B("**Uptime and service response** per site."),

  H1("8. What we need to believe, and how to test it"),
  table(["We need to believe", "How to test it (next 90 days)"], [
    ["Buyers pay for one system that does both, over split ACs plus geysers", "Quote 15–20 real Wave 1 sites; track wins and lost reasons"],
    ["Real sites show the saving our footnote promises", "Meter power at the first installs; publish before and after"],
    ["Several units run reliably side by side", "Run 5+ units together at one reference site; log alerts and safe-mode events"],
    ["There is an accepted answer for hot water held at 55 °C", "Jivo engineering: booster or periodic heat disinfection; write it up for consultants"],
    ["Our service promise holds as we grow", "Map technicians against the target cities before Wave 2"],
    ["Our scores and decision speeds are right", "About 20 conversations: 5 each with salon / spa owners, villa architects, restaurant chains, hotel chief engineers"],
  ], [0.45, 0.55], TW, 18),
  H2("Limits that shape the plan (say them first)"),
  B("**Hot water up to 55 °C:** no steam rooms, saunas, sterilisation or pasteurising; laundries and dishwashers get pre-heat."),
  B("**Chilled water down to 7 °C:** comfort and process pre-cooling, not cold rooms or milk chilling to 4 °C."),
  B("**20 TR is the largest unit:** big sites run several side by side."),
  B("**Existing VRF indoor units can’t be reused yet;** existing homes can feed their old geyser lines."),

  H1("9. Who we sell to (TG): roles and messages"),
  table(["Role", "What they care about", "AVITOR message"], [
    ["Owner / MD", "Return, running cost, long-term value", "One system, two outputs: up to 40% less power*"],
    ["Hotel GM / chief engineer", "Guest comfort, uptime, the 7–10 am shower peak", "Rooms cool and showers hot together; safe mode; phone alerts"],
    ["Facility / plant head", "Reliability, easy maintenance", "Units side by side; standard, proven parts"],
    ["MEP consultant", "Specification fit, sizing, efficiency", "Seven models, 3 to 20 TR; only water pipes indoors; Jivo sizes the system"],
    ["Architect / interior designer", "Clean facades and ceilings", "No split units on the facade; the AVITOR sits in a yard, terrace or shaft"],
    ["Developer / builder", "Saleable features, fast handover", "One quiet outdoor system: cooling and hot water for the whole home"],
    ["Homeowner (villas, HNI)", "Comfort, safety, a clean look", "Chilled bedrooms, hot showers, warm floors and pool; no gas inside the home"],
    ["Procurement", "Price, warranty, service", "Lifetime cost, not just unit price; 3-year warranty on the outdoor unit*"],
    ["Sustainability / energy manager", "Carbon and energy targets", "Heat that would be thrown away becomes hot water"],
  ], [0.24, 0.33, 0.43], TW, 18),
  B("**Buying triggers:** a new building in design (best time to shape the specification) · expansion or renovation · replacing a chiller, boiler or bank of geysers · rising fuel bills · a green-certification or energy audit · a new villa or full fit-out."),

  H1("Appendix A. The facts to use (and only these)"),
  table(["What", "AVITOR"], [
    ["Outputs", "Cool air down to 16 °C · chilled water at 7 °C · hot water up to 55 °C · warm air up to 30 °C in winter · warms floors and pools"],
    ["Hot water", "About 570 litres an hour from a 5 TR unit"],
    ["Savings", "Up to 40% less power* than a separate AC and water heater"],
    ["Range", "Seven models: 3, 5, 8, 10, 12, 16, 20 TR; several side by side; one large tank or several smaller (Jivo’s sizing software)"],
    ["Inside the building", "Only water. R134a stays sealed in the outdoor unit"],
    ["Peace of mind", "Safe mode, AVITOR app alerts, our team always ready; built from standard, proven parts, so any trained technician can work on it"],
    ["Warranty", "3-year warranty on the outdoor unit* (never “comprehensive”)"],
    ["Sizing", "8.75 TR per 1,000 sq ft; indoor units total 120–140% of the outdoor TR"],
  ], [0.22, 0.78], TW, 18),
  NOTE(FOOT40),
  H1("Appendix B. Method and sources"),
  P("**Method.** Answer first, then the supporting logic (the Minto pyramid); segments kept mutually exclusive; each segment scored on attractiveness and on ability to win (a GE / McKinsey-style prioritisation matrix), equal weights, 1–5. Scores are hypotheses to be tested, not data."),
  NOTE("Hotel market: HVS ANAROCK India Hospitality Industry Overview 2025 (hvs.com); Hindu BusinessLine, 5 May 2026, on HVS ANAROCK openings (lemontreehotels.com press); Hotelivate-Savills 2026 Indian Hospitality Trends report (hospitalitynet.org); Kotak Neo, India hospitality sector 2025 (IHCL, Lemon Tree keys). Hotel energy: WBCSD case study, ITC Rajputana; BW Hotelier, ITC Grand Chola; BNP / Watts and US EPA WaterSense at Work (hotel hot-water uses); Daikin hotel solutions. Legionella: UK HSE hot and cold water systems; IEA HPT Annex 46. Method: Minto pyramid (thinkinsights.net, managementconsulted.com, deckary.com); segment matrices (Umbrex targeting matrices; Springer, “The Targeting Decision”). AVITOR facts: Jivo register (CLAUDE.md, docs/CALCULATIONS.md, 9 Nov indoor-units report)."),
];


function footer(t) {
  return { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [
    new TextRun({ text: t + "   ·   ", color: GREY, size: 16 }), new TextRun({ children: [PageNumber.CURRENT], color: GREY, size: 16 })] })] }) };
}
const portrait = { page: { size: { width: PAGE_W, height: PAGE_H }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } };
const landscape = { page: { size: { width: PAGE_W, height: PAGE_H, orientation: PageOrientation.LANDSCAPE }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } };
const F = "AVITOR · TG and TMS v3 · Jivo Smart Climtech";

const out = process.argv[2] || "Avitor_TG_TMS_v3.docx";
const d = new Document({ creator: "Jivo Smart Climtech", styles, numbering, sections: [
  { properties: portrait, footers: footer(F), children: partA },
  { properties: landscape, footers: footer(F), children: partB },
  { properties: portrait, footers: footer(F), children: [...partC, ...partD] },
] });
Packer.toBuffer(d).then(b => { fs.writeFileSync(out, b); console.log("written", out); });
