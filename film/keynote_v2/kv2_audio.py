"""Keynote v2 sound: 19 Lily lines at their scene offsets, a synthesised score (slow pad + soft pulse), light Foley
(water under the water shots, a low fan hum under the AVITOR shots), mixed to -16 LUFS integrated, -1.5 dBTP.
  python film/keynote_v2/kv2_audio.py <out.wav>
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
VO = os.path.join(REPO, "render", "results", "f05v3", "kv2_vo", "vo")
TL = json.load(open(os.path.join(HERE, "kv2_timeline.json")))
SR = 48000
T = TL["total"] + 0.5
N = int(T * SR)
rng = np.random.default_rng(7)


def read_wav(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


def env(n, a=0.4, r=0.6):
    e = np.ones(n, np.float32)
    na, nr = int(a * SR), int(r * SR)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def lowpass(x, k):
    c = np.cumsum(np.insert(x, 0, 0.0))
    y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.full(k - 1, y[-1])])


vo = np.zeros(N, np.float32)
for i, s in enumerate(TL["scenes"]):
    w = read_wav(os.path.join(VO, f"{i + 1:02d}_{s['name']}.wav"))
    a = int(s["vo_at"] * SR)
    vo[a:a + len(w)] += w[:max(0, N - a)]

# score: a slow pad in D (D-A-Bm-G), each chord ~8 s, detuned sines, gentle swell; darker under "one more thing"
t = np.arange(N) / SR
chords = [(146.83, 220.0, 293.66, 369.99), (110.0, 164.81, 220.0, 277.18), (123.47, 185.0, 246.94, 293.66), (98.0, 146.83, 196.0, 246.94)]
pad = np.zeros(N, np.float32)
seg = int(8.0 * SR)
for k in range(0, N, seg):
    ch = chords[(k // seg) % 4]
    n = min(seg + int(1.5 * SR), N - k)
    tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * tt) * 0.5 + np.sin(2 * np.pi * f * 1.003 * tt + 1.3) * 0.5 for f in ch) / len(ch)
    s += 0.25 * np.sin(2 * np.pi * ch[0] / 2 * tt)
    pad[k:k + n] += (s * env(n, 2.0, 2.0)).astype(np.float32)
pulse = (np.sin(2 * np.pi * 55 * t) * np.exp(-((t % 0.75) * 9.0))).astype(np.float32)          # soft 80 BPM heartbeat
score = 0.22 * pad + 0.06 * pulse
for s in TL["scenes"]:                                   # duck the score a little under every line, drop it for "one more thing"
    a, b = int(s["vo_at"] * SR), int((s["vo_at"] + s["vo_len"]) * SR)
    score[a:b] *= 0.55
    if s["name"] == "omt":
        score[int(s["start"] * SR):int((s["start"] + s["dur"]) * SR)] *= 0.15

# Foley
fol = np.zeros(N, np.float32)
noise = rng.standard_normal(N).astype(np.float32)
water = lowpass(noise, 6) - lowpass(noise, 60)            # band-limited hiss, like running water
hum = (np.sin(2 * np.pi * 100 * t) * 0.6 + np.sin(2 * np.pi * 200 * t) * 0.25 + lowpass(noise, 200) * 3).astype(np.float32)
S = {s["name"]: s for s in TL["scenes"]}


def put(sig, name, t0, t1, g):
    s = S[name]
    a, b = int((s["start"] + t0) * SR), int((s["start"] + min(t1, s["dur"])) * SR)
    fol[a:b] += sig[a:b] * env(b - a, 0.3, 0.4) * g


for name, t0, t1 in (("intro", 5.3, 9), ("liters", 7.6, 99), ("temps", 8.8, 99), ("property", 7.0, 13.6), ("twice", 0, 99)):
    put(water, name, t0, t1, 0.10)
for name, t0, t1 in (("one", 0, 99), ("both", 0, 6.0), ("power", 0, 99), ("compare", 0, 99), ("who", 6.3, 99), ("omt", 0, 99)):
    put(hum, name, t0, t1, 0.035)
mix = vo * 1.0 + score * 0.35 + fol
tmp = out = sys.argv[1]
raw = out + ".raw.wav"
with wave.open(raw, "wb") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes((np.clip(mix / max(1e-6, np.abs(mix).max()) * 0.8, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", out], check=True)
os.remove(raw)
print("AUDIO", out)
