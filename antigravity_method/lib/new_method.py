"""Thin compatibility facade redirecting to the ONE canonical repo library:
- Materials, UVs, glass, Poly Haven loader -> `assets/standard/_lib/std.py`
- Cycles, compositor, HDRI, portals, IES, camera, physical flow -> `film/lib/lookdev.py`
- Frame audit (with dark-stage exception) -> `film/tools/light_check.py`

Merged on 2026-11-26 so there is ONLY ONE library across the entire repo (no parallel systems).
New scripts MUST import `std`, `archkit`, `lookdev`, `preflight`, and `light_check` directly.
"""
import os
import sys

AM_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
REPO = os.path.abspath(os.path.join(AM_DIR, ".."))
for _p in (
    os.path.join(REPO, "assets", "standard", "_lib"),
    os.path.join(REPO, "film", "lib"),
    os.path.join(REPO, "film", "tools"),
):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import std          # noqa: E402
import lookdev      # noqa: E402
import light_check  # noqa: E402

SCRATCH = os.environ.get("AVITOR_WORK_DIR", "/tmp/avitor_new_method_cache")
PH_TEX = os.path.join(SCRATCH, "ph", "tex")
PH_MOD = os.path.join(SCRATCH, "ph", "models")
REPO_PH = std.PH_LIB
IES_DIR = std.IES_DIR
ART_DIR = os.path.join(AM_DIR, "art")
AV_TEX = os.path.join(REPO, "assets", "standard", "avitor", "tex")
RENDER_OUT = os.environ.get("AVITOR_RENDER_OUT", os.path.join(SCRATCH, "renders"))
os.makedirs(RENDER_OUT, exist_ok=True)

# Direct re-exports from canonical modules (zero duplicated logic)
reset_scene = std.reset
srgb_to_lin = std.srgb_to_lin
hex_to_lin = std.hex_to_lin
load_img = std.load_img
find_ph_tex = std.find_tex_map
make_pbr_mat = std.pbr_mat
make_arch_glass = std.arch_glass
make_metal_mat = std.metal_mat
make_box = std.uv_box
append_blend_asset = std.load_polyhaven_blend

enable_best_cycles_device = lookdev.enable_best_cycles_device
setup_cycles = lookdev.setup_cycles
setup_compositor = lookdev.setup_compositor
setup_hdri_world = lookdev.setup_hdri_world
add_window_portal = lookdev.add_window_portal
add_recessed_downlight = lookdev.add_recessed_downlight
aim_camera = lookdev.aim_camera


def audit_frame(img_path, label="", mode="interior"):
    m, _, _ = light_check.audit_frame(img_path, mode=mode, label=label)
    return m


def parse_cli_args(default_mode="final"):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = default_mode
    if "--mode" in argv:
        mode = argv[argv.index("--mode") + 1]
    return mode, ("--dry-run" in argv)


def mode_settings(mode, spp_check=10, spp_draft=24, spp_final=48, spp_1080p=80):
    table = {
        "check": ((480, 270), spp_check, 0.035),
        "draft": ((960, 540), spp_draft, 0.025),
        "final": ((1280, 720), spp_final, 0.018),
        "1080p": ((1920, 1080), spp_1080p, 0.015),
    }
    return table[mode]


def patch_std_for_blender42(_std_mod):
    """No-op: std.py now handles use_nodes cleanly natively in bpy 5.2.2 and 4.2 LTS (no patch layer)."""
    return None
