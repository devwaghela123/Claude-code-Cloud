"""Tighten XTTS lines: trim lead/tail silence, cap inner pauses, slight speed-up.
python tighten_vo.py <in_dir> <out_dir> [pause_cap=0.36] [tempo=1.05]"""
import os
import subprocess
import sys
import wave

import numpy as np

src, dst = sys.argv[1], sys.argv[2]
cap = float(sys.argv[3]) if len(sys.argv) > 3 else 0.36
tempo = float(sys.argv[4]) if len(sys.argv) > 4 else 1.05
os.makedirs(dst, exist_ok=True)
for fn in sorted(os.listdir(src)):
    if not fn.endswith(".wav"):
        continue
    with wave.open(os.path.join(src, fn)) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch)[:, 0].astype(np.float32) / 32768
    win = int(sr * 0.01)
    n = len(x) // win
    rms = np.sqrt((x[: n * win].reshape(n, win) ** 2).mean(1) + 1e-12)
    loud = 20 * np.log10(rms) > -40
    idx = np.flatnonzero(loud)
    a, b = max(idx[0] - 4, 0), min(idx[-1] + 6, n)
    keep, run = [], 0
    for i in range(a, b):
        run = 0 if loud[i] else run + 1
        if run * 0.01 <= cap:
            keep.append(i)
    y = np.concatenate([x[i * win:(i + 1) * win] for i in keep])
    tmp = os.path.join(dst, "_t.raw")
    (np.clip(y, -1, 1) * 32767).astype(np.int16).tofile(tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", tmp,
                    "-af", f"atempo={tempo}", os.path.join(dst, fn)], check=True)
    os.remove(tmp)
    print(fn, round(len(x) / sr, 2), "->", round(len(y) / sr / tempo, 2))
