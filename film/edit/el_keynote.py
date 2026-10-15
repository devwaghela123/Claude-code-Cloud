"""Re-voice the keynote with ElevenLabs without re-rendering the picture.
Each line starts where the old line started (visuals stay in sync with the first word); a line that would overrun its
slot is sped up slightly (never slowed). Then the soundtrack is rebuilt and muxed onto the existing video stream.

XI_KEY=sk_... python el_keynote.py <voice_id> <scratch_dir>
"""
import concurrent.futures as cf
import time
import urllib.error
import json
import os
import subprocess
import sys
import urllib.request
import wave

from mg_lines import MG

voice, S = sys.argv[1], sys.argv[2]
KEY = os.environ["XI_KEY"]
ROOT = os.path.join(os.path.dirname(__file__), "..")
MGD = os.path.join(ROOT, "mg")
raw, out = os.path.join(S, "el", "raw"), os.path.join(S, "el", "wav")
os.makedirs(raw, exist_ok=True); os.makedirs(out, exist_ok=True)


def tts(kt):
    k, t = kt
    dst = os.path.join(raw, f"{k}.mp3")
    if os.path.exists(dst) and os.path.getsize(dst) > 2000:
        return k                      # already generated with this voice: do not spend characters twice
    body = json.dumps({"text": t.replace("AVITOR", "Avitor"), "model_id": "eleven_multilingual_v2",
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.15, "use_speaker_boost": True}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128", data=body,
                                 headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                open(dst, "wb").write(r.read())
            return k
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(2 + 2 * attempt)    # free plan: 2 concurrent requests
    raise RuntimeError(f"{k}: still rate limited")


with cf.ThreadPoolExecutor(2) as ex:
    print("generated", list(ex.map(tts, MG)))

TL = json.load(open(os.path.join(MGD, "src", "timeline.json")))
vos = [v for s in TL["scenes"] for v in s["vo"]]
for i, v in enumerate(vos):
    nxt = vos[i + 1]["start"] if i + 1 < len(vos) else TL["total"] - 1.0
    slot = nxt - v["start"] - 0.2
    tmp = os.path.join(out, "_t.wav")
    clean = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(raw, f"{v['key']}.mp3"), "-af", clean + ",loudnorm=I=-18:TP=-1.5:LRA=11",
                    "-ar", "48000", "-ac", "1", tmp], check=True)
    with wave.open(tmp) as w:
        d = w.getnframes() / w.getframerate()
    tempo = max(1.0, d / slot)
    af = f"atempo={min(tempo, 1.15):.4f}" if tempo > 1.0 else "anull"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", af, "-ar", "48000", os.path.join(out, f"{v['key']}.wav")], check=True)
    print(f"{v['key']} {d:5.2f}s slot {slot:5.2f}s" + (f"  sped x{tempo:.3f}" if tempo > 1.0 else ""))
os.remove(os.path.join(out, "_t.wav"))

mix = os.path.join(S, "audio", "keynote_mix_el.wav")
subprocess.run(["python3", os.path.join(MGD, "tools_mix.py"), os.path.join(MGD, "src", "timeline.json"), out,
                os.path.join(S, "music", "heatwaves_inst.mp3"), mix], check=True)
for name in ("AVITOR_keynote_720p60.mp4", "AVITOR_keynote_720p60_preview.mp4"):
    src = os.path.join(ROOT, "out", name)
    tmpv = src + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k" if "preview" not in name else "128k", "-shortest", "-movflags", "+faststart", tmpv], check=True)
    os.replace(tmpv, src)
    print("muxed", name)
