"""Film 05 v2 final: stitch the Cycles segments (PC + Modal) in frame order, lay the transparent type layer on top, mix
Lily + sound design, encode 720p60. Segments are [file, first_frame_in_file, use_from, use_to] (frames 1-based, inclusive).
python assemble.py <type.mov> <vo_mp3_dir> <out.mp4>"""
import json, os, subprocess, sys
TYPE, VO, OUT = sys.argv[1:4]
R = "render/results/f05v2"
SEG = [("pc_00001.mp4", 1, 1, 1000), ("pc_01001.mp4", 1001, 1001, 2000), ("pc_02001.mp4", 2001, 2001, 3000),
       ("pc_03001.mp4", 3001, 3001, 4000), ("pc_04001.mp4", 4001, 4001, 5000), ("pc_05001.mp4", 5001, 5001, 6000),
       ("modal_06001_redo.mp4", 6001, 6001, 6801), ("modal_06001.mp4", 6001, 6802, 8000), ("modal_08001.mp4", 8001, 8001, 10000),
       ("pc_10001.mp4", 10001, 10001, 11000), ("pc_11001.mp4", 11001, 11001, 12000), ("pc_12001.mp4", 12001, 12001, 13000),
       ("pc_13001.mp4", 13001, 13001, 13390)]
TOTAL = 13390
tmp = "/tmp/f05v2/asm"; os.makedirs(tmp, exist_ok=True)
parts, expect = [], 1
for f, first, a, b in SEG:
    assert a == expect, f"gap before {f}: expected frame {expect}, got {a}"
    p = os.path.join(R, f); assert os.path.exists(p), f"missing {p}"
    o = os.path.join(tmp, f"part_{a:05d}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", f"trim=start_frame={a - first}:end_frame={b - first + 1},setpts=PTS-STARTPTS",
                    "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p", "-r", "60", o], check=True)
    n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", o],
                           capture_output=True, text=True).stdout.strip())
    assert n == b - a + 1, f"{f}: got {n} frames, want {b - a + 1}"
    parts.append(o); expect = b + 1
assert expect == TOTAL + 1
lst = os.path.join(tmp, "list.txt"); open(lst, "w").writelines(f"file '{p}'\n" for p in parts)
plate = os.path.join(tmp, "plate.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", plate], check=True)
# sound: Lily on the timeline + room tone and small effects (film/mg/f05_mix.py), voice levelled to -16 LUFS
wav = os.path.join(tmp, "vo"); os.makedirs(wav, exist_ok=True)
for m in sorted(os.listdir(VO)):
    if m.endswith(".mp3"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(VO, m), "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5:LRA=9",
                        "-ar", "48000", "-ac", "1", os.path.join(wav, m[:-4] + ".wav")], check=True)
mix = os.path.join(tmp, "mix.wav")
subprocess.run([sys.executable, "film/mg/f05_mix.py", "film/mg/src/f05/timeline05.json", wav, mix], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", plate, "-i", TYPE, "-i", mix, "-filter_complex",
                "[0:v][1:v]overlay=0:0:format=auto,fade=t=in:st=0:d=0.8,format=yuv420p[v]", "-map", "[v]", "-map", "2:a",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-r", "60", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                "-shortest", OUT], check=True)
print("FINAL", OUT)
