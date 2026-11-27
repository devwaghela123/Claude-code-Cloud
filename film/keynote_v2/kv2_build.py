"""Keynote v2: build a batch of .blend files (one per shot source) for one Modal job, and write /tmp/multi.json.

  KV2_BATCH=plates python film/keynote_v2/kv2_build.py      (batch names below)
Each entry runs film/keynote_v2/kv2_one.py in its own process (every scene script resets Blender).
"""
import json
import os
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
REQUIRES = ["assets", "antigravity_method", "film/keynote_v2", "film/lib", "film/tools", "film/f05v4"]
P = [2560, 1440]
BATCHES = {
    # plates: one frame each at 2560x1440 (the edit moves slowly inside them at 60 fps)
    "plates": [
        ("ag_living", "ag:living", {"res": P}), ("ag_bedroom", "ag:bedroom", {"res": P}),
        ("ag_bathroom", "ag:bathroom", {"res": P}), ("ag_kitchen", "ag:kitchen", {"res": P}),
        ("ag_pool", "ag:bungalow_pool", {"res": P}), ("ag_court", "ag:court", {"res": P}),
        ("nm8b_study", "nm8b:1", {"res": P, "nm8b_frame": 1, "camera": "Cam_1_study"}),
        ("nm8b_roof", "nm8b:2", {"res": P, "nm8b_frame": 2, "camera": "Cam_2_roof"}),
        ("nm8b_laundry", "nm8b:3", {"res": P, "nm8b_frame": 3, "camera": "Cam_3_laundry"}),
        ("stage", "py:film/keynote_v2/kv2_stage.py", {"res": P, "keep_frames": True}),
    ],
    "stage": [("stage", "py:film/keynote_v2/kv2_stage.py", {"res": P, "keep_frames": True})],
    # re-renders with every pipe's emission cut (Antigravity's court / cutaway scripts carry a glowing pipe shader)
    "fix": [
        ("m_court", "ag:court", {"frames": 360, "push": 0.9}),
        ("m_cutaway", "ag:cutaway", {"frames": 360, "push": 0.6}),
        ("ag_court", "ag:court", {"res": P}),
        ("ag_pool", "ag:bungalow_pool", {"res": P}),
    ],
    "extra": [("stage", "py:film/keynote_v2/kv2_stage.py", {"res": P, "keep_frames": True, "only": "11-11"})],
    # motion: native 60 fps camera moves at 1920x1080
    "motion": [
        ("m_one", "ag:studio_reveal", {"frames": 540, "push": 0.55, "lights_up": 1.6}),
        ("m_court", "ag:court", {"frames": 360, "push": 0.9}),
        ("m_cutaway", "ag:cutaway", {"frames": 360, "push": 0.6}),
        ("m_pool", "ag:bungalow_pool", {"frames": 240, "push": 1.2, "rise": 0.15}),
        ("m_wastehot", "py:film/keynote_v2/kv2_regular.py", {"frames": 300, "push": 0.25, "camera": "Cam_WasteHot", "freeze_at": 2}),
        ("regular", "py:film/keynote_v2/kv2_regular.py", {"res": P, "keep_frames": True}),
        ("floor", "py:film/keynote_v2/stills_nm8.py", {"res": P, "frame": 3, "camera": "Cam_3_floor"}),
        ("stage", "py:film/keynote_v2/kv2_stage.py", {"res": P, "keep_frames": True, "only": "3-3"}),
    ],
}


def main():
    name = os.environ.get("KV2_BATCH") or os.environ.get("BATCH") or (sys.argv[1] if len(sys.argv) > 1 else "plates")
    out = []
    for bid, scene, spec in BATCHES[name]:
        blend = f"/tmp/kv2_{bid}.blend"
        if spec.get("keep_frames"):        # a multi-frame builder that saves itself (frames = its plates)
            env = dict(os.environ, SET_BLEND=blend)
            r = subprocess.run([sys.executable, os.path.join(REPO, scene.split(":", 1)[1])], env=env,
                               capture_output=True, text=True)
            print(r.stdout[-1500:], r.stderr[-1500:])
            import re
            m = re.search(r"BUILT .* \[(.*)\]", r.stdout)
            n = len(m.group(1).split(",")) if m else 0
            if r.returncode or not os.path.exists(blend):
                print("KV2 FAILED", bid); continue
            out.append({"id": bid, "blend": blend, "frames": spec.get("only", f"1-{n}")})
            continue
        r = subprocess.run([sys.executable, os.path.join(REPO, "film", "keynote_v2", "kv2_one.py"), scene, blend, json.dumps(spec)],
                           capture_output=True, text=True)
        tail = (r.stdout + r.stderr)[-1200:]
        if r.returncode or not os.path.exists(blend):
            print("KV2 FAILED", bid, tail); continue
        fr = json.load(open(blend + ".json"))["frames"]
        print("KV2 OK", bid, fr, os.path.getsize(blend) // 2**20, "MB")
        out.append({"id": bid, "blend": blend, "frames": fr})
    json.dump(out, open("/tmp/multi.json", "w"), indent=1)
    print("BUILT multi", len(out), "blends:", [o["id"] for o in out])


if __name__ == "__main__":
    main()
