"""Kunwar card machine (Dev, 4 Dec): the AVITOR cut-out in light brown, like the unit in Smeet's video, with a white
label plate carrying the colour lockup (as on the real machine) in place of the faded render decal.
In: assets/avitor_hero_white_hi.png · Out: assets/avitor_hero_tan_hi.png.  Colour only; nothing else on the body changes."""
from PIL import Image, ImageDraw
import numpy as np, cv2, pathlib
H = pathlib.Path(__file__).parent
LOCKUP = H.parents[1] / 'materials/08_brand/logo_system/out/AVITOR/05_PNG_transparent_3000px/AVITOR_lockup_colour.png'
im = Image.open(H / 'assets/avitor_hero_white_hi.png').convert('RGBA'); a = np.array(im).astype(float)
rgb = a[..., :3] / 255; al = a[..., 3]
L = rgb.mean(-1); sat = rgb.max(-1) - rgb.min(-1)
ss = lambda x, e0, e1: (lambda t: t * t * (3 - 2 * t))(np.clip((x - e0) / (e1 - e0), 0, 1))
mask = ss(L, 0.52, 0.66) * (1 - ss(sat, 0.06, 0.14)) * (al > 0)       # painted body: bright and neutral
TAN = np.array([200, 183, 152]) / 255.0                                   # lit panel colour, light brown
out = rgb * (1 - mask[..., None]) + rgb * (TAN / 0.955) * mask[..., None]
A = a.copy(); A[..., :3] = np.clip(out * 255, 0, 255); A = A.astype(np.uint8)
# erase the faded render decal (AVITOR wordmark on the lower panel)
x0, y0, x1, y1 = 720, 1200, 1140, 1400
reg = A[y0:y1, x0:x1, :3].astype(float); panel = np.median(reg.reshape(-1, 3), 0)
m = ((np.abs(reg - panel).max(-1) > 10) * 255).astype(np.uint8); m = cv2.dilate(m, np.ones((7, 7), np.uint8))
full = np.zeros(A.shape[:2], np.uint8); full[y0:y1, x0:x1] = m
A[..., :3] = cv2.cvtColor(cv2.inpaint(cv2.cvtColor(A[..., :3], cv2.COLOR_RGB2BGR), full, 9, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB)
# white label plate with the colour lockup; verticals stay vertical, horizontals follow the panel seams (slope -0.075)
S, PW, PH, s = 3, 270, 150, -0.075
plate = Image.new('RGBA', (PW * S, PH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(plate)
d.rounded_rectangle([0, 0, PW * S - 1, PH * S - 1], radius=5 * S, fill=(240, 240, 237, 255), outline=(190, 184, 172, 255), width=S)
lk = Image.open(LOCKUP); lw = int(PW * S * 0.76); lk = lk.resize((lw, int(lw * lk.height / lk.width)), Image.LANCZOS)
plate.alpha_composite(lk, ((PW * S - lk.width) // 2, (PH * S - lk.height) // 2))
cx, cy = 928, 1300; X0 = cx - PW / 2; Y0 = cy - PH / 2 - s * PW / 2
W, Hh = im.size
wa = np.array(plate.transform((W, Hh), Image.AFFINE, (S, 0, -S * X0, -S * s, S, -S * (Y0 - s * X0)), resample=Image.BICUBIC)).astype(float)
alpha = wa[..., 3:] / 255
# light the plate like the panel it sits on: white paint under the same light reads about 0.9 of paper white
Lp = cv2.GaussianBlur(cv2.cvtColor(A[..., :3], cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 25)
shade = np.clip(Lp / panel.mean(), 0.85, 1.03)[..., None] * 0.91
A[..., :3] = np.clip(A[..., :3] * (1 - alpha) + wa[..., :3] * shade * alpha, 0, 255).astype(np.uint8)
Image.fromarray(A, 'RGBA').save(H / 'assets/avitor_hero_tan_hi.png')
print('ok')
