"""Film 02 v3 timeline: every scene timed to the real Lily lines (durations + word timestamps from the voice job).
python f02_timeline.py ../../render/results/film02v3/vo src/f02/timeline02.json"""
import json, os, sys
vo, out = sys.argv[1], sys.argv[2]
D = json.load(open(os.path.join(vo, "vo.json")))["durations"]
W = json.load(open(os.path.join(vo, "words.json")))
GAP = 0.55
SCENES = [("intro", ["v01", "v02"], 1.4, 0.9, [1.0]), ("basics", ["v03", "v04"], 0.3, 1.0, []),
          ("venue", ["v05", "v06"], 0.5, 0.9, []), ("yard", ["v07"], 0.5, 1.1, []), ("pipes", ["v08"], 0.4, 1.4, []),
          ("salon", ["v09"], 0.7, 1.0, []), ("liters", ["w10", "w11"], 0.6, 1.4, [0.7]), ("treat", ["w12"], 0.7, 1.2, []),
          ("gym", ["w13"], 0.7, 0.9, []), ("treadmill", ["w14"], 0.5, 1.5, []), ("showers", ["w15"], 0.6, 1.1, []),
          ("together", ["v13"], 0.6, 1.5, []), ("vrf", ["w16", "w17", "w18", "w19"], 0.7, 1.3, [0.6, 0.6, 0.7]),
          ("power", ["v17", "w20"], 0.4, 1.6, [1.0]), ("fault", ["v19", "v20"], 0.7, 1.1, [0.6]),
          ("service", ["v21", "v22"], 0.5, 1.6, [0.8]), ("fits", ["v23", "v24"], 0.4, 1.3, [0.7]),
          ("omt", ["v25", "v26"], 1.3, 1.1, [1.1]), ("close", ["v27"], 0.9, 6.5, [])]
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
