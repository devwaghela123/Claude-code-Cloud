"""Film 01 v11 voice-over: ElevenLabs "Lily", one file per line, measured, loudness-matched.

  XI_KEY=... python film01_v11_vo.py <out_dir>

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

LINES = {   # Film 01 v11 "At home with AVITOR" (5 Nov 2026). TTS spellings: "geezer" = geyser; "Avitor" = AVITOR
    "c01": "Every home runs on three things. Cool air. Warm air on winter nights. And hot water, whenever you want it.",
    "c02": "Today, most premium homes get them from separate systems. A VRF to cool, with gas piped into every ceiling. "
           "A geezer on every bathroom wall. Each with its own installer, its own warranty, and its own bill.",
    "c03": "Meet Avitor. One machine, for all three.",
    "c04": "It sits outside, in your utility area, with its hot-water tank beside it. It cools your rooms, and instead "
           "of heating the air outside, it puts that heat into your hot water. Cooling and hot water, at the same time. "
           "Day and night, it switches by itself.",
    "c05": "Cool air, down to sixteen degrees. Warm air, up to thirty. Hot water, up to fifty-five.",
    "c06": "Let's take it home. A three-bedroom flat, about sixteen hundred square feet.",
    "c07": "In the bedroom, a slim cassette sits in the ceiling. Every room has its own.",
    "c08": "In the living room, the same hot water runs under the floor. Warm floors, on a cold morning.",
    "c09": "In the bathroom, hot water at the shower and the basin. And no geezer on the wall.",
    "c10": "In the kitchen, hot water at the tap, while the kitchen itself stays cool. Both at once.",
    "c11": "And behind the ceiling? Just water pipes. Four leave the machine. Two carry chilled water to the rooms, two "
           "carry hot water to the bathrooms and the kitchen. Insulated, on hangers, and tested with water for a full "
           "day. The gas never leaves the machine.",
    "c12": "A VRF runs refrigerant gas through copper into every room. If it leaks, you can't see it. Water is "
           "different. A leak is a wet patch you can see.",
    "c13": "With a VRF and geezers, that's an AC company, a geezer brand and a plumber, each with its own warranty and "
           "its own number. With Avitor, one team looks after the machine, the pipes and every indoor unit. Book any "
           "service with one tap in the Avitor app. All backed by a three-year comprehensive warranty on the outdoor unit.",
    "c14": "And if one indoor unit ever needs fixing, only that room pauses. Avitor goes into safe mode, not breakdown. "
           "The rest of your home stays cool, and the hot water keeps flowing.",
    "c15": "It fits the way India lives. Flats in high-rises. Penthouses. Row houses. Bungalows. Any home from fifteen "
           "hundred square feet. And hotels, hospitals and offices run several, side by side.",
    "c16": "Now, the power. Up to forty percent less than a separate AC and geezers. If your home uses a thousand units "
           "a month on them, that's up to four hundred units saved. Enough to charge an electric car about ten times, "
           "every month.",
    "c17": "And the hot water. The five-ton model makes up to five hundred and seventy liters an hour. That's about "
           "ten hot showers, every single hour.",
    "c18": "In a hotel, the power saved can run more of the building, at no extra cost.",
    "c19": "So. Cool air. Hot water. Less power. One machine. One team. One warranty.",
    "c20": "Seven models, from three to twenty tons. Patent applied. Weather changes. Avitor doesn't.",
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
