"""Hotel film v2 voice (Lily): slower, explained, with real pauses (Dev, 1 Dec: "pace so fast it feels like a robot").
speed 0.9 + SSML breaks; AVITOR written so it is said AV-i-tor (never "aveetor" / "avitur").
  python film/hotel/v2/vo_v2.py render/hotel_film/vo2
"""
import json, os, subprocess, sys, time, urllib.error, urllib.request, wave

LINES = {
    "b01": 'Every hotel needs four things. <break time="0.8s" /> Constantly.',
    "b02": 'Chilled air.',
    "b03": 'Hot water.',
    "b04": 'Warm air.',
    "b05": 'And chilled water.',
    "b06": 'Today, <break time="0.3s" /> that takes a whole, complicated system.',
    "b07": 'And the standard HVAC system at its heart <break time="0.3s" /> only cools your hotel\'s air. <break time="1.0s" /> That\'s it.',
}
LILY = "pFZP5JQG7iQjIQuC4Bku"


def api(path, key, body):
    req = urllib.request.Request("https://api.elevenlabs.io" + path, data=json.dumps(body).encode(),
                                 headers={"xi-api-key": key, "Content-Type": "application/json", "User-Agent": "avitor-film/1.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def main():
    out = sys.argv[1]
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    key = os.environ.get("XI_KEY")
    os.makedirs(out, exist_ok=True)
    durs = {}
    for k, text in LINES.items():
        mp3 = os.path.join(out, k + ".mp3")
        if (only is None and not os.path.exists(mp3)) or (only and k in only):
            body = {"text": text, "model_id": "eleven_multilingual_v2",
                    "voice_settings": {"stability": 0.62, "similarity_boost": 0.75, "style": 0.08, "use_speaker_boost": True,
                                       "speed": 0.9}}
            for attempt in range(6):
                try:
                    open(mp3, "wb").write(api(f"/v1/text-to-speech/{LILY}?output_format=mp3_44100_128", key, body))
                    break
                except urllib.error.HTTPError as e:
                    if e.code != 429:
                        raise SystemExit(f"{k}: {e.code} {e.read()[:300]}")
                    time.sleep(2 + 2 * attempt)
        wav = os.path.join(out, k + ".wav")
        trim = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                "silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5:LRA=9")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", trim, "-ar", "48000", "-ac", "1", wav], check=True)
        with wave.open(wav) as w:
            durs[k] = round(w.getnframes() / w.getframerate(), 3)
        print(k, durs[k], flush=True)
    json.dump({"voice": LILY, "durations": durs, "lines": LINES}, open(os.path.join(out, "vo.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
