"""Build src/timeline.json from the voice lines: every scene is timed to the real recording."""
import json, sys, wave, os
vo_dir, out = sys.argv[1], sys.argv[2]
def dur(k):
    with wave.open(os.path.join(vo_dir, f"{k}.wav")) as w:
        return w.getnframes() / w.getframerate()
SCENES = [("intro", ["m01"], 0.9, 1.3), ("waste", ["m02"], 0.4, 0.7), ("twice", ["m03"], 0.3, 1.4),
          ("three", ["m04"], 0.7, 0.4), ("again", ["m05"], 0.2, 0.9), ("one", ["m06"], 0.3, 2.6),
          ("how1", ["m07"], 0.5, 0.7), ("how2", ["m08"], 0.2, 0.7), ("how3", ["m09"], 0.2, 1.4),
          ("liters", ["m10"], 0.5, 1.2), ("power", ["m11"], 0.3, 1.4), ("temps", ["m12"], 0.5, 1.4),
          ("compare", ["m13"], 0.5, 1.6), ("who", ["m14"], 0.5, 1.4), ("recap", ["m15"], 0.5, 1.6),
          ("omt", ["m16"], 1.0, 0.9), ("promise", ["m17"], 0.3, 1.6), ("close", ["m18"], 0.8, 4.2)]
t, res = 0.0, []
for name, keys, pre, post in SCENES:
    start = t
    vo, cur = [], t + pre
    for k in keys:
        d = dur(k)
        vo.append({"key": k, "start": round(cur, 3), "dur": round(d, 3)})
        cur += d
    t = cur + post
    res.append({"name": name, "start": round(start, 3), "end": round(t, 3), "vo": vo})
json.dump({"total": round(t, 3), "scenes": res}, open(out, "w"), indent=1)
print("total", round(t, 1), "s")
