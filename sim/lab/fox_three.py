"""Fox: what fills the depth behind the face on a stored street scan. SIMULATED. Levels against the face; truth only sorts the lanes. Run: fox_three.py <file>"""
import sys, contextlib, io, warnings; warnings.filterwarnings("ignore"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_c as R
f = sys.argv[1]
with contextlib.redirect_stdout(io.StringIO()): q = R.load(f)
import villa as V
A, u, v, g = q["Az"], q["u"], q["v"], q["gap"]; W = [w for w in q["W"] if w["z"][0] < 3]; P = R.places(dict(q, W=W))
fur = [x["box"] for x in V.FURNITURE if x["cls"] not in ("door", "gate", "car", "duct") and x["box"][4] < 3]
med = lambda m: f"{np.median(m):4.0f}" if len(m) >= 5 else "   -"
print(f"# {q['h']} {q['kind']}: garden depth {g:.2f} m, twice {2 * g:.2f}")
for lo in np.arange(1.0, v.max(), 1.0):
    k = (v >= lo) & (v < lo + 1)
    if not k.any(): break
    top = np.array([A[i, k].max() for i in range(len(u))]); ok = top > -900
    wall = np.array([any(lo - .15 <= z < lo + 1.15 for z in P[i]) for i in range(len(u))])
    fu = np.array([any(b[0] <= x <= b[1] and lo <= b[2] < lo + 1 for b in fur) for x in u]) & ~wall
    none = ~wall & ~fu
    copy = "copy" if lo <= g < lo + 1 else "copy x2" if lo <= 2 * g < lo + 1 else ""
    print(f"{lo:.0f}-{lo + 1:.0f} | {med(top[ok])} | {np.mean(top > -32):.2f} | {med(top[wall & ok])} ({wall.sum()}) | {med(top[fu & ok])} ({fu.sum()}) | {med(top[none & ok])} ({none.sum()}) | {copy}")
