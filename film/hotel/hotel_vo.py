"""AVITOR for Hotels: voice-over (Lily, ElevenLabs). One file per line, trimmed, -16 LUFS, 48 kHz mono.

  XI_KEY=... python film/hotel/hotel_vo.py render/hotel_film/vo

Covers every fact of the original keynote (two machines today, heat thrown outside, pay twice, cooling system +
water heater + energy saver in one machine, cools and heats water at the same time, 16 / 30 / 55 degrees, switches by
itself, winter warmth, standard system only cools, chilled water, floors and pool, all at once across the property,
segments, seven models 3-20 TR, no gas only water, 3-year warranty on the outdoor unit, weather changes) plus the hotel
story. Never "comprehensive", never "VRF" (Dev, 1 Dec: "a standard cooling system"). Keys already made are not re-made.
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave

LINES = {
    "h01": "Every hotel needs three things. All day, and all night.",
    "h02": "Cool air. In the lobby, the corridors, every room, the restaurant, and the gym.",
    "h03": "Hot water. Not just for showers. For the kitchen, the laundry, and the spa.",
    "h04": "And warmth. Warm rooms, and warm floors, when winter comes.",
    "h05": "Today, that takes separate machines. A cooling system cools your rooms, and throws all of their heat into the sky.",
    "h06": "Then a boiler burns fuel, to make that heat all over again. You pay twice.",
    "h07": "And with a standard system, refrigerant gas runs through copper pipes, in the ceiling above every guest's bed.",
    "h08": "So we built one machine. A cooling system. A water heater. And an energy saver. We call it Avitor.",
    "h09": "Avitor cools your hotel, and instead of throwing that heat away, it heats your water. Cooling and heating, at the same time. That is exactly what it was built for.",
    "h10": "Only water goes into your hotel. Chilled water to every room. Hot water to every tap. The gas stays sealed inside the machine, on the roof.",
    "h11": "Cool air, down to sixteen degrees, in every room.",
    "h12": "Hot water, up to fifty-five degrees, for the kitchen, and the laundry.",
    "h13": "Now the hot water, done properly. One twenty-ton Avitor heats about two thousand litres an hour. Two of them, with two big tanks filled through the night, cover the morning rush: about a hundred hot showers, plus the kitchen, the laundry, and the spa.",
    "h14": "And when winter comes, the same system warms your rooms, up to thirty degrees, and warms your floors. In summer, the floors can run cool.",
    "h15": "Day and night, it switches by itself. All night, as it cools your guests' rooms, it stores that heat for the morning.",
    "h16": "A standard cooling system cools your air. That's it. In the same space, Avitor also warms your air, heats your water, chills water for the big halls, and warms your floors and your pool.",
    "h17": "And it uses up to forty percent less power, than a separate AC and water heater.",
    "h18": "Oh, and one more thing. There is no gas above any guest. Only water. If one room's unit stops, only that room is affected. Every other guest stays comfortable.",
    "h19": "If an Avitor needs attention, it goes into safe mode, the others keep running, and you get an alert on your phone. Our team is always ready.",
    "h20": "Built from standard, proven parts, so any trained technician can work on it.",
    "h21": "Homes. Hotels. Hospitals. Offices. Industry. Defence. Seven models, from three to twenty tons, side by side, sized for your hotel by our engineers.",
    "h22": "And every Avitor comes with a three-year warranty on the outdoor unit.",
    "h23": "Weather changes. Avitor doesn't.",
}
LILY = "pFZP5JQG7iQjIQuC4Bku"
MODELS = ("eleven_multilingual_v2", "eleven_v3")


def api(path, key, body=None):
    req = urllib.request.Request("https://api.elevenlabs.io" + path, data=json.dumps(body).encode() if body else None,
                                 headers={"xi-api-key": key, "Content-Type": "application/json", "User-Agent": "avitor-film/1.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def main():
    out = sys.argv[1]
    key = os.environ.get("XI_KEY") or os.environ.get("ELEVENLABS_API_KEY")
    os.makedirs(out, exist_ok=True)
    durs, model = {}, None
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
                            data = api(f"/v1/text-to-speech/{LILY}?output_format=mp3_44100_128", key, body)
                            break
                        except urllib.error.HTTPError as e:
                            if e.code != 429:
                                raise
                            time.sleep(2 + 2 * attempt)
                    open(mp3, "wb").write(data)
                    model = m
                    break
                except urllib.error.HTTPError as e:
                    print(f"{k}: model {m} refused ({e.code})")
            else:
                raise SystemExit(f"{k}: no model worked")
        wav = os.path.join(out, k + ".wav")
        trim = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                "silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5:LRA=9")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", trim, "-ar", "48000", "-ac", "1", wav], check=True)
        with wave.open(wav) as w:
            durs[k] = round(w.getnframes() / w.getframerate(), 3)
        print(k, durs[k], flush=True)
    json.dump({"voice": LILY, "model": model, "durations": durs, "lines": LINES}, open(os.path.join(out, "vo.json"), "w"), indent=1)
    print("TOTAL", round(sum(durs.values()), 1))


if __name__ == "__main__":
    sys.exit(main())
