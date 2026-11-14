import re, glob, os
from PIL import Image, ImageDraw, ImageFont
S="/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad"; G=S+"/gallant"; O=os.path.dirname(os.path.abspath(__file__))
import os; os.makedirs(O,exist_ok=True)
svg=open(G+"/materials/08_brand/logos_black/AVITOR-symbol-black.svg").read()
vx,vy,vw,vh=[float(v) for v in re.search(r'viewBox="([^"]+)"',svg).group(1).split()]
parts={g:(d,f) for g,d,f in re.findall(r'<g id="([^"]+)"><path d="([^"]+)" fill="(#[0-9A-Fa-f]+)"',svg)}
DEEP, FRESH, LEAF = "#0B7A3B", "#3DBA4E", "#7ED957"
# a leaf in the Λ's counter (the inner triangle: apex ~(627,454), base ~(387..866, 874)); tip up, stem down
cx, top, bot, half = 627.0, 560.0, 862.0, 92.0
leaf = (f"M{cx},{top} C{cx+half*1.55},{top+95} {cx+half*1.1},{bot-70} {cx},{bot} "
        f"C{cx-half*1.1},{bot-70} {cx-half*1.55},{top+95} {cx},{top} Z")
rib = f"M{cx},{top+38} L{cx},{bot-6}"
veins = " ".join(f"M{cx},{y} L{cx+s*half*0.62},{y-48}" for y in (690,760,830) for s in (-1,1))
fill={"mark":DEEP,"bar-red":FRESH,"bar-blue":DEEP}
body="".join(f'<path d="{parts[g][0]}" fill="{fill[g]}" fill-rule="evenodd"/>' for g in ("mark","bar-red","bar-blue"))
body+=f'<path d="{leaf}" fill="{LEAF}"/><path d="{rib} {veins}" stroke="#FFFFFF" stroke-width="9" stroke-linecap="round" fill="none"/>'
open(O+"/avitor_energy_saving_symbol.svg","w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx} {vy} {vw} {vh}" width="{vw:.0f}" height="{vh:.0f}">{body}</svg>')
# raster: polygons from the brand paths + a sampled leaf
def bez(p0,p1,p2,p3,n=40):
    return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t**2*c+t**3*d for a,b,c,d in zip(p0,p1,p2,p3)) for t in [i/n for i in range(n+1)]]
def sym(scale, rib_col=(255,255,255,255)):
    im=Image.new("RGBA",(int(vw*scale),int(vh*scale))); d=ImageDraw.Draw(im)
    T=lambda x,y:((x-vx)*scale,(y-vy)*scale)
    for g in ("mark","bar-red","bar-blue"):
        pts=[T(float(a),float(b)) for a,b in re.findall(r'([\d.]+),([\d.]+)',parts[g][0])]
        d.polygon(pts,fill=fill[g])
    L=bez((cx,top),(cx+half*1.55,top+95),(cx+half*1.1,bot-70),(cx,bot))+bez((cx,bot),(cx-half*1.1,bot-70),(cx-half*1.55,top+95),(cx,top))
    d.polygon([T(*p) for p in L],fill=LEAF)
    w=max(2,int(9*scale)); d.line([T(cx,top+38),T(cx,bot-6)],fill=rib_col,width=w)
    for y in (690,760,830):
        for s in (-1,1): d.line([T(cx,y),T(cx+s*half*0.62,y-48)],fill=rib_col,width=w)
    return im
sym(2.0).save(O+"/avitor_energy_saving_symbol.png")
def font(n,s): return ImageFont.truetype(glob.glob(f"{S}/fonts/x/**/{n}.otf",recursive=True)[0],s)
for name,bg,ink,sub in (("light",(255,255,255,0),(18,40,26),(11,122,59)),("dark",(10,24,16,255),(240,250,242),(126,217,87))):
    W,H=1800,640; im=Image.new("RGBA",(W,H),bg); s=sym(0.62); im.alpha_composite(s,(70,(H-s.height)//2)); d=ImageDraw.Draw(im)
    x=70+s.width+60
    d.text((x,170),"ENERGY",font=font("ClashGrotesk-Medium",150),fill=ink)
    d.text((x,320),"SAVING",font=font("ClashGrotesk-Medium",150),fill=ink)
    d.text((x+4,486),"BY AVITOR  ·  SMART HYDRONIC SYSTEM",font=font("GeneralSans-Semibold",34),fill=sub)
    im.save(O+f"/avitor_energy_saving_lockup_{name}.png")
# round badge (stickers, packaging): symbol in a green ring
B=1200; im=Image.new("RGBA",(B,B)); d=ImageDraw.Draw(im)
d.ellipse([20,20,B-20,B-20],fill=(255,255,255,255),outline=DEEP,width=34); d.ellipse([78,78,B-78,B-78],outline=FRESH,width=6)
s=sym(0.80); im.alpha_composite(s,((B-s.width)//2,205))
f=font("ClashGrotesk-Medium",104); t="ENERGY SAVING"; d.text(((B-f.getlength(t))/2,800),t,font=f,fill=DEEP)
f2=font("GeneralSans-Semibold",40); t2="BY AVITOR"; d.text(((B-f2.getlength(t2))/2,935),t2,font=f2,fill=(60,120,80))
im.save(O+"/avitor_energy_saving_badge.png")
print(os.listdir(O))
