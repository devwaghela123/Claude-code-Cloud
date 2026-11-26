"""Tier 6 #97: glass_ui_cards — Floating Frosted-Glass UI Cards with Icon Slots."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

GLASS = craft.make_glass_mat("FrostedGlass", "#EAF4FA")
TEAL = std._principled("CardTeal", std._srgb("#14968A"), metal=0.1, rough=0.25)
AMBER = std._principled("CardAmber", std._srgb("#D97706"), metal=0.1, rough=0.25)
GOLD = std._principled("CardGold", std._srgb("#C99E48"), metal=0.88, rough=0.20)
SLATE = std._principled("CardSlate", std._srgb("#334155"), metal=0.2, rough=0.32)
DARK_PAD = std._principled("CardPad", std._srgb("#1E293B"), metal=0.1, rough=0.35)
LIGHT_PAD = std._principled("CardLightPad", std._srgb("#E2E8F0"), metal=0.0, rough=0.38)


def make_card(name, w, h, loc, accent_mat, rim_mat, parent):
    std.rbox(name + "_glass", (w, 0.022, h), loc=loc, bev=0.012, seg=3, mat=GLASS, parent=parent)
    # Icon badge slot
    std.cyl(name + "_icon", 0.075, 0.026, loc=(loc[0] - w * 0.28, loc[1] - 0.008, loc[2] + h * 0.14), rot=(math.pi / 2, 0, 0), mat=accent_mat, parent=parent)
    # Two clean metric bars
    std.rbox(name + "_bar1", (w * 0.42, 0.014, 0.040), loc=(loc[0] + w * 0.12, loc[1] - 0.010, loc[2] + h * 0.18), bev=0.006, seg=2, mat=rim_mat, parent=parent)
    std.rbox(name + "_bar2", (w * 0.65, 0.014, 0.032), loc=(loc[0], loc[1] - 0.010, loc[2] - h * 0.18), bev=0.006, seg=2, mat=accent_mat, parent=parent)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    pad_mat = DARK_PAD if mode == "premium" else LIGHT_PAD
    std.rbox("plinth", (1.10, 0.48, 0.04), loc=(0, 0, 0.02), bev=0.012, seg=3, mat=pad_mat, parent=root)

    if mode == "normal":
        make_card("card_a", 0.78, 0.46, (0, 0, 0.34), TEAL, SLATE, root)
    elif mode == "warm":
        make_card("card_b1", 0.64, 0.38, (-0.12, 0.07, 0.36), AMBER, SLATE, root)
        make_card("card_b2", 0.64, 0.38, (0.14, -0.07, 0.28), TEAL, SLATE, root)
    else:
        make_card("card_c1", 0.60, 0.36, (-0.18, 0.09, 0.40), TEAL, GOLD, root)
        make_card("card_c2", 0.60, 0.36, (0.02, 0.0, 0.31), GOLD, TEAL, root)
        make_card("card_c3", 0.60, 0.36, (0.20, -0.09, 0.24), AMBER, GOLD, root)
    return root


roots = [
    build_variant("glass_ui_cards_normal_light", -2.0, "normal"),
    build_variant("glass_ui_cards_warm_indian_lived_in", 0.0, "warm"),
    build_variant("glass_ui_cards_premium_busy", 2.0, "premium"),
]

info = std.finish("glass_ui_cards", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

