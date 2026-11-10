"""2D mock-ups: the v2 stickers on the original closed CAD renders of AVITOR, one sheet per family.
Each sticker is a real-size rectangle on a face of the machine, projected through the camera solved from the render
(print/miniature/tools/fitcam*.py: body W : D : H = 0.69 : 0.32 : 1, body height taken as 1240 mm), then lit by the
render's own shading so it sits on the panel instead of floating over it.
   python mockup.py <out_dir>"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TEX = os.path.join(HERE, "..", "glb", "tex")
SCRATCH = os.environ.get("CAMS", "/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
UP = 3                                  # renders are 471/506 x 628; work at 3x
HB = 1240.0                             # body height in mm (= 1 unit of the camera solve)
FAMS = [("F1", "blue_hour", "Blue Hour", 6), ("F2", "porcelain", "Porcelain", 10), ("F3", "machined_plate", "Machined Plate", 2),
        ("F4", "thermal", "Thermal", 14), ("F5", "signal", "Signal", 3), ("F6", "terracotta", "Terracotta", 8),
        ("F7", "instrument", "Instrument", 4), ("F8", "editorial_brutalism", "Editorial Brutalism (experiment)", 0)]
SIZE = {"B01": (300, 90), "W01": (180, 120), "T03": (170, 105), "T04": (170, 105), "C01": (74, 30), "C03": (74, 30),
        "T06": (240, 80), "T02": (160, 110), "B08": (170, 80), "T01": (170, 125), "T05": (170, 90)}
SAFETY = {"T02", "T03", "T04", "T05", "T06", "C01", "C03"}

def cam(p):
    W, D, yaw, pitch, dist, f, cx, cy, tz = p
    t = np.array([0, 0, tz]); c = t + dist * np.array([np.sin(yaw) * np.cos(pitch), -np.cos(yaw) * np.cos(pitch), np.sin(pitch)])
    fwd = (t - c) / np.linalg.norm(t - c); right = np.cross(fwd, [0, 0, 1]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    def proj(X):
        v = np.array(X) - c; x, y, z = v @ right, v @ up, v @ fwd
        return np.array([cx + f * x / z, cy - f * y / z]) * UP
    return proj

def homography(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    b = np.array(dst, float).reshape(-1)
    h = np.linalg.solve(np.array(A, float), b); return np.append(h, 1).reshape(3, 3)

def die_mask(w, h, r_px, circle=False):
    m = Image.new("L", (w * 4, h * 4), 0); d = ImageDraw.Draw(m)
    if circle: d.ellipse((0, 0, w * 4 - 1, h * 4 - 1), fill=255)
    else: d.rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), radius=max(0, r_px * 4), fill=255)
    return m.resize((w, h), Image.LANCZOS)

def place(base, shade_ref, proj, key, code, centre, U, radius_mm):
    """centre (world units), U = unit vector along the sticker's width on the face; height runs up (+Z)."""
    w_mm, h_mm = SIZE[code]
    tex = Image.open(os.path.join(TEX, key, f"{code}.jpg")).convert("RGB")
    tw, th = tex.size
    rr = radius_mm if code[0] != "P" else min(radius_mm, 4)
    alpha = die_mask(tw, th, rr * tw / w_mm)
    c = np.array(centre); U = np.array(U, float); Z = np.array([0, 0, 1.0])
    hw, hh = w_mm / HB / 2, h_mm / HB / 2
    world = [c - U * hw + Z * hh, c + U * hw + Z * hh, c + U * hw - Z * hh, c - U * hw - Z * hh]
    dst = [proj(X) for X in world]
    Hm = homography([(0, 0), (tw, 0), (tw, th), (0, th)], dst)
    Hi = np.linalg.inv(Hm); Hi = Hi / Hi[2, 2]
    rgba = tex.copy(); rgba.putalpha(alpha)
    warped = rgba.transform(base.size, Image.PERSPECTIVE, tuple(Hi.reshape(-1)[:8]), resample=Image.BICUBIC)
    warped = warped.filter(ImageFilter.GaussianBlur(0.55))            # match the render's softness
    # light it with the render: panel luminance / panel white
    lum = np.asarray(base.convert("L").filter(ImageFilter.GaussianBlur(6)), float) / shade_ref
    shade = np.clip(lum, 0.55, 1.12)[..., None]
    rgb = np.asarray(warped.convert("RGB"), float) * shade
    a = np.asarray(warped.split()[3], float)[..., None] / 255.0
    # a hairline contact shadow under the lower edge (vinyl thickness)
    sh = warped.split()[3].transform(base.size, Image.AFFINE, (1, 0, -1.2, 0, 1, -1.6), resample=Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.6))
    sa = np.asarray(sh, float)[..., None] / 255.0 * 0.22
    b = np.asarray(base, float)
    b = b * (1 - sa * (1 - a))
    out = b * (1 - a) + rgb * a
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def front_view(key, radius):
    p = np.load(os.path.join(SCRATCH, "cam_front.npy")); W, D = p[0], p[1]; proj = cam(p)
    base = Image.open(os.path.join(ROOT, "materials", "02_product_renders", "render_front_closed.jpeg")).convert("RGB")
    base = base.resize((base.width * UP, base.height * UP), Image.LANCZOS)
    ref = np.percentile(np.asarray(base.convert("L"), float), 92)
    F, L = -D / 2, -W / 2
    Uf, Ul = (1, 0, 0), (0, -1, 0)                         # along the front face (to the right); along the left side (towards the front)
    for code, x, z in (("W01", 0.229, 0.855), ("T03", 0.232, 0.515), ("B01", -0.02, 0.355)):
        base = place(base, ref, proj, key, code, (x, F, z), Uf, radius)
    for code, y, z in (("C01", -0.008, 0.37), ("C03", 0.055, 0.162), ("T04", 0.0, 0.088)):
        base = place(base, ref, proj, key, code, (L, y, z), Ul, radius)
    return base

def coil_view(key, radius):
    """coil-side render: its 'front' face is the machine's back (coil grille), its visible side is the machine's right side"""
    p = np.load(os.path.join(SCRATCH, "cam_coil.npy")); W, D = p[0], p[1]; proj = cam(p)
    base = Image.open(os.path.join(ROOT, "materials", "02_product_renders", "render_coil_side_closed.jpeg")).convert("RGB")
    base = base.resize((base.width * UP, base.height * UP), Image.LANCZOS)
    ref = np.percentile(np.asarray(base.convert("L"), float), 92)
    F, L = -D / 2, -W / 2
    for code, x, z in (("T06", 0.01, 0.30),):
        base = place(base, ref, proj, key, code, (x, F, z), (1, 0, 0), radius)
    for code, y, z in (("T02", 0.0, 0.80), ("B08", 0.0, 0.645), ("T01", 0.0, 0.30), ("T05", 0.0, 0.135)):
        base = place(base, ref, proj, key, code, (L, y, z), (0, -1, 0), radius)
    return base

def sheet(code_f, key, name, radius, fv, cv):
    H = fv.height; gap = 60
    W = fv.width + cv.width + gap * 3
    sh = Image.new("RGB", (W, H + 300), (236, 236, 238))
    sh.paste(fv, (gap, 170)); sh.paste(cv, (gap * 2 + fv.width, 170))
    d = ImageDraw.Draw(sh)
    fb = os.path.join(HERE, "..", "fonts")
    t1 = ImageFont.truetype(os.path.join(fb, "Archivo-800-w125.ttf"), 64); t2 = ImageFont.truetype(os.path.join(fb, "Inter-500.ttf"), 30)
    d.text((gap, 50), f"{code_f}  {name}", font=t1, fill=(18, 24, 38))
    d.text((gap, 128), "AVITOR outdoor unit, closed, with the stickers a production unit carries (real size, solved perspective).", font=t2, fill=(95, 100, 110))
    d.text((gap, H + 198), "Front + pipe side:  wordmark plate · 3-year warranty ★ · moving-fan warning · connection labels · hot-water caution", font=t2, fill=(95, 100, 110))
    d.text((gap, H + 242), "Coil side + service side:  keep clear · electrical danger · service numbers · rating plate · refrigerant caution", font=t2, fill=(95, 100, 110))
    return sh

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for code_f, key, name, radius in FAMS:
        fv, cv = front_view(key, radius), coil_view(key, radius)
        if cv.height != fv.height: cv = cv.resize((int(cv.width * fv.height / cv.height), fv.height), Image.LANCZOS)
        sheet(code_f, key, name, radius, fv, cv).save(os.path.join(OUT, f"AVITOR_mockup_{code_f}_{key}.jpg"), quality=90)
        print("ok", code_f)
