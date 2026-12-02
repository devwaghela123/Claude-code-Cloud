"""Hotel v4: music cues (ElevenLabs Music) and background ambience (ElevenLabs Sound Effects), from vo_lines_v4.json.
  XI_KEY=... python film/hotel/v3/extras_v4.py render/hotel_v3/extras
Music only in parts of the film (build-up / reveal, the spa, the close); ambience is quiet room / water / city tone,
no machine sounds (Dev, 2 Dec). Failures are logged and skipped: the cut falls back to no music for that cue.
"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
KEY = os.environ["XI_KEY"]
CFG = json.load(open(os.path.join(HERE, os.environ.get("LINES_FILE", "vo_lines_v4.json"))))


def post(path, body, timeout=300):
    req = urllib.request.Request("https://api.elevenlabs.io" + path, data=json.dumps(body).encode(),
                                 headers={"xi-api-key": KEY, "Content-Type": "application/json", "User-Agent": "avitor-film/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def to_wav(mp3, wav):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ar", "48000", "-ac", "2", wav], check=True)


for key, ms, prompt in CFG["music"]:
    mp3 = os.path.join(OUT, key + ".mp3")
    try:
        data = post("/v1/music?output_format=mp3_44100_128", {"prompt": prompt, "music_length_ms": ms, "model_id": "music_v1"}, 600)
        open(mp3, "wb").write(data)
        to_wav(mp3, os.path.join(OUT, key + ".wav"))
        print("MUSIC OK", key, len(data))
    except urllib.error.HTTPError as e:
        print("MUSIC FAIL", key, e.code, e.read()[:300])
    except Exception as e:  # noqa: BLE001
        print("MUSIC FAIL", key, repr(e)[:300])
for key, secs, text in CFG["ambience"]:
    mp3 = os.path.join(OUT, key + ".mp3")
    try:
        data = post("/v1/sound-generation?output_format=mp3_44100_128", {"text": text, "duration_seconds": secs, "prompt_influence": 0.45})
        open(mp3, "wb").write(data)
        to_wav(mp3, os.path.join(OUT, key + ".wav"))
        print("AMB OK", key, len(data))
    except urllib.error.HTTPError as e:
        print("AMB FAIL", key, e.code, e.read()[:300])
    except Exception as e:  # noqa: BLE001
        print("AMB FAIL", key, repr(e)[:300])
for f in os.listdir(OUT):
    if f.endswith(".mp3"):
        os.remove(os.path.join(OUT, f))
