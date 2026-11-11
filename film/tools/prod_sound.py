"""Generated soundtrack for the films (nothing licensed): a soft warm pad, transitions and small sound effects, with the
voice on top and the bed ducked under it.

  build(total_s, events, voice, out_wav)
    events: [{"t": s, "k": "whoosh"|"swell"|"clunk"|"tap"|"chime"|"hit"}, {"t": s, "t1": s, "k": "hum"|"water"|"bleep"}]
    voice:  [(start_s, wav_path), ...]   48 kHz mono WAVs
"""
import wave

import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def _lp_fft(x, fc, order=2):
    """Smooth low-pass in the frequency domain (fast for long signals)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / fc) ** (2 * order))
    return np.fft.irfft(X, len(x))


def _bp_fft(x, f0, f1):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / np.sqrt(1 + (f / f1) ** 4)) * (1 / np.sqrt(1 + (f0 / np.maximum(f, 1)) ** 4))
    return np.fft.irfft(X, len(x))


def _env(n, a, r):
    e = np.ones(n)
    na, nr = min(int(a * SR), n // 2), min(int(r * SR), n // 2)    # short events: attack and release share the length
    if na:
        e[:na] = np.sin(np.linspace(0, np.pi / 2, na)) ** 2
    if nr:
        e[-nr:] *= np.cos(np.linspace(0, np.pi / 2, nr)) ** 2
    return e


NOTE = {"A1": 55.0, "B1": 61.74, "D2": 73.42, "E2": 82.41, "F#2": 92.5, "G2": 98.0, "A2": 110.0, "B2": 123.47, "C#3": 138.59,
        "D3": 146.83, "E3": 164.81, "F#3": 185.0, "G3": 196.0, "A3": 220.0, "B3": 246.94, "C#4": 277.18, "D4": 293.66,
        "E4": 329.63, "F#4": 369.99}
CHORDS = [("D2", "A2", "F#3", "C#4", "E4"), ("B1", "F#2", "D3", "A3", "C#4"), ("G2", "D3", "B3", "F#4", "A3"),
          ("A1", "E2", "C#3", "B3", "E4")]


def pad(total, seg=8.0):
    n = int(total * SR)
    t = np.arange(n) / SR
    L, R = np.zeros(n), np.zeros(n)
    k = 0
    start = 0.0
    while start < total:
        ch = CHORDS[k % len(CHORDS)]
        i0, i1 = int(max(start - 1.5, 0) * SR), int(min(start + seg + 1.5, total) * SR)
        tt = t[i0:i1]
        e = _env(i1 - i0, 2.0, 2.0)
        for j, nm in enumerate(ch):
            f = NOTE[nm]
            amp = (0.9 if j == 0 else 0.55) / len(ch)
            for det, side in ((-0.35, 0), (0.35, 1)):
                ph = rng.uniform(0, 2 * np.pi)
                s = np.sin(2 * np.pi * (f + det) * tt + ph) + 0.18 * np.sin(2 * np.pi * 2 * (f + det) * tt + ph)
                trem = 1 + 0.06 * np.sin(2 * np.pi * 0.13 * tt + j)
                (L if side == 0 else R)[i0:i1] += s * amp * e * trem
        start += seg
        k += 1
    L, R = _lp_fft(L, 1600), _lp_fft(R, 1600)
    return np.stack([L, R], 1) * 0.16


def noise(n):
    return rng.standard_normal(n)


def sfx(kind, dur=None):
    if kind == "whoosh":
        n = int(0.9 * SR)
        x = _bp_fft(noise(n), 300, 3500)
        e = np.sin(np.linspace(0, np.pi, n)) ** 3
        return x * e * 0.10
    if kind == "swell":
        n = int(2.2 * SR)
        t = np.arange(n) / SR
        x = np.sin(2 * np.pi * 55 * t) * 0.5 + np.sin(2 * np.pi * 110 * t) * 0.2
        return x * (np.sin(np.linspace(0, np.pi, n)) ** 2) * 0.10
    if kind == "clunk":
        n = int(0.35 * SR)
        t = np.arange(n) / SR
        x = np.sin(2 * np.pi * 95 * t) * np.exp(-t * 22) + _bp_fft(noise(n), 800, 4000) * np.exp(-t * 60) * 0.5
        return x * 0.22
    if kind == "tap":
        n = int(0.06 * SR)
        t = np.arange(n) / SR
        return _bp_fft(noise(n), 2000, 9000) * np.exp(-t * 120) * 0.18
    if kind == "bleep":                              # censor bleep over a removed word (needs t1)
        n = int(dur * SR)
        t = np.arange(n) / SR
        return np.sin(2 * np.pi * 1000 * t) * _env(n, 0.006, 0.006) * 0.22
    if kind == "chime":
        n = int(1.4 * SR)
        t = np.arange(n) / SR
        x = np.sin(2 * np.pi * 659.3 * t) * np.exp(-t * 4) + 0.7 * np.sin(2 * np.pi * 987.8 * (t - 0.09).clip(0)) * np.exp(-(t - 0.09).clip(0) * 4) * (t > 0.09)
        return x * 0.07
    if kind == "hit":
        n = int(3.0 * SR)
        t = np.arange(n) / SR
        x = np.sin(2 * np.pi * 44 * t) * np.exp(-t * 1.6) + _lp_fft(noise(n), 900) * np.exp(-t * 2.5) * 0.25
        return x * 0.30
    if kind == "hum":
        n = int(dur * SR)
        t = np.arange(n) / SR
        x = _lp_fft(noise(n), 380) * 0.6 + np.sin(2 * np.pi * 118 * t) * 0.12 + np.sin(2 * np.pi * 59 * t) * 0.18
        return x * _env(n, 0.6, 0.8) * 0.06
    if kind == "room":                               # soft room tone, so silences never sound dead
        n = int(dur * SR)
        return _lp_fft(noise(n), 260) * _env(n, 1.0, 1.0) * 0.05
    if kind == "water":
        n = int(dur * SR)
        x = _bp_fft(noise(n), 350, 2600)
        mod = _lp_fft(noise(n), 5.0)
        mod = 0.5 + 0.5 * mod / (np.abs(mod).max() + 1e-9)
        return x * mod * _env(n, 0.8, 0.8) * 0.035
    raise ValueError(kind)


def read_wav(path):
    with wave.open(path) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            a = a.reshape(-1, 2).mean(1)
    return a


def build(total, events, voice, out_wav, pad_on=True, pad=None):
    n = int(total * SR) + SR
    bed = np.zeros((n, 2))
    if pad is not None:
        pad_on = pad
    if pad_on:
        p = globals()["pad"](total + 1)
        bed[:len(p)] += p[:n]
    fx = np.zeros((n, 2))
    for e in events:
        if e["k"] in ("hum", "water", "room", "bleep"):
            if e["t1"] - e["t"] < 0.05:
                continue
            x = sfx(e["k"], e["t1"] - e["t"])
        else:
            x = sfx(e["k"])
        i0 = int(e["t"] * SR)
        i1 = min(n, i0 + len(x))
        if i0 >= n or i1 <= i0:
            continue
        pan = e.get("pan", 0.0)
        fx[i0:i1, 0] += x[:i1 - i0] * (1 - max(pan, 0))
        fx[i0:i1, 1] += x[:i1 - i0] * (1 + min(pan, 0))
        if e["k"] == "swell":
            bed[i0:i1] *= (1 + 0.6 * np.sin(np.linspace(0, np.pi, i1 - i0)) ** 2)[:, None]
    vo = np.zeros(n)
    for (t0, path) in voice:
        a = read_wav(path)
        i0 = int(t0 * SR)
        i1 = min(n, i0 + len(a))
        vo[i0:i1] += a[:i1 - i0]
    pres = (np.abs(vo) > 0.01).astype(np.float64)
    pres = _lp_fft(pres, 1.2)
    pres = np.clip(pres / (pres.max() + 1e-9) * 1.6, 0, 1)
    bed *= (1 - 0.55 * pres)[:, None]
    fx *= (1 - 0.25 * pres)[:, None]
    mix = bed + fx + vo[:, None] * 0.92
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix *= 0.89 / max(np.abs(mix).max(), 1e-6)
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm[:int(total * SR)].tobytes())
