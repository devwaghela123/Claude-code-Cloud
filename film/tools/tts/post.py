"""Trim silence to ~60 ms, loudnorm to -18 LUFS (two-pass), write 48 kHz mono 16-bit.

  python3 post.py <in.wav> <out.wav>   -> prints final duration
"""
import json
import subprocess
import sys
import wave

import numpy as np


def bounds(path, pad=0.06):
    with wave.open(path) as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float32) / 32768
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    hop = int(sr * 0.01)
    m = len(x) // hop
    db = 20 * np.log10(np.sqrt((x[: m * hop].reshape(m, hop) ** 2).mean(1)) + 1e-9)
    on = np.where(db > max(db.max() - 45, -60))[0]
    t0 = max(0.0, on[0] * hop / sr - pad)
    t1 = min(len(x) / sr, (on[-1] + 1) * hop / sr + pad)
    return t0, t1


def main(src, dst):
    t0, t1 = bounds(src)
    pre = f"atrim={t0:.3f}:{t1:.3f},asetpts=N/SR/TB,afade=t=in:d=0.015,areverse,afade=t=in:d=0.03,areverse"
    ln = "loudnorm=I=-18:TP=-1.5:LRA=11"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-af", f"{pre},{ln}:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    s = r.stderr
    meas = json.loads(s[s.rindex("{"): s.rindex("}") + 1])
    ln2 = (f"{ln}:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:measured_LRA={meas['input_lra']}"
           f":measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", src, "-af",
                    f"{pre},{ln2},aresample=48000", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", dst], check=True)
    with wave.open(dst) as w:
        print(f"{w.getnframes() / w.getframerate():.2f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
