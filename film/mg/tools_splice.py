"""Assemble a re-cut keynote from the previous render plus newly rendered ranges, lay the countdown over it, add the soundtrack.
python tools_splice.py <timeline.json> <old.mp4> <patch_dir: r<a>.mp4 per new range> <timer.mov (alpha)> <audio.wav> <out.mp4>
Old frames are taken by index (frame f of the new cut = frame f - shift of the old one), so nothing is re-timed or re-sampled."""
import json, subprocess, sys
from Timer_pos import TIMER_X, TIMER_Y  # noqa: E402  (kept beside this file so the overlay and the Timer composition agree)
tl_path, old, patches, timer, audio, out = sys.argv[1:7]
TL = json.load(open(tl_path))
ins, fl, labels = ["-i", old], [], []
for j, sp in enumerate(TL["splice"]):
    if sp["src"] == "old":
        a, b = sp["a"] - sp["shift"], sp["b"] - sp["shift"]
        fl.append(f"[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,format=yuv420p[p{j}]")
    else:
        ins += ["-i", f"{patches}/r{sp['a']:05d}.mp4"]
        k = len(ins) // 2 - 1
        fl.append(f"[{k}:v]trim=start_frame=0:end_frame={sp['b'] - sp['a']},setpts=PTS-STARTPTS,format=yuv420p[p{j}]")
    labels.append(f"[p{j}]")
fl.append("".join(labels) + f"concat=n={len(labels)}:v=1:a=0,settb=1/60,setpts=N/60/TB[cut]")
ins += ["-i", timer, "-i", audio]
nt, na = len(ins) // 2 - 2, len(ins) // 2 - 1
fl.append(f"[{nt}:v]format=yuva444p,setpts=N/60/TB[tm];[cut][tm]overlay=x={TIMER_X}:y={TIMER_Y}:format=auto:eof_action=pass,format=yuv420p[v]")
cmd = ["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[v]", "-map", f"{na}:a",
       "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "60", "-movflags", "+faststart",
       "-c:a", "aac", "-b:a", "256k", "-shortest", out]
subprocess.run(cmd, check=True)
print("->", out)
