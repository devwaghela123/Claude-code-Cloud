"""Audio for the 3D film: voice lines placed on the timeline, music bed ducked under the voice.
python mix.py <vo_dir> <music> <out.wav> [music_offset_s] [music_gain]
Heat Waves (instrumental): offset 12.45 lands the beat drop (17.45 s) on the AVITOR reveal at 0:05,
its quiet breakdown (118.5 s) under the five models, and the return (124.5 s) under the closing shot."""
import subprocess
import sys

VO = [("v01", 5.4), ("v02", 12.6), ("v03", 24.7), ("v04", 29.4), ("v05", 35.3), ("v06", 43.4), ("v07", 51.0),
      ("v08", 62.8), ("v09", 74.5), ("v10", 83.0), ("v11", 88.9), ("v12", 101.3), ("v13", 106.8), ("v14", 115.6)]
DUR = 124.0
vo_dir, music, out = sys.argv[1:4]
OFF = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
GAIN = float(sys.argv[5]) if len(sys.argv) > 5 else 0.42
args = ["ffmpeg", "-v", "error", "-y", "-ss", str(OFF), "-i", music]
for k, _ in VO:
    args += ["-i", f"{vo_dir}/{k}.wav"]
fl = []
for i, (k, t) in enumerate(VO, start=1):
    fl.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(t * 1000)}|{int(t * 1000)}[d{i}]")
fl.append("".join(f"[d{i}]" for i in range(1, len(VO) + 1)) + f"amix=inputs={len(VO)}:normalize=0,volume=1.6,apad=whole_dur={DUR}[vo]")
fl.append("[vo]asplit=2[vo1][vo2]")
fl.append(f"[0:a]aresample=48000,aformat=channel_layouts=stereo,volume='{GAIN}*if(lt(t,4.95),5.0,if(between(t,106.0,112.0),2.4,1))':eval=frame,afade=t=in:d=1.0,afade=t=out:st={DUR - 4}:d=4[mu]")
fl.append("[mu][vo1]sidechaincompress=threshold=0.03:ratio=8:attack=40:release=600[duck]")
fl.append(f"[duck][vo2]amix=inputs=2:normalize=0,alimiter=limit=0.9,atrim=0:{DUR}[out]")
args += ["-filter_complex", ";".join(fl), "-map", "[out]", "-c:a", "pcm_s16le", out]
subprocess.run(args, check=True)
print("MIX", out)
