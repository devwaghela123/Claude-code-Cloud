"""Tier 6 #96: app_screens_pack — Sleek Smartphone & Tablet HVAC Control Frames."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

CHASSIS_SILVER = std._principled("PhoneSilver", std._srgb("#CBD5E1"), metal=0.85, rough=0.22)
CHASSIS_DARK = std._principled("PhoneDark", std._srgb("#1E2229"), metal=0.75, rough=0.24)
CHASSIS_GOLD = std._principled("PhoneGold", std._srgb("#C99E48"), metal=0.88, rough=0.22)
SCREEN_BG = std._principled("ScreenDark", std._srgb("#0F172A"), metal=0.05, rough=0.15)
TEAL_UI = std._principled("UITeal", std._srgb("#14B8A6"), metal=0.0, rough=0.25)
AMBER_UI = std._principled("UIAmber", std._srgb("#F59E0B"), metal=0.0, rough=0.25)
BLUE_UI = std._principled("UIBlue", std._srgb("#3B82F6"), metal=0.0, rough=0.25)
WHITE_UI = std._principled("UIWhite", std._srgb("#F1F5F9"), metal=0.0, rough=0.30)
GLASS = craft.make_glass_mat("ScreenGlass", "#EAF4FF")


def build_device(name, w, h, d, chassis_mat, accent_mat, parent, loc=(0, 0, 0), tilt=0.14):
    holder = bpy.data.objects.new(name + "_grp", None)
    holder.location = loc
    holder.rotation_euler = (-tilt, 0, 0)
    bpy.context.scene.collection.objects.link(holder)
    holder.parent = parent

    std.rbox("chassis", (w, d, h), loc=(0, 0, h / 2), bev=0.012, seg=3, mat=chassis_mat, parent=holder)
    std.rbox("screen", (w * 0.90, 0.008, h * 0.90), loc=(0, -d / 2 - 0.001, h / 2), bev=0.006, seg=2, mat=SCREEN_BG, parent=holder)
    # Circular temperature dial widget
    std.torus("dial_ring", w * 0.24, 0.010, loc=(0, -d / 2 - 0.008, h * 0.58), rot=(math.pi / 2, 0, 0), mat=accent_mat, parent=holder)
    std.cyl("dial_core", w * 0.16, 0.008, loc=(0, -d / 2 - 0.006, h * 0.58), rot=(math.pi / 2, 0, 0), mat=WHITE_UI, parent=holder)
    # Bottom zone status pills
    for i in range(3):
        px = (i - 1) * (w * 0.26)
        std.rbox(f"pill_{i}", (w * 0.21, 0.008, h * 0.10), loc=(px, -d / 2 - 0.007, h * 0.22), bev=0.004, seg=2, mat=accent_mat if i == 0 else WHITE_UI, parent=holder)
    return holder


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    std.rbox("stand_pad", (0.90, 0.42, 0.03), loc=(0, 0, 0.015), bev=0.010, seg=3, mat=CHASSIS_DARK if mode == "premium" else CHASSIS_SILVER, parent=root)

    if mode == "normal":
        build_device("phone", 0.34, 0.68, 0.024, CHASSIS_SILVER, BLUE_UI, root, loc=(0, 0, 0.03))
    elif mode == "warm":
        build_device("tablet", 0.56, 0.74, 0.024, CHASSIS_DARK, AMBER_UI, root, loc=(0, 0, 0.03))
    else:
        build_device("tablet_p", 0.54, 0.72, 0.024, CHASSIS_DARK, TEAL_UI, root, loc=(-0.18, 0.04, 0.03), tilt=0.12)
        build_device("phone_p", 0.28, 0.56, 0.022, CHASSIS_GOLD, AMBER_UI, root, loc=(0.24, -0.06, 0.03), tilt=0.18)
    return root


roots = [
    build_variant("app_screens_pack_normal_light", -2.0, "normal"),
    build_variant("app_screens_pack_warm_indian_lived_in", 0.0, "warm"),
    build_variant("app_screens_pack_premium_busy", 2.0, "premium"),
]

info = std.finish("app_screens_pack", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

