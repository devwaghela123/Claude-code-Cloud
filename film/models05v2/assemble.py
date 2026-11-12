"""Film 05 v2 final: stitch the Cycles segments (PC + Modal) in frame order, lay the transparent type layer on top, mix
Lily + sound design, encode 720p60. Segments are [file, first_frame_in_file, use_from, use_to] (frames 1-based, inclusive).
python assemble.py <type.mov> <vo_mp3_dir> <out.mp4>"""
import json, os, subprocess, sys
TYPE, VO, OUT = sys.argv[1:4]
R = "render/results/f05v2"
SEG = [('pc_collect.mp4', 1, 1, 783),
       ('modal_rest_00784.mp4', 784, 784, 2283),
       ('modal_rest_02284.mp4', 2284, 2284, 3783),
       ('modal_rest_03784.mp4', 3784, 3784, 5283),
       ('modal_rest_05284.mp4', 5284, 5284, 6000),
       ('modal_06001_redo.mp4', 6001, 6001, 6801),
       ('modal_06001.mp4', 6001, 6802, 8000),
       ('modal_08001.mp4', 8001, 8001, 10000),
       ('modal_rest_10001.mp4', 10001, 10001, 11500),
       ('modal_rest_11501.mp4', 11501, 11501, 13000),
       ('modal_rest_13001.mp4', 13001, 13001, 13390)]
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
if os.path.isdir(TYPE):                          # PNG sequence from `remotion render Film05T --sequence` (index 0 = film frame 1)
    import glob
    first = sorted(glob.glob(os.path.join(TYPE, "element-*.png")))[0]
    digits = len(os.path.basename(first)[8:-4])
    type_in = ["-framerate", "60", "-start_number", "0", "-i", os.path.join(TYPE, f"element-%0{digits}d.png")]
else:
    type_in = ["-i", TYPE]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", plate, *type_in, "-i", mix, "-filter_complex",
                "[0:v][1:v]overlay=0:0:format=auto,fade=t=in:st=0:d=0.8,format=yuv420p[v]", "-map", "[v]", "-map", "2:a",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-r", "60", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                "-shortest", OUT], check=True)
print("FINAL", OUT)
