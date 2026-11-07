"""Repair tessellation slivers (e.g. the dome apex) so every STL is watertight: python repair_stl.py <dir>"""
import sys, glob, trimesh
for f in sorted(glob.glob(sys.argv[1] + "/*.stl")):
    m = trimesh.load(f); m.merge_vertices(digits_vertex=4)
    m.update_faces(m.nondegenerate_faces(height=1e-6)); m.remove_unreferenced_vertices()
    if not m.is_watertight: trimesh.repair.fill_holes(m)
    trimesh.repair.fix_normals(m)
    m.export(f)
    print(f.split("/")[-1], "watertight", m.is_watertight, "volume cm3", round(m.volume / 1000, 1))
