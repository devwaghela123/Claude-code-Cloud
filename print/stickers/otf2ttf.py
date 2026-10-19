"""CFF (OTF) -> TrueType outlines so ReportLab can embed SF Pro. Based on the fontTools otf2ttf snippet."""
import sys
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

src, dst = sys.argv[1:3]
font = TTFont(src)
order = font.getGlyphOrder()
gs = font.getGlyphSet()
glyf = newTable("glyf"); glyf.glyphOrder = order; glyf.glyphs = {}
for name in order:
    pen = TTGlyphPen(None)
    gs[name].draw(Cu2QuPen(pen, 1.0, reverse_direction=True))
    glyf[name] = pen.glyph()
font["loca"] = newTable("loca"); font["glyf"] = glyf
for t in ("CFF ", "CFF2", "VORG"):
    if t in font: del font[t]
maxp = font["maxp"]; maxp.tableVersion = 0x00010000
for k, v in dict(maxZones=1, maxTwilightPoints=0, maxStorage=0, maxFunctionDefs=0, maxInstructionDefs=0, maxStackElements=0,
                 maxSizeOfInstructions=0, maxComponentElements=max(len(g.components if hasattr(g, "components") else []) for g in glyf.glyphs.values())).items():
    setattr(maxp, k, v)
post = font["post"]; post.formatType = 2.0; post.extraNames = []; post.mapping = {}; post.glyphOrder = order
font["head"].indexToLocFormat = 0
font.sfntVersion = "\x00\x01\x00\x00"
font.save(dst)
print("ok", dst)
