import subprocess, numpy as np, json, sys
V=sys.argv[1]; W,H=192,108
p=subprocess.Popen(["ffmpeg","-v","error","-i",V,"-vf",f"scale={W}:{H}","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
rows=[]; prev=None; i=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)
    L=(0.2126*f[...,0]+0.7152*f[...,1]+0.0722*f[...,2])
    rg=f[...,0]-f[...,1]; yb=0.5*(f[...,0]+f[...,1])-f[...,2]
    col=np.sqrt(rg.std()**2+yb.std()**2)+0.3*np.sqrt(rg.mean()**2+yb.mean()**2)
    # flat area: 8x8 blocks with std < 2
    bl=L[:104,:192].reshape(13,8,24,8).std(axis=(1,3)); flat=(bl<2).mean()
    d=np.abs(L-prev).mean() if prev is not None else 0
    rows.append([i, float(np.median(L)), float(np.percentile(L,2)), float((L>=250).mean()*100), float(col), float(flat*100), float(d)])
    prev=L; i+=1
json.dump(rows,open("metrics.json","w")); print(i,"frames")
