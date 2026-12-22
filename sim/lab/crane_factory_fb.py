"""The frozen factory limit (crane_factory.py, -32.5 dB, 0.20 and 0.30 m windows) on the front and back scans: walls running left to right (axis x). Also the total over both directions. Simulated. Truth only scores.
The house width (15 m) and depth are taken as measured outside. Run: ... crane_factory_fb.py <G5xx> <west> <east> <front> <back>     (raw_hollow_*_d100_noext_fb40.npz)"""
import sys, os, importlib, hashlib; sys.path[:0] = ["sim", "sim/lab"]
assert hashlib.sha256(open("sim/lab/crane_factory.py", "rb").read()).hexdigest()[:16] == "96e000a9690e75ec", "version 1 changed"
import numpy as np, crane_factory as F, crane_controls as C

def load(villa, axis, files):
    os.environ.update(HARD="1", VILLA=villa, SIDE="west"); import villa as V; importlib.reload(V)
    Dp = float(V.OUT["depth"]); walk, deep = (Dp, 15.) if axis == "y" else (15., Dp)
    u = np.arange(.5, walk - .5, .1); v = np.arange(.6, deep - .6, .03); A = []
    for s, f, far in zip(("west", "east") if axis == "y" else ("front", "back"), files, (False, True)):
        q = np.load(f); assert float(q["dist"]) == 1.0 and sorted({round(float(z), 2) for z in q["tx"][:, 2]}) == [2.0, 2.3], f"{f}: needs 1.0 m and rows 2.0 and 2.3"
        _, x, d, M, _ = F.ns["focus_side_fullband"](f, villa, s)
        col = lambda p, grid: np.interp(grid, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
        wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u]); A.append(np.array([col(p, deep - v if far else v) for p in u]) - wall[:, None])
    return u, v, np.nan_to_num(np.fmax(*A), nan=-999.), [w for w in C.plan(villa) if w["axis"] == axis]

def count(u, v, A, W):
    """metres shown, metres of wall, metres drawn, metres wrong, and the marks' signed distance to the nearest wall standing there"""
    on = C.on_at(A, F.LIMIT); i, j = np.nonzero(on); at = np.array([w["at"] for w in W])
    has = np.array([(u > w["a"]) & (u < w["b"]) & ~C.near(u, w["doors"], 0) for w in W])
    if not len(i): return 0., has.sum() * .1, 0., 0., np.array([])
    e = np.where(has[:, i].T, v[j][:, None] - at[None], 9.); off = e[np.arange(len(i)), np.argmin(np.abs(e), 1)]
    hit = sum((np.abs(v[on[k]] - at[n]) <= .2).any() for n in range(len(W)) for k in np.flatnonzero(has[n]))
    return hit * .1, has.sum() * .1, len(i) * .1, (np.abs(off) > .3).sum() * .1, off

def line(name, h, t, d, w): print(f"{name:34s} shown {h / t:.2f} ({h:.1f} of {t:.1f} m), wrong {w / max(d, 1e-9):.2f} of {d:.1f} m drawn" + (" | DEAD" if w / max(d, 1e-9) > .3 or h / t < .5 else " | holds"))

if __name__ == "__main__":
    villa, files = sys.argv[1], sys.argv[2:]; total = np.zeros(4)
    for axis, name, ff in (("y", "front to back (west+east)", files[0:2]), ("x", "left to right (front+back)", files[2:4])):
        if len(ff) < 2: continue
        r = count(*load(villa, axis, ff)); line(f"{villa} {name}", *r[:4]); total += r[:4]
    if len(files) == 4: line(f"{villa} ALL GROUND FLOOR INNER WALLS", *total)
