"""cassette_compact: 4-way compact cassette for 600 x 600 ceiling grids (575 body / 620 panel), chilled-water.
Origin: ceiling plane centre (z = 0). Panel top seats on the ceiling at z = 0, face 46 mm below (z = -0.046) facing
down; body, connections and hangers above (+Z). See SPEC.md for sources.
Run: cd /tmp && /home/user/bpyenv/bin/python <this file>      (PROOF_RES=360 for a quick proof)
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, std_indoor as ind

P = dict(
    panel=0.620, panel_h=0.046, panel_r=0.022,          # decoration panel 620 x 620 x 46
    body=0.575, body_h=0.260, body_chamfer=0.050,        # body 575 x 575 x 260
    grille=0.380, grille_frame=0.018, bar_pitch=0.0105,  # centre return grille
    slot_in=0.206, slot_w=0.064, slot_half=0.192,        # 4 outlets: 384 x 64 mm, 40 mm outer border
    corner_gap=0.010, louvre_deg=30,
    conn_supply=(-0.03, 0.140), conn_return=(0.06, 0.140), conn_drain=(0.15, 0.200),
    coil_half=0.245, fan_r=0.16, rod_up=0.20,
)

std.reset()
root = std.root("cassette_compact")
ind.build_4way(root, P)
res = int(os.environ.get("PROOF_RES", 720))
st = std.finish("cassette_compact", [root], HERE, do_proof=False)
ind.ceiling_proof(os.path.join(HERE, "proof.jpg"), [root],
                  views=((-30, -38), (0, -62), (150, -30), (35, 32)), res=res, samples=48 if res >= 720 else 24)
print("STATS", st)
