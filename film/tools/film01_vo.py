"""Film 01 voice-over: ElevenLabs "Lily", one file per line, measured, loudness-matched.

  XI_KEY=... python film01_vo.py <out_dir>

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

LINES = {   # TTS spellings: "geezer" voices "geyser" correctly; "Avitor" avoids letter-by-letter reading
    "v01": "Every home pays for two things, every day. Cool rooms. And hot water.",
    "v02": "You pay your air conditioner to throw heat outside. Then you pay a geezer in every bathroom, to make heat again.",
    "v03": "A VRF also runs gas through copper into every ceiling, brazed joint by joint. If one leaks, the gas escapes "
           "unseen, and the fix happens inside your ceiling.",
    "v04": "Avitor stops you paying twice. It takes the heat your air conditioner throws away, and puts it into your hot "
           "water first.",
    "v05": "So, no geezers. A five-ton Avitor makes up to five hundred and seventy litres of hot water an hour.",
    "v06": "Inside: twin pumps. Four water pipes go into your home. Two cold, for the rooms. Two hot, for every bathroom. "
           "The gas stays outside, in the machine.",
    "v07": "They run together through the ceiling, to every room, and every bathroom.",
    "v08": "Water in your ceiling? Every AC already drains water there. Avitor's pipes are insulated, and pressure-tested "
           "for a full day before the ceiling closes. A leak is a wet patch you can see. Not gas escaping unseen.",
    "v09": "Repairs happen at the machine, outside. Replacing it? Close the valves, and swap it. The pipes in your home "
           "stay as they are.",
    "v10": "And it's all on your phone. If anything needs attention, Avitor goes into safe mode, not breakdown. And "
           "service is one tap away.",
    "v11": "Whatever you cool and heat with today, from a two-bedroom flat to a five-hundred-room hotel: up to forty "
           "percent less power.",
    "v12": "For homes from fifteen hundred square feet. Hotels, hospitals, offices, and industry.",
    "v13": "Avitor. Weather changes. Avitor doesn't.",
}
LINES_V8 = {
    "v01": "Every property needs two things, all day. Cool air. And hot water.",
    "v02": "Today, that takes two machines. Your AC throws the heat from your rooms outside. Then a geezer in every "
           "bathroom burns power to make heat again. You pay twice.",
    "v03": "Most are VRFs. Gas through copper in every ceiling, brazed joint by joint. One leak usually shuts the whole "
           "system down. And it only cools, so you still pay again to make your heat.",
    "v04": "Avitor does both, in one machine. It cools your rooms, and instead of throwing that heat away, it puts it "
           "into your hot water.",
    "v05": "When the tank is full, the spare heat goes outside. Day and night, it switches by itself.",
    "v06": "Up to five hundred and seventy litres of hot water an hour, from a five-ton Avitor. For showers and taps, warm "
           "floors, a heated pool, even a jacuzzi. Air from sixteen to thirty degrees. Water from seven to fifty-five.",
    "v07": "With the geezers gone, and one machine doing both jobs, it uses up to forty percent less power than a separate "
           "AC and geezers.",
    "v08": "Installing it? Water pipes. The machine goes on your terrace, ledge or shaft, its tank beside it. Pipes run to "
           "every room and bathroom, on hangers, insulated, tested with water for twenty-four hours. Then the ceiling "
           "closes. The gas stays at the machine.",
    "v09": "Already living there? Avitor can feed the hot-water lines your geezers use today.",
    "v10": "Water in your ceiling? Every AC already drains water there. And a leak is a wet patch you can see. Not gas you "
           "can't.",
    "v11": "Servicing one room? Only that room pauses. Every other room stays cool. The hot water keeps flowing.",
    "v12": "Control it all from the Avitor app. If anything goes wrong, our team is notified automatically. So you can "
           "sleep peacefully.",
    "v13": "Flats, villas, row houses and penthouses. Hotels, hospitals and offices run several, side by side. Every one "
           "with a three-year comprehensive warranty.",
    "v14": "Tell us about your property. We'll size Avitor for it. Weather changes. Avitor doesn't.",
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
    global LINES
    if len(sys.argv) > 2 and sys.argv[2] == "v8":
        LINES = LINES_V8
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
