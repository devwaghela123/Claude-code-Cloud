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
# Dev, 11 Nov: the whole "per 1,000 sq ft" section (scenes per1000 + power, 137.28-178.47 s = film frames 8238-10708) is cut;
# its facts move to a numbers card at the end (numbers_card.py), held 12 s.
CUT0, CUT1 = 8238, 10708                         # 1-based, inclusive (shot boundaries: F(137.282) .. F(178.464) - 1)
N0, N1 = CUT0 - 1, CUT1 - 1                      # 0-based frame indices
T0, T1 = N0 / 60, (N1 + 1) / 60                 # audio cut, seconds
CARD_S = 12.0
card = os.path.join(tmp, "numbers_card.png")
subprocess.run([sys.executable, "film/models05v2/numbers_card.py", card], check=True)
if os.path.isdir(TYPE):                          # PNG sequence from `remotion render Film05T --sequence` (index 0 = film frame 1)
    import glob
    first = sorted(glob.glob(os.path.join(TYPE, "element-*.png")))[0]
    digits = len(os.path.basename(first)[8:-4])
    type_in = ["-framerate", "60", "-start_number", "0", "-i", os.path.join(TYPE, f"element-%0{digits}d.png")]
else:
    type_in = ["-i", TYPE]
keep = f"not(between(n\\,{N0}\\,{N1}))"
fc = (f"[0:v]select='{keep}',setpts=N/60/TB[pv];[1:v]select='{keep}',setpts=N/60/TB[tv];"
      f"[pv][tv]overlay=0:0:format=auto:shortest=1,fade=t=in:st=0:d=0.8,format=yuv420p[mv];"
      f"[3:v]loop=loop=-1:size=1:start=0,trim=duration={CARD_S},setpts=N/60/TB,fps=60,format=yuv420p,fade=t=in:st=0:d=0.6,fade=t=out:st={CARD_S - 0.8}:d=0.8[cv];"
      f"[2:a]atrim=0:{T0:.4f},asetpts=N/SR/TB[a0];[2:a]atrim=start={T1:.4f},asetpts=N/SR/TB[a1];"
      f"[a0][a1]acrossfade=d=0.04[ma];anullsrc=r=48000:cl=mono,atrim=duration={CARD_S}[ca];"
      f"[mv][ma][cv][ca]concat=n=2:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", plate, *type_in, "-i", mix, "-loop", "1", "-framerate", "60", "-i", card,
                "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-r", "60", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
n = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", OUT],
                       capture_output=True, text=True).stdout.strip())
want = TOTAL - (CUT1 - CUT0 + 1) + int(CARD_S * 60)
assert n == want, f"final has {n} frames, want {want}"
print("FINAL", OUT, n, "frames")
