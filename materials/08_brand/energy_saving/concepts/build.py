import re, glob, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S="/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad"; G=S+"/gallant"; O=S+"/eco10/out"
svg=open(G+"/materials/08_brand/logos_black/AVITOR-symbol-black.svg").read()
vx,vy,vw,vh=[float(v) for v in re.search(r'viewBox="([^"]+)"',svg).group(1).split()]
P={g:[(float(a),float(b)) for a,b in re.findall(r'([\d.]+),([\d.]+)',d)] for g,d in re.findall(r'<g id="([^"]+)"><path d="([^"]+)"',svg)}
D=(11,122,59); F=(61,186,78); L=(126,217,87); M=(26,92,52); W_=(255,255,255); INK=(16,36,24); PALE=(232,246,234)
def font(n,s): return ImageFont.truetype(glob.glob(f"{S}/fonts/x/**/{n}.otf",recursive=True)[0],s)
def T(p,x,y,s): return (x+(p[0]-vx)*s, y+(p[1]-vy)*s)
def mark(d,x,y,w,col=D,bars=(F,D),bar=True):
    s=w/vw; d.polygon([T(p,x,y,s) for p in P["mark"]],fill=col)
    if bar:
        d.polygon([T(p,x,y,s) for p in P["bar-red"]],fill=bars[0]); d.polygon([T(p,x,y,s) for p in P["bar-blue"]],fill=bars[1])
    return s
def C(x,y,s): return T((x,y),0,0,1)  # unused
def at(x,y,s,ox,oy): return (ox+(x-vx)*s, oy+(y-vy)*s)
def bez(p0,p1,p2,p3,n=40): return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t**2*c+t**3*e for a,b,c,e in zip(p0,p1,p2,p3)) for t in [i/n for i in range(n+1)]]
def leaf(d,cx,top,bot,half,col,rib=W_,w=6,ang=0):
    pts=bez((cx,top),(cx+half*1.55,top+(bot-top)*.31),(cx+half*1.1,bot-(bot-top)*.23),(cx,bot))+bez((cx,bot),(cx-half*1.1,bot-(bot-top)*.23),(cx-half*1.55,top+(bot-top)*.31),(cx,top))
    if ang:
        c,s_=math.cos(ang),math.sin(ang); pts=[(cx+(px-cx)*c-(py-bot)*s_, bot+(px-cx)*s_+(py-bot)*c) for px,py in pts]
    d.polygon(pts,fill=col)
    if rib and not ang: d.line([(cx,top+(bot-top)*.13),(cx,bot-2)],fill=rib,width=w)
def text_c(d,y,s,f,col,W=1000): d.text(((W-f.getlength(s))/2,y),s,font=f,fill=col)
def canvas(bg=W_): im=Image.new("RGB",(1000,1000),bg); return im,ImageDraw.Draw(im)
H1=font("ClashGrotesk-Medium",86); H2=font("GeneralSans-Semibold",34); H3=font("ClashGrotesk-Medium",58)
out=[]
# 01 Leaf in the counter (the first one, refined)
im,d=canvas(); s=mark(d,240,150,520); cx,yb=240+(627-vx)*s,150+(874-vy)*s
leaf(d,cx,150+(560-vy)*s,yb-6,92*s,L,w=7); text_c(d,720,"ENERGY SAVING",H1,D); text_c(d,830,"BY AVITOR",H2,F); out.append((im,"01_leaf_in_the_symbol"))
# 02 Leaf-shaped symbol: the Λ drawn as one leaf, its midrib up the middle
im,d=canvas(); leaf(d,500,110,700,190,D,rib=None); d2=ImageDraw.Draw(im)
s=320/vw; ox,oy=500-(627-vx)*s,330-(316-vy)*s
d2.polygon([T(p,ox,oy,s) for p in P["mark"]],fill=W_)
d2.line([(500,690),(500,860)],fill=M,width=14)
text_c(d,880,"ENERGY SAVING",H3,D); out.append((im,"02_symbol_inside_a_leaf"))
# 03 Savings arrow: a down arrow in the counter (less energy in)
im,d=canvas(); s=mark(d,240,150,520); cx=240+(627-vx)*s; t=150+(560-vy)*s; b=150+(860-vy)*s
d.rectangle([cx-26,t,cx+26,b-80],fill=L); d.polygon([(cx-80,b-90),(cx+80,b-90),(cx,b)],fill=L)
text_c(d,720,"ENERGY SAVING",H1,D); text_c(d,830,"LESS POWER. SAME COMFORT.",H2,F); out.append((im,"03_down_arrow"))
# 04 Energy bolt in the counter
im,d=canvas(); s=mark(d,240,150,520); cx=240+(627-vx)*s; t=150+(540-vy)*s; b=150+(865-vy)*s; h=b-t
d.polygon([(cx+30,t),(cx-60,t+h*.58),(cx-2,t+h*.58),(cx-34,b),(cx+66,t+h*.40),(cx+6,t+h*.40)],fill=L)
text_c(d,720,"ENERGY SAVING",H1,D); text_c(d,830,"BY AVITOR",H2,F); out.append((im,"04_energy_bolt"))
# 05 Circular seal with ring text
im,d=canvas(); d.ellipse([60,60,940,940],fill=D); d.ellipse([170,170,830,830],fill=W_)
mw=400; s_=mw/vw; mx0=min(p[0] for g in P for p in P[g]); mx1=max(p[0] for g in P for p in P[g]); my0=min(p[1] for g in P for p in P[g]); my1=max(p[1] for g in P for p in P[g])
ox=500-((mx0+mx1)/2-vx)*s_; oy=500-((my0+my1)/2-vy)*s_                # the symbol's bounds centred exactly in the ring
s=mark(d,ox,oy,mw); cx=ox+(627-vx)*s; leaf(d,cx,oy+(575-vy)*s,oy+(868-vy)*s,70*s,L,w=5)
fr=font("GeneralSans-Semibold",44); R=388
def arc(txt, centre, top):              # text centred on an arc, upright: clockwise across the top, anticlockwise along the bottom
    step=math.radians(7.0); n=len(txt)
    for i,ch in enumerate(txt):
        a=math.radians(centre)+((i-(n-1)/2)*step if top else -(i-(n-1)/2)*step)
        g=Image.new("RGBA",(80,80)); ImageDraw.Draw(g).text((40,40),ch,font=fr,fill=W_,anchor="mm")
        g=g.rotate(-math.degrees(a)-90 if top else -math.degrees(a)+90,resample=Image.BICUBIC)
        im.paste(g,(int(500+R*math.cos(a)-40),int(500+R*math.sin(a)-40)),g)
arc("ENERGY SAVING",-90,True); arc("SMART HYDRONIC SYSTEM",90,False)
for a in (0,180): x_,y_=500+R*math.cos(math.radians(a)),500+R*math.sin(math.radians(a)); d.ellipse([x_-9,y_-9,x_+9,y_+9],fill=W_)
out.append((im,"05_round_seal"))
# 06 Energy-label rating bars (the familiar appliance label), the Λ on the top bar
im,d=canvas(PALE); cols=[(0,140,70),(60,170,70),(140,200,70),(200,220,80)]
for i,c in enumerate(cols):
    y=330+i*112; w_=430+i*90; d.rectangle([150,y,150+w_,y+88],fill=c); d.polygon([(150+w_,y),(150+w_+44,y+44),(150+w_,y+88)],fill=c)
mark(d,170,150,190,col=D); d.text((390,180),"ENERGY",font=H1,fill=INK); d.text((392,260-10),"",font=H2,fill=INK)
d.text((175,345),"SAVING",font=font("ClashGrotesk-Medium",64),fill=W_); text_c(d,820,"BY AVITOR  ·  SMART HYDRONIC SYSTEM",H2,M)
out.append((im,"06_energy_label_bars"))
# 07 Battery: the Λ inside a battery, charge in green
im,d=canvas(); d.rounded_rectangle([170,250,780,620],40,outline=D,width=26); d.rounded_rectangle([780,370,830,500],12,fill=D)
for i in range(3): d.rounded_rectangle([210+i*130,290,320+i*130,580],16,fill=[F,F,L][i])
mark(d,600,300,150,col=D,bar=False); text_c(d,700,"ENERGY SAVING",H1,D); text_c(d,810,"BY AVITOR",H2,F); out.append((im,"07_battery"))
# 08 Sprout: a leaf pair growing from the Λ apex
im,d=canvas(); s=mark(d,250,260,500); ax=250+(627-vx)*s; ay=260+(316-vy)*s
d.line([(ax,ay),(ax,ay-120)],fill=M,width=12); leaf(d,ax+8,ay-210,ay-110,40,L,rib=None,ang=0.9); leaf(d,ax-8,ay-190,ay-100,34,F,rib=None,ang=-0.9)
text_c(d,740,"ENERGY SAVING",H1,D); text_c(d,850,"BY AVITOR",H2,F); out.append((im,"08_sprout_from_the_apex"))
# 09 Reverse: white Λ on a solid green square tile (app icon / sticker)
im,d=canvas(); d.rounded_rectangle([140,90,860,810],120,fill=D); s=mark(d,250,200,500,col=W_,bars=(L,F))
cx=250+(627-vx)*s; leaf(d,cx,200+(575-vy)*s,200+(868-vy)*s,80*s,L,rib=D,w=6); text_c(d,860,"ENERGY SAVING",H3,D); out.append((im,"09_green_tile"))
# 10 Hot water + leaf: a drop in the counter with a leaf (hydronic, eco)
im,d=canvas(); s=mark(d,240,150,520); cx=240+(627-vx)*s; t=150+(545-vy)*s; b=150+(865-vy)*s; r=(b-t)*.36
d.polygon([(cx,t)]+[(cx+r*math.cos(a),b-r+r*math.sin(a)) for a in [math.radians(-30+k*6) for k in range(41)]],fill=F)
leaf(d,cx,b-r*1.25,b-r*.15,r*.33,W_,rib=None)
text_c(d,720,"ENERGY SAVING",H1,D); text_c(d,830,"HOT WATER FROM SAVED HEAT",H2,F); out.append((im,"10_water_drop_and_leaf"))
for im,n in out: im.save(f"{O}/{n}.png")
sheet=Image.new("RGB",(5*400,2*430),(236,236,232)); dd=ImageDraw.Draw(sheet)
for i,(im,n) in enumerate(out):
    x,y=(i%5)*400,(i//5)*430; sheet.paste(im.resize((380,380)),(x+10,y+10)); dd.text((x+14,y+396),n.replace("_"," "),font=font("GeneralSans-Medium",20),fill=(40,40,40))
sheet.save(S+"/eco10/AVITOR_energy_saving_10_logos_sheet.png"); print(len(out))
