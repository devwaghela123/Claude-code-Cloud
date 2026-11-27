"""Hard spend cap for Modal jobs (Dev, 28 Nov 2026): Keynote v2 may spend at most US$10 of REAL money on projetx, and
only the free credit left on forbiddenelon (~$3). devwaghela44 is never used.

  python film/tools/spend_cap.py check  <account> <job_budget>   -> prints the budget this job may use, or exits 1
  python film/tools/spend_cap.py record <account> <job_name> <run_log>   -> appends the job's spend to the ledger

Spent so far = max(live Modal billing delta since the baseline, sum of the guard's own estimates in the ledger).
The batch guard (modal_batch.py) over-estimates real cost (measured 2.3x), so capping the guard at the remaining
amount keeps real spend under the cap. Billing can lag a few minutes; the ledger covers that gap.
"""
import json
import os
import re
import subprocess
import sys

LEDGER = os.path.join(os.path.dirname(__file__), "..", "..", "render", "spend", "ledger_keynote_v2.json")   # first entries
LEDGER_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "render", "spend", "keynote_v2")       # one file per job (no merge conflicts)
ACCOUNTS = {
    # baseline = 'Metered Cost' read 27 Nov 21:30 UTC, before any Keynote v2 job
    "projetx":   {"baseline": 39.01, "cap": 10.00, "kind": "real money (credit already used up)"},
    "forbidden": {"baseline": 27.02, "cap": 2.80,  "kind": "free credit only ($30 - $27.02, minus a margin)"},
}


def metered():
    try:
        out = subprocess.run(["modal", "billing", "summary"], capture_output=True, text=True, timeout=120).stdout
        m = re.search(r"Metered Cost:\s+([\d.]+)", out)
        return float(m.group(1)) if m else None
    except Exception:
        return None


def load():
    try:
        jobs = json.load(open(LEDGER))["jobs"]
    except Exception:
        jobs = []
    if os.path.isdir(LEDGER_DIR):
        for f in sorted(os.listdir(LEDGER_DIR)):
            if f.endswith(".json"):
                jobs.append(json.load(open(os.path.join(LEDGER_DIR, f))))
    return {"jobs": jobs}


def spent(acct):
    led = sum(j["usd"] for j in load()["jobs"] if j["account"] == acct)
    m = metered()
    bill = (m - ACCOUNTS[acct]["baseline"]) if m is not None else 0.0
    return max(led, bill), led, m


def main():
    cmd, acct = sys.argv[1], sys.argv[2]
    if acct not in ACCOUNTS:
        sys.exit(f"SPEND CAP: account '{acct}' is not allowed (only {list(ACCOUNTS)}; never devwaghela44)")
    cap = ACCOUNTS[acct]["cap"]
    if cmd == "check":
        want = float(sys.argv[3])
        s, led, m = spent(acct)
        left = cap - s
        print(f"SPEND CAP [{acct}, {ACCOUNTS[acct]['kind']}]: cap ${cap:.2f}, spent ${s:.2f} (ledger ${led:.2f}, "
              f"billing metered {m}), left ${left:.2f}", file=sys.stderr)
        if left < 0.15:
            sys.exit(f"SPEND CAP REACHED on {acct}: ${s:.2f} of ${cap:.2f}. Job refused.")
        print(f"{min(want, left - 0.05):.2f}")
    elif cmd == "record":
        name, log = sys.argv[3], sys.argv[4]
        txt = open(log).read() if os.path.exists(log) else ""
        vals = [float(v) for v in re.findall(r"spent ~\$([\d.]+)", txt)]
        usd = max(vals) if vals else 0.0
        os.makedirs(LEDGER_DIR, exist_ok=True)
        import time
        json.dump({"account": acct, "job": name, "usd": round(usd, 3), "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
                  open(os.path.join(LEDGER_DIR, f"{time.strftime('%Y%m%dT%H%M%S', time.gmtime())}_{name}.json"), "w"))
        tot = sum(j["usd"] for j in load()["jobs"] if j["account"] == acct)
        print(f"LEDGER {acct}: +${usd:.2f} ({name}) -> ${tot:.2f} of ${cap:.2f}")


if __name__ == "__main__":
    main()
