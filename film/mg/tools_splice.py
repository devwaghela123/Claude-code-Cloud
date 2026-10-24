"""Assemble a re-cut keynote from earlier renders plus newly rendered ranges, lay the topic timers over it, add the soundtrack.
python tools_splice.py <out.mp4> <timer.mov (alpha)> <audio.wav> <base.mp4> <timeline_1.json>:<patches_1> [<timeline_2.json>:<patches_2> ...]

Each timeline's "splice" plan describes its cut against the cut before it (the first against <base.mp4>); new ranges are
r<a>.mp4 in that cut's patch folder. Every frame of the last cut is traced back to the file it was first rendered in and
taken by index, so frames are encoded once more at most — never re-timed, re-sampled or re-encoded through generations."""
import json, subprocess, sys
from Timer_pos import TIMER_X, TIMER_Y  # noqa: E402  (kept beside this file so the overlay and the Timer composition agree)
out, timer, audio, base = sys.argv[1:5]
GENS = [(json.load(open(tl)), pd) for tl, pd in (g.split(":") for g in sys.argv[5:])]


def resolve(k, a, b):
    """frames [a, b) of cut k -> [(file, start, end)]; cut 0 is the base render"""
    if k == 0:
        return [(base, a, b)]
    tl, pd = GENS[k - 1]
    res = []
    for sp in tl["splice"]:
        lo, hi = max(a, sp["a"]), min(b, sp["b"])
        if lo >= hi:
            continue
        if sp["src"] == "new":
            res.append((f"{pd}/r{sp['a']:05d}.mp4", lo - sp["a"], hi - sp["a"]))
        else:
            res += resolve(k - 1, lo - sp["shift"], hi - sp["shift"])
    return res


last = GENS[-1][0]
pieces = resolve(len(GENS), 0, last["splice"][-1]["b"])
ins, fl = [], []
for j, (f, a, b) in enumerate(pieces):
    ins += ["-i", f]
    fl.append(f"[{j}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,format=yuv420p[p{j}]")
    print(f"{a:6d}-{b:6d}  {f.split('/')[-1]}")
fl.append("".join(f"[p{j}]" for j in range(len(pieces))) + f"concat=n={len(pieces)}:v=1:a=0,settb=1/60,setpts=N/60/TB[cut]")
nt, na = len(pieces), len(pieces) + 1
ins += ["-i", timer, "-i", audio]
fl.append(f"[{nt}:v]format=yuva444p,setpts=N/60/TB[tm];[cut][tm]overlay=x={TIMER_X}:y={TIMER_Y}:format=auto:eof_action=pass,format=yuv420p[v]")
cmd = ["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[v]", "-map", f"{na}:a",
       "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "60", "-movflags", "+faststart",
       "-c:a", "aac", "-b:a", "256k", "-shortest", out]
subprocess.run(cmd, check=True)
print("->", out)
