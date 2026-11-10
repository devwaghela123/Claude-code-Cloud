"""The eight sticker families: colour, type and signature motif. Every font is from the brand shortlist (fonts/)."""
from kit import cmyk, rrect, rect, line, circle, poly, hgrad, MM, RED, BLUE, WHITE, BLACK
import math

def _rivets(c, x, y, w, h, col, inset=5.0, r=1.8):
    for px, py in ((x + inset, y + inset), (x + w - inset, y + inset), (x + inset, y + h - inset), (x + w - inset, y + h - inset)):
        circle(c, px, py, r, fill=col); circle(c, px - r * 0.3, py + r * 0.3, r * 0.35, fill=cmyk(5, 3, 3, 5))

def _brushed(c, x, y, w, h, b):
    hgrad(c, x - b, y - b, w + 2 * b, h + 2 * b, [(0, cmyk(18, 12, 12, 22)), (0.35, cmyk(8, 5, 5, 8)), (0.62, cmyk(16, 11, 11, 18)), (1, cmyk(10, 6, 6, 10))], steps=90)
    for i in range(int(h + 2 * b) * 2):
        yy = y - b + i * 0.5
        if i % 3 == 0: line(c, x - b, yy, x + w + b, yy, cmyk(6, 4, 4, 2) if i % 2 else cmyk(22, 16, 16, 30), 0.08)

FAMILIES = [
 dict(code="F1", key="blue_hour", light=False, name="Blue Hour",
      idea="Deep navy with a warm horizon. The keynote film's palette, made physical: calm, premium, night-time glow of the two loops.",
      bg=cmyk(92, 78, 38, 52), fg=WHITE, sub=cmyk(22, 10, 4, 0), cool=cmyk(70, 12, 0, 0), hot=cmyk(0, 52, 92, 0), accent=cmyk(0, 52, 92, 0),
      rule=cmyk(70, 50, 25, 25), head="Archivo-800-w125", num="Archivo-900-w125", body="Inter-500", bodyb="Inter-700", label="Archivo-600-w125",
      label_tr=0.08, upper=False, radius=6.0, layout="left", frame="glow", marks="horizon", hindi="NotoSansDevanagari-700"),
 dict(code="F2", key="porcelain", light=True, name="Porcelain",
      idea="Warm white, ink-navy type, hairline rules and one red accent. Apple-quiet, but the type is set big: restraint in colour, not in size.",
      bg=cmyk(1, 1, 4, 0), fg=cmyk(88, 72, 40, 55), sub=cmyk(50, 38, 30, 12), cool=BLUE, hot=RED, accent=RED,
      rule=cmyk(18, 12, 10, 0), head="Manrope-800", num="Manrope-800", body="Inter-500", bodyb="Inter-700", label="Inter-700",
      label_tr=0.10, upper=False, radius=10.0, layout="centre", frame="hairline", marks="dot", hindi="NotoSansDevanagari-600"),
 dict(code="F3", key="machined_plate", light=True, name="Machined Plate",
      idea="Brushed-aluminium nameplate with rivets and engraved black type: the language of serious machinery, built to look bolted on.",
      bg="brushed", fg=cmyk(70, 60, 55, 90), sub=cmyk(55, 45, 42, 45), cool=cmyk(95, 60, 10, 20), hot=cmyk(0, 95, 85, 15), accent=cmyk(0, 95, 85, 15),
      rule=cmyk(55, 45, 42, 45), head="Archivo-800-w125", num="JetBrainsMono-800", body="IBMPlexSans-600", bodyb="IBMPlexSans-700", label="Michroma-400",
      label_tr=0.04, upper=True, radius=2.0, layout="left", frame="rivets", marks="engrave", hindi="NotoSansDevanagari-700"),
 dict(code="F4", key="thermal", light=False, name="Thermal",
      idea="Charcoal with thermal-camera gradients: ice-blue for the cold loop, ironbow red-amber for the hot one. Heat made visible, as in Film 04.",
      bg=cmyk(72, 62, 55, 78), fg=WHITE, sub=cmyk(20, 12, 10, 8), cool=cmyk(80, 25, 0, 0), hot=cmyk(0, 75, 95, 0), accent=cmyk(0, 40, 95, 0),
      rule=cmyk(60, 50, 45, 55), head="SpaceGrotesk-700", num="SpaceGrotesk-700", body="Inter-500", bodyb="Inter-700", label="SpaceGrotesk-700",
      label_tr=0.08, upper=False, radius=14.0, layout="left", frame=None, marks="thermal", hindi="NotoSansDevanagari-700"),
 dict(code="F5", key="signal", light=False, name="Signal",
      idea="Airport-wayfinding clarity: black, white and signal yellow, heavy grotesk, nothing decorative. The most legible family: readable from across a terrace.",
      bg=cmyk(60, 50, 40, 100), fg=WHITE, sub=cmyk(0, 0, 0, 12), cool=cmyk(0, 12, 100, 0), hot=cmyk(0, 12, 100, 0), accent=cmyk(0, 12, 100, 0),
      rule=cmyk(0, 12, 100, 0), head="Inter-900", num="Inter-900", body="Inter-600", bodyb="Inter-800", label="Inter-800",
      label_tr=0.04, upper=True, radius=3.0, layout="left", frame=None, marks="bar", hindi="NotoSansDevanagari-800"),
 dict(code="F6", key="terracotta", light=True, name="Terracotta",
      idea="Indian warmth: cream, terracotta and deep teal, a serif with character, arch-topped shapes and every key line also in Hindi.",
      bg=cmyk(2, 6, 14, 0), fg=cmyk(92, 42, 55, 48), sub=cmyk(35, 45, 55, 30), cool=cmyk(92, 42, 55, 48), hot=cmyk(10, 72, 88, 10), accent=cmyk(10, 72, 88, 10),
      rule=cmyk(10, 40, 50, 5), head="Fraunces-600", num="Fraunces-800", body="Mukta-700", bodyb="Mukta-800", label="Mukta-800",
      label_tr=0.10, upper=False, radius=8.0, layout="centre", frame="double", marks="arch", hindi="Mukta-700", bilingual=True),
 dict(code="F7", key="instrument", light=False, name="Instrument",
      idea="Matte black control panel: readouts in cyan and amber, a fine engineering grid, wide technical labels. AVITOR's PLC brain, on the outside.",
      bg=cmyk(70, 60, 55, 88), fg=cmyk(8, 0, 2, 0), sub=cmyk(40, 25, 22, 10), cool=cmyk(62, 0, 12, 0), hot=cmyk(0, 38, 95, 0), accent=cmyk(62, 0, 12, 0),
      rule=cmyk(72, 58, 52, 62), head="Sora-700", num="JetBrainsMono-800", body="IBMPlexSans-600", bodyb="IBMPlexSans-700", label="Michroma-400",
      label_tr=0.03, upper=True, radius=4.0, layout="left", frame="grid", marks="readout", hindi="NotoSansDevanagari-700"),
 dict(code="F8", key="editorial_brutalism", light=True, name="Editorial Brutalism (experiment)",
      idea="The experiment. Raw editorial grid, heavy rules, oversized numerals running to the edge, index numbers, one red block. Loud on purpose.",
      bg=cmyk(2, 2, 6, 0), fg=cmyk(60, 50, 40, 100), sub=cmyk(60, 50, 40, 100), cool=cmyk(60, 50, 40, 100), hot=cmyk(0, 95, 90, 0), accent=cmyk(0, 95, 90, 0),
      rule=cmyk(60, 50, 40, 100), head="ArchivoBlack-400", num="Unbounded-900", body="Inter-700", bodyb="Inter-800", label="JetBrainsMono-700",
      label_tr=0.02, upper=True, radius=0.0, layout="brut", frame="brut", marks="index", hindi="NotoSansDevanagari-800"),
]

def background(c, S, x, y, w, h, b, shape):
    """sticker background extended by bleed b (mm) beyond the trim, in the sticker's die shape"""
    if S["bg"] == "brushed":
        c.saveState(); _clip(c, x, y, w, h, b, shape, S); _brushed(c, x, y, w, h, b); c.restoreState(); return
    c.saveState(); _clip(c, x, y, w, h, b, shape, S); rect(c, x - b, y - b, w + 2 * b, h + 2 * b, S["bg"]); c.restoreState()

def _clip(c, x, y, w, h, b, shape, S):
    p = c.beginPath()
    if shape == "circle": p.circle((x + w / 2) * MM, (y + h / 2) * MM, (w / 2 + b) * MM)
    elif shape == "arch":
        rr = w / 2 + b
        p.moveTo((x - b) * MM, (y - b) * MM); p.lineTo((x + w + b) * MM, (y - b) * MM); p.lineTo((x + w + b) * MM, (y + h - w / 2) * MM)
        p.arcTo((x - b) * MM, (y + h - w / 2 - rr) * MM, (x + w + b) * MM, (y + h - w / 2 + rr) * MM, 0, 180); p.close()
    else: p.roundRect((x - b) * MM, (y - b) * MM, (w + 2 * b) * MM, (h + 2 * b) * MM, (S["radius"] + b if S["radius"] else 0) * MM)
    c.clipPath(p, stroke=0, fill=0)

def frame(c, S, x, y, w, h, shape):
    f = S["frame"]
    if f == "hairline" and shape != "circle":
        rrect(c, x + 3.5, y + 3.5, w - 7, h - 7, max(0, S["radius"] - 3.5), stroke=S["rule"], lw=0.35)
    elif f == "rivets" and shape != "circle":
        rrect(c, x + 2.2, y + 2.2, w - 4.4, h - 4.4, 1.2, stroke=cmyk(40, 30, 30, 40), lw=0.4)
        if min(w, h) >= 40: _rivets(c, x, y, w, h, cmyk(35, 28, 28, 38))
    elif f == "double" and shape not in ("circle",):
        if shape == "arch": return
        rrect(c, x + 3, y + 3, w - 6, h - 6, max(0, S["radius"] - 3), stroke=S["rule"], lw=0.8)
        rrect(c, x + 4.6, y + 4.6, w - 9.2, h - 9.2, max(0, S["radius"] - 4.6), stroke=S["rule"], lw=0.3)
    elif f == "grid" and shape != "circle":
        step = 5.0; col = S["rule"]
        i = 1
        while i * step < w: line(c, x + i * step, y, x + i * step, y + h, col, 0.12); i += 1
        i = 1
        while i * step < h: line(c, x, y + i * step, x + w, y + i * step, col, 0.12); i += 1
        for (px, py, sx, sy) in ((x + 3, y + 3, 1, 1), (x + w - 3, y + 3, -1, 1), (x + 3, y + h - 3, 1, -1), (x + w - 3, y + h - 3, -1, -1)):
            line(c, px, py, px + sx * 6, py, S["accent"], 0.6); line(c, px, py, px, py + sy * 6, S["accent"], 0.6)
    elif f == "brut" and shape != "circle":
        rect(c, x, y + h - 2.2, w, 2.2, S["fg"]); rect(c, x, y, w, 1.0, S["fg"])
    elif f == "glow" and shape != "circle":
        hgrad(c, x, y, w, 1.6, [(0, S["cool"]), (0.5, cmyk(40, 30, 20, 10)), (1, S["hot"])], steps=80)
