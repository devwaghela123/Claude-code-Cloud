"""Keynote soundtrack without music: the voice, plus quiet sound design generated here (nothing licensed).
  - a soft air whoosh on each scene change (filtered pink noise)
  - a low warm swell + sub touch on the big moments (AVITOR, "Both at the same time", the 3, the end card)
  - a barely-there room tone so silences never sound dead

python tools_sound.py <timeline.json> <vo_dir> <out.wav>
"""
import json
import subprocess
import sys

tl_path, vo_dir, out = sys.argv[1:4]
TL = json.load(open(tl_path))
T = TL["total"]
sc = {s["name"]: s for s in TL["scenes"]}


def word_at(scene, words, frac):
    v = sc[scene]["vo"][0]
    for w in v.get("words", []):
        if w["w"].lower().strip(".,!?'") in words:
            return v["start"] + w["s"]
    return v["start"] + v["dur"] * frac


whooshes = [s["start"] - 0.35 for s in TL["scenes"][1:] if s["name"] not in ("omt", "again")]
swells = [word_at("one", {"avitor", "avatar", "aviator"}, 0.9) - 0.05, word_at("both", {"both"}, 0.54) - 0.05,
          word_at("promise", {"three", "3"}, 0.75) - 0.4, word_at("close", {"doesn't", "doesnt"}, 0.75) + 1.75]

ins, fl, labels = [], [], []
n = 0
for t0 in whooshes:
    ms = max(0, int(t0 * 1000))
    fl.append(f"anoisesrc=color=pink:duration=1.5:amplitude=0.6:seed={n + 3},highpass=f=350,lowpass=f=4200,"
              f"afade=t=in:d=0.75:curve=qsin,afade=t=out:st=0.75:d=0.75:curve=qsin,volume=0.09,aformat=channel_layouts=stereo,"
              f"adelay={ms}|{ms + 40}[w{n}]")
    labels.append(f"[w{n}]"); n += 1
for t0 in swells:
    ms = max(0, int((t0 - 1.2) * 1000))
    # a soft major-ninth pad that blooms into the moment, then a gentle low sine touch on the beat
    fl.append(f"sine=f=146.8:d=4.5[a{n}];sine=f=220:d=4.5[b{n}];sine=f=329.6:d=4.5[c{n}];sine=f=440:d=4.5[e{n}];"
              f"[a{n}][b{n}][c{n}][e{n}]amix=inputs=4:normalize=1,tremolo=f=0.6:d=0.15,lowpass=f=2500,"
              f"afade=t=in:d=1.2:curve=qsin,afade=t=out:st=1.8:d=2.7:curve=exp,volume=0.22,aformat=channel_layouts=stereo,adelay={ms}|{ms}[s{n}]")
    labels.append(f"[s{n}]")
    ms2 = int(t0 * 1000)
    fl.append(f"sine=f=55:d=1.4,afade=t=in:d=0.02,afade=t=out:st=0.1:d=1.3:curve=exp,volume=0.28,aformat=channel_layouts=stereo,adelay={ms2}|{ms2}[k{n}]")
    labels.append(f"[k{n}]"); n += 1
fl.append(f"anoisesrc=color=brown:duration={T}:amplitude=0.5:seed=1,lowpass=f=600,volume=0.012,aformat=channel_layouts=stereo[room]")
labels.append("[room]")
fl.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,apad=whole_dur={T}[fx]")
vos = [v for s in TL["scenes"] for v in s["vo"]]
for j, v in enumerate(vos):
    ins += ["-i", f"{vo_dir}/{v['key']}.wav"]
    ms = int(v["start"] * 1000)
    fl.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{j}]")
fl.append("".join(f"[v{j}]" for j in range(len(vos))) + f"amix=inputs={len(vos)}:normalize=0,volume=1.45,apad=whole_dur={T}[vo]")
fl.append(f"[vo][fx]amix=inputs=2:normalize=0,alimiter=limit=0.9,atrim=0:{T},afade=t=out:st={T - 1.5}:d=1.5[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[out]", "-ar", "48000", "-c:a", "pcm_s16le", out], check=True)
print(f"{len(whooshes)} whooshes, {len(swells)} swells ->", out)
