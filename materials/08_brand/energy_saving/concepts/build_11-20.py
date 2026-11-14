import math, random
S="/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad"
src=open(S+"/eco10/make.py").read(); exec(src[:src.index("out=[]")])        # same symbol + helpers as the first ten
from PIL import ImageFont
O=S+"/eco20/out"
MONO=lambda s: ImageFont.truetype("/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf",s)
MONOR=lambda s: ImageFont.truetype("/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf",s)
BLK=(12,12,12); ACID=(150,240,90); PAPER=(242,240,232); out=[]
# 11 Brutalist stack: huge black type, the Λ as a green block bleeding off the edge, hard rules, mono labels
im,d=canvas(PAPER); f=font("CabinetGrotesk-Black",210)
d.text((40,40),"ENERGY",font=f,fill=BLK); d.text((40,250),"SAVING",font=f,fill=BLK)
d.rectangle([40,505,960,521],fill=BLK); mark(d,430,560,700,col=D,bars=(ACID,D))
d.text((40,560),"AVITOR",font=MONO(46),fill=BLK); d.text((40,620),"ES—01",font=MONOR(34),fill=BLK)
d.text((40,900),"SMART HYDRONIC SYSTEM",font=MONOR(28),fill=BLK); out.append((im,"11_brutalist_stack"))
# 12 Swiss grid tag: four cells, hairline grid, mono data
im,d=canvas(W_); d.rectangle([60,60,940,940],outline=BLK,width=8); d.line([(500,60),(500,940)],fill=BLK,width=8); d.line([(60,500),(940,500)],fill=BLK,width=8)
mark(d,110,140,340,col=D); d.text((535,130),"ENERGY",font=font("CabinetGrotesk-Black",92),fill=BLK); d.text((535,250),"SAVING",font=font("CabinetGrotesk-Black",92),fill=D)
d.text((110,560),"SOURCE",font=MONOR(30),fill=BLK); d.text((110,610),"HEAT\nRECOVERY",font=MONO(64),fill=BLK,spacing=6)
d.rectangle([500,500,940,940],fill=D); d.text((550,560),"BY",font=MONOR(30),fill=W_); d.text((550,610),"AVITOR",font=MONO(80),fill=W_)
out.append((im,"12_swiss_grid_tag"))
# 13 Oversized crop: acid-green Λ filling the tile, tiny mono caption (editorial poster mark)
im,d=canvas(BLK); mark(d,-260,40,1500,col=ACID,bars=(ACID,(90,200,70)))
d.text((50,50),"ENERGY SAVING",font=MONO(40),fill=W_); d.text((50,100),"— AVITOR",font=MONOR(34),fill=W_)
d.text((560,50),"Nº 01",font=MONOR(30),fill=W_); d.text((560,95),"HEAT IS NOT WASTE",font=MONOR(30),fill=W_); out.append((im,"13_oversized_crop"))
# 14 Rubber stamp: rotated, double border, ink texture
st=Image.new("RGBA",(900,560)); sd=ImageDraw.Draw(st); ink=D
sd.rectangle([10,10,890,550],outline=ink,width=16); sd.rectangle([40,40,860,520],outline=ink,width=5)
sd.text((450,120),"CERTIFIED",font=MONO(56),fill=ink,anchor="mm"); mark(sd,370,165,160,col=ink,bars=(ink,ink))
sd.text((450,390),"ENERGY SAVING",font=font("CabinetGrotesk-Black",92),fill=ink,anchor="mm"); sd.text((450,475),"AVITOR · HYDRONIC",font=MONOR(34),fill=ink,anchor="mm")
random.seed(3); px=st.load()
for _ in range(26000):
    x,y=random.randrange(900),random.randrange(560)
    if px[x,y][3]: px[x,y]=(0,0,0,0)
st=st.rotate(-8,resample=Image.BICUBIC,expand=True); im,d=canvas(PAPER); im.paste(st,((1000-st.width)//2,(1000-st.height)//2),st); out.append((im,"14_rubber_stamp"))
# 15 Spec label: shipping-label brutalism, bars, data fields
im,d=canvas(W_); d.rectangle([80,80,920,920],outline=BLK,width=10)
d.rectangle([80,80,920,300],fill=BLK); d.text((120,110),"ENERGY",font=font("CabinetGrotesk-Black",96),fill=W_); d.text((120,195),"SAVING",font=font("CabinetGrotesk-Black",96),fill=ACID)
mark(d,700,120,180,col=W_,bars=(ACID,(90,200,70)))
rows=[("SYSTEM","SMART HYDRONIC"),("PRINCIPLE","HEAT RECOVERY"),("OUTPUT","COOL AIR + HOT WATER"),("MAKER","AVITOR")]
for i,(k,v) in enumerate(rows):
    y=330+i*95; d.text((120,y),k,font=MONOR(28),fill=BLK); d.text((420,y),v,font=MONO(34),fill=BLK); d.line([(80,y+75),(920,y+75)],fill=BLK,width=3)
random.seed(7); x=120
while x<880:
    w=random.choice((4,4,8,12)); d.rectangle([x,725,x+w,880],fill=BLK); x+=w+random.choice((4,6,8))
out.append((im,"15_spec_label"))
# 16 Wordmark: the A of SAVING is the Λ symbol
im,d=canvas(W_); f=font("CabinetGrotesk-Black",190); y=380
d.text((70,170),"ENERGY",font=f,fill=BLK)
xs=70; d.text((xs,y),"S",font=f,fill=BLK); xs+=f.getlength("S")+6
s=mark(d,xs-4,y+28,190,col=D,bars=(F,D)); xs+=184
d.text((xs,y),"VING",font=f,fill=BLK); d.text((76,640),"BY AVITOR — SMART HYDRONIC SYSTEM",font=MONOR(30),fill=D); out.append((im,"16_symbol_as_the_A"))
# 17 Monoline: the Λ and a leaf in one thin green line (quiet, editorial)
im,d=canvas(PAPER); s=560/vw; pts=[T(p,220,170,s) for p in P["mark"]]
d.line(pts+[pts[0]],fill=D,width=9,joint="curve"); cx=220+(627-vx)*s
lp=bez((cx,170+(570-vy)*s),(cx+120,170+(650-vy)*s),(cx+90,170+(820-vy)*s),(cx,170+(868-vy)*s))+bez((cx,170+(868-vy)*s),(cx-90,170+(820-vy)*s),(cx-120,170+(650-vy)*s),(cx,170+(570-vy)*s))
d.line(lp,fill=F,width=9,joint="curve"); d.line([(cx,170+(600-vy)*s),(cx,170+(868-vy)*s)],fill=F,width=6)
text_c(d,760,"Energy, saved.",font("Gambetta-MediumItalic",92),BLK); text_c(d,880,"AVITOR",MONOR(30),D); out.append((im,"17_monoline_serif"))
# 18 Editorial cover: serif headline, rule, small symbol (magazine masthead feel)
im,d=canvas(PAPER); d.text((70,70),"Nº 01",font=MONOR(30),fill=BLK); d.text((70,100+10),"",font=MONOR(30),fill=BLK)
d.line([(70,130),(930,130)],fill=BLK,width=4); d.text((70,170),"The heat",font=font("Zodiak-Bold",150) if glob.glob(f"{S}/fonts/x/**/Zodiak-Bold.otf",recursive=True) else font("Gambetta-Bold",150),fill=BLK)
d.text((70,330),"stays.",font=font("Gambetta-BoldItalic",150),fill=D); d.line([(70,540),(930,540)],fill=BLK,width=4)
mark(d,70,600,300,col=D); d.text((420,620),"ENERGY\nSAVING",font=font("CabinetGrotesk-Black",100),fill=BLK,spacing=-8)
d.text((420,850),"BY AVITOR",font=MONOR(30),fill=D); out.append((im,"18_editorial_cover"))
# 19 Minus: a giant minus sign and kWh, the Λ as the signature
im,d=canvas(ACID); f=font("CabinetGrotesk-Black",360); d.text((40,120),"−kWh",font=f,fill=BLK)
d.rectangle([40,560,960,576],fill=BLK); mark(d,40,640,260,col=BLK,bars=(BLK,BLK)); d.text((360,660),"ENERGY\nSAVING",font=font("CabinetGrotesk-Black",96),fill=BLK,spacing=-4)
d.text((360,880),"AVITOR",font=MONO(34),fill=BLK); out.append((im,"19_minus_kwh"))
# 20 Pattern: a field of grey Λs, one in green ("the one that saves")
im,d=canvas(W_)
for r in range(5):
    for c in range(6):
        x,y=70+c*145,70+r*125; mark(d,x,y,120,col=(214,214,210),bars=((214,214,210),(214,214,210)))
mark(d,70+3*145,70+2*125,120,col=D)
d.rectangle([0,700,1000,1000],fill=BLK); d.text((70,740),"ENERGY SAVING",font=font("CabinetGrotesk-Black",110),fill=W_); d.text((74,890),"ONE MACHINE. TWO JOBS. — AVITOR",font=MONOR(30),fill=ACID)
out.append((im,"20_pattern_one_green"))
for im,n in out: im.save(f"{O}/{n}.png")
sheet=Image.new("RGB",(5*400,2*430),(236,236,232)); dd=ImageDraw.Draw(sheet)
for i,(im,n) in enumerate(out):
    x,y=(i%5)*400,(i//5)*430; sheet.paste(im.resize((380,380)),(x+10,y+10)); dd.text((x+14,y+396),n.replace("_"," "),font=font("GeneralSans-Medium",20),fill=(40,40,40))
sheet.save(S+"/eco20/AVITOR_energy_saving_11-20_sheet.png"); print(len(out))
