"""Pick the best take per line, post-process into ../audio/v2raw/<key>.wav, write takes.md."""
import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "audio", "v2raw")
SLOT = dict(v01=6.9, v02=11.8, v03=4.4, v04=5.6, v05=7.8, v06=7.3, v07=11.5, v08=11.4, v09=8.2, v10=5.6,
            v11=12.1, v12=5.2, v13=8.5, v14=5.5)
PAD, BREATH = 0.12, 0.25          # 2 x 60 ms trim pad + a small breath before the next line

rows = []
for f in sys.argv[1:] or ["scores_final.json"]:
    rows += json.load(open(os.path.join(HERE, f)))
g = collections.defaultdict(list)
for d in rows:
    g[d["id"].split("_")[0]].append(d)

os.makedirs(OUT, exist_ok=True)
lines = ["| line | take | duration s | slot s | fits | UTMOS | WER | F0 std st | takes ok/total |", "|---|---|---|---|---|---|---|---|---|"]
for k in sorted(g):
    ok = [d for d in g[k] if d["wer"] <= 0.05 and d["ends_ok"] and not d["spelled"] and d["max_gap"] <= 1.2 and d["clip"] == 0]
    slot = SLOT.get(k)
    fit = [d for d in ok if slot is None or d["speech"] + PAD + BREATH <= slot]
    fit = [d for d in fit if d["f0std"] >= 2.0] or fit       # avoid flat (robotic) takes when possible
    pick = max(fit, key=lambda d: d["utmos"]) if fit else min(ok, key=lambda d: d["speech"])
    dst = os.path.join(OUT, f"{k}.wav")
    dur = float(subprocess.run([sys.executable, os.path.join(HERE, "post.py"), os.path.join(HERE, "takes", pick["id"] + ".wav"), dst],
                               capture_output=True, text=True, check=True).stdout)
    fits = "" if slot is None else ("yes" if dur + BREATH <= slot else f"NO (+{dur + BREATH - slot:.2f}s, {100 * (dur + BREATH) / slot - 100:.1f}%)")
    lines.append(f"| {k} | {pick['id']} | {dur:.2f} | {slot or '-'} | {fits or '-'} | {pick['utmos']:.2f} | {pick['wer'] * 100:.0f}% | {pick['f0std']:.1f} | {len(ok)}/{len(g[k])} |")
open(os.path.join(HERE, "takes.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
