"""Runs the frozen sim/lab/crane_farwall.py on other scan files without changing a byte of it. A side not given draws nothing. Simulated.
Run: ... crane_farwall_run.py west=<scan.npz> [east=<scan.npz>]"""
import sys, types, inspect, runpy, hashlib; sys.path[:0] = ["sim", "sim/lab"]
assert hashlib.sha256(open("sim/lab/crane_farwall.py", "rb").read()).hexdigest()[:16] == "72f2144ff0d1a774", "rule file changed"
import numpy as np, crane_controls as C, neon_hood_reconstruct as H
files = dict(a.split("=", 1) for a in sys.argv[1:]); assert files and set(files) <= {"west", "east"}
u, v = C.u, C.v; src = inspect.getsource(H.focus_side_fullband)
for a, b in (("ds = np.arange(0.45, L_depth - 0.55, DG)", "ds = np.arange(-0.75, 17.45, DG)"), ("- cos_th)\n", "- cos_th) * (Dj[None, :] > 0)\n")):  # as in crane_limit_maps.py
    assert src.count(a) == 1; src = src.replace(a, b)
ns = dict(H.__dict__); exec(src, ns)
L = types.ModuleType("crane_limit_maps"); L.C = C; L.vx = np.arange(-.72, 17.42, .03); L.IN = {}; L.EXT = {}
for s in ("west", "east"):
    if s not in files: L.IN[s] = np.full((len(u), len(v)), -999.); L.EXT[s] = np.full((len(u), len(L.vx)), -999.); continue
    q = np.load(files[s]); print(f"{s}: {files[s]}, dist {float(q['dist'])} m, rows {sorted({round(float(z), 2) for z in q['tx'][:, 2]})}")
    _, x, d, M, _ = ns["focus_side_fullband"](files[s], "G502", s)
    row = lambda p, grid: np.interp(grid, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
    own = np.array([row(p, 15. - v if s == "east" else v) for p in u]); mid = np.nanmedian(own)
    L.IN[s] = np.nan_to_num(own - mid, nan=-999.); L.EXT[s] = np.nan_to_num(np.array([row(p, L.vx) for p in u]) - mid, nan=-999.)
sys.modules["crane_limit_maps"] = L
runpy.run_path("sim/lab/crane_farwall.py", run_name="__main__")
