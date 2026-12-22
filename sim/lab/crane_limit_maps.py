"""Side maps of G502 (1.0 m, yard removed) over depths -0.75 to 17.45 m, for crane_farwall.py. Simulated."""
import sys, inspect; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_controls as C, neon_hood_reconstruct as H
from scipy.ndimage import maximum_filter1d
u, v, WL = C.u, C.v, C.WL
src = inspect.getsource(H.focus_side_fullband)
for a, b in (("ds = np.arange(0.45, L_depth - 0.55, DG)", "ds = np.arange(-0.75, 17.45, DG)"), ("- cos_th)\n", "- cos_th) * (Dj[None, :] > 0)\n")):
    assert src.count(a) == 1; src = src.replace(a, b)
ns = dict(H.__dict__); exec(src, ns)
vx = np.arange(-.72, 17.42, .03); FRONT = (vx >= -.75) & (vx <= -.2); DEEP = (vx >= 15.1) & (vx <= 17.4); IN = {}; EXT = {}
for s in ("west", "east"):
    _, x, d, M, _ = ns["focus_side_fullband"](f"results/neon/raw_hollow_G502_{s}_d100_noext_fb40.npz", "G502", s)
    row = lambda q, grid: np.interp(grid, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan)
    own = np.array([row(q, 15. - v if s == "east" else v) for q in u]); mid = np.nanmedian(own)
    IN[s] = np.nan_to_num(own - mid, nan=-999.); EXT[s] = np.nan_to_num(np.array([row(q, vx) for q in u]) - mid, nan=-999.)
