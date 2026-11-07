import numpy as np
from scipy.optimize import least_squares
# render_front_closed.jpeg (471 x 628): box corners under the lid, front = the fan face, visible side = left
P = {"TFL": (150, 92), "TFR": (412, 60), "TBL": (45, 75), "BFL": (150, 603), "BFR": (404, 522), "BBL": (58, 558)}
def corners(W, D):
    return {"TFL": (-W/2, -D/2, 1), "TFR": (W/2, -D/2, 1), "TBL": (-W/2, D/2, 1), "BFL": (-W/2, -D/2, 0), "BFR": (W/2, -D/2, 0), "BBL": (-W/2, D/2, 0)}
def project(X, p):
    W, D, yaw, pitch, dist, f, cx, cy, tz = p
    t = np.array([0, 0, tz])
    # camera looks at t from direction (yaw around z, pitch up)
    c = t + dist * np.array([np.sin(yaw) * np.cos(pitch), -np.cos(yaw) * np.cos(pitch), np.sin(pitch)])
    fwd = (t - c) / np.linalg.norm(t - c); right = np.cross(fwd, [0, 0, 1]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    v = np.array(X) - c
    x, y, z = v @ right, v @ up, v @ fwd
    return np.array([cx + f * x / z, cy - f * y / z])
def res(p):
    W, D = p[0], p[1]; C = corners(W, D)
    return np.concatenate([project(C[k], p) - np.array(P[k]) for k in P])
best = None
for yaw0 in (-0.9, -0.6, -0.3):
    for dist0 in (3, 5, 8):
        p0 = [0.8, 0.5, yaw0, 0.25, dist0, 900, 235, 314, 0.5]
        r = least_squares(res, p0, bounds=([0.2, 0.1, -1.5, -0.5, 1.2, 100, 0, 0, -1], [2, 2, 1.5, 1.2, 50, 20000, 471, 628, 2]))
        if best is None or r.cost < best.cost: best = r
p = best.x
print("W:D:H (body, H = 1) =", round(p[0], 3), round(p[1], 3), 1.0, " rms px", round(np.sqrt(np.mean(best.fun ** 2)), 2))
print("yaw deg", round(np.degrees(p[2]), 1), "pitch deg", round(np.degrees(p[3]), 1), "dist", round(p[4], 2), "f", round(p[5]), "cx,cy", round(p[6]), round(p[7]))
np.save("/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/cam_front.npy", p)
# back-project features on the front face (y = -D/2) and the left side (x = -W/2) by ray-plane intersection
def ray(px, py, p):
    W, D, yaw, pitch, dist, f, cx, cy, tz = p
    t = np.array([0, 0, tz]); c = t + dist * np.array([np.sin(yaw) * np.cos(pitch), -np.cos(yaw) * np.cos(pitch), np.sin(pitch)])
    fwd = (t - c) / np.linalg.norm(t - c); right = np.cross(fwd, [0, 0, 1]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    d = fwd + right * (px - cx) / f - up * (py - cy) / f
    return c, d
def on_plane(px, py, axis, val, p):
    c, d = ray(px, py, p); s = (val - c[axis]) / d[axis]; return c + s * d
W, D = p[0], p[1]
for name, (px, py) in {"seam L": (160, 375), "seam R": (410, 318), "fan centre": (268, 218), "fan left": (193, 218), "fan right": (344, 218), "fan top": (268, 118), "fan bottom": (268, 318)}.items():
    q = on_plane(px, py, 1, -D / 2, p); print(f"front  {name:11s} x={q[0]:+.3f} z={q[2]:.3f}")
for name, (px, py) in {"port upper": (83, 397), "port low a": (85, 475), "port low b": (104, 472)}.items():
    q = on_plane(px, py, 0, -W / 2, p); print(f"left   {name:11s} y={q[1]:+.3f} z={q[2]:.3f}")
