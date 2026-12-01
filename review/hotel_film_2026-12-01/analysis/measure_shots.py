"""Per video: cut detection, shot lengths, median motion per shot, loudness (EBU R128), silence, and a sheet of every
shot's middle frame.   python3 measure_shots.py <video.mp4> <tag>   ->  <tag>_shots.json, <tag>_shots.jpg"""
import subprocess, sys, json, numpy as np, os, tempfile
from PIL import Image, ImageDraw, ImageFont
V = sys.argv[1]; tag = sys.argv[2]
W, H = 256, 144
dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",V]))
fps = 10
raw = subprocess.run(["ffmpeg","-v","error","-i",V,"-vf",f"fps={fps},scale={W}:{H},format=gray","-f","rawvideo","-"],capture_output=True).stdout
a = np.frombuffer(raw,np.uint8); n=len(a)//(W*H); a=a[:n*W*H].reshape(n,H,W).astype(np.float32)
# cut detection: histogram distance between consecutive frames
def hist(f): h,_=np.histogram(f,bins=32,range=(0,256)); return h/h.sum()
hs=np.array([hist(f) for f in a]); hd=np.abs(np.diff(hs,axis=0)).sum(1)
md=np.abs(np.diff(a,axis=0)).mean(axis=(1,2))
cuts=[0]
for i,(h,m) in enumerate(zip(hd,md)):
    t=(i+1)/fps
    if (h>0.35 or m>28) and t-cuts[-1]/fps>0.6: cuts.append(i+1)
cuts.append(n)
shots=[]
for s,e in zip(cuts[:-1],cuts[1:]):
    seg=md[s:e-1] if e-1>s else np.array([0.0])
    # crossfade frames inflate; use median
    shots.append({"start":round(s/fps,2),"end":round(e/fps,2),"len":round((e-s)/fps,2),"motion":round(float(np.median(seg)),2)})
# audio
r=subprocess.run(["ffmpeg","-v","info","-i",V,"-af","ebur128=framelog=quiet,silencedetect=n=-38dB:d=0.35","-f","null","-"],capture_output=True,text=True).stderr
import re
I=re.findall(r"I:\s+(-?[\d.]+) LUFS",r); LRA=re.findall(r"LRA:\s+([\d.]+) LU",r)
sil=sum(float(x) for x in re.findall(r"silence_duration: ([\d.]+)",r))
out={"video":os.path.basename(V),"dur":round(dur,1),"shots":len(shots),"avg_shot":round(dur/len(shots),2),
     "median_motion":round(float(np.median([s['motion'] for s in shots])),2),"LUFS":I[-1] if I else None,"LRA":LRA[-1] if LRA else None,
     "silence_s":round(sil,1),"shot_list":shots}
json.dump(out,open(f"{tag}_shots.json","w"),indent=1)
# contact sheet: middle frame of every shot, labelled
th=[]
for i,s in enumerate(shots):
    t=(s["start"]+s["end"])/2
    p=os.path.join(tempfile.gettempdir(),"_shot_frame.jpg")
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i",V,"-frames:v","1","-vf","scale=480:-1",p])
    im=Image.open(p).convert("RGB"); d=ImageDraw.Draw(im)
    lab=f"{i+1:02d}  {s['start']:.1f}s  {s['len']:.1f}s  m{s['motion']}"
    d.rectangle([0,0,im.width,22],fill=(0,0,0)); d.text((6,4),lab,fill=(255,255,0),font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",15))
    th.append(im)
cols=6; rows=-(-len(th)//cols); tw,thh=th[0].size
sheet=Image.new("RGB",(cols*tw,rows*thh),(20,20,20))
for i,im in enumerate(th): sheet.paste(im,((i%cols)*tw,(i//cols)*thh))
sheet.save(f"{tag}_shots.jpg",quality=82)
print(json.dumps({k:v for k,v in out.items() if k!="shot_list"}))
