"""Film 01 v13 timeline: every scene timed to the real Lily lines (durations + word timestamps from the voice job).
python f01_timeline.py <vo_dir> src/f04/timeline04.json"""
import json, os, sys
vo, out = sys.argv[1], sys.argv[2]
D = json.load(open(os.path.join(vo, "vo.json")))["durations"]
W = json.load(open(os.path.join(vo, "words.json")))
GAP = 0.36
SCENES = [("open", ["a01", "a02"], 1.2, 0.5, [0.7]), ("thermal", ["a03"], 0.3, 1.2, []),
          ("heatout", ["b01"], 0.3, 0.8, []), ("boiler", ["b02"], 0.3, 0.7, []), ("twice", ["b03"], 0.3, 1.3, []),
          ("meet", ["c01", "c02"], 0.6, 0.8, [0.5]), ("inside", ["c03"], 0.4, 0.8, []), ("gas", ["c04", "c05"], 0.3, 1.0, [0.5]),
          ("plant", ["d01", "d02"], 0.4, 0.6, [0.5]), ("tank", ["d03"], 0.3, 0.8, []), ("uses", ["d04"], 0.3, 0.8, []),
          ("reheat", ["d05"], 0.3, 1.0, []), ("bill", ["e01", "e02", "e03"], 0.5, 0.7, [0.5, 0.5]),
          ("numbers", ["e04", "e05"], 0.3, 1.2, [0.6]), ("travel", ["f01", "f02"], 0.5, 1.4, [0.5]),
          ("data", ["g01"], 0.5, 0.8, []), ("sectors", ["g02", "g03"], 0.3, 0.8, [0.5]), ("list", ["g04", "g05"], 0.3, 1.0, [0.6]),
          ("win", ["h01"], 0.4, 1.0, []), ("close", ["h02", "h03"], 0.6, 4.6, [1.0])]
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
