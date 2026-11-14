"""Two AVITOR visiting cards with the Energy Saving logo beside the AVITOR wordmark (round seal; leaf symbol), one PDF."""
import os, sys
S="/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad"; G=S+"/gallant"
sys.path.insert(0, G+"/print/cards"); import card as C
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import pymupdf
LOGOS=[("seal",G+"/materials/08_brand/energy_saving/concepts/05_round_seal.png"),
       ("leaf",G+"/materials/08_brand/energy_saving/avitor_energy_saving_symbol.png")]
dev=[p for p in C.PEOPLE if p[0]=="Dev Waghela"][0]
orig=C.card; out=S+"/ecocard/both"; os.makedirs(out,exist_ok=True)
from reportlab.pdfgen.canvas import Canvas
lw=C.wordmark(Canvas(os.devnull),0,0,232*C.PX)          # wordmark height (in), at its card width
wx, wtop = 42*C.PX, 38*C.PX                             # wordmark left + top (in from the card top)
def make_card(path, kind):
    def card(c, ox, oy, person):
        orig(c, ox, oy, person)
        im=ImageReader(path); iw,ih=im.getSize()
        h=lw*(1.30 if kind=="seal" else 1.0); w=h*iw/ih  # seal a touch taller than the wordmark; the symbol matches its height
        gap=0.12; x=wx+232*C.PX+gap*1.6
        cy=C.H-wtop-lw/2                                 # centred on the wordmark's height
        c.setStrokeColor(C.K30); c.setLineWidth(0.35)    # hairline divider between the two marks
        c.line((ox+wx+232*C.PX+gap*0.8)*C.IN,(oy+cy-lw*0.55)*C.IN,(ox+wx+232*C.PX+gap*0.8)*C.IN,(oy+cy+lw*0.55)*C.IN)
        c.drawImage(im,(ox+x)*C.IN,(oy+cy-h/2)*C.IN,w*C.IN,h*C.IN,mask="auto")
    return card
pw,ph=C.W+2*C.BLEED+0.5,C.H+2*C.BLEED+0.5; pdf=f"{out}/avitor_cards_energy_saving_2.pdf"
c=canvas.Canvas(pdf,pagesize=(pw*C.IN,ph*C.IN)); c.setTitle("AVITOR cards: Energy Saving (seal, leaf)")
for kind,path in LOGOS:
    C.card=make_card(path,kind); ox,oy=C.page(c,dev,ph)
c.save(); doc=pymupdf.open(pdf); clip=pymupdf.Rect(ox*72,(ph-oy-C.H)*72,(ox+C.W)*72,(ph-oy)*72)
for k,(kind,_) in enumerate(LOGOS): doc[k].get_pixmap(dpi=600,clip=clip).save(f"{out}/card_{k+1}_{kind}.png")
print(pdf, doc.page_count)
