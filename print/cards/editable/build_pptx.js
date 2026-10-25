// Editable AVITOR visiting cards: one 3.5 x 2 in slide per person, every line a plain text box (Arial, so it opens the
// same anywhere). Logo, icons and each person's QR are images clipped from the print PDF. Layout numbers come from spec.json
// (python editable/spec.py), so this file and card.py stay in step.   node editable/build_pptx.js <out.pptx>
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const S = JSON.parse(fs.readFileSync(path.join(__dirname, "spec.json"), "utf8"));
const out = process.argv[2] || path.join(__dirname, "..", "out", "avitor_cards_editable.pptx");
const A = (f) => path.join(__dirname, "assets", f);
const FONT = "Arial";
const ASC = 0.905;                                   // Arial ascent (em): baseline = box top + ascent with zero margins
const pt = (p) => p / 72;

const pres = new pptxgen();
pres.defineLayout({ name: "CARD", width: S.card.w, height: S.card.h });
pres.layout = "CARD";
pres.title = "AVITOR visiting cards";
pres.author = "Jivo Smart Climtech Solutions";

function line(slide, text, o) {                      // one line placed by its baseline (inches from the card top)
  const size = o.size;
  const y = o.base - pt(size) * ASC;
  const w = o.w || 2.3;
  const x = o.align === "right" ? o.x - w : o.x;
  slide.addText(text, { x, y, w, h: pt(size) * 1.25, fontFace: FONT, fontSize: size, bold: !!o.bold, color: o.color || "000000",
    align: o.align || "left", valign: "top", margin: 0, charSpacing: o.cs || 0, isTextBox: true, objectName: o.name, fit: "none", wrap: false });
}

function block(slide, lines, o) {                    // several lines with a fixed step, one editable box
  const size = o.size;
  const lead = pt(o.step) ? o.step : 0;
  const y = o.base - pt(size) * ASC;
  slide.addText(lines.map((t, i) => ({ text: t, options: { breakLine: i < lines.length - 1, ...(o.runs ? o.runs[i] : {}) } })),
    { x: o.x, y, w: o.w, h: o.step * (lines.length - 1) + pt(size) * 1.3, fontFace: FONT, fontSize: size, color: o.color || "000000",
      align: o.align || "left", valign: "top", margin: 0, lineSpacing: o.step * 72, isTextBox: true, objectName: o.name, fit: "none" });
}

for (const p of S.people) {
  const s = pres.addSlide();
  s.background = { color: "FFFFFF" };
  s.addImage({ path: A(S.logo.file), x: S.logo.x, y: S.logo.y, w: S.logo.w, h: S.logo.h, altText: "AVITOR Smart Hydronic System", objectName: "Logo" });
  S.icons.forEach((ic, k) => s.addImage({ path: A(ic.file), x: ic.x, y: ic.y, w: ic.w, h: ic.h, altText: ["Phone", "Email", "Website", "Address"][k], objectName: "Icon " + (k + 1) }));
  s.addImage({ path: A(p.qr), x: S.qr.x, y: S.qr.y, w: S.qr.w, h: S.qr.h, altText: "QR code: " + p.url, objectName: "QR" });
  const R = S.x.right, T = S.x.text, B = S.base, Z = S.type;
  line(s, p.name, { x: R, base: B.name, size: Z.name, bold: true, align: "right", w: 2.0, name: "Name" });
  block(s, p.title, { x: R - 2.0, w: 2.0, base: B.title, step: B.titleStep, size: Z.title, color: "737373", align: "right", name: "Title" });
  line(s, p.phone, { x: T, base: B.rows[0], size: Z.row, name: "Phone" });
  line(s, p.email, { x: T, base: B.rows[1], size: Z.row, name: "Email" });
  line(s, p.web, { x: T, base: B.rows[2], size: Z.row, name: "Website" });
  const tel = "Tel No.: " + S.office.filter((n) => n !== p.phone).join(" | ");
  const addr = [S.company, ...S.address, tel];
  block(s, addr, { x: T, w: S.qr.x - T - 0.05, base: B.company, step: B.addrStep, size: Z.addr, color: "262626", name: "Company and address",
    runs: addr.map((_, i) => (i === 0 ? { fontSize: Z.company, color: "000000", charSpacing: 0.3 } : i === addr.length - 1 ? { color: "000000" } : {})) });
}

pres.writeFile({ fileName: out }).then((f) => console.log("->", f));
