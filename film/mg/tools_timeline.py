"""Build src/timeline.json from the voice lines: every scene is timed to the real recording."""
import json, sys, wave, os
vo_dir, out = sys.argv[1], sys.argv[2]
WORDS = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}
def dur(k):
    with wave.open(os.path.join(vo_dir, f"{k}.wav")) as w:
        return w.getnframes() / w.getframerate()
SCENES = [("intro", ["m01"], 1.5, 0.9), ("waste", ["m02"], 0.4, 0.7), ("twice", ["m03"], 0.3, 1.2),
          ("three", ["m04"], 0.6, 0.3), ("again", ["m05"], 0.2, 0.6), ("one", ["m06"], 0.3, 2.4),
          ("both", [], 0.0, 8.0),                      # no voice: cool rooms + hot water, at the same time
          ("liters", ["m10"], 0.5, 0.9), ("power", ["m11"], 0.3, 1.2), ("temps", ["m12"], 0.4, 1.3),
          ("compare", ["m13"], 0.4, 1.2), ("who", ["m14"], 0.4, 1.2), ("recap", ["m15"], 0.4, 1.4),
          ("omt", ["m16"], 1.3, 1.0), ("promise", ["m17"], 0.4, 1.6), ("close", ["m18"], 2.2, 6.5)]
t, res = 0.0, []
for name, keys, pre, post in SCENES:
    start = t
    vo, cur = [], t + pre
    for k in keys:
        d = dur(k)
        vo.append({"key": k, "start": round(cur, 3), "dur": round(d, 3), "words": WORDS.get(k, [])})
        cur += d
    t = cur + post
    res.append({"name": name, "start": round(start, 3), "end": round(t, 3), "vo": vo})
json.dump({"total": round(t, 3), "scenes": res}, open(out, "w"), indent=1)
print("total", round(t, 1), "s")
