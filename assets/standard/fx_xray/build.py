"""AVITOR Standard Kit: fx_xray (Tier 5 B3 Look, Light & FX Presets, asset #130).
X-ray / ghost / cutaway material & shader library (architecture dimmed and translucent,
AVITOR pipes & equipment saturated and luminous), demonstrated on a cutaway wall/ceiling + pipe assembly.

Variants:
  1. ghosted_glass_architecture: Architectural walls/slabs rendered in dark smoked fresnel-edge
     ghost shader (12% opacity, dark slate tint) while internal CHW/HW pipes glow with
     full-saturation crimson and cobalt shaders.
  2. wireframe_blueprint_cutaway: Technical wireframe-edge architectural shell overlay with solid
     opaque MEP equipment and piping inside.
  3. section_box_boolean_reveal: Clean architectural cross-section cut with glowing orange/white
     section-cap highlight material and dimmed interior context.

Sources:
  - BIM / MEP Coordination Visualization Standards (ISO 19650 / Revit & Navisworks X-Ray Ghosting Conventions).
  - ASME A13.1 Pipe Identification & Thermodynamic Fluid Color Coding (Cobalt Blue CHW Supply/Return, Crimson Red HW Recovery).
  - Architectural Section-Cut Poché & Fresnel Edge-Falloff Shader Pipeline for Cycles & glTF 2.0 (KHR_materials_transmission).

Origin: (0, 0, 0) at bottom centre of each variant architectural cutaway module. Front faces -Y.
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=24, bev=0.002, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def make_fresnel_ghost_mat(name, base_hex="#18202C", edge_hex="#4C74A8", alpha=0.12):
    """Creates a dark smoked Fresnel-edge ghost architectural shader (12% opacity, dark slate tint)
    that works in both Cycles (LayerWeight Fresnel emission/alpha) and glTF (alpha blend + transmission)."""
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    S = std._srgb
    mat = bpy.data.materials.new(name)
    mat.blend_method = "BLEND" if hasattr(mat, "blend_method") else "HASHED"
    nt = mat.node_tree
    N = nt.nodes
    L = nt.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*S(base_hex), 1.0)
    b.inputs["Roughness"].default_value = 0.14
    b.inputs["IOR"].default_value = 1.48
    b.inputs["Transmission Weight"].default_value = 0.88
    b.inputs["Coat Weight"].default_value = 0.60
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Emission Color"].default_value = (*S(edge_hex), 1.0)
    b.inputs["Emission Strength"].default_value = 0.45

    # Layer Weight Fresnel edge node driving grazing rim visibility & alpha in Cycles
    lw = N.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    mr_a = N.new("ShaderNodeMapRange")
    mr_a.inputs["To Min"].default_value = alpha
    mr_a.inputs["To Max"].default_value = 0.58
    L.new(lw.outputs["Facing"], mr_a.inputs["Value"])
    L.new(mr_a.outputs["Result"], b.inputs["Alpha"])

    mr_e = N.new("ShaderNodeMapRange")
    mr_e.inputs["To Min"].default_value = 0.08
    mr_e.inputs["To Max"].default_value = 1.65
    L.new(lw.outputs["Facing"], mr_e.inputs["Value"])
    L.new(mr_e.outputs["Result"], b.inputs["Emission Strength"])
    return mat

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    return dict(
        # Variant 1: Ghosted Glass Architecture (12% opacity dark slate tint + Fresnel edge)
        ghost_slate_12=make_fresnel_ghost_mat("xray_ghost_slate_12pct", "#18202C", "#5482B8", alpha=0.12),
        ghost_edge_trim=std._principled("xray_ghost_edge_trim", S("#3A587E"), rough=0.25,
                                        emis=S("#4C78A8"), emis_s=1.4, alpha=0.45, noise=0.0),

        # Luminous Saturated AVITOR MEP Pipes & Equipment (Cobalt CHW & Crimson HW)
        pipe_chw_cobalt_lum=std._principled("xray_pipe_chw_cobalt_lum", S("#0066FF"), rough=0.22, coat=0.4,
                                            emis=S("#0055FF"), emis_s=4.2, noise=0.0),
        pipe_chw_ret_lum=std._principled("xray_pipe_chw_ret_lum", S("#1A8CFF"), rough=0.25, coat=0.3,
                                         emis=S("#1A8CFF"), emis_s=3.0, noise=0.0),
        pipe_hw_crimson_lum=std._principled("xray_pipe_hw_crimson_lum", S("#FF1E27"), rough=0.22, coat=0.4,
                                            emis=S("#FF1820"), emis_s=4.5, noise=0.0),
        pipe_hw_ret_lum=std._principled("xray_pipe_hw_ret_lum", S("#FF5238"), rough=0.25, coat=0.3,
                                        emis=S("#FF4830"), emis_s=3.2, noise=0.0),
        pipe_cond_emerald=std._principled("xray_pipe_cond_emerald", S("#00D68F"), rough=0.28,
                                          emis=S("#00C880"), emis_s=2.4, noise=0.0),

        # Variant 2: Wireframe Blueprint Cutaway (technical cyan/white blueprint wireframe + solid opaque MEP)
        wire_blueprint_cyan=std._principled("xray_wire_blueprint_cyan", S("#38B6FF"), rough=0.25,
                                            emis=S("#2EA8FF"), emis_s=3.6, noise=0.0),
        wire_blueprint_fine=std._principled("xray_wire_blueprint_fine", S("#1C588C"), rough=0.35,
                                            emis=S("#246EB0"), emis_s=1.5, noise=0.0),
        blueprint_floor_dark=std._principled("xray_blueprint_floor", S("#0E1726"), rough=0.65, noise=0.03),
        mep_chw_solid=std._principled("xray_mep_chw_solid", S("#005CE6"), rough=0.28, coat=0.35,
                                      emis=S("#0047B3"), emis_s=0.65, noise=0.02),
        mep_hw_solid=std._principled("xray_mep_hw_solid", S("#D91E26"), rough=0.28, coat=0.35,
                                     emis=S("#B3141B"), emis_s=0.65, noise=0.02),

        # Variant 3: Section Box Boolean Reveal (dimmed interior context + glowing orange/white section-cap poché)
        arch_dimmed_context=std._principled("xray_arch_dimmed_ctx", S("#252830"), rough=0.72, noise=0.05),
        arch_dimmed_plaster=std._principled("xray_arch_dimmed_plaster", S("#323640"), rough=0.68, noise=0.04),
        section_cap_orange=std._principled("xray_section_cap_orange", S("#FF6B1A"), rough=0.20,
                                           emis=S("#FF5E0E"), emis_s=6.5, noise=0.0),
        section_cap_white=std._principled("xray_section_cap_white", S("#FFF8F0"), rough=0.15,
                                          emis=(1.0, 0.96, 0.88), emis_s=8.5, noise=0.0),
        section_laser_plane=make_fresnel_ghost_mat("xray_section_laser_plane", "#FF5500", "#FF8833", alpha=0.08),

        # Shared Equipment & Valve Hardware Materials
        eq_avitor_body=std._principled("xray_eq_avitor_body", S("#DCE0E6"), rough=0.30, coat=0.3,
                                       emis=S("#88A4C8"), emis_s=0.35, noise=0.03),
        eq_dark_trim=std.M("powder_coat_dark"),
        brass=std.M("brass"),
        stainless=std.M("stainless"),
        chrome=std.M("chrome"),
        galv=std.M("galvanized"),
        black=std.M("black_plastic"),
        copper=std.M("copper"),
    )

# ---------------------------------------------------------------- Shared Internal MEP Assembly (Pipes, Valves, Riser, FCU, Tank)
def build_internal_mep_core(root, prefix, M, luminous=True):
    """Builds the rich internal AVITOR MEP assembly inside the architectural wall/ceiling cutaway:
    - Vertical riser shaft with 4 main insulated header pipes (CHW Supply/Return in Cobalt, HW Supply/Return in Crimson)
    - Horizontal ceiling plenum branch runs with 90° elbows, bronze isolation valves, pressure gauges, and trapeze hangers
    - Concealed ceiling Fan Coil Unit (FCU) / 4-way cassette heat exchanger coil & condensate drain line
    - Wall-recessed domestic Hot-Water Recovery manifold & insulated storage cylinder
    """
    m_chw_s = M["pipe_chw_cobalt_lum"] if luminous else M["mep_chw_solid"]
    m_chw_r = M["pipe_chw_ret_lum"] if luminous else M["mep_chw_solid"]
    m_hw_s  = M["pipe_hw_crimson_lum"] if luminous else M["mep_hw_solid"]
    m_hw_r  = M["pipe_hw_ret_lum"] if luminous else M["mep_hw_solid"]
    m_cond  = M["pipe_cond_emerald"]

    # 1. Vertical MEP Riser Headers (4 parallel pipes climbing inside the back-left service shaft cavity)
    riser_pipes = [
        ("chw_sup", -0.78, 0.42, 0.028, m_chw_s),
        ("chw_ret", -0.66, 0.42, 0.028, m_chw_r),
        ("hw_sup",  -0.52, 0.42, 0.024, m_hw_s),
        ("hw_ret",  -0.40, 0.42, 0.024, m_hw_r),
    ]
    for pname, px, py, pr, pmat in riser_pipes:
        # Vertical riser run from floor slab (z=0.14) into ceiling plenum (z=1.88) and horizontal distribution across ceiling
        z_top = 1.82 if "chw" in pname else 1.94
        pts_riser = [
            (px, py, 0.14),
            (px, py, z_top),
            (0.75, py, z_top),
            (0.75, -0.32, z_top),
        ]
        std.tube(f"{prefix}_riser_{pname}", pts_riser, r=pr, mat=pmat, parent=root, res=16)

        # Riser pipe clamps on structural shaft backing at z = 0.55, 1.05, 1.55
        for cz in (0.55, 1.05, 1.55):
            cyl_axis(f"{prefix}_clamp_{pname}_{cz:.2f}", pr + 0.006, 0.022, (px, py, cz),
                     M["stainless"], root, axis="Z", verts=16, bev=0.001)
            # Isolation ball valve & flange assembly at z = 0.80
        cyl_axis(f"{prefix}_valve_body_{pname}", pr + 0.012, 0.065, (px, py, 0.80),
                 M["brass"], root, axis="Z", verts=20, bev=0.002)
        std.rbox(f"{prefix}_valve_handle_{pname}", (0.012, 0.085, 0.016), (px, py - pr - 0.025, 0.82),
                 mat=pmat, parent=root, bev=0.002)

    # 2. Ceiling Plenum Trapeze Hangers (threaded drop rods + galvanized Unistrut channels supporting ceiling pipes)
    for hx in (-0.25, 0.25, 0.68):
        std.rbox(f"{prefix}_trapeze_strut_{hx:.2f}", (0.04, 0.85, 0.025), (hx, 0.08, 1.76),
                 mat=M["galv"], parent=root, bev=0.001)
        for hy in (-0.30, 0.46):
            cyl_axis(f"{prefix}_drop_rod_{hx:.2f}_{hy:.2f}", 0.005, 0.38, (hx, hy, 1.95),
                     M["stainless"], root, axis="Z", verts=12)

    # 3. Concealed Ceiling Fan Coil Unit (FCU) & Chilled Water Coil Assembly (mounted in ceiling plenum at Z = 1.78 m)
    fcu_x, fcu_y, fcu_z = 0.18, -0.22, 1.78
    std.rbox(f"{prefix}_fcu_plenum_box", (0.72, 0.52, 0.24), (fcu_x, fcu_y, fcu_z),
             mat=M["eq_avitor_body"], parent=root, bev=0.004)
    # Internal copper-tube / aluminium-fin heat exchanger coil exposed inside cutaway window of FCU
    std.rbox(f"{prefix}_fcu_coil_core", (0.56, 0.08, 0.18), (fcu_x, fcu_y - 0.12, fcu_z),
             mat=M["copper"], parent=root, bev=0.002)
    for cl in range(-2, 3):
        cyl_axis(f"{prefix}_fcu_coil_return_{cl}", 0.012, 0.58, (fcu_x, fcu_y - 0.12, fcu_z + cl * 0.032),
                 m_chw_s, root, axis="X", verts=14)
    # Dual centrifugal blower scrolls inside FCU
    for bx in (-0.16, 0.16):
        cyl_axis(f"{prefix}_fcu_blower_{bx:.2f}", 0.085, 0.14, (fcu_x + bx, fcu_y + 0.08, fcu_z),
                 M["eq_dark_trim"], root, axis="X", verts=24, bev=0.002)
    # Condensate drain line (luminous emerald green) sloping to riser
    pts_drain = [(fcu_x - 0.36, fcu_y - 0.18, fcu_z - 0.09), (-0.82, fcu_y - 0.18, 1.64), (-0.82, 0.42, 1.60), (-0.82, 0.42, 0.14)]
    std.tube(f"{prefix}_condensate_drain", pts_drain, r=0.014, mat=m_cond, parent=root, res=12)

    # 4. Wall-Cavity Hot-Water Recovery Manifold & Thermal Cylinder (Right Side of Cutaway)
    tk_x, tk_y, tk_z = 0.52, 0.26, 0.78
    cyl_axis(f"{prefix}_hw_recovery_cylinder", 0.24, 1.08, (tk_x, tk_y, tk_z),
             M["eq_avitor_body"], root, axis="Z", verts=36, bev=0.005)
    # Internal helical heat-recovery copper/crimson coil wrapping inside tank cutaway
    coil_pts = []
    for ci in range(42):
        ang = ci * (2.0 * math.pi / 10.0)
        cz = tk_z - 0.34 + ci * 0.016
        coil_pts.append((tk_x + math.cos(ang) * 0.17, tk_y - 0.06 + math.sin(ang) * 0.17, cz))
    std.tube(f"{prefix}_hw_internal_helix_coil", coil_pts, r=0.015, mat=m_hw_s, parent=root, res=12)

    # Branch pipes connecting vertical HW risers to tank manifold & wall mixing station
    pts_hw_in = [(-0.52, 0.42, 1.18), (tk_x - 0.12, 0.42, 1.18), (tk_x - 0.12, tk_y, 1.18)]
    pts_hw_out = [(-0.40, 0.42, 0.42), (tk_x + 0.12, 0.42, 0.42), (tk_x + 0.12, tk_y, 0.42)]
    std.tube(f"{prefix}_hw_branch_sup", pts_hw_in, r=0.020, mat=m_hw_s, parent=root, res=12)
    std.tube(f"{prefix}_hw_branch_ret", pts_hw_out, r=0.020, mat=m_hw_r, parent=root, res=12)

    # Hydronic circulation pump & manifold block on wall cavity
    cyl_axis(f"{prefix}_circ_pump_motor", 0.065, 0.16, (0.02, 0.38, 1.18), M["eq_dark_trim"], root, axis="Y", verts=24, bev=0.002)
    cyl_axis(f"{prefix}_circ_pump_volute", 0.075, 0.08, (0.02, 0.42, 1.18), m_hw_s, root, axis="X", verts=24, bev=0.002)


# ---------------------------------------------------------------- Variant 1: ghosted_glass_architecture
def build_ghosted_glass_architecture(cx, M):
    """Variant 1: Architectural walls/slabs rendered in dark smoked fresnel-edge ghost shader
    (12% opacity, dark slate tint) while internal CHW/HW pipes glow with full-saturation
    crimson and cobalt shaders."""
    root = std.root("fx_xray__ghosted_glass_architecture", loc=(cx, 0, 0))

    # 1. Internal Luminous Saturated MEP Piping & Equipment
    build_internal_mep_core(root, "ghost", M, luminous=True)

    # 2. Architectural Floor Slab, Ceiling Slab, Suspended Ceiling Grid, Partition Wall & Riser Shaft Enclosure
    #    All rendered in the 12% opacity dark smoked Fresnel-edge ghost shader so internal MEP shines through!
    m_ghost = M["ghost_slate_12"]
    m_edge = M["ghost_edge_trim"]

    # Base structural floor slab
    std.rbox("ghost_floor_slab", (2.20, 1.60, 0.14), (0, 0, 0.07), mat=m_ghost, parent=root, bev=0.004)
    # Upper structural ceiling slab (Z = 2.12 m)
    std.rbox("ghost_ceiling_slab", (2.20, 1.60, 0.14), (0, 0, 2.12), mat=m_ghost, parent=root, bev=0.004)
    # Suspended false ceiling plane (Z = 1.58 m) enclosing the ceiling plenum
    std.rbox("ghost_suspended_ceiling", (2.16, 1.56, 0.025), (0, 0, 1.58), mat=m_ghost, parent=root, bev=0.002)
    # Back architectural wall & service riser partition wall
    std.rbox("ghost_back_wall", (2.20, 0.16, 1.98), (0, 0.72, 1.06), mat=m_ghost, parent=root, bev=0.004)
    std.rbox("ghost_left_shaft_wall", (0.14, 1.44, 1.98), (-1.03, 0.0, 1.06), mat=m_ghost, parent=root, bev=0.004)
    std.rbox("ghost_front_partition_wall", (2.16, 0.12, 1.44), (0, -0.02, 0.86), mat=m_ghost, parent=root, bev=0.003)

    # Crisp Fresnel edge-highlight corner strips outlining the ghosted architectural volume
    for kz in (0.14, 1.58, 2.05):
        std.rbox(f"ghost_fresnel_rim_x_{kz:.2f}", (2.20, 0.008, 0.008), (0, -0.78, kz),
                 mat=m_edge, parent=root, bev=0.001)
    for kx in (-1.09, 1.09):
        std.rbox(f"ghost_fresnel_rim_z_{kx:.2f}", (0.008, 0.008, 2.05), (kx, -0.78, 1.08),
                 mat=m_edge, parent=root, bev=0.001)

    return root


# ---------------------------------------------------------------- Variant 2: wireframe_blueprint_cutaway
def build_wireframe_blueprint_cutaway(cx, M):
    """Variant 2: Technical wireframe-edge architectural shell overlay with solid opaque
    MEP equipment and piping inside."""
    root = std.root("fx_xray__wireframe_blueprint_cutaway", loc=(cx, 0, 0))

    # 1. Dark Blueprint Reference Plinth Base (solid dark blueprint ground plane with CAD coordinate grid)
    std.rbox("bp_base_pad", (2.24, 1.64, 0.04), (0, 0, 0.02), mat=M["blueprint_floor_dark"], parent=root, bev=0.002)
    for gx in range(-5, 6):
        std.rbox(f"bp_grid_x_{gx}", (0.004, 1.58, 0.003), (gx * 0.20, 0, 0.042),
                 mat=M["wire_blueprint_fine"], parent=root)
    for gy in range(-3, 4):
        std.rbox(f"bp_grid_y_{gy}", (2.18, 0.004, 0.003), (0, gy * 0.22, 0.042),
                 mat=M["wire_blueprint_fine"], parent=root)

    # 2. Solid Opaque MEP Equipment & Piping Inside
    build_internal_mep_core(root, "blueprint", M, luminous=False)

    # 3. Technical Wireframe-Edge Architectural Shell Overlay
    #    Constructed using explicit 3D wireframe lattice struts & wireframe modifier cages so every architectural
    #    wall stud, ceiling tile grid, slab edge, and structural column renders as crisp glowing cyan blueprint lines
    m_wire_main = M["wire_blueprint_cyan"]
    m_wire_sub  = M["wire_blueprint_fine"]

    def wire_box_cage(name, size, center, r_strut=0.006, mat=m_wire_main, subdiv_x=1, subdiv_y=1, subdiv_z=1):
        sx, sy, sz = size
        cx0, cy0, cz0 = center
        x0, x1 = cx0 - sx / 2.0, cx0 + sx / 2.0
        y0, y1 = cy0 - sy / 2.0, cy0 + sy / 2.0
        z0, z1 = cz0 - sz / 2.0, cz0 + sz / 2.0
        # 12 outer edges
        for yy in (y0, y1):
            for zz in (z0, z1):
                cyl_axis(f"{name}_ex_{yy:.2f}_{zz:.2f}", r_strut, sx, (cx0, yy, zz), mat, root, axis="X", verts=8, bev=0)
        for xx in (x0, x1):
            for zz in (z0, z1):
                cyl_axis(f"{name}_ey_{xx:.2f}_{zz:.2f}", r_strut, sy, (xx, cy0, zz), mat, root, axis="Y", verts=8, bev=0)
        for xx in (x0, x1):
            for yy in (y0, y1):
                cyl_axis(f"{name}_ez_{xx:.2f}_{yy:.2f}", r_strut, sz, (xx, yy, cz0), mat, root, axis="Z", verts=8, bev=0)
        # Internal CAD subdivision grid lines
        if subdiv_x > 1:
            for ix in range(1, subdiv_x):
                px = x0 + ix * (sx / subdiv_x)
                cyl_axis(f"{name}_subz_{ix}", r_strut * 0.65, sz, (px, y0, cz0), m_wire_sub, root, axis="Z", verts=6, bev=0)
                cyl_axis(f"{name}_suby_{ix}", r_strut * 0.65, sy, (px, cy0, z1), m_wire_sub, root, axis="Y", verts=6, bev=0)
        if subdiv_y > 1:
            for iy in range(1, subdiv_y):
                py = y0 + iy * (sy / subdiv_y)
                cyl_axis(f"{name}_subx_{iy}", r_strut * 0.65, sx, (cx0, py, z1), m_wire_sub, root, axis="X", verts=6, bev=0)

    # Floor slab wireframe envelope
    wire_box_cage("bp_wire_floor_slab", (2.20, 1.60, 0.10), (0, 0, 0.09), r_strut=0.006, subdiv_x=6, subdiv_y=4)
    # Upper structural ceiling slab wireframe envelope
    wire_box_cage("bp_wire_ceil_slab", (2.20, 1.60, 0.12), (0, 0, 2.12), r_strut=0.006, subdiv_x=6, subdiv_y=4)
    # Suspended 600x600 mm acoustic ceiling grid wireframe
    wire_box_cage("bp_wire_susp_ceiling", (2.20, 1.60, 0.02), (0, 0, 1.58), r_strut=0.005, subdiv_x=4, subdiv_y=3)
    # Back structural wall wireframe with vertical stud lines
    wire_box_cage("bp_wire_back_wall", (2.20, 0.14, 1.94), (0, 0.73, 1.09), r_strut=0.006, subdiv_x=6, subdiv_y=1)
    # Left riser shaft enclosure wireframe
    wire_box_cage("bp_wire_shaft_wall", (0.48, 0.62, 1.94), (-0.86, 0.42, 1.09), r_strut=0.005, subdiv_x=2, subdiv_y=2)
    # Front partition wall wireframe
    wire_box_cage("bp_wire_partition_wall", (2.20, 0.12, 1.44), (0, -0.02, 0.86), r_strut=0.005, subdiv_x=5, subdiv_y=1)

    return root


# ---------------------------------------------------------------- Variant 3: section_box_boolean_reveal
def build_section_box_boolean_reveal(cx, M):
    """Variant 3: Clean architectural cross-section cut with glowing orange/white
    section-cap highlight material and dimmed interior context."""
    root = std.root("fx_xray__section_box_boolean_reveal", loc=(cx, 0, 0))

    # 1. Internal Luminous MEP Equipment & Piping Revealed Inside Section Cut
    build_internal_mep_core(root, "secbox", M, luminous=True)

    # 2. Dimmed Architectural Context (Sliced cleanly along an L-shaped / stepped 3D Section Box plane)
    #    Every sliced architectural face is capped with a dual-layer glowing Orange (#FF6B1A) + White Core
    #    poché section-cap highlight so the cross-section plane reads unmistakably at any distance!
    m_dim_slab = M["arch_dimmed_context"]
    m_dim_wall = M["arch_dimmed_plaster"]
    m_cap_org  = M["section_cap_orange"]
    m_cap_wht  = M["section_cap_white"]

    def build_sliced_element(name, size, loc, mat_body, cap_faces=("FRONT",)):
        """Creates a dimmed architectural element and places glowing orange + white section-cap
        poché highlight strips on the boolean-sliced faces."""
        std.rbox(name, size, loc, mat=mat_body, parent=root, bev=0.002)
        sx, sy, sz = size
        lx, ly, lz = loc
        cap_th = 0.006
        inset = 0.014
        if "FRONT" in cap_faces:  # Sliced along -Y face
            fy = ly - sy / 2.0 - cap_th / 2.0
            std.rbox(f"{name}_cap_F_org", (sx, cap_th, sz), (lx, fy, lz), mat=m_cap_org, parent=root, bev=0.001)
            if sx > 2 * inset and sz > 2 * inset:
                std.rbox(f"{name}_cap_F_wht", (sx - 2 * inset, cap_th + 0.002, sz - 2 * inset),
                         (lx, fy - 0.001, lz), mat=m_cap_wht, parent=root, bev=0.0005)
        if "RIGHT" in cap_faces:  # Sliced along +X face
            fx = lx + sx / 2.0 + cap_th / 2.0
            std.rbox(f"{name}_cap_R_org", (cap_th, sy, sz), (fx, ly, lz), mat=m_cap_org, parent=root, bev=0.001)
            if sy > 2 * inset and sz > 2 * inset:
                std.rbox(f"{name}_cap_R_wht", (cap_th + 0.002, sy - 2 * inset, sz - 2 * inset),
                         (fx + 0.001, ly, lz), mat=m_cap_wht, parent=root, bev=0.0005)
        if "LEFT" in cap_faces:   # Sliced along -X face
            fx = lx - sx / 2.0 - cap_th / 2.0
            std.rbox(f"{name}_cap_L_org", (cap_th, sy, sz), (fx, ly, lz), mat=m_cap_org, parent=root, bev=0.001)
            if sy > 2 * inset and sz > 2 * inset:
                std.rbox(f"{name}_cap_L_wht", (cap_th + 0.002, sy - 2 * inset, sz - 2 * inset),
                         (fx - 0.001, ly, lz), mat=m_cap_wht, parent=root, bev=0.0005)
        if "TOP" in cap_faces:    # Sliced along +Z face
            fz = lz + sz / 2.0 + cap_th / 2.0
            std.rbox(f"{name}_cap_T_org", (sx, sy, cap_th), (lx, ly, fz), mat=m_cap_org, parent=root, bev=0.001)
            if sx > 2 * inset and sy > 2 * inset:
                std.rbox(f"{name}_cap_T_wht", (sx - 2 * inset, sy - 2 * inset, cap_th + 0.002),
                         (lx, ly, fz + 0.001), mat=m_cap_wht, parent=root, bev=0.0005)

    # Sliced Floor Slab (shows cross-section cut along front Y = -0.78 and right X = +1.08)
    build_sliced_element("sec_floor_slab", (2.16, 1.56, 0.14), (0, 0, 0.07),
                         m_dim_slab, cap_faces=("FRONT", "RIGHT"))
    # Sliced Upper Structural Roof Slab (cut back to Y = -0.15 to reveal ceiling plenum from front-above)
    build_sliced_element("sec_ceil_slab", (2.16, 0.96, 0.14), (0, 0.30, 2.12),
                         m_dim_slab, cap_faces=("FRONT", "RIGHT"))
    # Sliced Suspended Ceiling Plasterboard (cut with stepped reveal around FCU and risers)
    build_sliced_element("sec_susp_ceil_left", (0.75, 1.30, 0.035), (-0.70, 0.12, 1.58),
                         m_dim_wall, cap_faces=("FRONT", "RIGHT"))
    build_sliced_element("sec_susp_ceil_right", (0.95, 0.55, 0.035), (0.60, 0.50, 1.58),
                         m_dim_wall, cap_faces=("FRONT", "LEFT"))
    # Sliced Back Structural Wall (shows vertical wall thickness section on right & top)
    build_sliced_element("sec_back_wall", (2.16, 0.16, 1.92), (0, 0.70, 1.10),
                         m_dim_wall, cap_faces=("RIGHT", "TOP"))
    # Sliced Left Return Wall (cut vertically at Y = -0.35 to expose riser shaft from front)
    build_sliced_element("sec_left_wall", (0.16, 1.12, 1.92), (-1.00, 0.22, 1.10),
                         m_dim_wall, cap_faces=("FRONT", "TOP"))
    # Sliced Internal Partition Wall (cut away in the middle to expose vertical riser pipes & tank manifold)
    build_sliced_element("sec_mid_wall_low", (1.85, 0.12, 0.48), (0.12, -0.02, 0.38),
                         m_dim_wall, cap_faces=("TOP", "RIGHT"))

    # 3. Section-Box Bounding Laser Cage & Corner Gizmo Markers
    for sx in (-1.12, 1.12):
        for sz in (0.02, 2.22):
            std.rbox(f"sec_box_corner_{sx:.1f}_{sz:.1f}", (0.08, 0.08, 0.015), (sx, -0.80, sz),
                     mat=m_cap_org, parent=root, bev=0.001)

    return root


# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building fx_xray (3 variants)...")
    r_ghost = build_ghosted_glass_architecture(-2.85, M)
    r_wire  = build_wireframe_blueprint_cutaway(0.00, M)
    r_sec   = build_section_box_boolean_reveal(2.85, M)
    roots = [r_ghost, r_wire, r_sec]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total fx_xray tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    t0 = time.time()
    st = std.finish("fx_xray", roots, here=HERE,
                    proof_views=((-28, 18), (0, 10), (32, 20)),
                    res=720, samples=48, extra_dist=0.92)
    elapsed = time.time() - t0
    print(f"FINISHED fx_xray: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
