"""Subtle photo grade for the brochure images: balance, tone curve, local contrast, clarity, vibrance, split tone.
python grade_photos.py in.jpg out.jpg [--warm]
--warm: for warm-story images (heated floors): no white-balance pull and no cool shadows.
--pipes: also lift the glowing floor-heating pipes (saturated orange in the lower half) so they read at a glance."""
import sys, cv2, numpy as np
src = cv2.imread(sys.argv[1]).astype(np.float32) / 255
img = src.copy()
WARM = '--warm' in sys.argv
# 1. white balance: pull a third of the way toward grey-world, so the orange cast eases but the warmth stays
m = img.reshape(-1, 3).mean(0); img *= (1 + (0 if WARM else 0.33) * (m.mean() / m - 1))
# 2. tone: lift the midtones, keep a real black, roll the highlights off softly
lum = img.mean(2, keepdims=True)
gain = np.clip((lum ** 0.72) / np.maximum(lum, 1e-4), 1, 2.2)          # brighter mids, blacks barely move
img = img * gain
img = img / (1 + 0.18 * img)                                          # soft shoulder
img = np.clip((img - 0.012) / (img.max() * 0.985 - 0.012), 0, 1)
# 3. local contrast on lightness (CLAHE, half strength) + clarity (large-radius unsharp mask)
lab = cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
L = lab[..., 0]
cl = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8)).apply(L.astype(np.uint8)).astype(np.float32)
L = 0.55 * L + 0.45 * cl
L = L + 0.22 * (L - cv2.GaussianBlur(L, (0, 0), 22))
lab[..., 0] = np.clip(L, 0, 255)
img = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32) / 255
# 4. vibrance: lift the quiet colours more than the loud ones
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); s = hsv[..., 1]
hsv[..., 1] = np.clip(s + 0.22 * s * (1 - s) * 2, 0, 1)
img = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
# 5. split tone: a breath of cool in the shadows (the cool air), warm kept in the highlights (the lamps)
lum = img.mean(2, keepdims=True); sh = np.clip(1 - lum * 2.2, 0, 1); hi = np.clip(lum * 2 - 1, 0, 1)
img += (0 if WARM else 1) * sh * np.array([0.018, 0.006, -0.008]) + hi * np.array([-0.012, 0.0, 0.014])     # BGR
# 6. fine sharpen
img = np.clip(img + 0.35 * (img - cv2.GaussianBlur(img, (0, 0), 1.1)), 0, 1)
if '--pipes' in sys.argv:
    # the pipes are thin lines brighter than the floor around them and orange-red: find them with a top-hat on brightness
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); h, s_, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]   # h in degrees
    hue = np.clip(1 - np.abs(((h + 180) % 360 - 180) - 16) / 22, 0, 1)
    tophat = v - cv2.GaussianBlur(v, (0, 0), 5)
    rows = np.linspace(0, 1, img.shape[0])[:, None]; floor = np.clip((rows - 0.55) / 0.1, 0, 1)
    m = hue * np.clip((s_ - 0.55) / 0.25, 0, 1) * np.clip((tophat - 0.025) / 0.07, 0, 1) * floor
    m = np.clip(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8) * 1.4, 0, 1)
    near = np.clip(cv2.GaussianBlur(m, (0, 0), 7) * 3, 0, 1) * floor * (1 - m)
    hsv[..., 0] = h - 3 * m                                       # a touch redder
    hsv[..., 1] = np.clip(s_ * (1 + 0.22 * m), 0, 1)              # richer
    hsv[..., 2] = np.clip(v * (1 + 0.16 * m) * (1 - 0.08 * near), 0, 1)   # pipes up, the stone right around them down
    img = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    img = np.clip(img + cv2.GaussianBlur(m, (0, 0), 3)[..., None] * np.array([0.0, 0.035, 0.11]), 0, 1)   # faint warm glow
cv2.imwrite(sys.argv[2], (img * 255).round().astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
