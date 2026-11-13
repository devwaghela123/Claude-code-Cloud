"""AVITOR Standard Kit: asm_chiller_yard (Tier 5 B2 System Assembly, asset #125).
Conventional air-cooled chiller yard assembly (chiller_air + primary/secondary chilled-water pumps + headers).

Variants:
  - single_100kw_chiller_pump_skid: 100 kW V-coil air-cooled scroll chiller on concrete plinths with spring vibration
                                    isolators, coupled to a dual end-suction chilled-water pump skid, buffer tank,
                                    butterfly valves, and Victaulic grooved headers.
  - duplex_200kw_rooftop_chiller_plant: Two 100 kW air-cooled chillers in parallel on a structural steel rooftop dunnage
                                        frame with acoustic barrier walls and 150 mm insulated CHW mains.
  - chiller_plus_boiler_legacy_yard: Side-by-side legacy hotel plant showing an air-cooled chiller rejecting heat to the
                                     sky right next to a hot-water boiler burning fuel — the exact thermodynamic waste
                                     AVITOR eliminates.

Real dimensions:
  - single_100kw_chiller_pump_skid: ~3200 x 2400 x 2100 mm.
  - duplex_200kw_rooftop_chiller_plant: ~3800 x 2800 x 2350 mm.
  - chiller_plus_boiler_legacy_yard: ~3500 x 2400 x 2600 mm.
  - Carrier 30XA / Trane Sintesis / Armstrong Hydronic Pump Skid / ASHRAE 90.1 Plant Yard standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y.
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FONT_CANDIDATES = [
    os.path.join(REPO, "print", "stickers_v2", "fonts", "Inter-700.ttf"),
    os.path.join(REPO, "film", "brand", "fonts", "Figtree-600.ttf"),
    "/System/Library/Fonts/SFNS.ttf",
]
FONT = next((f for f in FONT_CANDIDATES if os.path.exists(f)), None)

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=16, bev=0.002, seg=1, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def rbox1(name, size, loc, mat=None, parent=None, bev=0.003, seg=1, rot=(0, 0, 0)):
    return std.rbox(name, size, loc, mat=mat, parent=parent, bev=bev, seg=seg, rot=rot)

def text_curve(name, text, size, loc, mat, parent, rot=(math.pi / 2, 0, 0), align_x="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = text
    if FONT:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = size
    cu.align_x = align_x
    cu.align_y = "CENTER"
    cu.extrude = 0.0002
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    return dict(
        # Concrete, Steel & Acoustic Screens
        concrete=std._principled("yard_concrete_plinth", S("#84888C"), rough=0.70, noise=0.08, bump=0.10),
        dunnage_steel=std._principled("dunnage_ibeam_galv", S("#6E747A"), rough=0.38, metal=0.85, noise=0.06),
        acoustic_wall=std._principled("acoustic_louvre_panel", S("#B8BEC4"), rough=0.40, metal=0.5, noise=0.04),
        spring_orange=std._principled("isolator_spring_orange", S("#E65100"), rough=0.35, noise=0.03),

        # Chiller & Boiler Bodies
        chiller_grey=std._principled("chiller_cabinet_grey", S("#D0D3D4"), rough=0.38, noise=0.05),
        frame_dark=std._principled("chiller_frame_charcoal", S("#2C2F33"), rough=0.44, metal=0.7, noise=0.06),
        coil_fin=std.M("aluminium_fin"),
        fan_cowl=std._principled("axial_cowl_black", S("#25272A"), rough=0.36, noise=0.04),
        fan_blade=std.M("fan_blade"),
        boiler_blue=std._principled("legacy_boiler_blue", S("#0E4C92"), rough=0.35, noise=0.05),
        burner_red=std._principled("legacy_burner_red", S("#C81922"), rough=0.32, noise=0.04),
        gas_yellow=std._principled("legacy_gas_yellow", S("#F2B800"), rough=0.35),

        # Hydronic Piping, Victaulic Couplings & Pumps
        chw_blue=std.M("jacket_blue"),
        hw_red=std.M("jacket_red"),
        victaulic_orange=std._principled("victaulic_coupling_orange", S("#D84315"), rough=0.34, metal=0.3),
        pump_blue=std._principled("chw_pump_blue", S("#15589C"), rough=0.35, metal=0.4),
        buffer_silver=std._principled("buffer_cladding_alu", S("#C4C9CE"), rough=0.28, metal=0.9, noise=0.05),
        flue_ss=std._principled("flue_stack_stainless", S("#D0D4D8"), rough=0.22, metal=1.0, noise=0.05),

        # UI & Controls
        lcd_cyan=std._principled("ui_screen_cyan", S("#00E5FF"), rough=0.2, emis=S("#00E5FF"), emis_s=14.0),
        run_green=std._principled("lamp_run_green", S("#00E676"), rough=0.2, emis=S("#00E676"), emis_s=14.0),
        brass=std.M("brass"),
        stainless=std.M("stainless"),
        rubber=std.M("rubber"),
        black=std.M("black_plastic"),
    )

# ---------------------------------------------------------------- Reusable Sub-Assemblies
def build_chiller_100kw_unit(parent, prefix, cx, cy, z0, M):
    """Builds a 100 kW V-coil air-cooled chiller (1.15 m W x 2.15 m L x 1.85 m H) with spring vibration isolators."""
    W, L, H = 1.120, 2.100, 1.820
    # 6 Spring vibration isolator mounts under base C-channel rails
    for sx in (cx - W / 2 + 0.060, cx + W / 2 - 0.060):
        for sy in (cy - 0.820, cy, cy + 0.820):
            cyl_axis(f"{prefix}_spring_{sx:.2f}_{sy:.2f}", 0.042, 0.090, (sx, sy, z0 + 0.045), M["spring_orange"], parent, axis="Z", verts=14)
        rbox1(f"{prefix}_rail_{sx:.2f}", (0.080, L, 0.110), (sx, cy, z0 + 0.145), mat=M["frame_dark"], parent=parent, bev=0.003)

    # Lower compressor & insulated evaporator compartment
    comp_z = z0 + 0.540
    rbox1(f"{prefix}_comp_box", (W - 0.050, L - 0.320, 0.680), (cx, cy + 0.080, comp_z), mat=M["chiller_grey"], parent=parent, bev=0.004)
    cyl_axis(f"{prefix}_evap_shell", 0.145, L - 0.480, (cx - 0.150, cy + 0.080, comp_z - 0.120), M["black"], parent, axis="Y", verts=20)

    # Front electrical control cabinet with Touch Pilot display & disconnect handle
    cab_y = cy - L / 2 + 0.140
    rbox1(f"{prefix}_ctrl_cab", (W - 0.080, 0.260, 0.820), (cx, cab_y, z0 + 0.610), mat=M["chiller_grey"], parent=parent, bev=0.004)
    rbox1(f"{prefix}_lcd_panel", (0.170, 0.010, 0.110), (cx, cab_y - 0.132, z0 + 0.740), mat=M["lcd_cyan"], parent=parent, bev=0.002)
    rbox1(f"{prefix}_iso_switch", (0.025, 0.030, 0.075), (cx + 0.300, cab_y - 0.135, z0 + 0.780), mat=M["burner_red"], parent=parent, bev=0.002)

    # Upper V-Bank Microchannel Condenser Coils (inclined at ±26°)
    coil_z = z0 + 1.210
    ang = math.radians(26)
    for bi, by in enumerate((cy - 0.280, cy + 0.460)):
        rbox1(f"{prefix}_vcoil_L_{bi}", (0.440, 0.700, 0.042), (cx - 0.215, by, coil_z), mat=M["coil_fin"], parent=parent, bev=0.002, rot=(0, ang, 0))
        rbox1(f"{prefix}_vcoil_R_{bi}", (0.440, 0.700, 0.042), (cx + 0.215, by, coil_z), mat=M["coil_fin"], parent=parent, bev=0.002, rot=(0, -ang, 0))

    # Top Fan Deck & Twin Ø800 mm Axial Condenser Fans
    deck_z = z0 + 1.540
    rbox1(f"{prefix}_fan_deck", (W - 0.020, L - 0.300, 0.035), (cx, cy + 0.080, deck_z), mat=M["chiller_grey"], parent=parent, bev=0.003)
    for fi, fy in enumerate((cy - 0.280, cy + 0.460)):
        cyl_axis(f"{prefix}_cowl_{fi}", 0.410, 0.170, (cx, fy, deck_z + 0.095), M["fan_cowl"], parent, axis="Z", verts=28, bev=0.006)
        cyl_axis(f"{prefix}_hub_{fi}", 0.090, 0.120, (cx, fy, deck_z + 0.080), M["frame_dark"], parent, axis="Z", verts=18)
        for b in range(5):
            ba = b * 2 * math.pi / 5
            rbox1(f"{prefix}_blade_{fi}_{b}", (0.310, 0.080, 0.008), (cx + 0.190 * math.cos(ba), fy + 0.190 * math.sin(ba), deck_z + 0.090), mat=M["fan_blade"], parent=parent, bev=0.001, rot=(0, 0, ba + 0.35))
        std.torus(f"{prefix}_guard_{fi}", 0.405, 0.006, (cx, fy, deck_z + 0.185), mat=M["stainless"], parent=parent, major=28, minor=6)

    # Side CHW Supply & Return nozzles (exiting +X side of chiller)
    px = cx + W / 2
    s_pos = (px + 0.080, cy + 0.320, z0 + 0.480)
    r_pos = (px + 0.080, cy - 0.180, z0 + 0.480)
    cyl_axis(f"{prefix}_chw_sup_noz", 0.048, 0.180, s_pos, M["chw_blue"], parent, axis="X", verts=18)
    cyl_axis(f"{prefix}_chw_ret_noz", 0.048, 0.180, r_pos, M["chw_blue"], parent, axis="X", verts=18)
    return s_pos, r_pos

def build_end_suction_pump_skid(parent, prefix, px, py, z0, M):
    """Builds a dual end-suction chilled-water pump skid with Victaulic grooved headers and butterfly valves."""
    rbox1(f"{prefix}_skid_base", (0.920, 1.150, 0.100), (px, py, z0 + 0.050), mat=M["frame_dark"], parent=parent, bev=0.003)
    for i, dy in enumerate((-0.280, 0.280)):
        y = py + dy
        # End-suction volute + horizontal TEFC motor
        cyl_axis(f"{prefix}_volute_{i}", 0.115, 0.110, (px - 0.180, y, z0 + 0.240), M["pump_blue"], parent, axis="X", verts=20, bev=0.004)
        cyl_axis(f"{prefix}_motor_{i}", 0.105, 0.340, (px + 0.110, y, z0 + 0.240), M["pump_blue"], parent, axis="X", verts=20, bev=0.006)
        rbox1(f"{prefix}_pedestal_{i}", (0.480, 0.220, 0.080), (px + 0.020, y, z0 + 0.130), mat=M["frame_dark"], parent=parent, bev=0.002)
        # Discharge riser with orange Victaulic grooved couplings & lever butterfly valve
        cyl_axis(f"{prefix}_disch_riser_{i}", 0.045, 0.720, (px - 0.180, y, z0 + 0.650), M["chw_blue"], parent, axis="Z", verts=18)
        for vz in (z0 + 0.420, z0 + 0.820):
            cyl_axis(f"{prefix}_vic_cpl_{i}_{vz:.2f}", 0.056, 0.032, (px - 0.180, y, vz), M["victaulic_orange"], parent, axis="Z", verts=18)
        rbox1(f"{prefix}_bfly_handle_{i}", (0.016, 0.140, 0.014), (px - 0.180, y - 0.065, z0 + 0.620), mat=M["victaulic_orange"], parent=parent, bev=0.002)

    # Suction & Discharge Grooved Headers spanning along Y
    cyl_axis(f"{prefix}_suction_hdr", 0.065, 1.100, (px - 0.360, py, z0 + 0.240), M["chw_blue"], parent, axis="Y", verts=20)
    cyl_axis(f"{prefix}_disch_hdr", 0.065, 1.100, (px - 0.180, py, z0 + 1.020), M["chw_blue"], parent, axis="Y", verts=20)

# ---------------------------------------------------------------- Variant 1: single_100kw_chiller_pump_skid
def build_single_100kw_chiller_pump_skid(x_offset, M):
    root = std.root("asm_chiller_yard__single_100kw_chiller_pump_skid", loc=(x_offset, 0, 0))

    # Concrete yard foundation plinths (3.10 x 2.30 m footprint)
    rbox1("v1_yard_slab", (3.100, 2.300, 0.100), (0, 0, 0.050), mat=M["concrete"], parent=root, bev=0.004)
    rbox1("v1_chiller_plinth", (1.260, 2.180, 0.120), (-0.750, 0, 0.160), mat=M["concrete"], parent=root, bev=0.003)

    # 1. 100 kW Air-Cooled Scroll/Screw Chiller on Concrete Plinth (X = -0.75)
    s_pos, r_pos = build_chiller_100kw_unit(root, "v1_chiller", -0.750, 0.0, 0.220, M)

    # 2. Dual End-Suction Chilled-Water Pump Skid on Right-Front (X = 0.72, Y = -0.32)
    build_end_suction_pump_skid(root, "v1_pump_skid", 0.720, -0.320, 0.100, M)

    # 3. Insulated Vertical Chilled-Water Buffer Tank (Ø640 x 1550 mm) at Right-Rear (X = 0.85, Y = 0.62)
    cyl_axis("v1_buffer_tank", 0.320, 1.480, (0.850, 0.620, 0.920), M["buffer_silver"], root, axis="Z", verts=28, bev=0.015)
    for leg_a in (0.4, 2.5, 4.6):
        cyl_axis(f"v1_buf_leg_{leg_a:.1f}", 0.025, 0.220, (0.850 + 0.240 * math.cos(leg_a), 0.620 + 0.240 * math.sin(leg_a), 0.180), M["frame_dark"], root, axis="Z", verts=12)
    text_curve("v1_txt_buffer", "CHW BUFFER • 500L", 0.024, (0.850, 0.295, 1.150), M["chw_blue"], root)

    # 4. Victaulic Grooved Chilled-Water Mains Bridge connecting Chiller, Pump Skid & Buffer Tank
    std.tube("v1_chw_sup_bridge", [s_pos, (0.180, s_pos[1], s_pos[2]), (0.180, 0.620, 1.120), (0.530, 0.620, 1.120)], 0.052, mat=M["chw_blue"], parent=root, res=12)
    std.tube("v1_chw_ret_bridge", [(0.360, -0.320, 0.340), (0.020, -0.320, 0.340), (0.020, r_pos[1], r_pos[2]), r_pos], 0.052, mat=M["chw_blue"], parent=root, res=12)
    for cx_v in (-0.050, 0.180):
        cyl_axis(f"v1_vic_clamp_{cx_v:.2f}", 0.064, 0.035, (cx_v, s_pos[1], s_pos[2]), M["victaulic_orange"], root, axis="X", verts=18)

    return root

# ---------------------------------------------------------------- Variant 2: duplex_200kw_rooftop_chiller_plant
def build_duplex_200kw_rooftop_chiller_plant(x_offset, M):
    root = std.root("asm_chiller_yard__duplex_200kw_rooftop_chiller_plant", loc=(x_offset, 0, 0))

    # 1. Structural Steel Rooftop Dunnage Frame (3.60 x 2.60 m elevated 320 mm on steel H-columns)
    for py in (-1.050, 0.0, 1.050):
        rbox1(f"v2_dunnage_girder_{py:.2f}", (3.550, 0.120, 0.160), (0, py, 0.280), mat=M["dunnage_steel"], parent=root, bev=0.003)
        for px in (-1.550, 0.0, 1.550):
            rbox1(f"v2_dunnage_post_{px:.2f}_{py:.2f}", (0.140, 0.140, 0.240), (px, py, 0.120), mat=M["dunnage_steel"], parent=root, bev=0.002)
            rbox1(f"v2_baseplate_{px:.2f}_{py:.2f}", (0.240, 0.240, 0.020), (px, py, 0.010), mat=M["concrete"], parent=root, bev=0.002)
    for px in (-1.450, -0.350, 0.350, 1.450):
        rbox1(f"v2_dunnage_cross_{px:.2f}", (0.100, 2.350, 0.120), (px, 0, 0.320), mat=M["dunnage_steel"], parent=root, bev=0.002)

    # 2. Twin 100 kW Air-Cooled Chillers in Parallel (200 kW total plant at X = -0.90 and X = +0.90)
    s1, r1 = build_chiller_100kw_unit(root, "v2_chiller_1", -0.900, 0.050, 0.360, M)
    s2, r2 = build_chiller_100kw_unit(root, "v2_chiller_2", 0.900, 0.050, 0.360, M)

    # 3. Acoustic Louvered Barrier Screen Walls on Left, Right & Rear Perimeter
    for sx in (-1.760, 1.760):
        rbox1(f"v2_acoustic_side_{sx:.2f}", (0.065, 2.400, 1.850), (sx, 0.050, 1.280), mat=M["acoustic_wall"], parent=root, bev=0.003)
    rbox1("v2_acoustic_rear", (3.580, 0.065, 1.850), (0, 1.250, 1.280), mat=M["acoustic_wall"], parent=root, bev=0.003)

    # 4. 150 mm (DN150) Insulated Chilled-Water Supply & Return Common Mains across Front (Y = -1.18 m)
    cyl_axis("v2_dn150_chw_supply", 0.085, 3.100, (0, -1.180, 0.620), M["chw_blue"], root, axis="X", verts=22)
    cyl_axis("v2_dn150_chw_return", 0.085, 3.100, (0, -1.180, 0.920), M["chw_blue"], root, axis="X", verts=22)
    # Branch risers dropping from each chiller into the DN150 common headers
    for ci, (sp, rp) in enumerate(((s1, r1), (s2, r2))):
        std.tube(f"v2_br_sup_{ci}", [sp, (sp[0] + 0.140, sp[1], sp[2]), (sp[0] + 0.140, -1.180, 0.620)], 0.048, mat=M["chw_blue"], parent=root, res=10)
        std.tube(f"v2_br_ret_{ci}", [rp, (rp[0] + 0.140, rp[1], rp[2]), (rp[0] + 0.140, -1.180, 0.920)], 0.048, mat=M["chw_blue"], parent=root, res=10)

    return root

# ---------------------------------------------------------------- Variant 3: chiller_plus_boiler_legacy_yard
def build_chiller_plus_boiler_legacy_yard(x_offset, M):
    root = std.root("asm_chiller_yard__chiller_plus_boiler_legacy_yard", loc=(x_offset, 0, 0))

    # Shared concrete plant yard slab (3.40 x 2.30 m) illustrating side-by-side thermodynamic waste
    rbox1("v3_legacy_slab", (3.400, 2.300, 0.100), (0, 0, 0.050), mat=M["concrete"], parent=root, bev=0.004)

    # 1. Left Side: 100 kW Air-Cooled Chiller Rejecting Condenser Heat to the Sky (X = -0.92)
    s_pos, r_pos = build_chiller_100kw_unit(root, "v3_chiller", -0.920, 0.050, 0.100, M)

    # 2. Right Side: Commercial Hot-Water Shell Boiler Burning Fuel Right Next to Chiller (X = +0.82)
    bx, by = 0.820, 0.100
    # Boiler skid & Ø740 mm blue insulated shell
    for sx in (bx - 0.320, bx + 0.320):
        rbox1(f"v3_boiler_skid_{sx:.2f}", (0.075, 1.380, 0.090), (sx, by, 0.145), mat=M["frame_dark"], parent=root, bev=0.002)
    cyl_axis("v3_boiler_shell", 0.370, 1.280, (bx, by, 0.640), M["boiler_blue"], root, axis="Y", verts=32, bev=0.006)
    cyl_axis("v3_boiler_door", 0.355, 0.045, (bx, by - 0.650, 0.640), M["frame_dark"], root, axis="Y", verts=28, bev=0.006)
    # Forced-draft burner + yellow gas train on front
    rbox1("v3_burner_body", (0.250, 0.280, 0.260), (bx, by - 0.820, 0.610), mat=M["burner_red"], parent=root, bev=0.006)
    cyl_axis("v3_gas_train_pipe", 0.026, 0.480, (bx + 0.240, by - 0.820, 0.610), M["gas_yellow"], root, axis="X", verts=16)
    # Stainless steel exhaust flue chimney rising to Z = 2.55 m
    cyl_axis("v3_boiler_flue_stack", 0.130, 1.540, (bx, by + 0.480, 1.780), M["flue_ss"], root, axis="Z", verts=28, bev=0.004)
    cyl_axis("v3_boiler_flue_cap", 0.175, 0.060, (bx, by + 0.480, 2.560), M["flue_ss"], root, axis="Z", verts=24, bev=0.004)

    # 3. Separate Chilled-Water (Blue) & Hot-Water (Red) Circulation Pumps & Parallel Headers in Center Alley
    # Blue CHW inline pump + header from chiller
    cyl_axis("v3_chw_pump_motor", 0.095, 0.320, (-0.120, -0.550, 0.380), M["pump_blue"], root, axis="Z", verts=20)
    cyl_axis("v3_chw_header_pipe", 0.055, 1.750, (-0.120, 0.150, 1.350), M["chw_blue"], root, axis="Y", verts=18)
    # Red HW inline pump + header from boiler
    cyl_axis("v3_hw_pump_motor", 0.095, 0.320, (0.240, -0.550, 0.380), M["burner_red"], root, axis="Z", verts=20)
    cyl_axis("v3_hw_header_pipe", 0.055, 1.750, (0.240, 0.150, 1.350), M["hw_red"], root, axis="Y", verts=18)
    std.tube("v3_boiler_hw_riser", [(bx, by - 0.150, 1.010), (bx, by - 0.150, 1.350), (0.240, by - 0.150, 1.350)], 0.045, mat=M["hw_red"], parent=root, res=10)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building asm_chiller_yard (3 variants)...")
    r_v1 = build_single_100kw_chiller_pump_skid(0.0, M)
    r_v2 = build_duplex_200kw_rooftop_chiller_plant(3.9, M)
    r_v3 = build_chiller_plus_boiler_legacy_yard(8.0, M)
    roots = [r_v1, r_v2, r_v3]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total asm_chiller_yard tris across all 3 variants: {total_tris}")

    t0 = time.time()
    st = std.finish("asm_chiller_yard", roots, here=HERE,
                    proof_views=((-35, 18), (0, 8), (145, 18)),
                    res=720, samples=48, extra_dist=1.35)
    elapsed = time.time() - t0
    print(f"FINISHED asm_chiller_yard: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
