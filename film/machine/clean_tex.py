"""Clean the AI scan's baked texture without moving anything: same UVs, same geometry, new finishes.
    python clean_tex.py <work_dir>   (needs tex1.png = scan base colour, housing_mask.png, copper_mask.png from masks.py)
Writes base_clean.png (sRGB) and rm_clean.png (glTF layout: G = roughness, B = metallic), 2048 px.
  housing (outer skin, from the geometry)    -> even RAL 9016 white powder coat; rust edges and grime gone
  copper stubs (from the geometry)           -> copper
  inside: red shell -> satin red, teal shell -> teal, light parts -> white PVC/pump bodies, mid -> steel, dark -> charcoal"""
import sys, os, cv2, numpy as np
W = sys.argv[-1]; R = 2048
src = cv2.imread(os.path.join(W, "tex1.png"))[:, :, :3]
up = cv2.resize(src, (R, R), interpolation=cv2.INTER_LANCZOS4)
smooth = cv2.bilateralFilter(up, 9, 40, 7)
hsv = cv2.cvtColor(smooth, cv2.COLOR_BGR2HSV).astype(np.float32)
H, Sa, V = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
used = V > 0.02
house = cv2.dilate((cv2.imread(os.path.join(W, "housing_mask.png"), 0) > 0).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
copper = cv2.dilate((cv2.imread(os.path.join(W, "copper_mask.png"), 0) > 0).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
orange = (H >= 12) & (H <= 48) & (Sa > 0.3) & (V > 0.2)
red = ((H < 12) | (H > 340)) & (Sa > 0.35) & (V > 0.12)
teal = (H >= 165) & (H <= 220) & (Sa > 0.22) & (V > 0.15)
L = cv2.cvtColor(smooth, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
blur = cv2.GaussianBlur(L, (0, 0), 12)
detail = np.clip(L - blur, -0.25, 0.25)
# one label per texel, then a majority filter inside the machine so each part is one clean colour (no grime blotches)
lab = np.full((R, R), -1, np.int8)
rules = [(copper & used, 0), (house & used & (V < 0.17) & ~orange, 1), (house & used, 2), (red & used, 3), (teal & used, 4),
         (used & (Sa < 0.25) & (V > 0.40), 5), (used & (Sa < 0.3) & (V > 0.22), 6), (used, 7)]
for m, k in rules: lab[(lab < 0) & m] = k
inner = lab >= 3
votes = np.stack([cv2.GaussianBlur(((lab == k) & inner).astype(np.float32), (0, 0), 7) for k in range(3, 8)])
best = (votes.argmax(0) + 3).astype(np.int8)
lab = np.where(inner, best, lab)
out = np.zeros((R, R, 3), np.float32); rough = np.full((R, R), 0.5, np.float32); metal = np.zeros((R, R), np.float32)
FIN = {0: ((70, 118, 196), 0.4, 0.27, 1.0, None), 1: ((40, 42, 45), 0.3, 0.45, 0.2, None), 2: ((227, 230, 232), 0.12, 0.36, 0.0, (0.96, 0.05)),
       3: ((42, 52, 178), 0.35, 0.40, 0.0, None), 4: ((160, 122, 30), 0.35, 0.38, 0.0, None), 5: ((228, 229, 228), 0.25, 0.32, 0.0, (0.88, 0.15)),
       6: ((168, 172, 176), 0.4, 0.33, 0.6, (0.8, 0.35)), 7: ((36, 38, 41), 0.5, 0.5, 0.15, (0.85, 0.4))}
for k, (bgr, kd, r, mt, shade) in FIN.items():
    m = lab == k
    c = np.array(bgr, np.float32) / 255
    sh = 1.0 + kd * detail[m]
    if shade is not None: sh = sh * (shade[0] + shade[1] * np.clip(blur[m], 0, 1))
    out[m] = np.clip(c[None, :] * sh[:, None], 0, 1); rough[m] = r; metal[m] = mt
o8 = (out * 255).astype(np.uint8); mask = used.astype(np.uint8); k = np.ones((5, 5), np.uint8)
for _ in range(3):                                                                    # pad charts: no black bleeding in
    grown = cv2.dilate(o8, k); o8 = np.where(mask[..., None] > 0, o8, grown); mask = cv2.dilate(mask, k)
cv2.imwrite(os.path.join(W, "base_clean.png"), o8)
rm = np.zeros((R, R, 3), np.uint8); rm[..., 1] = (rough * 255).astype(np.uint8); rm[..., 0] = (metal * 255).astype(np.uint8)
cv2.imwrite(os.path.join(W, "rm_clean.png"), rm)
cv2.imwrite(os.path.join(W, "panel_mask.png"), (house * 255).astype(np.uint8))          # the x-ray uses the housing mask
print("clean texture written")
