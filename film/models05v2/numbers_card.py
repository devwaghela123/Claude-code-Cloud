"""End card that carries the facts from the removed 'per 1,000 sq ft' section (Dev, 11 Nov: section cut, info kept at the end).
python numbers_card.py <out.png>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mg", "public", "fonts")
f = lambda w, s: ImageFont.truetype(os.path.join(F, f"SFPRODISPLAY{w}.OTF"), s)
W, H = 1280, 720
im = Image.new("RGB", (W, H), (11, 13, 16)); d = ImageDraw.Draw(im)
def ctext(y, s, font, col, track=0):
    if track:
        w = sum(d.textlength(ch, font=font) for ch in s) + track * (len(s) - 1); x = (W - w) / 2
        for ch in s: d.text((x, y), ch, font=font, fill=col); x += d.textlength(ch, font=font) + track
    else:
        d.text(((W - d.textlength(s, font=font)) / 2, y), s, font=font, fill=col)
GREEN, PINK, WHITE, GREY = (43, 232, 156), (248, 33, 72), (245, 245, 247), (150, 156, 162)
ctext(150, "THE NUMBERS  ·  PER 1,000 SQ FT OF SALON", f("BOLD", 15), PINK, track=4)
ctext(205, "With AVITOR, no water heaters to buy, wire or mount.", f("BOLD", 30), WHITE)
ctext(252, "Only water pipes inside. The gas work stays at the machine, outside.", f("MEDIUM", 22), (190, 196, 202))
ctext(330, "Up to 40% less power.*", f("BOLD", 40), GREEN)
ctext(390, "Up to ₹9,800 a month, about ₹1.2 lakh a year.*", f("BOLD", 34), GREEN)
ctext(446, "A regular AC with water heaters uses about 2,460 units a month.", f("MEDIUM", 20), (190, 196, 202))
ctext(560, "*Illustration per 1,000 sq ft: 8 TR, 12 h a day, ~40 hair washes a day, ~₹10 a unit (commercial, Maharashtra).", f("REGULAR", 15), GREY)
ctext(582, "Up to 40% vs a separate AC and water heaters; savings depend on use.", f("REGULAR", 15), GREY)
im.save(OUT); print("card", OUT)
