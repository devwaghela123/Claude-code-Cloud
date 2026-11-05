"""Film 01 v13 soundtrack: Lily on the timeline, a soft room tone, transitions and small effects (no music, like the keynote).
python f01_mix.py <timeline01.json> <vo_wav_dir> <out.wav>"""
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
ev += [{"t": 1.0, "k": "swell"}, {"t": word("intro", {"both"}), "k": "chime"},
       {"t": sc["pipes"]["start"], "t1": sc["together"]["end"], "k": "hum"},
       {"t": word("bath", {"shower"}), "t1": sc["together"]["end"], "k": "water"},
       {"t": word("liters", {"seventy", "570"}, 0.1), "k": "hit"},
       {"t": sc["hard"]["start"], "t1": sc["twice"]["end"], "k": "hum"},
       {"t": word("twice", {"pay"}, 0.1), "k": "tap"},
       {"t": word("capture", {"captures"}, 0.3), "k": "swell"},
       {"t": word("capture", {"570", "seventy"}, 0.6), "k": "hit"},
       {"t": word("power", {"forty", "40"}, 0.6), "k": "swell"},
       {"t": word("drive", {"delhi"}, 0.6), "k": "chime"},
       {"t": word("fault", {"attention"}, 0.4), "k": "tap"},
       {"t": word("fault", {"notified"}, 0.8), "k": "chime"},
       {"t": word("service", {"tap"}, 0.45), "k": "tap"}, {"t": word("service", {"tap"}, 0.45) + 0.3, "k": "chime"},
       {"t": word("big", {"customised"}, 0.3), "k": "chime"},
       {"t": sc["omt"]["start"] + 0.4, "k": "swell"},
       {"t": sc["omt"]["vo"][0]["start"], "t1": sc["close"]["end"], "k": "hum"},
       {"t": word("close", {"weather"}, 0.0), "k": "hit"}]
voice = [(v["start"], os.path.join(vo_dir, v["key"] + ".wav")) for s in T["scenes"] for v in s["vo"]]
SND.build(T["total"], ev, voice, out, pad=False)
print("mixed", out, T["total"])
