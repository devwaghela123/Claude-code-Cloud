"""Film 03 timeline: every scene timed to the real Lily lines (durations + word timestamps from the voice job).
python f03_timeline.py ../../render/results/film03/vo src/f03/timeline03.json"""
import json, os, sys
vo, out = sys.argv[1], sys.argv[2]
D = json.load(open(os.path.join(vo, "vo.json")))["durations"]
W = json.load(open(os.path.join(vo, "words.json")))
GAP = 0.55
SCENES = [("intro", ["t01", "t02", "t03"], 1.2, 1.0, [0.7, 0.6]), ("plan", ["t04c", "t05b"], 0.5, 0.8, []),
          ("rise", ["t06"], 0.4, 1.2, []), ("pipes", ["t07", "t08", "t09"], 0.4, 1.2, [0.4, 0.5]),
          ("liters", ["t10", "t11"], 0.5, 1.0, [0.5]), ("usual", ["t12", "t13", "t14"], 0.6, 0.9, [0.4, 0.5]),
          ("twice", ["t15", "t16"], 0.3, 1.1, [0.6]), ("morning", ["t17", "t18"], 0.4, 1.2, [0.6]), ("pool", ["p01", "p02"], 0.4, 1.3, [0.6]),
          ("power", ["t19", "t20", "t21"], 0.4, 1.1, [0.5, 0.5]), ("safe", ["t22", "t23", "t24"], 0.5, 1.3, [0.5, 0.6]),
          ("town", ["t25", "t26", "t27", "t28", "t29"], 0.6, 1.2, [0.4, 0.5, 0.6, 0.6]), ("range", ["t30"], 0.4, 1.2, []),
          ("recap", ["t31"], 0.4, 7.6, []), ("close", ["t32"], 0.5, 6.0, [])]
t, res = 0.0, []
for name, keys, pre, post, gaps in SCENES:
    start, cur, v = t, t + pre, []
    for i, k in enumerate(keys):
        v.append({"key": k, "start": round(cur, 3), "dur": D[k], "words": W.get(k, [])})
        cur += D[k] + (gaps[i] if i < len(gaps) else GAP)
    t = cur - (gaps[len(keys) - 1] if len(keys) - 1 < len(gaps) else GAP) + post
    res.append({"name": name, "start": round(start, 3), "end": round(t, 3), "vo": v})
json.dump({"total": round(t, 3), "scenes": res}, open(out, "w"), indent=0)
print("total", round(t, 2), [(s["name"], round(s["end"] - s["start"], 1)) for s in res])
