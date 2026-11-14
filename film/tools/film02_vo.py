"""Lily voice-over for a Film 02 job: lines come from the job file, cached files are never generated twice.

  XI_KEY=... python film02_vo.py <job.json> <out_dir>
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from film01_vo import api, lily, MODELS   # noqa: E402

J = json.load(open(sys.argv[1]))
out = sys.argv[2]
key = os.environ.get("XI_KEY") or os.environ.get("ELEVENLABS_API_KEY")
if not key:
    print("NO_VOICE_KEY")
    sys.exit(0)
os.makedirs(out, exist_ok=True)
voice = lily(key)
durs = {}
model = None
LINES = [(ln["key"], ln["text"]) for ln in J.get("lines", [])] + [tuple(x) for sh in J.get("shots", []) for x in sh.get("say", [])]
WHO = {ln["key"]: ln["voice"] for ln in J.get("lines", []) if ln.get("voice")}   # optional: other speakers, by name


def by_name(names):
    try:
        vs = json.loads(api("/v1/voices", key))["voices"]
    except Exception as e:  # noqa: BLE001
        print("voice list failed:", e); return voice
    for n in names:
        for v in vs:
            if v["name"].lower().startswith(n.lower()):
                print("voice", n, "->", v["voice_id"]); return v["voice_id"]
    return voice


VOICES = {}
for k, text in LINES:
    mp3 = os.path.join(out, k + ".mp3")
    if not (os.path.exists(mp3) and os.path.getsize(mp3) > 2000):
        body = {"text": text, "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.12,
                                                 "use_speaker_boost": True}}
        for m in ([model] if model else MODELS):
            body["model_id"] = m
            try:
                for attempt in range(6):
                    try:
                        vid = voice
                        if k in WHO:
                            nm = tuple(WHO[k]); VOICES.setdefault(nm, by_name(nm)); vid = VOICES[nm]
                            body["voice_settings"]["style"] = 0.35
                        data = api(f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128", key, body)
                        break
                    except urllib.error.HTTPError as e:
                        if e.code != 429:
                            raise
                        time.sleep(2 + 2 * attempt)
                open(mp3, "wb").write(data)
                model = m
                break
            except urllib.error.HTTPError as e:
                print(f"{k}: model {m} refused ({e.code}); trying the next")
        else:
            raise SystemExit(f"{k}: no model worked")
    wav = os.path.join(out, k + ".wav")
    trim = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
            "silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5:LRA=9")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", trim, "-ar", "48000", "-ac", "1", wav], check=True)
    with wave.open(wav) as w:
        durs[k] = round(w.getnframes() / w.getframerate(), 3)
    print(k, durs[k])
json.dump({"voice": voice, "durations": durs}, open(os.path.join(out, "vo.json"), "w"), indent=1)
