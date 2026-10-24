"""Build src/timeline.json from the voice lines: every scene is timed to the real recording.
python tools_timeline.py <vo_dir> <out.json> <words.json> [<previous timeline.json> [<changed scene,...>]]

With a previous timeline, scenes that did not change keep their exact length and are shifted by a whole number of
frames, so their frames can be re-used from the previous render. The output then also carries:
  clock:  [[t, offset], ...]  world time = t - offset (particles, flows and fans stay continuous across a splice)
  splice: [{a, b, src, shift}]   frame ranges: src "old" = copy frame f - shift from the previous render, "new" = render
"""
import json, math, sys, wave, os
vo_dir, out = sys.argv[1], sys.argv[2]
WORDS = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}
PREV = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else None
FPS = 60
def dur(k):
    with wave.open(os.path.join(vo_dir, f"{k}.wav")) as w:
        return w.getnframes() / w.getframerate()
SCENES = [("intro", ["m01"], 1.5, 0.9), ("waste", ["m02c"], 0.4, 0.7), ("twice", ["m03"], 0.3, 1.2),
          ("three", ["m04"], 0.6, 0.3), ("again", ["m05"], 0.2, 0.6), ("one", ["m06"], 0.3, 2.4),
          ("both", ["m07c"], 0.5, 1.6),                 # cool rooms + hot water: both at the same time
          ("liters", ["m10"], 0.5, 0.9), ("power", ["m11"], 0.3, 1.2), ("temps", ["m12"], 0.4, 1.3),
          ("heater", ["m12h"], 0.4, 1.3),              # winter: warm air like a heater
          ("compare", ["m13"], 0.4, 1.2),
          ("property", ["m13q"], 0.4, 1.4),            # a home running everything at once: cool, warm, hot water, pool
          ("who", ["m14"], 0.4, 1.2),
          ("fits", ["m14f"], 0.4, 1.4),                # flats, bungalows, villas, row houses, penthouses
          ("recap", ["m15"], 0.4, 1.4),
          ("omt", ["m16"], 1.3, 1.0), ("promise", ["m17w"], 0.4, 1.6), ("close", ["m18"], 2.2, 6.5)]
CHANGED = set(sys.argv[5].split(",")) if len(sys.argv) > 5 else {"both", "heater", "property", "fits", "promise"}
SWAP = {"m03": "m03g", "m11": "m11g"}          # re-voiced lines that keep their slot (same words, within 0.1 s): only the audio changes
old = {s["name"]: s for s in PREV["scenes"]} if PREV else {}
t, res = 0.0, []
for name, keys, pre, post in SCENES:
    if PREV and name not in CHANGED and res and res[-1]["name"] in CHANGED:
        # land this re-used scene on a whole-frame shift from its old start (lengthen the changed scene before it)
        q = math.ceil(round((t - old[name]["start"]) * FPS, 6)) / FPS
        t = old[name]["start"] + q
        res[-1]["end"] = round(t, 6)
    start = t
    vo, cur = [], t + pre
    for k in keys:
        d = dur(k)
        vo.append({"key": k, "start": round(cur, 6), "dur": round(d, 6), "words": WORDS.get(k, [])})
        cur += d
    t = cur + post
    if PREV and name not in CHANGED:   # re-used: identical length and voice placement, only shifted
        o = old[name]; sh = start - o["start"]
        vo = [dict(v, start=round(v["start"] + sh, 6), key=SWAP.get(v["key"], v["key"])) for v in o["vo"]]
        t = o["end"] + sh
    res.append({"name": name, "start": round(start, 6), "end": round(t, 6), "vo": vo})
TL = {"total": round(t, 6), "scenes": res}
if PREV:
    sc = {s["name"]: s for s in res}
    shift = {n: round((sc[n]["start"] - old[n]["start"]) * FPS) for n in old}      # in frames
    for n in shift: assert abs(shift[n] - (sc[n]["start"] - old[n]["start"]) * FPS) < 1e-3, n
    # new renders: each changed run, carried 1.4 s into the next re-used scene (past its 1.2 s blend), so the
    # clock jump of the splice lands where only slow or symmetric things are on screen
    runs, cur = [], None
    for s in res:
        if s["name"] in CHANGED:
            if cur and cur[1] == s["name"]: pass
            cur = [s["start"], None, s["name"]]; runs.append(cur)
        elif cur and cur[1] is None:
            cur[1] = s["start"] + (0.0 if s["name"] == "close" else 1.4); cur.append(s["name"]); cur = None
    def prevoff(tp):                    # world-clock offset the previous cut used at its time tp
        off = 0.0
        for t0, o in PREV.get("clock", []):
            if tp >= t0 - 1e-4: off = o
        return off
    def woff(n, t):                     # offset that makes re-used frames of scene n (shown at t) keep their world time
        return round(shift[n] / FPS + prevoff(t - shift[n] / FPS), 6)
    clock, splice, f = [[0.0, 0.0]], [], 0
    for a, b, first, nxt in runs:
        fa, fb = round(a * FPS), round(b * FPS)
        if first == "promise":          # its start sits in the dark "one more thing": take the clock of what follows
            off = woff(nxt, fb / FPS)
        else:                           # continuous with the re-used scene before it
            prev_name = res[[s["name"] for s in res].index(first) - 1]["name"]
            off = woff(prev_name, fa / FPS - 1e-3)
        clock += [[round(fa / FPS, 6), off], [round(fb / FPS, 6), woff(nxt, fb / FPS)]]
        if fa > f:
            src_scene = next(s for s in reversed(res) if s["start"] * FPS <= f + 1e-6)
            splice.append({"a": f, "b": fa, "src": "old", "shift": shift[src_scene["name"]]})
        splice.append({"a": fa, "b": fb, "src": "new", "scenes": f"{first}..{nxt}"})
        f = fb
    nf = math.ceil(TL["total"] * FPS)
    splice.append({"a": f, "b": nf, "src": "old", "shift": shift["close"]})
    # an old run may span several scenes; they must share one shift (true when no changed scene sits between them)
    for sp in splice:
        if sp["src"] == "old":
            names = [s["name"] for s in res if s["end"] * FPS > sp["a"] + 0.5 and s["start"] * FPS < sp["b"] - 0.5]
            assert len({shift[n] for n in names}) == 1, (sp, names)
    TL["clock"], TL["splice"] = clock, splice
json.dump(TL, open(out, "w"), indent=1)
print("total", round(t, 2), "s")
for sp in TL.get("splice", []): print(sp, round((sp["b"] - sp["a"]) / FPS, 2), "s")
