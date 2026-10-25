"""UV masks from the straightened scan's geometry (rasterised into the 2048 texture):
  housing_mask.png - the outer housing skin (sides, back, top, the front panel incl. its recess round the fan, the frame
                     posts), excluding the open lower bay's contents  -> clean powder-coat white, and the x-ray glass
  copper_mask.png  - the refrigerant stubs at the evaporator's left end -> copper
python masks.py <work_dir>"""
import bpy, sys, os, numpy as np, cv2
W = sys.argv[-1]; R = 2048
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "chiller_aligned.blend"))
ob = bpy.data.objects["AVITOR_unit"]; me = ob.data; me.calc_loop_triangles()
co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
nt = len(me.loop_triangles); tv = np.zeros(nt * 3, np.int64); me.loop_triangles.foreach_get("vertices", tv); tv = tv.reshape(-1, 3)
tl = np.zeros(nt * 3, np.int64); me.loop_triangles.foreach_get("loops", tl); tl = tl.reshape(-1, 3)
uv = np.zeros(len(me.loops) * 2); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
P = co[tv]; C = P.mean(1); N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
mn, mx = co.min(0), co.max(0)
in_bay = (C[:, 2] < 0.405) & (C[:, 0] > -0.27) & (C[:, 0] < 0.30) & (C[:, 1] > mn[1] + 0.012)
in_bay_side = (C[:, 2] < 0.405) & (C[:, 0] < mn[0] + 0.05) & (C[:, 1] > -0.13) & (C[:, 1] < 0.15)
fan = (np.hypot(C[:, 0] + 0.053, C[:, 2] - 0.640) < 0.18) & (C[:, 1] < mn[1] + 0.13)
hull = np.zeros(nt, bool)
for ax, tol in ((0, 0.03), (1, 0.05), (2, 0.04)):
    hull |= ((np.abs(C[:, ax] - mn[ax]) < tol) | (np.abs(C[:, ax] - mx[ax]) < tol)) & (np.abs(N[:, ax]) > 0.55)
hull &= ~in_bay & ~in_bay_side & ~fan
posts = (C[:, 2] < 0.42) & ((np.abs(C[:, 0] - mn[0]) < 0.06) | (np.abs(C[:, 0] - mx[0]) < 0.06)) & (C[:, 1] < mn[1] + 0.06)
house = hull | posts
copper = (C[:, 0] < -0.22) & (C[:, 2] > 0.09) & (C[:, 2] < 0.23) & (C[:, 1] < -0.06)
U = uv[tl]; U = np.stack([U[..., 0] * R, (1 - U[..., 1]) * R], -1).astype(np.int32)
for name, m in (("housing_mask.png", house), ("copper_mask.png", copper)):
    img = np.zeros((R, R), np.uint8); cv2.fillPoly(img, list(U[m]), 255); cv2.imwrite(os.path.join(W, name), img)
    print(name, int(m.sum()))
