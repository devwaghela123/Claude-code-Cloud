"""Film 01 v8: join the scene segments, build the soundtrack (Lily + generated bed), mux, loudness-normalise.

  python film01_v8_finish.py <segs_dir> <plan.json> <vo_dir|-> <out.mp4>
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prod_sound as SND   # noqa: E402

segs, plan, vo, out = sys.argv[1:5]
PL = json.load(open(plan))
S, total = PL["scenes"], PL["total"]
tmp = tempfile.mkdtemp()
lst = os.path.join(tmp, "list.txt")
files = sorted(glob.glob(os.path.join(segs, "seg_*.mp4")))
open(lst, "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
pic = os.path.join(tmp, "picture.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", pic], check=True)
by = {s["name"]: s for s in S}
ev = [{"t": max(0, s["start"] - 0.35), "k": "whoosh"} for s in S[1:]]
ev += [{"t": by["twice"]["start"], "t1": by["twice"]["start"] + by["twice"]["T"] * 0.5, "k": "hum", "pan": -0.3},
       {"t": by["one"]["start"] + 0.3, "k": "swell"}, {"t": by["numbers"]["start"] + 0.2, "k": "swell"},
       {"t": by["power"]["start"] + 0.3, "k": "swell"},
       {"t": by["install"]["start"], "t1": by["install"]["start"] + by["install"]["T"], "k": "water"},
       {"t": by["oneroom"]["start"] + 0.18 * by["oneroom"]["V"] + 0.5, "k": "clunk"},
       {"t": by["app"]["start"] + 0.55 * by["app"]["V"], "k": "chime"},
       {"t": by["close"]["start"] + 0.1, "k": "hit"}]
voice = []
if vo not in ("-", "") and os.path.isdir(vo):
    voice = [(s["start"] + s["at"], os.path.join(vo, s["key"] + ".wav")) for s in S
             if os.path.exists(os.path.join(vo, s["key"] + ".wav"))]
track = os.path.join(tmp, "track.wav")
SND.build(total, ev, voice, track)
# web master: two-pass H.264 sized to stay under GitHub's 100 MB file limit (~5 Mbps at 2:30, clean at 1080p)
kbps = int((92 * 8 * 1024) / max(total, 1) - 192)
p1 = ["ffmpeg", "-y", "-v", "error", "-i", pic, "-c:v", "libx264", "-preset", "slow", "-b:v", f"{kbps}k", "-pix_fmt", "yuv420p"]
subprocess.run(p1 + ["-pass", "1", "-passlogfile", os.path.join(tmp, "x264"), "-an", "-f", "mp4", os.devnull], check=True)
subprocess.run(p1[:4] + ["-i", track] + p1[4:] + ["-pass", "2", "-passlogfile", os.path.join(tmp, "x264"), "-af",
                "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out],
               check=True)
print("web master", round(os.path.getsize(out) / 1e6, 1), "MB at", kbps, "kbps")
print(f"DONE {out} {total:.1f}s, {len(files)} scenes, voice lines: {len(voice)}")
