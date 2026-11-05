"""Film 01 v13 timeline: every scene timed to the real Lily lines (durations + word timestamps from the voice job).
python f01_timeline.py <vo_dir> src/f01/timeline01.json"""
import json, os, sys
vo, out = sys.argv[1], sys.argv[2]
D = json.load(open(os.path.join(vo, "vo.json")))["durations"]
W = json.load(open(os.path.join(vo, "words.json")))
GAP = 0.42
SCENES = [("intro", ["h01", "h02"], 1.0, 0.7, [0.8]), ("basics", ["h03", "h04"], 0.3, 1.0, []), ("home", ["h05", "h06"], 0.5, 0.9, []),
          ("yard", ["h07"], 0.5, 1.1, []), ("pipes", ["h08"], 0.4, 1.4, []), ("bedroom", ["h09"], 0.7, 1.0, []),
          ("liters", ["h10", "h11"], 0.5, 1.2, [0.6]), ("bath", ["h12"], 0.7, 1.1, []), ("kitchen", ["h13"], 0.7, 1.0, []),
          ("floor", ["h14"], 0.7, 1.2, []), ("together", ["h15"], 0.6, 1.5, []), ("hard", ["h16"], 0.5, 0.7, []),
          ("vrfheat", ["h17"], 0.3, 0.8, []), ("geysers", ["h18"], 0.3, 0.8, []), ("twice", ["h19"], 0.3, 1.5, []),
          ("capture", ["c01"], 0.5, 1.1, []), ("power", ["h20"], 0.4, 1.0, []), ("drive", ["h21b"], 0.4, 1.3, []), ("fault", ["h22", "h23"], 0.7, 1.1, [0.6]),
          ("service", ["h24", "h25"], 0.4, 1.3, [0.6]), ("office", ["o01", "o02"], 0.4, 1.2, [0.8]), ("big", ["b01"], 0.4, 1.4, []),
          ("fits", ["h26", "h27"], 0.4, 1.3, [0.7]), ("omt", ["h29"], 1.0, 1.2, []), ("close", ["h30"], 0.7, 5.4, [])]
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
