"""Film 02 plates on Modal: photoreal stills (RealVisXL v4, OpenRAIL++ licence) + depth maps (Depth-Anything-V2-Small,
Apache-2.0) for depth-based camera moves. Weights come from Hugging Face (ungated) and are cached in a Modal volume.

  modal run film/tools/film02_modal.py --job render/film02/<job>.json --out render/out/<name>

Job: {"name", "plates": [{"id", "prompt", "seeds": [..]}], "negative", "steps", "guidance"}
Writes <out>/plates/<id>_<seed>.png (1920x1088) and <id>_<seed>_depth.png (16-bit, near = bright).
"""
import io
import json
import os
import time

import modal

app = modal.App("avitor-film02")
hf = modal.Volume.from_name("avitor-hf-cache", create_if_missing=True)
image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install("torch==2.5.1", "diffusers==0.31.0", "transformers==4.46.3", "accelerate==1.1.1", "safetensors",
                 "pillow", "numpy<2", "sentencepiece", "huggingface_hub==0.26.2")
    .env({"HF_HOME": "/hf", "HF_HUB_ENABLE_HF_TRANSFER": "0"})
)
MODEL = "SG161222/RealVisXL_V4.0"
DEPTH = "depth-anything/Depth-Anything-V2-Small-hf"


@app.function(gpu="L40S", image=image, volumes={"/hf": hf}, timeout=1800, max_containers=1, scaledown_window=2)
def make(plates: list, common: dict) -> list:
    import numpy as np
    import torch
    from PIL import Image
    from diffusers import StableDiffusionXLPipeline, StableDiffusionXLImg2ImgPipeline, DPMSolverMultistepScheduler
    from transformers import pipeline as hf_pipeline
    t0 = time.time()
    try:                                           # fp16 weights only (half the download), full weights if absent
        pipe = StableDiffusionXLPipeline.from_pretrained(MODEL, torch_dtype=torch.float16, variant="fp16")
    except Exception as e:                         # noqa: BLE001
        print("no fp16 variant:", type(e).__name__)
        pipe = StableDiffusionXLPipeline.from_pretrained(MODEL, torch_dtype=torch.float16)
    pipe = pipe.to("cuda")
    print(f"model ready at {time.time() - t0:.0f}s", flush=True)
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True)
    refine = StableDiffusionXLImg2ImgPipeline(**pipe.components)
    depth = hf_pipeline("depth-estimation", model=DEPTH, device=0)
    hf.commit()
    out = []
    for plate, seed in [(p, sd) for p in plates for sd in p["seeds"]]:
        g = torch.Generator("cuda").manual_seed(seed)
        img = pipe(prompt=plate["prompt"], negative_prompt=common["negative"], width=1344, height=768,
                   num_inference_steps=common.get("steps", 32), guidance_scale=common.get("guidance", 5.0), generator=g).images[0]
        big = img.resize((1920, 1088), Image.LANCZOS)
        g = torch.Generator("cuda").manual_seed(seed + 1)
        big = refine(prompt=plate["prompt"], negative_prompt=common["negative"], image=big, strength=0.30,
                     num_inference_steps=30, guidance_scale=common.get("guidance", 5.0), generator=g).images[0]
        d = depth(big)["predicted_depth"]
        d = torch.nn.functional.interpolate(d[None, None] if d.dim() == 2 else d[None], size=(1088, 1920), mode="bicubic")[0, 0]
        d = d.cpu().numpy()
        d = (d - d.min()) / max(d.max() - d.min(), 1e-6)
        dpng = Image.fromarray((d * 65535).astype(np.uint16))
        b1, b2 = io.BytesIO(), io.BytesIO()
        big.save(b1, "PNG")
        dpng.save(b2, "PNG")
        out.append((f"{plate['id']}_{seed}", b1.getvalue(), b2.getvalue()))
        print(f"{plate['id']} seed {seed} done at {time.time() - t0:.0f}s", flush=True)
    return out


@app.local_entrypoint()
def main(job: str, out: str):
    J = json.load(open(job))
    os.makedirs(os.path.join(out, "plates"), exist_ok=True)
    common = {k: J[k] for k in ("negative", "steps", "guidance") if k in J}
    t0 = time.time()
    todo = []                                       # plates already made (fetched from the cache) are never redone
    for pl in J["plates"]:
        seeds = [sd for sd in pl["seeds"] if not os.path.exists(os.path.join(out, "plates", f"{pl['id']}_{sd}.png"))]
        if seeds:
            todo.append(dict(pl, seeds=seeds))
    print("plates to make:", [(p["id"], p["seeds"]) for p in todo])
    J["plates"] = todo
    for name, png, dpng in (make.remote(todo, common) if todo else []):
        open(os.path.join(out, "plates", name + ".png"), "wb").write(png)
        open(os.path.join(out, "plates", name + "_depth.png"), "wb").write(dpng)
    secs = time.time() - t0
    cost = (secs + 40) * (0.000542 + 0.00008) if todo else 0.0        # rough: one L40S container + CPU/mem
    json.dump({"wall_s": round(secs, 1), "estimated_cost_usd": round(cost, 3)}, open(os.path.join(out, "plates_report.json"), "w"))
    print(f"plates done in {secs:.0f}s, ~${cost:.2f}")


# ---- The cut on Modal CPUs: one container per shot, reading plates and frames straight from the volumes ----------
v02 = modal.Volume.from_name("avitor-film02", create_if_missing=True)
frames_vol = modal.Volume.from_name("avitor-film01-frames", create_if_missing=True)
cut_image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("ffmpeg")
    .pip_install("numpy<2", "opencv-python-headless", "pillow")
    .add_local_dir("film/tools", "/root/film/tools")
    .add_local_dir("film/brand", "/root/film/brand")
    .add_local_dir("print/brochure/fonts/sf", "/root/print/brochure/fonts/sf")
)


@app.function(image=cut_image, cpu=4.0, memory=6144, timeout=1800, max_containers=24, volumes={"/v02": v02, "/frames": frames_vol})
def cut_shot(ctx: dict, si: int) -> bytes:
    import sys
    sys.path.insert(0, "/root/film/tools")
    import film02_cut as C
    t = time.time()
    seg = C.render_shot(dict(ctx, plates="/v02/plates", frames="/frames", tmp="/tmp"), si)
    print(f"shot {si}: {time.time() - t:.0f}s", flush=True)
    return open(seg, "rb").read()


@app.local_entrypoint()
def cut(job: str, vo: str, out: str):
    import sys
    import tempfile
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import film02_cut as C
    J = json.load(open(job))
    vo = vo if vo and os.path.isdir(vo) else None
    shots, total = C.timeline(J, C.load_durs(vo))
    tmp = tempfile.mkdtemp()
    ctx = dict(J=J, shots=shots)
    t0 = time.time()
    segs = []
    for si, data in enumerate(cut_shot.map([ctx] * len(shots), range(len(shots)))):
        segs.append(os.path.join(tmp, f"seg_{si:03d}.mp4"))
        open(segs[-1], "wb").write(data)
    secs = time.time() - t0
    print(f"{len(shots)} shots cut on Modal in {secs:.0f}s")
    C.finish_film(J, total, segs, vo, out, tmp)
    rep = os.path.join(os.path.dirname(out), "cut_report.json")
    json.dump({"wall_s": round(secs, 1), "shots": len(shots), "total_s": round(total, 1),
               "estimated_cost_usd": round(len(shots) * secs * 0.6 * (4 * 0.0000131 + 6 * 0.00000222), 3)}, open(rep, "w"))
