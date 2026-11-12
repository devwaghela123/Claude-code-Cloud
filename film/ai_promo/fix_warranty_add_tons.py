"""AI promo (WhatsApp 2026-11-11 20:11): Dev's fixes, 12 Nov.
 1. "3-year comprehensive warranty." -> "3-year warranty on the outdoor unit." (we do not give a comprehensive warranty)
 2. A new card with the seven models (3 to 20 TR), in the video's own style, before "Come and see it run."
Seamless by construction: the old line is lifted onto the video's own blank background (frames 1600-1607 are an identical,
clean blank), the new type is SF Pro Display at the measured size, colour and fade/rise curve; the card is exactly one
music bar (4.0 s = 96 frames) and the music repeats one bar, spliced inside two near-silent gaps (65.40 s and 69.40 s).
   python fix_warranty_add_tons.py <in.mp4> <out.mp4>"""
import sys, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1:3]
W, H, FPS = 848, 480, 24
SF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mg", "public", "fonts")
IN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "print", "stickers_v2", "fonts")
BOLD = os.path.join(SF, "SFPRODISPLAYBOLD.OTF")                       # headlines: SF Pro Display Bold (exact match)
TXT, TXT_S = os.path.join(IN, "Inter-500.ttf"), 17.45                  # small lines: the video uses SF Pro Text; Inter Medium matches its weight and width
LBL = os.path.join(IN, "Inter-400.ttf")
INS = 1608                       # card goes in before this frame ("Come and see it run." starts fading in here, 67.0 s)
CARD = 96                        # one bar
A_IN, A_FROM = 69.40, 65.40      # audio: repeat A[65.40:69.40] at 69.40 (both inside silent gaps)
INK, GREY = (17, 17, 17), (24, 24, 24)

def text_layer(items):
    """items: (text, font, size, cx, top, alpha, colour). Returns premultiplied colour and alpha (float)."""
    acc_c = np.zeros((H, W, 3)); acc_a = np.zeros((H, W))
    for text, font, size, cx, top, alpha, col in items:
        if alpha <= 0: continue
        f = ImageFont.truetype(font, size)
        probe = Image.new("L", (W * 2, 200), 0); ImageDraw.Draw(probe).text((0, 50), text, font=f, fill=255)
        P = np.asarray(probe) > 0; r = np.nonzero(P.any(1))[0]; c = np.nonzero(P.any(0))[0]
        L = Image.new("L", (W, H), 0)
        ImageDraw.Draw(L).text((cx - (c.max() - c.min() + 1) / 2 - c.min(), top - (r.min() - 50)), text, font=f, fill=255)
        a = np.asarray(L, float) / 255 * alpha
        acc_c = acc_c * (1 - a[..., None]) + np.array(col, float) * a[..., None]; acc_a = acc_a + a * (1 - acc_a)
    return acc_c, acc_a

def comp(base, layer):
    c, a = layer
    return base * (1 - a[..., None]) + c

# the video's own fade-in curve and 6 px rise (measured on the warranty line, frames 1554-1561)
EASE = [0.0, 0.275, 0.482, 0.652, 0.768, 0.873, 0.936, 0.966, 0.996, 1.0]
RISE = [6, 6, 5, 4, 3, 2, 1, 1, 0, 0]
def ease(k): return EASE[min(max(k, 0), 9)]
def rise(k): return RISE[min(max(k, 0), 9)]

# 1. warranty line: frames 1554..1599; per-frame opacity measured from the old line
LINE_A = {1554: .275, 1555: .482, 1556: .652, 1557: .768, 1558: .873, 1559: .936, 1560: .966, 1561: .996,
          1594: .836, 1595: .699, 1596: .558, 1597: .423, 1598: .287, 1599: .142}
LINE_Y = {1554: 253, 1555: 252, 1556: 251, 1557: 250, 1558: 249, 1559: 248, 1560: 248, 1561: 247}
NEW_LINE = "3-year warranty on the outdoor unit."

# 2. tonnage card (frames k = 0..95 of the insert): header, seven sizes, a caption; out with the video's 8-frame fade
SIZES = ["3", "5", "8", "10", "12", "16", "20"]
def card(bg, k):
    out_a = 1.0 if k < 80 else max(0.0, 1 - (k - 79) / 8)            # fade-out k 80..87, blank 88..95 (as before the CTA)
    items = [("Seven models. 3 to 20 TR.", BOLD, 40.6, W / 2, 150 + rise(k), ease(k + 1) * out_a, INK)]
    span = 510; xs = [W / 2 - span / 2 + i * span / 6 for i in range(7)]
    for i, (s, x) in enumerate(zip(SIZES, xs)):
        kk = k - 9 - 3 * i
        items.append((s, BOLD, 52, x, 236 + rise(kk), ease(kk + 1) * out_a, INK))
        items.append(("TR", LBL, 12, x, 288 + rise(kk), ease(kk + 1) * out_a, (110, 110, 112)))
    kk = k - 34
    items.append(("Cooling capacity, in tons of refrigeration.", TXT, TXT_S, W / 2, 338 + rise(kk), ease(kk + 1) * out_a, GREY))
    return np.clip(comp(bg, text_layer(items)), 0, 255)

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", "/tmp/_promo_v.mp4"], stdin=subprocess.PIPE)
bg = None; n = 0; written = 0
def put(f):
    global written
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes()); written += 1
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(float)
    idx = n; n += 1
    if idx == 1554:                                                     # need the clean blank (1600) before editing 1554+
        hold = [fr]; continue
    if 1554 < idx < INS:
        hold.append(fr)
        if idx == INS - 1:
            bg = hold[1600 - 1554].copy()
            for i, f in enumerate(hold):
                m = 1554 + i
                if m <= 1599:
                    f = f.copy(); f[236:276, 120:730] = bg[236:276, 120:730]        # lift the old line (nothing else in this band)
                    f = comp(f, text_layer([(NEW_LINE, TXT, TXT_S, W / 2, LINE_Y.get(m, 247), LINE_A.get(m, 1.0), GREY)]))
                put(f)
            for k in range(CARD):
                put(card(bg, k))
        continue
    put(fr)
enc.stdin.close(); enc.wait(); dec.wait()
assert written == n + CARD, (written, n)
print("frames", n, "->", written)

# audio: repeat one bar
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-vn", "-ac", "2", "-ar", "44100", "-f", "wav", "/tmp/_promo_a.wav"], check=True)
w = wave.open("/tmp/_promo_a.wav"); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2); prm = w.getparams(); w.close()
i_in, i_from = round(A_IN * sr), round(A_FROM * sr); L = i_in - i_from
assert abs(L / sr - CARD / FPS) < 1e-3
y = np.concatenate([x[:i_in], x[i_from:i_in], x[i_in:]])
o = wave.open("/tmp/_promo_a2.wav", "wb"); o.setparams(prm); o.writeframes(y.astype(np.int16).tobytes()); o.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/_promo_v.mp4", "-i", "/tmp/_promo_a2.wav", "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
print("out", OUT)
