import os, sys
S="/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad"; G=S+"/gallant"
sys.path.insert(0, G+"/print/cards"); import card as C
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import pymupdf
LOGOS={"seal":G+"/materials/08_brand/energy_saving/concepts/05_round_seal.png",
       "leaf":G+"/materials/08_brand/energy_saving/avitor_energy_saving_symbol.png"}
dev=[p for p in C.PEOPLE if p[0]=="Dev Waghela"][0]
orig=C.card
for kind,path in LOGOS.items():
    def card(c, ox, oy, person, path=path, kind=kind):
        orig(c, ox, oy, person)
        im=ImageReader(path); iw,ih=im.getSize()
        right=689*C.PX; qs=122*C.PX
        w=0.56 if kind=="seal" else 0.50; h=w*ih/iw
        cx=right-qs/2                                 # centred over the QR column
        top=C.H-0.62                                   # under the job title
        c.drawImage(im,(ox+cx-w/2)*C.IN,(oy+top-h)*C.IN,w*C.IN,h*C.IN,mask="auto")
    C.card=card
    out=f"{S}/ecocard/out_{kind}"; os.makedirs(out+"/preview",exist_ok=True)
    pw,ph=C.W+2*C.BLEED+0.5,C.H+2*C.BLEED+0.5; pdf=f"{out}/avitor_card_dev_energy_{kind}.pdf"
    c=canvas.Canvas(pdf,pagesize=(pw*C.IN,ph*C.IN)); ox,oy=C.page(c,dev,ph); c.save()
    doc=pymupdf.open(pdf); clip=pymupdf.Rect(ox*72,(ph-oy-C.H)*72,(ox+C.W)*72,(ph-oy)*72)
    doc[0].get_pixmap(dpi=600,clip=clip).save(f"{out}/avitor_card_dev_energy_{kind}.png"); print(pdf)
