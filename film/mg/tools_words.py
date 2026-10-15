"""Word timestamps for every voice line (faster-whisper, CPU), so visuals can land on the spoken word.
python tools_words.py <vo_dir> <out.json>"""
import json, os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
vo_dir, out = sys.argv[1], sys.argv[2]
model = WhisperModel("small.en", device="cpu", compute_type="int8")
res = {}
for fn in sorted(os.listdir(vo_dir)):
    if not fn.endswith(".wav"):
        continue
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(vo_dir, fn), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    segs, _ = model.transcribe(np.frombuffer(pcm, np.float32), word_timestamps=True, beam_size=5, language="en")
    words = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in s.words]
    res[fn[:-4]] = words
    print(fn, " ".join(w["w"] for w in words))
json.dump(res, open(out, "w"), indent=0)
