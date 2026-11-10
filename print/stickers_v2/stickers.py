"""The 27 stickers: sizes, intended reading distances and layouts. Facts only from the locked list / documents."""
import kit
from kit import (text, fit, wrap, para, para_h, width, wordmark, wordmark_h, rrect, rect, line, circle, poly, hgrad, icon, tri,
                 is_arrow, cmyk, SEA_GREEN, CANARY, LIGHT_GREY, SAFE_YELLOW, SAFE_RED, BLACK, WHITE, RED, BLUE, MM)
from families import background, frame

PHONE1, PHONE2, WEB = "+91 98201 12340", "+91 91526 13999", "jivoscs.com"
ORANGE, NOTICE_BLUE = cmyk(0, 60, 100, 0), cmyk(100, 55, 0, 10)
GOLD = cmyk(0, 28, 85, 0)

# code, kind, w, h (mm), die shape, where it goes, intended reading distance of the key line (m)
STICKERS = [
 ("B01", "brand",    300, 90,  "rrect", "Outdoor unit, front panel, upper half", 3.0),
 ("B02", "promise",  220, 110, "rrect", "Outdoor unit side panel / showroom unit", 2.0),
 ("B03", "numbers",  320, 110, "rrect", "Outdoor unit side panel", 2.0),
 ("B04", "water",    180, 100, "rrect", "Outdoor unit side panel, near the pipe outlets", 1.2),
 ("B05", "power",    180, 110, "rrect", "Outdoor unit side panel / showroom", 5.0),
 ("B06", "patent",   110, 110, "circle", "Outdoor unit front, lower corner", 1.35),
 ("W01", "warranty", 180, 120, "rrect", "OUTDOOR UNIT ONLY: front panel, next to the wordmark (one per unit)", 3.0),
 ("B07", "indoor",   130, 40,  "rrect", "Indoor unit (cassette / fan-coil) panel edge", 0.75),
 ("B08", "service",  170, 80,  "rrect", "Outdoor unit, beside the electrical panel; inside the tank room", 1.05),
 ("T01", "rating",   170, 125, "rrect", "Outdoor unit, inside the service door (filled in at the factory)", 0.5),
 ("T02", "danger",   160, 110, "rrect", "Electrical panel door", 1.95),
 ("T03", "fan",      170, 105, "rrect", "Fan guard / any panel that opens onto the fan", 1.95),
 ("T04", "hot",      170, 105, "rrect", "Hot-water tank, hot-water outlet of the machine", 1.95),
 ("T05", "refrig",   170, 90,  "rrect", "Refrigerant section access panel", 1.95),
 ("T06", "clear",    240, 80,  "rrect", "Air-intake / coil side of the outdoor unit", 1.95),
 ("P01", "pipe", 450, 100, "rrect", "Chilled-water SUPPLY pipe, flow to the right (on the insulation)", 2.0, dict(fluid="chw", sr="SUPPLY", left=False)),
 ("P02", "pipe", 450, 100, "rrect", "Chilled-water SUPPLY pipe, flow to the left", 2.0, dict(fluid="chw", sr="SUPPLY", left=True)),
 ("P03", "pipe", 450, 100, "rrect", "Chilled-water RETURN pipe, flow to the right", 2.0, dict(fluid="chw", sr="RETURN", left=False)),
 ("P04", "pipe", 450, 100, "rrect", "Chilled-water RETURN pipe, flow to the left", 2.0, dict(fluid="chw", sr="RETURN", left=True)),
 ("P05", "pipe", 450, 100, "rrect", "Hot-water SUPPLY pipe, flow to the right", 2.0, dict(fluid="hw", sr="SUPPLY", left=False)),
 ("P06", "pipe", 450, 100, "rrect", "Hot-water SUPPLY pipe, flow to the left", 2.0, dict(fluid="hw", sr="SUPPLY", left=True)),
 ("P07", "pipe", 450, 100, "rrect", "Hot-water RETURN pipe, flow to the right", 2.0, dict(fluid="hw", sr="RETURN", left=False)),
 ("P08", "pipe", 450, 100, "rrect", "Hot-water RETURN pipe, flow to the left", 2.0, dict(fluid="hw", sr="RETURN", left=True)),
 ("V01", "tag", 100, 50, "rrect", "Drain points (machine, tank, lowest pipe points)", 1.8, dict(lines=["DRAIN"])),
 ("V02", "tag", 100, 50, "rrect", "Air-vent points (highest pipe points)", 1.3, dict(lines=["AIR", "VENT"])),
 ("V03", "tag", 100, 50, "rrect", "Isolation valves on every circuit", 1.1, dict(lines=["ISOLATION", "VALVE"])),
 ("E01", "earth", 45, 45, "circle", "Earthing terminal of the machine and the panel", 0.675),
 ("C01", "port", 74, 30, "rrect", "Beside the chilled-water outlet on the machine", 0.8, dict(fluid="chw", way="OUT")),
 ("C02", "port", 74, 30, "rrect", "Beside the chilled-water inlet on the machine", 0.8, dict(fluid="chw", way="IN")),
 ("C03", "port", 74, 30, "rrect", "Beside the hot-water outlet on the machine", 0.8, dict(fluid="hw", way="OUT")),
 ("C04", "port", 74, 30, "rrect", "Beside the hot-water inlet on the machine", 0.8, dict(fluid="hw", way="IN")),
]

def U(S, s): return s.upper() if S["upper"] else s
def pad(w, h): return max(7.0, min(w, h) * 0.085)

def T(c, S, s, f, cap, x, y, col, align="l", tr=0.0, dist=0.5):
    return text(c, s, f, cap, x, y, col, align, tr, dist)

def TF(c, S, s, f, cap, maxw, x, y, col, align="l", tr=0.0, dist=0.5):
    """fit-to-width text; the legibility check still applies to the fitted size (the build fails if it gets too small)"""
    cp = fit(s, f, cap, maxw, tr); text(c, s, f, cp, x, y, col, align, tr, dist); return cp

def ink_for_wordmark(S): return S["fg"]

def deco(c, S, x, y, w, h, kind):
    m = S["marks"]
    if m == "horizon":
        hgrad(c, x, y, w, 5.0, [(0, cmyk(92, 78, 38, 52)), (0.55, cmyk(60, 45, 30, 20)), (0.85, cmyk(0, 40, 75, 5)), (1, cmyk(0, 55, 92, 0))], steps=90)
    elif m == "thermal":
        stops = [(0, cmyk(90, 45, 0, 0)), (0.3, cmyk(55, 0, 8, 0)), (0.5, cmyk(55, 95, 15, 35)), (0.72, cmyk(0, 90, 75, 0)), (0.9, cmyk(0, 45, 95, 0)), (1, cmyk(0, 8, 85, 0))]
        n = 120
        for i in range(n):
            col = kit._mix(stops, i / (n - 1)); rect(c, x - 3, y - 3 + (h + 6) * i / n, 10.0, (h + 6) / n + 0.05, col)
    elif m == "bar":
        rect(c, x, y, 7.0, h, S["accent"])
    elif m == "dot":
        circle(c, x + w - 9, y + h - 9, 2.2, fill=S["accent"])

def brand_bars(S): return dict(bar_red=RED, bar_blue=BLUE)

# ------------------------------------------------------------------ brand + marketing
def k_brand(c, S, x, y, w, h, d):
    P = pad(w, h); deco(c, S, x, y, w, h, "brand")
    wm = 205 if S["layout"] != "brut" else 230
    wh = wordmark_h(wm)
    tag = U(S, "Smart Hydronic System")
    capt = 6.5
    total = wh + 6 + capt
    y0 = y + (h - total) / 2 + capt + 6 + (2 if S["marks"] in ("horizon", "thermal") else 0)
    if S["layout"] == "centre":
        wordmark(c, x + (w - wm) / 2, y0, wm, ink_for_wordmark(S), **brand_bars(S))
        T(c, S, "SMART HYDRONIC SYSTEM", S["label"], capt, x + w / 2, y0 - 6 - capt, S["sub"], "c", 0.22, 0.9)
    elif S["layout"] == "brut":
        wordmark(c, x + P, y0 + 4, wm, S["fg"], **brand_bars(S))
        rect(c, x, y0 - 3.5, w, 1.6, S["fg"])
        T(c, S, "SMART HYDRONIC SYSTEM", S["label"], capt, x + P, y + P - 1, S["fg"], "l", 0.05, 0.9)
        T(c, S, "No. 01", S["label"], capt, x + w - P, y + P - 1, S["accent"], "r", 0.0, 0.9)
    else:
        xl = x + P + (7 if S["marks"] in ("bar", "thermal") else 0)
        wordmark(c, xl, y0, wm, ink_for_wordmark(S), **brand_bars(S))
        T(c, S, "SMART HYDRONIC SYSTEM", S["label"], capt, xl, y0 - 6 - capt, S["sub"], "l", 0.22 if S["label_tr"] > 0.05 else 0.12, 0.9)

def k_promise(c, S, x, y, w, h, d):
    P = pad(w, h); deco(c, S, x, y, w, h, "promise")
    xl = x + P + (7 if S["marks"] in ("bar", "thermal") else 0); maxw = w - (xl - x) - P
    cap = 14.0
    l1, l2 = U(S, "Cooling +"), U(S, "hot water.")
    sub = "At the same time, from one machine."
    hin = "ठंडक और गर्म पानी, एक ही मशीन से।" if S.get("bilingual") else None
    if S["layout"] == "brut":
        rect(c, x, y + h - 2.2, w, 2.2, S["fg"])
        T(c, S, "No. 02", S["label"], 4.0, x + w - P, y + P, S["accent"], "r", 0, 0.6)
        cp = TF(c, S, l1, S["head"], 17, maxw, x + P, y + h - 9 - 17, S["fg"], "l", -0.01, 2.0)
        rect(c, x, y + h - 9 - 17 - 13 - cp - 4.5, w * 0.86, cp + 9, S["accent"])
        TF(c, S, l2, S["head"], cp, maxw, x + P, y + h - 9 - 17 - 13 - cp, WHITE, "l", -0.01, 2.0)
        T(c, S, sub, S["body"], 5.0, x + P, y + P, S["fg"], "l", 0, 0.75)
        return
    align, ax = ("c", x + w / 2) if S["layout"] == "centre" else ("l", xl)
    block = cap * 2 + cap * 0.55 + 10 + 5 + (5 * 1.9 if hin else 0)
    top = y + (h + block) / 2 + 1
    c1, c2 = (S["cool"], S["hot"]) if S["key"] not in ("porcelain", "machined_plate", "editorial_brutalism") else (S["fg"], S["accent"])
    if S["key"] == "signal": c1, c2 = WHITE, S["accent"]
    if S["key"] == "terracotta": c1, c2 = S["fg"], S["accent"]
    cp = TF(c, S, l1, S["head"], cap, maxw, ax, top - cap, c1, align, -0.01, 2.0)
    if S["key"] == "signal":
        wl2 = width(l2, S["head"], cp, -0.01); rect(c, ax - 3, top - cap * 2 - cap * 0.55 - 4, wl2 + 6, cp + 8, S["accent"]); c2 = BLACK
    TF(c, S, l2, S["head"], cp, maxw, ax, top - cap * 2 - cap * 0.55, c2, align, -0.01, 2.0)
    yb = top - cap * 2 - cap * 0.55 - 10 - 5
    T(c, S, sub, S["body"], 5.0, ax, yb, S["sub"], align, 0, 0.75)
    if hin: T(c, S, hin, S["hindi"], 5.0, ax, yb - 9.5, S["sub"], align, 0, 0.75)

def k_numbers(c, S, x, y, w, h, d):
    P = pad(w, h); deco(c, S, x, y, w, h, "numbers")
    items = [("snow", "Cool air", "down to", "16°C", "cool"), ("sun", "Warm air", "up to", "30°C", "hot"),
             ("drop", "Chilled water", "down to", "7°C", "cool"), ("flame", "Hot water", "up to", "55°C", "hot")]
    if S["layout"] == "brut":
        cw, ch = w / 2, (h - 2.2) / 2
        for i, (ic, lab, q, num, tone) in enumerate(items):
            cx, cy = x + (i % 2) * cw, y + (1 - i // 2) * ch
            if i % 2: line(c, cx, cy, cx, cy + ch, S["fg"], 0.8)
            if i // 2 == 0: line(c, cx, cy, cx + cw, cy, S["fg"], 0.8)
            col = S["accent"] if tone == "hot" else S["fg"]
            T(c, S, f"{lab.upper()} · {q.upper()}", S["label"], 3.6, cx + 5, cy + ch - 9, S["fg"], "l", 0, 0.54)
            TF(c, S, num, S["num"], 24, cw - 10, cx + 5, cy + 6, col, "l", -0.02, 3.0)
        rect(c, x, y + h - 2.2, w, 2.2, S["fg"])
        return
    n = 4; cw = (w - 2 * P) / n
    for i, (ic, lab, q, num, tone) in enumerate(items):
        cx = x + P + i * cw
        col = S["cool"] if tone == "cool" else S["hot"]
        if S["key"] in ("porcelain", "terracotta", "machined_plate"): col = S["fg"] if tone == "cool" else S["accent"]
        if S["key"] == "signal": col = WHITE if tone == "cool" else S["accent"]
        if i: line(c, cx, y + P + 2, cx, y + h - P - 2, S["rule"], 0.35)
        ix = cx + 5 if i else cx
        icon(c, ic, ix, y + h - P - 12, 12, col, bg=S["bg"] if isinstance(S["bg"], kit.CMYKColor) else WHITE)
        T(c, S, lab, S["bodyb"], 4.5, ix, y + h - P - 22, S["fg"], "l", 0, 0.675)
        T(c, S, q, S["body"], 3.6, ix, y + h - P - 30, S["sub"], "l", 0, 0.54)
        if S["marks"] == "readout":
            rrect(c, ix - 2.5, y + P - 1, cw - 7, 23, 1.5, fill=cmyk(75, 62, 58, 92), stroke=S["rule"], lw=0.3)
            circle(c, ix + cw - 13, y + P + 18.5, 1.1, fill=col)
        TF(c, S, num, S["num"], 14.0, cw - 9 - (4 if S["marks"] == "readout" else 0), ix, y + P + 4, col, "l", -0.02, 1.8)

def k_water(c, S, x, y, w, h, d):
    P = pad(w, h); deco(c, S, x, y, w, h, "water")
    xl = x + P + (7 if S["marks"] in ("bar", "thermal") else 0); maxw = w - (xl - x) - P
    icol = S["cool"] if S["key"] not in ("editorial_brutalism",) else S["accent"]
    if S["key"] == "signal": icol = S["accent"]
    hin = "घर के अंदर सिर्फ़ पानी।" if S.get("bilingual") else None
    if S["layout"] == "centre":
        icon(c, "drop", x + w / 2 - 10, y + h - P - 22, 20, icol)
        cp = TF(c, S, "Only water inside your home.", S["head"], 8.2, maxw, x + w / 2, y + h - P - 36, S["fg"], "c", 0, 1.2)
        T(c, S, "The gas never leaves the machine.", S["body"], 4.5, x + w / 2, y + h - P - 50, S["sub"], "c", 0, 0.675)
        if hin: T(c, S, hin, S["hindi"], 4.5, x + w / 2, y + h - P - 60, S["sub"], "c", 0, 0.675)
        return
    icon(c, "drop", xl, y + h - P - 20, 20, icol)
    l1, l2 = U(S, "Only water"), U(S, "inside your home.")
    cp = min(fit(l1, S["head"], 9.0, maxw), fit(l2, S["head"], 9.0, maxw))
    T(c, S, l1, S["head"], cp, xl, y + h - P - 34, S["fg"], "l", 0, 1.2)
    T(c, S, l2, S["head"], cp, xl, y + h - P - 34 - cp * 1.6, S["fg"], "l", 0, 1.2)
    T(c, S, "The gas never leaves the machine.", S["body"], 4.5, xl, y + P + 1, S["sub"], "l", 0, 0.675)

def k_power(c, S, x, y, w, h, d):
    P = pad(w, h); deco(c, S, x, y, w, h, "power")
    xl = x + P + (7 if S["marks"] in ("bar", "thermal") else 0); maxw = w - (xl - x) - P
    foot = "*Than a separate AC and geyser. Savings depend on how much cooling and hot water you use together."
    numcol = S["accent"] if S["key"] not in ("blue_hour", "thermal", "instrument") else S["hot"]
    if S["key"] == "instrument": numcol = S["cool"]
    if S["layout"] == "brut":
        T(c, S, "UP TO", S["label"], 5.0, x + P, y + h - P - 5, S["fg"], "l", 0, 0.75)
        TF(c, S, "40%", S["num"], 44, w - P * 2, x + P - 1, y + h - P - 55, S["accent"], "l", -0.03, 5.0)
        T(c, S, "LESS POWER*", S["head"], 8.0, x + P, y + h - P - 68, S["fg"], "l", 0, 1.2)
        rect(c, x, y + 25, w, 1.2, S["fg"])
        para(c, foot, S["body"], 3.2, x + P, y + 22, w - 2 * P, S["fg"], 1.75, "l", 0, 0.48)
        return
    align, ax = ("c", x + w / 2) if S["layout"] == "centre" else ("l", xl)
    T(c, S, U(S, "Up to"), S["label"], 5.0, ax, y + h - P - 5, S["sub"], align, S["label_tr"], 0.75)
    if S["key"] == "signal":
        wn = width("40%", S["num"], fit("40%", S["num"], 34, maxw, -0.02), -0.02); rect(c, ax - 3, y + h - P - 48, wn + 6, 42, S["accent"]); numcol = BLACK
    TF(c, S, "40%", S["num"], 34, maxw, ax, y + h - P - 44, numcol, align, -0.02, 5.0)
    T(c, S, U(S, "less power*"), S["head"], 8.0, ax, y + h - P - 57, S["fg"], align, 0, 1.2)
    para(c, foot, S["body"], 3.2, ax if align == "l" else x + P, y + P + 9, maxw if align == "l" else w - 2 * P, S["sub"], 1.75, align if align == "l" else "l", 0, 0.48) if align == "l" else \
        [T(c, S, ln, S["body"], 3.2, x + w / 2, y + P + 7 - k * 5.6, S["sub"], "c", 0, 0.48) for k, ln in enumerate(wrap(foot, S["body"], 3.2, w - 2 * P))]

def k_patent(c, S, x, y, w, h, d):
    cx, cy, r = x + w / 2, y + h / 2, w / 2
    ring = S["accent"] if S["key"] not in ("porcelain",) else S["fg"]
    circle(c, cx, cy, r - 5, stroke=ring, lw=1.2 if S["key"] != "editorial_brutalism" else 3.0)
    if S["frame"] == "double": circle(c, cx, cy, r - 7.5, stroke=ring, lw=0.4)
    wm = 64; wh = wordmark_h(wm)
    wordmark(c, cx - wm / 2, cy + 4, wm, S["fg"], **brand_bars(S))
    T(c, S, "PATENT", S["head"], 9.0, cx, cy - 10, S["fg"], "c", 0.06, 1.35)
    T(c, S, "APPLIED", S["head"], 9.0, cx, cy - 24, S["fg"] if S["key"] != "editorial_brutalism" else S["accent"], "c", 0.06, 1.35)

def k_warranty(c, S, x, y, w, h, d):
    P = pad(w, h); deco(c, S, x, y, w, h, "warranty")
    star = GOLD if S["key"] not in ("editorial_brutalism", "signal", "terracotta") else S["accent"]
    hin = "3 साल की कॉम्प्रिहेंसिव वारंटी" if S.get("bilingual") else None
    foot1, foot2 = "*Terms and conditions apply.", PHONE1
    if S["layout"] == "brut":
        icon(c, "star", x + w - P - 26, y + h - P - 26, 26, S["accent"])
        TF(c, S, "3-YEAR", S["num"], 20, w - 2 * P - 32, x + P, y + h - P - 21, S["fg"], "l", -0.02, 2.4)
        T(c, S, "COMPREHENSIVE", S["head"], 6.5, x + P, y + h - P - 36, S["fg"], "l", 0, 0.97)
        T(c, S, "WARRANTY*", S["head"], 6.5, x + P, y + h - P - 47, S["fg"], "l", 0, 0.97)
        rect(c, x, y + 33, w, 9.5, S["fg"])
        T(c, S, "ON THE OUTDOOR UNIT", S["label"], 5.0, x + P, y + 35.2, WHITE, "l", 0.02, 0.75)
        T(c, S, foot1, S["body"], 3.4, x + P, y + P + 9, S["fg"], "l", 0, 0.5)
        T(c, S, foot2, S["bodyb"], 3.4, x + P, y + P + 1.5, S["fg"], "l", 0, 0.5)
        return
    centre = S["layout"] == "centre"
    if centre:
        icon(c, "star", x + w / 2 - 14, y + h - P - 27, 28, star)
        TF(c, S, "3-YEAR", S["num"], 16.5, w - 2 * P, x + w / 2, y + h - P - 47, S["fg"], "c", 0.0, 2.4)
        T(c, S, "Comprehensive warranty*", S["bodyb"], 6.5, x + w / 2, y + h - P - 59, S["fg"], "c", 0, 0.97)
        T(c, S, "on the outdoor unit", S["body"], 5.0, x + w / 2, y + h - P - 68, S["sub"], "c", 0, 0.75)
        if hin: T(c, S, hin, S["hindi"], 4.5, x + w / 2, y + h - P - 77, S["sub"], "c", 0, 0.675)
        T(c, S, f"{foot1}  {foot2}", S["body"], 3.4, x + w / 2, y + P - 1.5, S["sub"], "c", 0, 0.5)
        return
    xl = x + P + (7 if S["marks"] in ("bar", "thermal") else 0)
    icon(c, "star", xl, y + h - P - 30, 30, star)
    tx = xl + 38; maxw = x + w - P - tx
    cp = TF(c, S, "3-YEAR", S["num"], 18, maxw, tx, y + h - P - 21, S["fg"], "l", -0.01, 2.4)
    T(c, S, U(S, "Comprehensive warranty*"), S["bodyb"], 6.5, xl, y + h - P - 45, S["fg"], "l", 0.0, 0.97) if width(U(S, "Comprehensive warranty*"), S["bodyb"], 6.5) < w - 2 * P - (xl - x - P) \
        else TF(c, S, U(S, "Comprehensive warranty*"), S["bodyb"], 6.5, w - 2 * P, xl, y + h - P - 45, S["fg"], "l", 0, 0.97)
    T(c, S, U(S, "on the outdoor unit"), S["body"], 5.0, xl, y + h - P - 56, S["sub"], "l", 0, 0.75)
    T(c, S, foot1, S["body"], 3.4, xl, y + P + 7, S["sub"], "l", 0, 0.5)
    T(c, S, foot2, S["bodyb"], 3.4, xl, y + P + 0.5, S["sub"], "l", 0, 0.5)

def k_indoor(c, S, x, y, w, h, d):
    P = 6.0
    wm = 70; wh = wordmark_h(wm)
    if S["marks"] == "bar": rect(c, x, y, 5, h, S["accent"])
    wordmark(c, x + P + (4 if S["marks"] == "bar" else 0), y + (h - wh) / 2, wm, S["fg"], **brand_bars(S))
    line(c, x + P + 78, y + 8, x + P + 78, y + h - 8, S["rule"], 0.4)
    T(c, S, "Only water", S["bodyb"], 4.6, x + P + 83, y + h / 2 + 1.4, S["fg"], "l", 0, 0.69)
    T(c, S, "inside", S["bodyb"], 4.6, x + P + 83, y + h / 2 - 7.6, S["fg"], "l", 0, 0.69)

def k_service(c, S, x, y, w, h, d):
    P = pad(w, h); deco(c, S, x, y, w, h, "service")
    xl = x + P + (7 if S["marks"] in ("bar", "thermal") else 0)
    col = S["accent"]
    icon(c, "phone", xl - 2, y + h - P - 18, 18, col)
    T(c, S, U(S, "Service & support"), S["label"] if S["upper"] else S["bodyb"], 5.5, xl + 18, y + h - P - 12, S["fg"], "l", S["label_tr"] * 0.5, 0.8)
    T(c, S, PHONE1, S["bodyb"], 7.0, xl, y + h - P - 33, S["fg"], "l", 0.01, 1.05)
    T(c, S, PHONE2, S["bodyb"], 7.0, xl, y + h - P - 46, S["fg"], "l", 0.01, 1.05)
    T(c, S, WEB, S["body"], 5.5, xl, y + P + 0.5, S["sub"], "l", 0, 0.8)

# ------------------------------------------------------------------ functional
def k_rating(c, S, x, y, w, h, d):
    P = 7.0; fg = S["fg"] if S["light"] else cmyk(70, 60, 55, 90)
    S = dict(S, fg=fg, sub=S["sub"] if S["light"] else cmyk(50, 40, 38, 30), rule=S["rule"] if S["light"] else cmyk(30, 22, 20, 10))
    wm = 50; wordmark(c, x + P, y + h - P - wordmark_h(wm), wm, fg, **brand_bars(S))
    T(c, S, "RATING PLATE", S["label"], 4.5, x + w - P, y + h - P - 7, S["sub"], "r", 0.08, 0.675)
    yl = y + h - P - 15; line(c, x + P, yl, x + w - P, yl, S["rule"], 0.5)
    rows = [("Model", "TR"), ("Serial number", ""), ("Cooling capacity", "kW"), ("Hot-water capacity", "kW"), ("Power input", "kW"),
            ("Electrical supply", "V   /   ph   /   Hz"), ("Refrigerant  /  charge", "kg"), ("Max. hot-water temp.", "55 °C"),
            ("Month / year of manufacture", ""), ("Manufactured by", "")]
    pitch = (yl - (y + P)) / len(rows)
    for i, (lab, unit) in enumerate(rows):
        yy = yl - (i + 1) * pitch
        T(c, S, lab, S["body"], 3.4, x + P, yy + pitch * 0.32, fg, "l", 0, 0.5)
        if unit == "55 °C":
            T(c, S, unit, S["bodyb"], 4.5, x + 78, yy + pitch * 0.30, fg, "l", 0, 0.675)
        else:
            line(c, x + 78, yy + pitch * 0.22, x + w - P - (16 if unit and len(unit) < 4 else 0), yy + pitch * 0.22, S["rule"], 0.3)
            if unit == "V   /   ph   /   Hz": T(c, S, "V", S["body"], 3.4, x + 104, yy + pitch * 0.32, S["sub"], "l", 0, 0.5); T(c, S, "ph", S["body"], 3.4, x + 128, yy + pitch * 0.32, S["sub"], "l", 0, 0.5); T(c, S, "Hz", S["body"], 3.4, x + w - P, yy + pitch * 0.32, S["sub"], "r", 0, 0.5)
            elif unit: T(c, S, unit, S["body"], 3.4, x + w - P, yy + pitch * 0.32, S["sub"], "r", 0, 0.5)
        if i < len(rows) - 1: line(c, x + P, yy, x + w - P, yy, S["rule"], 0.12)

SIGNAL = {"danger": ("DANGER", "खतरा", SAFE_RED, WHITE), "warning": ("WARNING", "चेतावनी", ORANGE, BLACK),
          "caution": ("CAUTION", "सावधान", SAFE_YELLOW, BLACK), "notice": ("NOTICE", "सूचना", NOTICE_BLUE, WHITE)}

def alert(c, x, y, s, fill, mark):
    """ANSI-style safety alert symbol: filled triangle with an exclamation mark"""
    import math
    hgt = s * math.sqrt(3) / 2
    poly(c, [(x, y), (x + s, y), (x + s / 2, y + hgt)], fill=fill)
    rrect(c, x + s / 2 - s * 0.055, y + hgt * 0.36, s * 0.11, hgt * 0.42, s * 0.05, fill=mark)
    circle(c, x + s / 2, y + hgt * 0.2, s * 0.065, fill=mark)

def _safety(c, S, x, y, w, h, level, glyph, head, msg, hin, dist):
    """product-safety label layout (signal-word panel + symbol + message), hazard colours fixed, family type and shape"""
    word, hword, pc, tc = SIGNAL[level]
    ph = 24.0
    c.saveState(); p = c.beginPath(); p.roundRect((x - 3) * MM, (y - 3) * MM, (w + 6) * MM, (h + 6) * MM, (S["radius"] + 3) * MM); c.clipPath(p, stroke=0, fill=0)
    rect(c, x - 3, y + h - ph, w + 6, ph + 3, pc)
    body_bg = WHITE if level != "notice" or True else WHITE
    rect(c, x - 3, y - 3, w + 6, h - ph + 3, WHITE)
    c.restoreState()
    hf = "Inter-900"
    # signal word: alert triangle + word + Hindi word
    ts = 16.0
    if level != "notice": alert(c, x + 7, y + h - ph + 4.5, ts, tc, pc)
    xw = x + 7 + (ts + 4 if level != "notice" else 0)
    T(c, S, word, hf, 11.5, xw, y + h - ph + 6.5, tc, "l", 0.03, 1.7)
    hw = width(hword, "NotoSansDevanagari-800", 8.5)
    assert xw + width(word, hf, 11.5, 0.03) + 6 < x + w - 7 - hw, "signal words collide"
    T(c, S, hword, "NotoSansDevanagari-800", 8.5, x + w - 7, y + h - ph + 7.0, tc, "r", 0, 1.25)
    # symbol + message
    bh = h - ph; P = 6.0
    sym = min(bh - 2 * P, 44.0)
    if glyph:
        tri(c, x + P, y + bh - P - sym * 0.866 - 2, sym, SAFE_YELLOW, BLACK, glyph, BLACK)
        tx = x + P + sym + 6
    else:
        icon(c, "wind", x + P, y + (bh - 30) / 2, 30, NOTICE_BLUE); tx = x + P + 36
    maxw = x + w - P - tx
    hc = 7.0 if level != "notice" else 11.0
    dist = 0.8 if level != "notice" else 1.5
    hfont = S["bodyb"] if S["key"] != "editorial_brutalism" else "Inter-800"
    cp = fit(head, hfont, hc, maxw)
    hfn = S["hindi"] if S["hindi"] != "Mukta-700" else "NotoSansDevanagari-600"
    avail = bh - 2 * P
    for mc in (5.2, 4.8, 4.5, 4.2):
        blk = cp + 6.0 + para_h(msg, "Inter-600", mc, maxw, 1.75) + (5.0 + para_h(hin, hfn, mc, maxw, 1.9) if hin else 0)
        if blk <= avail: break
    top = y + P + (avail + blk) / 2
    T(c, S, head, hfont, cp, tx, top - cp, BLACK, "l", 0, dist)
    last = para(c, msg, "Inter-600", mc, tx, top - cp - 6.0, maxw, BLACK, 1.75, "l", 0, 0.63)
    if hin: para(c, hin, hfn, mc, tx, last - 5.0, maxw, cmyk(0, 0, 0, 80), 1.9, "l", 0, 0.63)

def k_danger(c, S, x, y, w, h, d):
    _safety(c, S, x, y, w, h, "danger", "bolt", "Electric shock", "Switch off and lock the main supply before opening this panel.",
            "बिजली का झटका लग सकता है। खोलने से पहले मेन सप्लाई बंद करें।", d)

def k_fan(c, S, x, y, w, h, d):
    _safety(c, S, x, y, w, h, "warning", "fan", "Moving fan", "It can start without warning. Switch off the supply before opening.",
            "घूमता पंखा। खोलने से पहले बिजली बंद करें।", d)

def k_hot(c, S, x, y, w, h, d):
    _safety(c, S, x, y, w, h, "caution", "flame", "Hot water", "Up to 55 °C. It can scald.", "गर्म पानी, 55 °C तक। जल सकते हैं।", d)

def k_refrig(c, S, x, y, w, h, d):
    _safety(c, S, x, y, w, h, "caution", "gauge", "Refrigerant under pressure",
            "Sealed inside this machine. Only trained technicians may open the circuit.", "केवल प्रशिक्षित तकनीशियन ही खोलें।", d)

def k_clear(c, S, x, y, w, h, d):
    _safety(c, S, x, y, w, h, "notice", None, "Keep clear", "Don't block the air flow. Don't stack things on or against the machine.",
            "हवा का रास्ता खुला रखें। मशीन पर या उससे सटाकर सामान न रखें।", d)

# ------------------------------------------------------------------ pipe markers (IS 2379 colours; family type)
def k_pipe(c, S, x, y, w, h, d, fluid="chw", sr="SUPPLY", left=False):
    c.saveState(); p = c.beginPath(); p.roundRect((x - 3) * MM, (y - 3) * MM, (w + 6) * MM, (h + 6) * MM, (min(S["radius"], 4) + 3) * MM); c.clipPath(p, stroke=0, fill=0)
    rect(c, x - 3, y - 3, w + 6, h + 6, SEA_GREEN)
    bands = [(BLACK, 25.0), (CANARY, 6.25)] if fluid == "chw" else [(LIGHT_GREY, 25.0)]
    if left: bands = bands[::-1]
    bx = x + 48
    for col, bw in bands: rect(c, bx, y - 3, bw, h + 6, col); bx += bw
    lx0 = x + 100; lw_ = 225
    lb = WHITE; lt = BLACK
    if S["key"] in ("blue_hour",): lb, lt = cmyk(92, 78, 38, 52), WHITE
    if S["key"] in ("thermal", "instrument", "signal"): lb, lt = cmyk(70, 60, 55, 88), WHITE
    rect(c, lx0, y - 3, lw_, h + 6, lb)
    ab = WHITE
    rect(c, x + w - 120, y + 10, 112, h - 20, ab)
    c.restoreState()
    name = "CHILLED WATER" if fluid == "chw" else "HOT WATER"
    sub = {("chw", "SUPPLY"): "SUPPLY  ·  7 °C", ("chw", "RETURN"): "RETURN  ·  12 °C", ("hw", "SUPPLY"): "SUPPLY  ·  UP TO 55 °C", ("hw", "RETURN"): "RETURN"}[(fluid, sr)]
    hf = S["head"] if S["key"] not in ("terracotta",) else "Inter-900"
    if S["key"] == "porcelain": hf = "Manrope-800"
    cp = TF(c, S, name, hf, 14.0, lw_ - 16, lx0 + 8, y + h - 34, lt, "l", 0.0, 2.0)
    T(c, S, sub, "Inter-700", 9.0, lx0 + 8, y + 18, lt, "l", 0.02, 1.35)
    is_arrow(c, x + w - 120 + (112 - 125 * 50 / 65) / 2, y + (h - 50) / 2, 50, BLACK, left=left)

def k_tag(c, S, x, y, w, h, d, lines=("DRAIN",)):
    P = 6.0
    if S["marks"] == "bar": rect(c, x, y, 5, h, S["accent"])
    hf = S["head"]
    if len(lines) == 1:
        TF(c, S, lines[0], hf, 13.0, w - 2 * P, x + w / 2, y + (h - 13) / 2, S["fg"], "c", 0.02, d)
    else:
        cp = min(fit(lines[0], hf, 9.5, w - 2 * P, 0.02), fit(lines[1], hf, 9.5, w - 2 * P, 0.02))
        T(c, S, lines[0], hf, cp, x + w / 2, y + h / 2 + 2.8, S["fg"], "c", 0.02, d)
        T(c, S, lines[1], hf, cp, x + w / 2, y + h / 2 - cp - 2.8, S["fg"], "c", 0.02, d)

def k_earth(c, S, x, y, w, h, d):
    cx, cy = x + w / 2, y + h / 2
    icon(c, "earth", cx - 9, cy - 2, 18, S["fg"])
    T(c, S, "EARTH", "Inter-800", 4.5, cx, y + 8.0, S["fg"], "c", 0.06, 0.675)

def k_port(c, S, x, y, w, h, d, fluid="chw", way="OUT"):
    """connection label: IS 2379 colour code as a strip (sea green + its bands), name and direction"""
    rect(c, x - 3, y - 3, 13, h + 6, SEA_GREEN)
    if fluid == "chw": rect(c, x + 3.5, y - 3, 4.0, h + 6, BLACK); rect(c, x + 7.5, y - 3, 1.0, h + 6, CANARY)
    else: rect(c, x + 3.5, y - 3, 4.0, h + 6, LIGHT_GREY)
    name = "CHILLED WATER" if fluid == "chw" else "HOT WATER"
    tx = x + 15; maxw = w - 15 - 4
    f1 = "Inter-700" if S["key"] in ("terracotta", "porcelain", "editorial_brutalism") else S["bodyb"]
    T(c, S, name, f1, fit(name, f1, 3.4, maxw, 0.04), tx, y + h - 10.5, BLACK, "l", 0.04, 0.51)
    arrow = "  →" if way == "OUT" else "  ←"
    hf = S["head"] if S["key"] not in ("terracotta",) else "Inter-900"
    T(c, S, way, hf, 6.0, tx, y + 6.5, BLACK, "l", 0.04, 0.9)
    wx = tx + width(way, hf, 6.0, 0.04) + 3
    is_w = 125 * 5.5 / 65
    is_arrow(c, wx, y + 6.5, 5.5, BLACK, left=(way == "IN"))

KINDS = dict(port=k_port, brand=k_brand, promise=k_promise, numbers=k_numbers, water=k_water, power=k_power, patent=k_patent, warranty=k_warranty,
             indoor=k_indoor, service=k_service, rating=k_rating, danger=k_danger, fan=k_fan, hot=k_hot, refrig=k_refrig, clear=k_clear,
             pipe=k_pipe, tag=k_tag, earth=k_earth)
SAFETY = {"danger", "fan", "hot", "refrig", "clear", "pipe", "port"}

def render(c, S, st, x, y, bleed=kit.BLEED):
    code, kind, w, h, shape, where, dist = st[:7]; extra = st[7] if len(st) > 7 else {}
    kit.CTX["sticker"] = code
    if kind == "rating" and not S["light"]:
        c.saveState(); p = c.beginPath(); p.roundRect((x - bleed) * MM, (y - bleed) * MM, (w + 2 * bleed) * MM, (h + 2 * bleed) * MM, (S["radius"] + bleed) * MM)
        c.clipPath(p, stroke=0, fill=0); rect(c, x - bleed, y - bleed, w + 2 * bleed, h + 2 * bleed, cmyk(2, 1, 2, 3)); c.restoreState()
        frame(c, S, x, y, w, h, shape) if S["frame"] in ("rivets", "hairline", "double") else None
    elif kind not in SAFETY:
        background(c, S, x, y, w, h, bleed, shape)
        frame(c, S, x, y, w, h, shape)
    else:
        bgcol = WHITE if kind != "pipe" else SEA_GREEN
        c.saveState(); p = c.beginPath(); p.roundRect((x - bleed) * MM, (y - bleed) * MM, (w + 2 * bleed) * MM, (h + 2 * bleed) * MM, (S["radius"] + bleed) * MM)
        c.clipPath(p, stroke=0, fill=0); rect(c, x - bleed, y - bleed, w + 2 * bleed, h + 2 * bleed, bgcol if kind != "pipe" else SEA_GREEN); c.restoreState()
    c.saveState()
    if kind not in SAFETY:
        from families import _clip
        _clip(c, x, y, w, h, bleed, shape, S)
    KINDS[kind](c, S, x, y, w, h, dist, **extra)
    c.restoreState()
