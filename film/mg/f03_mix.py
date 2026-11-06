"""Film 03 soundtrack: Lily on the timeline, room tone, soft transitions, small effects; no music.
python f03_mix.py <timeline03.json> <vo_wav_dir> <out.wav>"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import prod_sound as SND
tl, vo_dir, out = sys.argv[1:4]
T = json.load(open(tl)); sc = {s["name"]: s for s in T["scenes"]}
def word(name, words, frac=0.5, li=None):
    for i, v in enumerate(sc[name]["vo"]):
        if li is not None and i != li: continue
        for w in v["words"]:
            if w["w"].lower().strip(".,!?'\"%") in words: return v["start"] + w["s"]
    v = sc[name]["vo"][li or 0]; return v["start"] + v["dur"] * frac
ev = [{"t": 0.0, "t1": T["total"], "k": "room"}]
for s in T["scenes"][1:]: ev.append({"t": max(0, s["start"] - 0.4), "k": "whoosh"})
ev += [{"t": 1.0, "k": "swell"}, {"t": word("intro", {"one"}, 0.0, 1), "k": "chime"},
       {"t": sc["rise"]["start"] + 1.2, "k": "swell"},
       {"t": sc["pipes"]["start"], "t1": sc["liters"]["start"], "k": "water"},
       {"t": word("liters", {"570", "five"}, 0.2, 0), "k": "hit"},
       {"t": sc["usual"]["start"], "t1": sc["twice"]["end"], "k": "hum"},
       {"t": word("usual", {"six", "that's"}, 0.1, 2), "k": "clunk"},
       {"t": word("morning", {"waiting"}, 0.8, 1), "k": "chime"},
       {"t": sc["pool"]["start"], "t1": sc["pool"]["end"], "k": "water"},
       {"t": word("power", {"40", "forty"}, 0.6, 0), "k": "swell"},
       {"t": word("safe", {"attention"}, 0.4, 0), "k": "tap"}, {"t": word("safe", {"tap"}, 0.5, 1), "k": "tap"},
       {"t": word("town", {"scale"}, 0.5, 0), "k": "swell"}, {"t": word("town", {"hundred"}, 0.9, 3), "k": "chime"},
       {"t": sc["recap"]["start"] + 0.4, "k": "swell"},
       {"t": word("close", {"weather"}, 0.0), "k": "hit"}]
for i in range(15): ev.append({"t": sc["recap"]["start"] + 0.5 + 0.25 * i, "k": "tap", "pan": (i % 3 - 1) * 0.3})
voice = [(v["start"], os.path.join(vo_dir, v["key"] + ".wav")) for s in T["scenes"] for v in s["vo"]]
SND.build(T["total"], ev, voice, out, pad=False)
print("mixed", out, T["total"])
