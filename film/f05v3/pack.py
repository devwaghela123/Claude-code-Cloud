"""Runner side: turn rendered frames (/tmp/frames/fNNNN.jpg) into one mp4 per moving shot + one jpg per still.
   python pack.py shots.json /tmp/frames <outdir>"""
import json, os, shutil, subprocess, sys
shots, frames, out = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
for s in shots:
    if s["kind"] == "still":
        src = f"{frames}/f{s['start']:04d}.jpg"
        if os.path.exists(src): shutil.copy(src, f"{out}/{s['name']}.jpg")
        continue
    have = [f for f in range(s["start"], s["end"] + 1) if os.path.exists(f"{frames}/f{f:04d}.jpg")]
    print(s["name"], len(have), "of", s["end"] - s["start"] + 1)
    if len(have) != s["end"] - s["start"] + 1: continue
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(s.get("fps", 60)), "-start_number", str(s["start"]), "-i", f"{frames}/f%04d.jpg",
                    "-frames:v", str(len(have)), "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p", f"{out}/{s['name']}.mp4"], check=True)
json.dump(shots, open(f"{out}/shots.json", "w"), indent=1)
