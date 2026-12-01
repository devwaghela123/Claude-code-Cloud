"""Hotels v2 opening voice, take 3: Lily with the keynote's exact settings (film/edit/el_keynote.py: eleven_multilingual_v2,
stability 0.5, similarity 0.75, style 0.15, normal speed), full conversational sentences, no forced breaks.
  python film/hotel/v2/vo_k.py render/hotel_film/vo4
"""
import json, os, subprocess, sys, urllib.request, wave

LINES = {
    "k01": "Every great hotel runs on four things. Every hour, of every day.",
    "k02": "Rooms that stay cool, however hot it gets outside. Hot water, the moment a guest turns the tap. "
           "Warm air, on a cold winter morning. And chilled water, running quietly behind every wall.",
    "k03": "Today, that takes a whole system of separate machines. And the standard HVAC system at its heart only cools "
           "your air. That's it.",
}
LILY = "pFZP5JQG7iQjIQuC4Bku"
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
durs = {}
for k, t in LINES.items():
    mp3 = os.path.join(out, k + ".mp3")
    body = json.dumps({"text": t.replace("AVITOR", "Avitor"), "model_id": "eleven_multilingual_v2",
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.15, "use_speaker_boost": True}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{LILY}?output_format=mp3_44100_128", data=body,
                                 headers={"xi-api-key": os.environ["XI_KEY"], "Content-Type": "application/json", "User-Agent": "avitor-film/1.0"})
    open(mp3, "wb").write(urllib.request.urlopen(req, timeout=180).read())
    wav = os.path.join(out, k + ".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5:LRA=9", "-ar", "48000", "-ac", "1", wav], check=True)
    with wave.open(wav) as w:
        durs[k] = round(w.getnframes() / w.getframerate(), 3)
    print(k, durs[k])
json.dump({"durations": durs, "lines": LINES}, open(os.path.join(out, "vo.json"), "w"), indent=1)
