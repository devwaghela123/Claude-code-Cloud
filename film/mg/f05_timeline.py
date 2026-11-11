"""Film 05 (Enrich) timeline: scenes timed to the real Lily lines.
python f05_timeline.py ../../render/results/film05/vo src/f05/timeline05.json"""
import json, os, sys
vo, out = sys.argv[1], sys.argv[2]
D = json.load(open(os.path.join(vo, "vo.json")))["durations"]
W = json.load(open(os.path.join(vo, "words.json")))
GAP = 0.75
SCENES = [("open", ["e01", "e02"], 1.6, 0.9, [0.9]), ("day", ["e03"], 0.5, 1.2, []),
          ("oldway", ["e04", "e05", "e06"], 0.5, 0.6, [0.5, 0.6]), ("twice", ["e07"], 0.3, 1.2, []),
          ("meet", ["e08", "e09"], 0.6, 0.8, [0.7]), ("numbers", ["e10", "e11"], 0.3, 1.2, [0.6]), ("gas", ["e12"], 0.3, 1.0, []),
          ("fit", ["e13", "e14", "e15"], 0.5, 1.4, [0.6, 0.7]), ("rush", ["e16", "e17", "e18", "e19"], 0.6, 1.2, [0.6, 0.6, 0.5]),
          ("winter", ["e20"], 0.6, 1.4, []), ("per1000", ["e21", "e22", "e23"], 0.5, 0.8, [0.6, 0.7]),
          ("power", ["e24", "e25"], 0.3, 1.8, [0.6]), ("safe", ["e26"], 0.6, 1.0, []), ("app", ["e27", "e28"], 0.4, 1.2, [0.6]),
          ("sizes", ["e29"], 0.4, 1.3, []), ("close", ["e30"], 1.0, 6.5, [])]
t, res = 0.0, []
for name, keys, pre, post, gaps in SCENES:
    pre, post, gaps = pre + 0.45, post + 1.3, [g + 0.25 for g in gaps]
    start, cur, v = t, t + pre, []
    for i, k in enumerate(keys):
        v.append({"key": k, "start": round(cur, 3), "dur": D[k], "words": W.get(k, [])})
        cur += D[k] + (gaps[i] if i < len(gaps) else GAP)
    t = cur - (gaps[len(keys) - 1] if len(keys) - 1 < len(gaps) else GAP) + post
    res.append({"name": name, "start": round(start, 3), "end": round(t, 3), "vo": v})
json.dump({"total": round(t, 3), "scenes": res}, open(out, "w"), indent=0)
print("total", round(t, 2), [(s["name"], round(s["end"] - s["start"], 1)) for s in res])
