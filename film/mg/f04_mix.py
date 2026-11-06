"""Film 04 (factories) soundtrack: Lily on the timeline, a soft room tone, transitions and small effects (no music, like the keynote).
python f04_mix.py <timeline04.json> <vo_wav_dir> <out.wav>"""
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
       {"t": word("thermal", {"thermal"}, 0.2), "k": "hit"},
       {"t": sc["heatout"]["start"], "t1": sc["twice"]["end"], "k": "hum"},
       {"t": word("twice", {"twice"}, 0.3), "k": "tap"},
       {"t": word("meet", {"meet"}, 0.0), "k": "chime"},
       {"t": sc["fridge"]["start"], "t1": sc["four"]["end"], "k": "hum"},
       {"t": word("idea", {"takes"}, 0.2), "k": "tap"},
       {"t": sc["plant"]["start"], "t1": sc["uses"]["end"], "k": "hum"},
       {"t": word("plant", {"chilled"}, 0.5), "t1": sc["uses"]["end"], "k": "water"},
       {"t": word("tank", {"570", "seventy"}, 0.6), "k": "hit"},
       {"t": word("bill", {"forty", "40"}, 0.6), "k": "swell"},
       {"t": word("numbers", {"85", "eighty"}, 0.6), "k": "hit"},
       {"t": word("travel", {"30", "thirty"}, 0.6), "k": "chime"},
       {"t": word("proof", {"proof"}, 0.2), "k": "swell"},
       {"t": word("proof", {"every"}, 0.9), "k": "chime"},
       {"t": word("win", {"notified"}, 0.6), "k": "chime"},
       {"t": sc["close"]["start"], "t1": sc["close"]["end"], "k": "hum"},
       {"t": word("close", {"weather"}, 0.0), "k": "hit"}]
voice = [(v["start"], os.path.join(vo_dir, v["key"] + ".wav")) for s in T["scenes"] for v in s["vo"]]
SND.build(T["total"], ev, voice, out, pad=False)
print("mixed", out, T["total"])
