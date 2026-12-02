"""AVITOR for Hotels v3 voice: Lily with the ORIGINAL keynote recipe, and a measured check on how she says "Avitor".

  XI_KEY=... python film/hotel/v3/vo_v3.py render/hotel_v3/vo

Why: since the keynote, our voice tools drifted (film02_vo.py tries eleven_v4 / v3 first; keynote v2 respelled the name
"Ah-vee-tor"), and Lily started saying "aaa-veee-tur". This script goes back to film/edit/el_keynote.py exactly
(eleven_multilingual_v2, stability 0.5, similarity 0.75, style 0.15, speaker boost, no speed, text "Avitor").
Every line that says the name gets three takes (seeds); ElevenLabs' character timestamps locate the word, and each take's
"Avitor" is compared with the seven times Lily says it in the approved AVITOR_keynote_FINAL_1080p60 (MFCC + DTW distance,
plus its length: the keynote's is 0.28-0.44 s mid-sentence). The closest take wins. avitor_check.wav plays the keynote's
"Avitor" and then every chosen one, for a listen.
"""
import base64
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
KEY = os.environ["XI_KEY"]
LILY = "pFZP5JQG7iQjIQuC4Bku"
_LF = json.load(open(os.path.join(HERE, os.environ.get("LINES_FILE", "vo_lines.json"))))
SETTINGS = _LF.get("settings") or {"stability": 0.5, "similarity_boost": 0.75, "style": 0.15, "use_speaker_boost": True}
LINES = _LF["lines"]
SEEDS = (101, 202, 303)
os.makedirs(os.path.join(OUT, "takes"), exist_ok=True)


def sh(*a):
    subprocess.run(a, check=True)


def read_wav(p):
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0


def to16k(src, dst, ss=None, t=None):
    a = ["ffmpeg", "-v", "error", "-y"]
    if ss is not None:
        a += ["-ss", f"{ss:.3f}", "-t", f"{t:.3f}"]
    sh(*a, "-i", src, "-ac", "1", "-ar", "16000", "-sample_fmt", "s16", dst)


def mfcc(x, sr=16000, n=13):
    x = np.append(x[0], x[1:] - 0.97 * x[:-1])
    fl, hop, nfft = 400, 160, 512
    if len(x) < fl:
        x = np.pad(x, (0, fl - len(x)))
    nf = 1 + (len(x) - fl) // hop
    fr = np.stack([x[i * hop:i * hop + fl] for i in range(nf)]) * np.hamming(fl)
    p = np.abs(np.fft.rfft(fr, nfft)) ** 2 / nfft
    mel = lambda f: 2595 * np.log10(1 + f / 700.0)
    imel = lambda m: 700 * (10 ** (m / 2595.0) - 1)
    pts = imel(np.linspace(mel(60), mel(7600), 28))
    bins = np.floor((nfft + 1) * pts / sr).astype(int)
    fb = np.zeros((26, nfft // 2 + 1))
    for m in range(1, 27):
        a, b, c = bins[m - 1], bins[m], bins[m + 1]
        fb[m - 1, a:b] = (np.arange(a, b) - a) / max(1, b - a)
        fb[m - 1, b:c] = (c - np.arange(b, c)) / max(1, c - b)
    e = np.log(p @ fb.T + 1e-10)
    k = np.arange(26)
    dct = np.cos(np.pi / 26 * (k + 0.5)[None, :] * np.arange(1, n + 1)[:, None])
    c = e @ dct.T
    return c - c.mean(0)                          # cepstral mean normalisation: room / channel removed


def dtw(a, b):
    n, m = len(a), len(b)
    d = np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(-1))
    D = np.full((n + 1, m + 1), np.inf)
    D[0, 0] = 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i, j] = d[i - 1, j - 1] + min(D[i - 1, j], D[i, j - 1], D[i - 1, j - 1])
    return D[n, m] / (n + m)


# --- the reference: Lily saying "Avitor" in the approved keynote (word times from film/mg/src/timeline.json)
KEYNOTE = os.path.join(REPO, "film", "out", "AVITOR_keynote_FINAL_1080p60.mp4")
TL = json.load(open(os.path.join(REPO, "film", "mg", "src", "timeline.json")))
REF = []
for s in TL["scenes"]:
    for v in s["vo"]:
        for w in v["words"]:
            if w["w"].lower().strip(".,") in ("avitor", "avatar"):
                REF.append((v["start"] + w["s"], v["start"] + w["e"]))
refs = []
for i, (a, b) in enumerate(REF):
    p = os.path.join(OUT, "takes", f"ref_{i}.wav")
    to16k(KEYNOTE, p, a - 0.02, (b - a) + 0.04)
    refs.append((mfcc(read_wav(p)), b - a, p))
print("keynote references:", [(round(a, 2), round(b - a, 2)) for a, b in REF])


def tts(text, seed, prev_t, next_t):
    body = {"text": text, "model_id": "eleven_multilingual_v2", "voice_settings": SETTINGS, "seed": seed}
    if prev_t:
        body["previous_text"] = prev_t
    if next_t:
        body["next_text"] = next_t
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{LILY}/with-timestamps?output_format=mp3_44100_128",
                                 data=json.dumps(body).encode(),
                                 headers={"xi-api-key": KEY, "Content-Type": "application/json", "User-Agent": "avitor-film/1.0"})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise RuntimeError(f"ElevenLabs {e.code}: {e.read()[:300]}")
            time.sleep(3 + 3 * attempt)
    raise RuntimeError("rate limited")


def word_spans(text, al, word="Avitor"):
    ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    joined = "".join(ch)
    out, i = [], joined.find(word)
    while i >= 0:
        out.append((st[i], en[i + len(word) - 1], i + len(word) >= len(joined.rstrip(". ")) - 1))
        i = joined.find(word, i + 1)
    return out


report, chosen_words, durs, aligns = {}, [], {}, {}
ONLY = [x for x in os.environ.get("ONLY", "").split(",") if x]
if ONLY and os.path.exists(os.path.join(OUT, "vo.json")):        # re-voice some lines, keep the rest as they are
    old = json.load(open(os.path.join(OUT, "vo.json")))
    report, durs, aligns = old.get("report", {}), old.get("durations", {}), old.get("align", {})
for li, (k, text) in enumerate(LINES):
    if ONLY and k not in ONLY:
        continue
    prev_t = LINES[li - 1][1] if li else None
    next_t = LINES[li + 1][1] if li + 1 < len(LINES) else None
    seeds = SEEDS if "Avitor" in text else SEEDS[:1]
    best = None
    for sd in seeds:
        r = tts(text, sd, prev_t, next_t)
        mp3 = os.path.join(OUT, "takes", f"{k}_s{sd}.mp3")
        open(mp3, "wb").write(base64.b64decode(r["audio_base64"]))
        al = r.get("alignment") or r.get("normalized_alignment")
        score, notes = 0.0, []
        spans = word_spans(text, al) if "Avitor" in text else []
        for j, (a, b, final) in enumerate(spans):
            p = os.path.join(OUT, "takes", f"{k}_s{sd}_w{j}.wav")
            to16k(mp3, p, max(0.0, a - 0.02), (b - a) + 0.04)
            f = mfcc(read_wav(p))
            dist = min(dtw(f, rf) for rf, _, _ in refs)
            dur = b - a
            limit = 0.70 if final else 0.46                     # the keynote: 0.28-0.44 s mid-sentence, 0.68 s at a full stop
            pen = max(0.0, dur - limit) * 40.0
            score += dist + pen
            notes.append(dict(dur=round(dur, 3), dtw=round(dist, 2), final=final, wav=os.path.basename(p)))
        score = score / max(1, len(spans))
        report.setdefault(k, []).append(dict(seed=sd, score=round(score, 3), words=notes))
        print(k, "seed", sd, "score", round(score, 3), notes, flush=True)
        if best is None or score < best[0]:
            best = (score, sd, mp3, al, notes)
    _, sd, mp3, al, notes = best
    wav = os.path.join(OUT, f"{k}.wav")
    sh("ffmpeg", "-v", "error", "-y", "-i", mp3, "-af",
       "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,"
       "areverse,loudnorm=I=-18:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1", wav)
    with wave.open(wav) as w:
        durs[k] = round(w.getnframes() / w.getframerate(), 3)
    aligns[k] = {"seed": sd, "chars": "".join(al["characters"]), "start": al["character_start_times_seconds"],
                 "end": al["character_end_times_seconds"]}
    chosen_words += [os.path.join(OUT, "takes", n["wav"]) for n in notes]
    print("CHOSEN", k, "seed", sd, durs[k], "s", flush=True)

# avitor_check.wav: the keynote's "Avitor" x3, a beat, then every chosen one
parts = [refs[0][2], refs[1][2], refs[4][2]] + chosen_words
lst = os.path.join(OUT, "takes", "list.txt")
gap = os.path.join(OUT, "takes", "gap.wav")
sh("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=16000:cl=mono", "-t", "0.45", "-sample_fmt", "s16", gap)
with open(lst, "w") as f:
    for i, p in enumerate(parts):
        f.write(f"file '{os.path.abspath(p)}'\nfile '{os.path.abspath(gap)}'\n")
        if i == 2:
            f.write(f"file '{os.path.abspath(gap)}'\nfile '{os.path.abspath(gap)}'\n")
sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ar", "48000", os.path.join(OUT, "avitor_check.wav"))
json.dump({"voice": LILY, "model": "eleven_multilingual_v2", "settings": SETTINGS, "durations": durs,
           "lines": dict(LINES), "report": report, "align": aligns}, open(os.path.join(OUT, "vo.json"), "w"), indent=1)
for f in os.listdir(os.path.join(OUT, "takes")):                 # keep the takes' mp3 (small); drop the scratch wavs
    if f.endswith(".wav") or f == "list.txt":
        os.remove(os.path.join(OUT, "takes", f))
print("TOTAL speech", round(sum(durs.values()), 1), "s")
