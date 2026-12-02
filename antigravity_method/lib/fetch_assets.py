import json
import math
import os
import shutil
import urllib.request
from concurrent.futures import ThreadPoolExecutor

AM_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
REPO = os.path.abspath(os.path.join(AM_DIR, ".."))
SCRATCH = os.environ.get("AVITOR_WORK_DIR", "/tmp/avitor_new_method_cache")
PH_TEX = os.path.join(SCRATCH, "ph", "tex")
PH_MOD = os.path.join(SCRATCH, "ph", "models")
AV_TEX = os.path.join(SCRATCH, "avitor_tex")
IES_DIR = os.path.join(AM_DIR, "ies")
ART_DIR = os.path.join(AM_DIR, "art")

for d in (PH_TEX, PH_MOD, AV_TEX, IES_DIR, ART_DIR):
    os.makedirs(d, exist_ok=True)


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "AntigravityReview/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def download(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 100:
        return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "AntigravityReview/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    with open(dest, "wb") as f:
        f.write(data)
    return dest


def extract_avitor_decals():
    """Ensure transparent AVITOR wordmark & delta decals exist in AV_TEX (copying committed art/ first)."""
    needed = ("avitor_delta_color.png", "avitor_wordmark_color.png")
    all_ready = True
    for fn in needed:
        dst = os.path.join(AV_TEX, fn)
        if os.path.exists(dst) and os.path.getsize(dst) > 100:
            continue
        for src in (
            os.path.join(REPO, "assets/standard/avitor/tex", fn),
            os.path.join(ART_DIR, fn),
        ):
            if os.path.exists(src) and os.path.getsize(src) > 100:
                shutil.copy2(src, dst)
                print(f"Copied {fn} -> {dst}")
                break
        if not os.path.exists(dst):
            all_ready = False
    if all_ready:
        return

    from PIL import Image
    import numpy as np
    proof_path = os.path.join(REPO, "assets/standard/avitor/proof.jpg")
    im = Image.open(proof_path).convert("RGB")
    w, h = im.size
    print(f"proof.jpg size: {w}x{h}")
    arr = np.asarray(im, dtype=np.float32)

    # Center tile is x in [w//3, 2*w//3]
    x0, x1 = w // 3, 2 * w // 3
    tile = arr[:, x0:x1, :]
    th, tw, _ = tile.shape

    def extract_region(ry0, ry1, rx0, rx1, out_name, target_ar=None):
        crop = tile[int(ry0 * th):int(ry1 * th), int(rx0 * tw):int(rx1 * tw), :]
        # Sample background powder-coat color from border pixels of the crop
        border = np.concatenate([
            crop[0:4, :, :].reshape(-1, 3),
            crop[-4:, :, :].reshape(-1, 3),
            crop[:, 0:4, :].reshape(-1, 3),
            crop[:, -4:, :].reshape(-1, 3),
        ], axis=0)
        bg = np.median(border, axis=0)
        # Distance from background
        diff = np.linalg.norm(crop - bg[None, None, :], axis=2)
        # Tight bounding box around foreground pixels
        mask = diff > 16.0
        ys, xs = np.where(mask)
        if len(ys) == 0:
            raise RuntimeError(f"Could not locate foreground for {out_name}")
        pad = 3
        y_min, y_max = max(0, ys.min() - pad), min(crop.shape[0], ys.max() + pad + 1)
        x_min, x_max = max(0, xs.min() - pad), min(crop.shape[1], xs.max() + pad + 1)
        sub = crop[y_min:y_max, x_min:x_max, :]
        dsub = diff[y_min:y_max, x_min:x_max]

        # Smooth alpha matte + un-premultiply edge fringe against powder coat bg
        alpha = np.clip((dsub - 10.0) / 38.0, 0.0, 1.0)
        # Boost solid ink alpha
        alpha = np.where(alpha > 0.65, np.minimum(1.0, alpha * 1.25), alpha)
        # Recover unblended foreground color on semi-transparent edge pixels
        a_safe = np.maximum(alpha, 0.08)[..., None]
        fg = np.clip((sub - bg[None, None, :] * (1.0 - alpha[..., None])) / a_safe, 0.0, 255.0)
        # For very low alpha, keep dark/neutral to avoid bright halo
        fg = np.where(alpha[..., None] < 0.05, 0.0, fg)

        rgba = np.dstack([fg, alpha * 255.0]).astype(np.uint8)
        out = Image.fromarray(rgba, mode="RGBA")
        # Upscale 4x with Lanczos for crisp anti-aliased decal in Cycles
        nw, nh = out.size[0] * 4, out.size[1] * 4
        if target_ar is not None:
            # Pad canvas transparently to exact aspect ratio (h/w = target_ar) expected by avitor/build.py
            cur_ar = nh / nw
            if cur_ar < target_ar:
                canv_h = int(round(nw * target_ar))
                canv = Image.new("RGBA", (nw, canv_h), (0, 0, 0, 0))
                out_up = out.resize((nw, nh), Image.Resampling.LANCZOS)
                canv.paste(out_up, (0, (canv_h - nh) // 2))
                out = canv
            else:
                canv_w = int(round(nh / target_ar))
                canv = Image.new("RGBA", (canv_w, nh), (0, 0, 0, 0))
                out_up = out.resize((nw, nh), Image.Resampling.LANCZOS)
                canv.paste(out_up, ((canv_w - nw) // 2, 0))
                out = canv
        else:
            out = out.resize((nw, nh), Image.Resampling.LANCZOS)

        dest = os.path.join(AV_TEX, out_name)
        out.save(dest)
        print(f"Saved {dest} ({out.size}, bg={bg.round(1)})")
        return dest

    # Delta logo is top-right of the cabinet in center tile (~x: 0.56-0.76, y: 0.17-0.30)
    extract_region(0.195, 0.275, 0.60, 0.715, "avitor_delta_color.png", target_ar=800 / 1024)
    # Wordmark is lower center of cabinet (~x: 0.35-0.68, y: 0.62-0.76)
    extract_region(0.62, 0.76, 0.35, 0.68, "avitor_wordmark_color.png", target_ar=501 / 2048)


def fetch_polyhaven_textures():
    tex_ids = [
        "plaster_grey_04",
        "marble_01",
        "oak_veneer_01",
        "fine_grained_wood",
        "wool_boucle",
        "rough_linen",
        "concrete_pavers_02",
        "beige_wall_001",
        "terrazzo_tiles",
    ]
    tasks = []
    for tid in tex_ids:
        meta = get_json(f"https://api.polyhaven.com/files/{tid}")
        for channel in ("Diffuse", "Rough", "nor_gl"):
            ch = meta.get(channel)
            if not ch:
                continue
            res_dict = ch.get("2k") or ch.get("1k")
            if not res_dict:
                continue
            # Prefer png, fallback to exr or jpg
            fmt = "png" if "png" in res_dict else ("exr" if "exr" in res_dict else "jpg")
            info = res_dict[fmt]
            ext = fmt
            dest = os.path.join(PH_TEX, tid, f"{tid}_{channel.lower()}_2k.{ext}")
            tasks.append((info["url"], dest))

    print(f"Downloading {len(tasks)} Poly Haven 2K texture maps...")
    with ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(lambda t: download(*t), tasks))
    print("Textures ready.")


def fetch_polyhaven_models():
    model_ids = [
        "sofa_03",
        "sofa_02",
        "modern_arm_chair_01",
        "side_table_01",
        "tree_small_02",
        "shrub_01",
        "shrub_02",
        "modern_coffee_table_01",
        "ceramic_vase_02",
        "brass_vase_03",
        "potted_plant_01",
        "potted_plant_02",
        "potted_plant_04",
        "brass_diya_lantern",
        "brass_pot_01",
        "brass_pan_01",
        "brass_vase_01",
        "tea_set_01",
        "throw_pillows_01",
        "wooden_bowl_01",
        "wicker_basket_02",
        "planter_box_01",
        "fern_02",
        "mid_century_lounge_chair",
        "ceramic_pot",
        "brass_candleholders",
        "side_table_tall_01",
    ]
    tasks = []
    for mid in model_ids:
        meta = get_json(f"https://api.polyhaven.com/files/{mid}")
        blend_info = meta.get("blend", {})
        res_dict = blend_info.get("2k") or blend_info.get("1k")
        if not res_dict or "blend" not in res_dict:
            print(f"WARN: no blend for {mid}")
            continue
        b = res_dict["blend"]
        mdir = os.path.join(PH_MOD, mid)
        tasks.append((b["url"], os.path.join(mdir, f"{mid}.blend")))
        for rel_path, inc in b.get("include", {}).items():
            tasks.append((inc["url"], os.path.join(mdir, rel_path)))
        # Also grab thumbnail to check appearance
        tasks.append((f"https://cdn.polyhaven.com/asset_img/thumbs/{mid}.png?height=300", os.path.join(mdir, "thumb.png")))

    print(f"Downloading {len(tasks)} Poly Haven model files...")
    with ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(lambda t: download(*t), tasks))
    print("Models ready.")


def write_ies_files():
    """Write real LM-63-1995 IES photometric files for clean architectural recessed downlights & sconces."""
    def make_ies(path, half_angle_deg, soft_tail=0.06, up_lobe=0.0):
        v_angles = list(range(0, 181, 5))
        vals = []
        ha = max(5.0, half_angle_deg)
        for a in v_angles:
            if a <= 90:
                # Smooth cosine^n + soft architectural feather
                x = a / ha
                c = math.exp(-0.693 * (x ** 2.6)) * (1.0 - soft_tail) + soft_tail * max(0.0, math.cos(math.radians(a))) ** 1.5
                if a > 82:
                    c *= max(0.0, (90 - a) / 8.0)
                vals.append(round(1000.0 * c, 1))
            else:
                if up_lobe > 0:
                    a_up = 180 - a
                    x = a_up / (ha * 1.15)
                    c = up_lobe * math.exp(-0.693 * (x ** 2.4))
                    if a < 98:
                        c *= max(0.0, (a - 90) / 8.0)
                    vals.append(round(1000.0 * c, 1))
                else:
                    vals.append(0.0)
        lines = [
            "IESNA:LM-63-1995",
            "[TEST] Architectural Recessed Downlight",
            "[MANUFAC] AVITOR Architectural Spec",
            "TILT=NONE",
            f"1 1200 1.0 {len(v_angles)} 1 1 2 0.08 0.08 0.02",
            "1.0 1.0 12.0",
            " ".join(str(a) for a in v_angles),
            "0",
            " ".join(str(v) for v in vals),
        ]
        with open(path, "w") as f:
            f.write("\n".join(lines) + "\n")

    make_ies(os.path.join(IES_DIR, "downlight_36deg.ies"), 22.0, soft_tail=0.04, up_lobe=0.0)
    make_ies(os.path.join(IES_DIR, "downlight_55deg.ies"), 34.0, soft_tail=0.06, up_lobe=0.0)
    make_ies(os.path.join(IES_DIR, "sconce_updown.ies"), 28.0, soft_tail=0.03, up_lobe=0.72)
    print("IES profiles ready.")


def make_art_canvases():
    """Generate tasteful minimalist textured gallery canvases if not already present."""
    p1 = os.path.join(ART_DIR, "gallery_art_01.png")
    p2 = os.path.join(ART_DIR, "gallery_art_02.png")
    if os.path.exists(p1) and os.path.exists(p2):
        print("Gallery art already present.")
        return
    from PIL import Image, ImageFilter
    import numpy as np
    rng = np.random.default_rng(42)
    W, H = 1024, 1280
    # Canvas 1: warm architectural wabi-sabi minimalist plaster relief art
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[:, :] = [232, 224, 211]
    yy, xx = np.mgrid[0:H, 0:W]
    xn, yn = xx / W, yy / H

    # Organic warm ochre arch + deep charcoal line + soft terracotta block
    arch = ((xn - 0.48) ** 2 / 0.13 + (yn - 0.56) ** 2 / 0.16) < 1.0
    arch = arch & (yn < 0.78)
    base[arch] = [184, 149, 114]

    # Soft stone-grey offset crescent
    c2 = ((xn - 0.62) ** 2 / 0.07 + (yn - 0.36) ** 2 / 0.055) < 1.0
    base[c2] = [138, 127, 115]

    # Fine deep espresso architectural line
    line1 = (np.abs(xn - 0.33) < 0.0045) & (yn > 0.22) & (yn < 0.80)
    line2 = (np.abs(yn - 0.72) < 0.004) & (xn > 0.25) & (xn < 0.74)
    base[line1 | line2] = [44, 39, 35]

    # Subtle linen weave + plaster grain
    grain = rng.normal(0, 4.5, (H, W, 1))
    weave = (np.sin(xx * 0.8) * 1.5 + np.sin(yy * 0.8) * 1.5)[..., None]
    img = np.clip(base + grain + weave, 0, 255).astype(np.uint8)
    im = Image.fromarray(img).filter(ImageFilter.GaussianBlur(radius=0.6))
    im.save(os.path.join(ART_DIR, "gallery_art_01.png"))

    # Canvas 2: companion diptych (muted warm stone + burnt umber horizon)
    base2 = np.zeros((H, W, 3), dtype=np.float32)
    base2[:, :] = [228, 221, 209]
    band = (yn > 0.52) & (yn < 0.82) & (xn > 0.14) & (xn < 0.86)
    base2[band] = [156, 114, 84]
    circle = ((xn - 0.42) ** 2 / 0.045 + (yn - 0.36) ** 2 / 0.032) < 1.0
    base2[circle] = [68, 63, 58]
    img2 = np.clip(base2 + grain + weave, 0, 255).astype(np.uint8)
    im2 = Image.fromarray(img2).filter(ImageFilter.GaussianBlur(radius=0.6))
    im2.save(os.path.join(ART_DIR, "gallery_art_02.png"))
    print("Gallery art ready.")


if __name__ == "__main__":
    extract_avitor_decals()
    fetch_polyhaven_textures()
    fetch_polyhaven_models()
    write_ies_files()
    make_art_canvases()
    print("ALL ASSETS FETCHED AND PREPARED.")
