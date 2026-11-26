"""cassette_4way: standard 4-way ceiling cassette (840 body / 950 panel), chilled-water. See SPEC.md for sources.
Origin: ceiling plane centre (z = 0 = underside of the ceiling board). Panel top seats on the ceiling at z = 0, its
face is 50 mm below (z = -0.050) facing down; body, connections and hangers above (+Z, in the ceiling void).
Run: cd /tmp && /home/user/bpyenv/bin/python <this file>      (PROOF_RES=360 for a quick proof)
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, std_indoor as ind

P = dict(
    panel=0.950, panel_h=0.050, panel_r=0.030,          # decoration panel 950 x 950 x 50
    body=0.840, body_h=0.288, body_chamfer=0.075,        # body 840 x 840 x 288 (chilled-water round-flow class)
    grille=0.600, grille_frame=0.022, bar_pitch=0.0115,  # centre return grille
    slot_in=0.326, slot_w=0.094, slot_half=0.310,        # 4 outlets: 620 x 94 mm, 55 mm outer border
    corner_gap=0.012, louvre_deg=30,
    conn_supply=(0.06, 0.160), conn_return=(0.16, 0.160), conn_drain=(0.26, 0.225),   # (y, z) on the +X side
    coil_half=0.37, fan_r=0.24, rod_up=0.20,
)

std.reset()
root = std.root("cassette_4way")
ind.build_4way(root, P)
res = int(os.environ.get("PROOF_RES", 720))
st = std.finish("cassette_4way", [root], HERE, do_proof=False)
ind.ceiling_proof(os.path.join(HERE, "proof.jpg"), [root],
                  views=((-30, -38), (0, -62), (150, -30), (35, 32)), res=res, samples=48 if res >= 720 else 24)
print("STATS", st)
