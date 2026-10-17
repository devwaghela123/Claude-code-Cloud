"""Generate the keynote lines with ElevenLabs (natural speed), then trim and loudness-match them.
XI_KEY=sk_... python el_lines.py <voice_id> <model_id> <raw_dir> <out_dir>"""
import concurrent.futures as cf
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

from mg_lines import MG

voice, model, raw, out = sys.argv[1:5]
KEY = os.environ["XI_KEY"]
os.makedirs(raw, exist_ok=True); os.makedirs(out, exist_ok=True)


def tts(kt):
    k, t = kt
    dst = os.path.join(raw, f"{k}.mp3")
    if not (os.path.exists(dst) and os.path.getsize(dst) > 2000):
        body = json.dumps({"text": t.replace("AVITOR", "Avitor"), "model_id": model,
                           "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.1, "use_speaker_boost": True, "speed": 1.0}}).encode()
        req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128", data=body,
                                     headers={"xi-api-key": KEY, "Content-Type": "application/json"})
        for attempt in range(8):
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    open(dst, "wb").write(r.read())
                break
            except urllib.error.HTTPError as e:
                if e.code != 429:
                    raise RuntimeError(f"{k}: {e.code} {e.read()[:300]}")
                time.sleep(2 + 2 * attempt)
    clean = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
             "loudnorm=I=-18:TP=-1.5:LRA=11")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dst, "-af", clean, "-ar", "48000", "-ac", "1", os.path.join(out, f"{k}.wav")], check=True)
    return k


with cf.ThreadPoolExecutor(2) as ex:   # free plan: 2 concurrent requests
    print("done", list(ex.map(tts, MG)))
