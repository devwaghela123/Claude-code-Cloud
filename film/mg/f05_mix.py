"""Film 05 (Enrich) soundtrack: Lily on the timeline, a soft room tone, transitions and small effects (no music, like the keynote).
python f05_mix.py <timeline05.json> <vo_wav_dir> <out.wav>"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import prod_sound as SND

tl, vo_dir, out = sys.argv[1:4]
T = json.load(open(tl))
sc = {s["name"]: s for s in T["scenes"]}
def word(name, words, frac=0.5, n=0):
    for v in sc[name]["vo"]:
        c = 0
        for w in v["words"]:
            if w["w"].lower().strip(".,!?'\"") in words:
                if c == n: return v["start"] + w["s"]
                c += 1
    v = sc[name]["vo"][0]; return v["start"] + v["dur"] * frac
ev = [{"t": 0.0, "t1": T["total"], "k": "room"}]
for s in T["scenes"][1:]:
    ev.append({"t": max(0, s["start"] - 0.45), "k": "whoosh", "pan": 0.0})
ev += [{"t": 1.0, "k": "swell"},
       {"t": sc["oldway"]["start"], "t1": sc["twice"]["end"], "k": "hum"},
       {"t": word("twice", {"twice"}, 0.8), "k": "tap"},
       {"t": word("meet", {"meet"}, 0.0), "k": "chime"},
       {"t": word("numbers", {"sixteen"}, 0.2), "k": "tap"}, {"t": word("numbers", {"fifty-five", "fifty"}, 0.4), "k": "tap"},
       {"t": word("numbers", {"seven"}, 0.6), "k": "tap"}, {"t": word("numbers", {"thirty"}, 0.8), "k": "tap"},
       {"t": sc["fit"]["start"], "t1": sc["rush"]["end"], "k": "hum"},
       {"t": word("fit", {"chilled"}, 0.5), "t1": sc["rush"]["end"], "k": "water"},
       {"t": word("rush", {"570", "five"}, 0.6), "k": "hit"},
       {"t": word("power", {"forty", "40"}, 0.4), "k": "swell"},
       {"t": word("power", {"nine"}, 0.6), "k": "hit"},
       {"t": word("safe", {"pauses"}, 0.5), "k": "tap"},
       {"t": word("app", {"books"}, 0.4), "k": "chime"},
       {"t": word("sizes", {"seven"}, 0.2), "k": "swell"},
       {"t": sc["close"]["start"], "t1": sc["close"]["end"], "k": "hum"},
       {"t": word("close", {"weather"}, 0.0), "k": "hit"}]
voice = [(v["start"], os.path.join(vo_dir, v["key"] + ".wav")) for s in T["scenes"] for v in s["vo"]]
SND.build(T["total"], ev, voice, out, pad=False)
print("mixed", out, T["total"])
