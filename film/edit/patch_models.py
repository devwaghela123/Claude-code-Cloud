"""Patch the finished 3D film (Video 1) to "Six models. 3 to 20 TR." without its 3D frames.

The models card (106.5-110.5 s) is pure graphics, so edit.py re-renders it exactly; every other frame is
taken from the finished master. The 10-frame dissolve into the next (3D) shot is corrected by adding the
difference between the new and old last card frame, blurred and faded the way frame_at() dissolves.

Audio (optional): with a new v13 voice line and the "Heat Waves" file, the stretch 106.4-115.0 s is rebuilt
the way mix.py built it (same offset, gain, ducking, limiter) and crossfaded into the master's own audio.
The rebuilt music is checked against the master in a voice-free stretch first; the patch refuses to run if
it doesn't line up (wrong music file or offset), unless --force.

python patch_models.py <master.mp4> <gfx_dir> <font_dir> <out.mp4> [--v13 v13.wav --music heat_waves.wav]
"""
import argparse
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument("master")
ap.add_argument("gfx")
ap.add_argument("fonts")
ap.add_argument("out")
ap.add_argument("--v13", help="new v13 line (post.py output: trimmed, -18 LUFS, 48 kHz)")
ap.add_argument("--music", help="Heat Waves (instrumental), the file mix.py used")
ap.add_argument("--music-offset", type=float, default=12.45)
ap.add_argument("--music-gain", type=float, default=0.42)
ap.add_argument("--force", action="store_true", help="patch the audio even if the music check fails")
a = ap.parse_args()
if bool(a.v13) != bool(a.music):
    sys.exit("--v13 and --music go together")

W, H, FPS = 1280, 720, 30
S0, S1 = 106.5, 110.5                       # the models segment in edit.py's SEG
F0, F1 = round(S0 * FPS), round(S1 * FPS)   # frames 3195..3314 are re-rendered
DISS = 10                                   # frame_at() dissolves over 10 frames into the next segment
V13_AT = 106.8                              # edit.py / mix.py VO timeline
A0, A1, XF = 106.4, 115.0, 0.3              # rebuilt audio stretch (v12 has ended, v14 starts at 115.6)
SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp(prefix="patch_models_")


def run(args):
    subprocess.run(args, check=True)


def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def read_frames(path, n=None):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    i = 0
    while n is None or i < n:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
        i += 1
    p.stdout.close()
    p.wait()


def blur(img, r):
    if r < 0.3:
        return img
    ch = [np.asarray(Image.fromarray(img[..., c]).filter(ImageFilter.GaussianBlur(r)), np.float32) for c in range(3)]
    return np.stack(ch, axis=2)


# ---------------------------------------------------------------- picture
seg = os.path.join(tmp, "models.mp4")
os.makedirs(os.path.join(tmp, "frames"), exist_ok=True)     # the models card uses no 3D plates
run([sys.executable, os.path.join(HERE, "edit.py"), os.path.join(tmp, "frames"), a.gfx, a.fonts, seg, "--range", str(S0), str(S1)])
new = list(read_frames(seg))
assert len(new) == F1 - F0, f"expected {F1 - F0} frames, got {len(new)}"

vid = os.path.join(tmp, "video.mp4")
enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
last = None
n = 0
for i, fr in enumerate(read_frames(a.master)):
    if F0 <= i < F1:
        out = new[i - F0]
        if i == F1 - 1:
            last = (out, fr)     # new and old last card frame
    elif F1 <= i < F1 + DISS:
        # frame_at(): blur(prev, 6k) * (1 - k) + next * k, so swap the old prev for the new one
        k = smooth((i - F1) / DISS)
        r = max(6 * k, 1.0)      # at least a light blur, to keep grain/compression noise out of the delta
        d = blur(last[0], r) - blur(last[1], r)
        out = np.clip(fr.astype(np.float32) + d * (1 - k), 0, 255).astype(np.uint8)
    else:
        out = fr
    enc.stdin.write(np.ascontiguousarray(out).tobytes())
    n += 1
enc.stdin.close()
enc.wait()
print(f"picture: {n} frames, {F1 - F0} re-rendered, {DISS} dissolve frames corrected", flush=True)

# ---------------------------------------------------------------- audio
if not a.v13:
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", a.master, "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", a.out])
    print("audio: master's own (v13 still says the old line; run again with --v13 and --music)")
    print("DONE", a.out)
    raise SystemExit


def wav(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


def rebuild(vo_path, start, dur):
    """mix.py's chain for [start, start+dur) of the film; vo_path=None gives the music bed alone."""
    out = os.path.join(tmp, f"win_{start:.2f}_{bool(vo_path)}.wav")
    gain = f"{a.music_gain}*if(between(t+{start},106.0,112.0),2.4,1)"     # mix.py's envelope, film time = t + start
    args = ["ffmpeg", "-v", "error", "-y", "-ss", str(a.music_offset + start), "-t", str(dur), "-i", a.music]
    fl = [f"[0:a]aresample={SR},aformat=channel_layouts=stereo,volume='{gain}':eval=frame[mu]"]
    if vo_path:
        d = max(0, int(round((V13_AT - start) * 1000)))
        args += ["-i", vo_path]
        fl += [f"[1:a]aresample={SR},aformat=channel_layouts=stereo,adelay={d}|{d},volume=1.6,apad=whole_dur={dur}[vo]",
               "[vo]asplit=2[vo1][vo2]",
               "[mu][vo1]sidechaincompress=threshold=0.03:ratio=8:attack=40:release=600[duck]",
               f"[duck][vo2]amix=inputs=2:normalize=0,alimiter=limit=0.9,atrim=0:{dur}[out]"]
    else:
        fl += [f"[mu]alimiter=limit=0.9,atrim=0:{dur}[out]"]
    run(args + ["-filter_complex", ";".join(fl), "-map", "[out]", "-c:a", "pcm_f32le", out])
    return wav(out)


master = wav(a.master)

# check: music alone vs the master where nobody speaks (after v13 ends, before v14)
v13_len = len(wav(a.v13)) / SR
c0 = max(V13_AT + v13_len + 1.0, 110.5)     # ducking has released
c1 = 115.3
if c1 - c0 < 1.5:
    sys.exit(f"v13 runs {v13_len:.2f} s, too long for its 8.5 s slot")
bed = rebuild(None, c0, c1 - c0).mean(1)
ref = master[int(c0 * SR): int(c1 * SR)].mean(1)
m = min(len(bed), len(ref))
bed, ref = bed[:m], ref[:m]
spec = np.fft.irfft(np.fft.rfft(ref, 2 * m) * np.conj(np.fft.rfft(bed, 2 * m)))
lag = int(np.argmax(np.abs(np.r_[spec[-2400:], spec[:2401]]))) - 2400      # within +-50 ms
sh = np.roll(bed, lag)
corr = float(np.dot(sh, ref) / (np.linalg.norm(sh) * np.linalg.norm(ref) + 1e-9))
g = float(np.dot(sh, ref) / (np.dot(sh, sh) + 1e-12))
print(f"music check {c0:.1f}-{c1:.1f} s: correlation {corr:.3f}, lag {lag / SR * 1000:+.1f} ms, gain x{g:.3f}")
if corr < 0.9 and not a.force:
    sys.exit("music does not line up with the master: wrong file or offset (use --force to patch anyway)")

win = rebuild(a.v13, A0, A1 - A0) * (g if 0.8 < g < 1.25 else 1.0)
win = np.roll(win, lag, axis=0)
i0, i1, nx = int(A0 * SR), int(A1 * SR), int(XF * SR)
win = win[: i1 - i0]
fade = np.ones(len(win), np.float32)
fade[:nx] = np.linspace(0, 1, nx)
fade[-nx:] = np.linspace(1, 0, nx)
patched = master.copy()
patched[i0:i0 + len(win)] = master[i0:i0 + len(win)] * (1 - fade[:, None]) + win * fade[:, None]
aud = os.path.join(tmp, "audio.wav")
r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", aud],
                   input=np.clip(patched, -1, 1).astype(np.float32).tobytes(), check=True)
run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
     "-movflags", "+faststart", a.out])
print(f"audio: {A0}-{A1} s rebuilt with the new v13 ({v13_len:.2f} s)")
print("DONE", a.out)
