"""Keynote soundtrack: voice lines on the timeline + a music edit of the Heat Waves instrumental cut to the story,
ducked under the voice.

  intro      song 0-17.4 (soft synth intro)                 -> under the problem
  bridge     song 148.5-174.6 (quiet build + 1 s of silence) -> lands exactly on the word "AVITOR"
  hit        song 174.6-222 (the final drop)                -> the reveal and the explainer
  chorus     song from a downbeat (29.3 s) on               -> numbers, comparison, segments, recap
  silence    for "Oh, and one more thing."
  intro/drop song intro again, its drop on "Weather changes"

python tools_mix.py <timeline.json> <vo_dir> <song.mp3> <out.wav>
"""
import json
import subprocess
import sys

tl_path, vo_dir, song, out = sys.argv[1:5]
TL = json.load(open(tl_path))
T = TL["total"]
sc = {s["name"]: s for s in TL["scenes"]}


def word_at(scene, words, frac):
    v = sc[scene]["vo"][0]
    for w in v.get("words", []):
        if w["w"].lower().strip(".,!?'") in words:
            return v["start"] + w["s"]
    return v["start"] + v["dur"] * frac


BAR = 4 * 60 / 81                     # Heat Waves: 81 BPM
DROP1, BRIDGE, HIT, HIT_END = 17.45, 148.5, 174.62, 222.0
t_hit = word_at("one", {"avitor", "avatar", "aviator", "avator", "avatore"}, 0.9)
t_omt = sc["omt"]["start"]
t_prom = sc["promise"]["start"]
t_weather = word_at("close", {"weather"}, 0.0)

segs = []  # (song_from, song_to, video_at, gain, fade_in, fade_out)
b_at = t_hit - (HIT - BRIDGE)
segs.append((0.0, DROP1, 0.0, 4.2, 0.8, 1.5))     # the soft intro, gently stretched to reach the bridge (pads hide it)
STRETCH = max(0.8, min(1.0, DROP1 / (b_at + 1.2)))
segs.append((BRIDGE, HIT, b_at, 3.0, 1.5, 0.05))
segs.append((HIT, HIT_END, t_hit, 0.32, 0.0, 1.5))
c_at = t_hit + (HIT_END - HIT) - 1.5
d_from = DROP1 + 4 * BAR
segs.append((d_from, d_from + (t_omt - 0.2 - c_at), c_at, 0.32, 1.5, 1.0))
e_from = max(0.0, DROP1 - (t_weather - t_prom))
e_at = t_weather - (DROP1 - e_from)
segs.append((e_from, e_from + (T - e_at), e_at, 1.0, 2.0, 3.5))   # gain shaped below: soft intro louder, drop quieter

fl, ins = [], ["-i", song]
for i, (a, b, at, g, fi, fo) in enumerate(segs):
    d = b - a
    gain = g if i != 4 else f"'if(lt(t,{DROP1 - e_from:.3f}),4.2,0.32)':eval=frame"
    st = f"atempo={STRETCH:.4f}," if i == 0 else ""
    if i == 0:
        d = d / STRETCH
    fl.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,{st}aresample=48000,aformat=channel_layouts=stereo,volume={gain},"
              f"afade=t=in:d={fi},afade=t=out:st={max(0.0, d - fo):.3f}:d={fo},adelay={int(at * 1000)}|{int(at * 1000)}[m{i}]")
fl.append("".join(f"[m{i}]" for i in range(len(segs))) + f"amix=inputs={len(segs)}:normalize=0,apad=whole_dur={T}[mu]")
vos = [v for s in TL["scenes"] for v in s["vo"]]
for j, v in enumerate(vos, start=1):
    ins += ["-i", f"{vo_dir}/{v['key']}.wav"]
    ms = int(v["start"] * 1000)
    fl.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{j}]")
fl.append("".join(f"[v{j}]" for j in range(1, len(vos) + 1)) + f"amix=inputs={len(vos)}:normalize=0,volume=1.5,apad=whole_dur={T}[vo]")
fl.append("[vo]asplit=2[vo1][vo2]")
fl.append("[mu][vo1]sidechaincompress=threshold=0.03:ratio=8:attack=40:release=650[duck]")
fl.append(f"[duck][vo2]amix=inputs=2:normalize=0,alimiter=limit=0.9,atrim=0:{T},afade=t=out:st={T - 2.5}:d=2.5[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[out]", "-c:a", "pcm_s16le", out], check=True)
print(f"hit {t_hit:.2f}  bridge@{b_at:.2f}  omt {t_omt:.2f}  weather {t_weather:.2f}  ->", out)
for s in segs:
    print("  song %.2f-%.2f at %.2f" % s[:3])
