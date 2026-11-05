"""Film 01 v10 voice-over: ElevenLabs "Lily", one file per line, measured, loudness-matched.

  XI_KEY=... python film01_v10_vo.py <out_dir>

Writes <out_dir>/<key>.wav (48 kHz mono, -16 LUFS) and <out_dir>/vo.json {key: seconds}. Lines already generated are
not generated again (characters cost money). The key comes from the environment only (GitHub secret XI_KEY or
ELEVENLABS_API_KEY); it is never written anywhere.
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave

LINES = {   # Film 01 v10 (5 Nov 2026). TTS spellings: "geezer" voices "geyser"; "Avitor" avoids letter-by-letter reading
    "v01": "Every home, and every building, needs two things, all day. Cool air. And hot water.",
    "v02": "Many premium homes use two systems. A VRF cools your rooms, and heats the air outside as it does. Its gas "
           "runs through copper, into every ceiling.",
    "v03": "But it only cools. So every bathroom still needs a geezer, burning power to make heat again. You pay for "
           "heat twice.",
    "v04": "Avitor does both. In one machine. At the same time. It cools your rooms, and instead of heating the air "
           "outside, it puts that heat into your hot water. When the tank is full, it switches by itself.",
    "v05": "Only water goes into your home. Chilled water for the rooms. Hot water for the bathrooms. The gas stays "
           "inside the machine.",
    "v06": "So the geezers go.",
    "v07": "Cool bedrooms. Hot showers. A hot kitchen tap. Warm floors. All at once. A five-ton Avitor makes up to "
           "five hundred and seventy liters of hot water an hour.",
    "v08": "And with one machine doing both jobs, it uses up to forty percent less power than a separate AC and geezers.",
    "v09": "Bigger buildings run bigger models, several side by side. Hotels, hospitals and offices get their cooling "
           "and their hot water from the same machines.",
    "v10": "Every pipe is insulated, hung, and tested with water for a full day before the ceiling closes. If water ever "
           "leaks, it's a wet patch you can see. Not gas you can't.",
    "v11": "If anything needs attention, Avitor tells our team, automatically.",
    "v12": "Seven models, from three to twenty tons. A three-year comprehensive warranty on the outdoor unit. Weather "
           "changes. Avitor doesn't.",
}
LILY_FALLBACK = "pFZP5JQG7iQjIQuC4Bku"          # ElevenLabs premade "Lily"
MODELS = ("eleven_v4", "eleven_v3", "eleven_multilingual_v2")


def api(path, key, body=None):
    req = urllib.request.Request("https://api.elevenlabs.io" + path, data=json.dumps(body).encode() if body else None,
                                 headers={"xi-api-key": key, "Content-Type": "application/json",
                                          "User-Agent": "avitor-film/1.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def lily(key):
    try:
        vs = json.loads(api("/v1/voices", key))["voices"]
        for v in vs:
            if v["name"].lower().startswith("lily"):
                return v["voice_id"]
    except Exception as e:                                   # noqa: BLE001 (any listing problem: use the premade id)
        print("voice list failed:", e)
    return LILY_FALLBACK


def main():
    out = sys.argv[1]
    key = os.environ.get("XI_KEY") or os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        print("NO_VOICE_KEY: add the repo secret XI_KEY to voice the film")
        return 2
    os.makedirs(out, exist_ok=True)
    voice = lily(key)
    print("voice", voice)
    durs = {}
    model = None
    for k, text in LINES.items():
        mp3 = os.path.join(out, k + ".mp3")
        if not (os.path.exists(mp3) and os.path.getsize(mp3) > 2000):
            body = {"text": text, "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.15,
                                                     "use_speaker_boost": True}}
            for m in ([model] if model else MODELS):
                body["model_id"] = m
                try:
                    for attempt in range(6):
                        try:
                            data = api(f"/v1/text-to-speech/{voice}?output_format=mp3_44100_128", key, body)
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
        print(k, durs[k], "s")
    json.dump({"voice": voice, "model": model, "durations": durs}, open(os.path.join(out, "vo.json"), "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
