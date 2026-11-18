"""Build deliver/AVITOR_visiting_cards_final.zip from out/ (run card.py and editable/ first).  python package.py"""
import os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import card as C
import pymupdf

REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
NAME = "AVITOR_visiting_cards_final"
root = os.path.join(REPO, "deliver", NAME); out = os.path.join(HERE, "out")
shutil.rmtree(root, ignore_errors=True)
p1, p2, p3 = (os.path.join(root, d) for d in ("01_Print_PDF", "02_CorelDRAW", "03_Preview"))
for d in (p1, p2, p3): os.makedirs(d)
doc = pymupdf.open(os.path.join(out, "avitor_cards_all.pdf")); assert doc.page_count == len(C.PEOPLE)
prev = sorted(os.listdir(os.path.join(out, "preview"))); assert len(prev) == len(C.PEOPLE)
for k, (n, _, _) in enumerate(C.PEOPLE):
    base = f"{k + 1:02d}_{n.replace(' ', '_')}"
    one = pymupdf.open(); one.insert_pdf(doc, from_page=k, to_page=k); one.save(os.path.join(p1, base + ".pdf"))
    d = os.path.join(p2, base); os.makedirs(d); shutil.copy(os.path.join(p1, base + ".pdf"), d)
    subprocess.run(["pdftocairo", "-eps", os.path.join(p1, base + ".pdf"), os.path.join(d, base + ".eps")], check=True)
    open(os.path.join(d, base + "_curves.svg"), "w").write(one[0].get_svg_image(text_as_path=True))
    shutil.copy(os.path.join(out, "preview", prev[k]), os.path.join(p3, base + ".png"))
shutil.copy(os.path.join(out, "avitor_cards_all.pdf"), os.path.join(root, "00_all_cards.pdf"))
shutil.copy(os.path.join(out, "avitor_cards_editable.pptx"), os.path.join(root, "00_all_cards_editable.pptx"))
open(os.path.join(root, "README.txt"), "w").write(f"""AVITOR visiting cards: final (18 Nov 2026), {len(C.PEOPLE)} people, one file per card.
Changes from 16 Nov: all content 15% larger (card size unchanged); Vasant Chheda added as Chief Mentor.

00_all_cards.pdf            All cards in one PDF, one card per page.
00_all_cards_editable.pptx  Editable version (PowerPoint).

01_Print_PDF/
  One print-ready PDF per person. Card 3.5 x 2 in (88.9 x 50.8 mm), 0.125 in bleed, crop marks,
  CMYK, vector, fonts embedded. Send these straight to the printer.

02_CorelDRAW/ (one folder per person)
  <name>.pdf          Open it in CorelDRAW (File > Open). Best choice: keeps CMYK and the exact layout.
  <name>.eps          The same artwork as EPS (File > Import).
  <name>_curves.svg   All text converted to curves, so no font is needed or substituted. Note: SVG colours are RGB.
  To get a .cdr: open the PDF in CorelDRAW, then File > Save As > CDR (one step).

03_Preview/  PNG preview of each card (600 dpi).

A native .cdr file can't be generated outside CorelDRAW (closed format). CorelDRAW opens the PDF and EPS here directly.
Fonts used: Inter (OFL), plus the AVITOR wordmark as vector artwork.
""")
z = os.path.join(REPO, "deliver", NAME + ".zip")
if os.path.exists(z): os.remove(z)
subprocess.run(["zip", "-qr", NAME + ".zip", NAME], cwd=os.path.join(REPO, "deliver"), check=True)
shutil.rmtree(root)
print("->", z, os.path.getsize(z) // 1024, "KB")
