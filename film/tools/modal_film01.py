"""Film 01 production renders on Modal GPUs, with a hard dollar budget.

  modal run film/tools/modal_film01.py --job render/modal/film01_test.json --out render/out/film01_test

Job file: {"name", "budget_usd", "res": [w, h], "samples", "groups": [{"id", "gpu": "L4"|"L40S", "variant",
           "seconds", "tasks": [[shot, first_frame, last_frame, nopipes], ...]}]}
Each group is one container: it builds the set once (the pipe check must pass), then renders its tasks in order and
stops by itself before its `seconds` run out. Containers shut down 2 s after their last frame. Frames stream back as
they finish (PNG + AOV .npz + projected label anchors) and are also kept in the Modal volume avitor-film01-frames,
so a later job only renders what changed; a report with seconds and estimated cost is written to --out.
"""
import json
import os
import threading
import time

import modal

# Modal list prices per second (2026): GPU + CPU core + memory GiB. Used only for the estimate in the report.
RATE = {"L4": 0.000222, "L40S": 0.000542, "A10": 0.000306}
CPU, MEM_GB = 4.0, 12
CPU_RATE, MEM_RATE = 0.0000131, 0.00000222
COLD_START_S = 30

app = modal.App("avitor-film01")
ASSET_CMDS = [f"python /root/fetch_assets.py ph_model {m} 1k" for m in (
    "sofa_02", "modern_arm_chair_01", "modern_coffee_table_01", "dining_table", "dining_chair_02", "potted_plant_02",
    "potted_plant_04", "side_table_01", "ceramic_vase_02")]
ASSET_CMDS += [f"python /root/fetch_assets.py ph_tex {t} 1k" for t in (
    "marble_01", "herringbone_parquet", "large_floor_tiles_02", "fabric_pattern_07")]
ASSET_CMDS += [f"python /root/fetch_assets.py ph_hdri {h} 2k" for h in (
    "qwantani_late_afternoon_puresky", "qwantani_dusk_2_puresky")]
image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("libxi6", "libxxf86vm1", "libxfixes3", "libxrender1", "libgl1", "libegl1", "libxkbcommon0", "libsm6",
                 "libice6", "libx11-6", "libgomp1")
    .pip_install("bpy==5.2.2", "OpenEXR", "numpy")
    .env({"ASSETS": "/assets"})
    .add_local_file("film/tools/fetch_assets.py", "/root/fetch_assets.py", copy=True)
    .run_commands(*ASSET_CMDS)
    .add_local_dir("film/lib", "/root/film/lib")
    .add_local_dir("film/scenes", "/root/film/scenes")
    .add_local_dir("materials/08_brand/logos_black", "/root/materials/08_brand/logos_black")
)


frames_vol = modal.Volume.from_name("avitor-film01-frames", create_if_missing=True)
cut_image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("ffmpeg", "libegl1", "libgl1", "libfontconfig1")
    .pip_install("skia-python", "numpy", "opencv-python-headless", "pillow")
    .add_local_dir("film/tools", "/root/film/tools")
    .add_local_dir("film/brand", "/root/film/brand")
)


@app.function(image=cut_image, cpu=4.0, memory=8192, timeout=1800, max_containers=16, volumes={"/cache": frames_vol})
def cut_scene(i: int, plan: dict) -> bytes:
    """One scene of the v8 cut, rendered from the stored frames (runs in parallel with the other scenes)."""
    import sys
    sys.path.insert(0, "/root/film/tools")
    import film01_v8_cut as C
    t = time.time()
    errs = C.render_scene("/cache", plan["scenes"], i, f"/tmp/seg_{i:02d}.mp4")
    print(f"scene {i} {plan['scenes'][i]['name']}: {time.time() - t:.0f}s, {errs} frame errors")
    return open(f"/tmp/seg_{i:02d}.mp4", "rb").read()


def _render_group(group, common):
    import sys
    t0 = time.time()
    os.environ.update(ASSETS="/assets", DEVICE="GPU", GPU_API=group.get("api", "CUDA"))
    sys.path.insert(0, "/root/film/scenes")
    import film01_prod as F
    log = {"id": group["id"], "gpu": group["gpu"], "variant": group["variant"], "frames": [], "stopped": None, "reused": 0}
    def tag_of(shot, nop, fr):
        return f"{shot}_{group['variant']}{'_np' if nop else ''}_{fr:03d}"
    def stored(tag):
        return not group.get("rerender") and all(os.path.exists(f"/cache/{tag}.{e}") for e in ("png", "npz", "json"))
    todo = [(sh, f0, f1, nop) for sh, f0, f1, nop in group["tasks"]
            if not all(stored(tag_of(sh, nop, fr)) for fr in range(f0, f1 + 1))]
    if not todo:
        log["reused"] = sum(f1 - f0 + 1 for _, f0, f1, _ in group["tasks"])
        log["total_s"] = round(time.time() - t0, 1)
        yield ("log", log)
        return
    F.build(group["variant"])
    log["build_s"] = round(time.time() - t0, 1)
    budget = group["seconds"]
    est = None
    done = False
    for shot, f0, f1, nop in group["tasks"]:
        F.setup_shot(shot, res=tuple(common["res"]), samples=common["samples"], nopipes=bool(nop))
        for fr in range(f0, f1 + 1):
            left = budget - (time.time() - t0)
            if left < (est or 25.0):
                log["stopped"] = f"time budget reached before {shot} frame {fr}"
                done = True
                break
            tag = tag_of(shot, nop, fr)
            if stored(tag):
                log["reused"] += 1
                continue
            ts = time.time()
            secs = F.render(fr, f"/tmp/{tag}")
            anchors = F.project(F.anchors(shot))
            wall = time.time() - ts
            est = wall * 1.1 + 0.3
            log["frames"].append([tag, round(secs, 2), round(wall, 2)])
            png, npz = open(f"/tmp/{tag}.png", "rb").read(), open(f"/tmp/{tag}.npz", "rb").read()
            for ext, data in (("png", png), ("npz", npz), ("json", json.dumps(anchors).encode())):
                open(f"/cache/{tag}.{ext}", "wb").write(data)       # kept on Modal: never render a frame twice
            yield ("frame", tag, png, npz, anchors)
        if done:
            break
    frames_vol.commit()
    log["total_s"] = round(time.time() - t0, 1)
    yield ("log", log)


common_fn = dict(image=image, cpu=CPU, memory=MEM_GB * 1024, timeout=1500, max_containers=8, scaledown_window=2,
                 volumes={"/cache": frames_vol})


@app.function(gpu="L4", **common_fn)
def render_l4(group: dict, common: dict):
    yield from _render_group(group, common)


@app.function(gpu="L40S", **common_fn)
def render_l40s(group: dict, common: dict):
    yield from _render_group(group, common)


def cost(gpu, seconds):
    if gpu == "CPU":
        return (4 * CPU_RATE + 8 * MEM_RATE) * seconds
    return (RATE[gpu] + CPU * CPU_RATE + MEM_GB * MEM_RATE) * seconds


@app.local_entrypoint()
def main(job: str, out: str, plan: str = ""):
    J = json.load(open(job))
    os.makedirs(os.path.join(out, "frames"), exist_ok=True)
    # (no file-by-file wipe: it took ~1 s a file. Frames are keyed by shot name; a changed shot gets re-rendered via
    #  "rerender": true in its group, everything already stored is reused.)
    planned = sum(cost(g["gpu"], g["seconds"] + COLD_START_S) for g in J["groups"])
    print(f"planned worst case ${planned:.3f} (budget ${J['budget_usd']})")
    if planned > J["budget_usd"] * 1.02:
        raise SystemExit("job plan exceeds its budget; trim group seconds")
    logs, anchors, lock = [], {}, threading.Lock()
    common = {"res": J["res"], "samples": J["samples"]}

    def go(g):
        fn = render_l40s if g["gpu"] == "L40S" else render_l4
        try:
            for item in fn.remote_gen(g, common):
                if item[0] == "frame":
                    _, tag, png, npz, anc = item
                    open(os.path.join(out, "frames", tag + ".png"), "wb").write(png)
                    open(os.path.join(out, "frames", tag + ".npz"), "wb").write(npz)
                    with lock:
                        anchors[tag] = anc
                    print(f"[{g['id']}] {tag}", flush=True)
                else:
                    with lock:
                        logs.append(item[1])
        except Exception as e:                      # a failed group must not hide the others' frames
            with lock:
                logs.append({"id": g["id"], "gpu": g["gpu"], "error": repr(e)[:400], "total_s": g["seconds"]})
    t0 = time.time()
    th = [threading.Thread(target=go, args=(g,)) for g in J["groups"]]
    for t in th:
        t.start()
    for t in th:
        t.join()
    spent = sum(cost(l["gpu"], l.get("total_s", 0) + (COLD_START_S if l["gpu"] != "CPU" else 0)) for l in logs)
    rep = {"job": J["name"], "wall_s": round(time.time() - t0, 1), "estimated_cost_usd": round(spent, 3),
           "budget_usd": J["budget_usd"], "groups": logs}
    for l in logs:
        fr = l.get("frames", [])
        if fr:
            l["mean_frame_s"] = round(sum(f[2] for f in fr) / len(fr), 2)
            l["cost_per_frame_usd"] = round(cost(l["gpu"], l["mean_frame_s"]), 5)
    if plan:                                        # v8: cut every scene in parallel on CPUs, from the stored frames
        PL = json.load(open(plan))
        os.makedirs(os.path.join(out, "segs"), exist_ok=True)
        tc = time.time()
        for i, data in enumerate(cut_scene.map(range(len(PL["scenes"])), kwargs={"plan": PL})):
            open(os.path.join(out, "segs", f"seg_{i:02d}.mp4"), "wb").write(data)
        cut_s = time.time() - tc
        print(f"cut {len(PL['scenes'])} scenes in {cut_s:.0f}s")
        logs.append({"id": "cut", "gpu": "CPU", "total_s": cut_s * min(len(PL["scenes"]), 16) * 0.6})
    json.dump(anchors, open(os.path.join(out, "anchors.json"), "w"))
    json.dump(rep, open(os.path.join(out, "report.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != "groups"}, indent=1))
