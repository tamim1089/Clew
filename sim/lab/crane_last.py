"""Two stored-file checks: summing length of 1, 3 or 5 places (0.1, 0.3, 0.5 m), and rooms closed by two adjacent sides. Aimed G502 west and front, pole height, frozen rule. Simulated.
  python sim/lab/crane_last.py"""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v4 as F
from scipy.ndimage import label
V, R, S = F.V, F.R, F.V.S; src = S.src; keep = {}
for n in (1, 3, 5):
    code = src
    for a, b in (("box = (cs[5:] - cs[:-5]) / 5.0", f"box = (cs[{n}:] - cs[:-{n}]) / {n}.0"), ("M_pow[2:nx-2, j0:j0 + len(Dj)]", f"M_pow[{n // 2}:nx-{n // 2}, j0:j0 + len(Dj)]")):
        assert code.count(a) == 1, a; code = code.replace(a, b)
    ns = dict(S.H.__dict__); exec(code, ns); S.ns = ns; tot = np.zeros(4); part = []
    for s in ("west", "front"):
        with contextlib.redirect_stdout(io.StringIO()): q, M = V.face(f"results/neon/raw_hollow_G502_{s}_far20_pole_aim.npz"); a = V.score(q, M, ("ground", "up"))
        tot += a; part.append(f"{s} {a[0] / a[1]:.2f}/{a[2] / max(a[3], 1):.2f}"); keep[n, s] = (q, M)
    print(f"sum over {n} places: {', '.join(part)}, both {tot[0] / tot[1]:.2f}/{tot[2] / tot[3]:.2f} shown/wrong")

import villa as H
with contextlib.redirect_stdout(io.StringIO()): S.walls_of("G502", "front")
W = [w for w in H.WALLS if w["z"][0] < .1]; D = next(w["at"] for w in W if w["name"] == "back"); free = np.ones((151, int(round(D / .1)) + 1), bool)
for w in W:
    i0, i1, k = int(round(w["a"] / .1)), int(round(w["b"] / .1)), int(round(w["at"] / .1))
    if w["axis"] == "x": free[i0:i1 + 1, k] = False
    else: free[k, i0:i1 + 1] = False
rooms, n = label(free); closed = total = 0; sides_ok = sides = 0
for r in range(1, n + 1):
    cells = rooms == r
    if cells.sum() < 100: continue
    total += 1; good = True
    for w in W:
        if w.get("grp") != "in": continue
        k = int(round(w["at"] / .1)); c = cells if w["axis"] == "x" else cells.T
        near = np.zeros(c.shape[0], bool)
        for d in (-1, 1):
            if 0 <= k + d < c.shape[1]: near |= c[:, k + d]
        q, M = keep[5, "front" if w["axis"] == "x" else "west"]
        lanes = [j for j, u in enumerate(q["u"]) if w["a"] < u < w["b"] and near[int(round(u / .1))] and not any(a <= u <= b for a, b in w["doors"])]
        if len(lanes) < 3: continue
        ok = np.mean([any(i == j and abs(p - w["at"]) <= .2 for i, p in M) for j in lanes]) >= .5; good &= bool(ok); sides += 1; sides_ok += bool(ok)
    closed += good
print(f"G502 ground rooms closed by west plus front (each inner side drawn over half its length, outer walls given): {closed} of {total}; inner room sides drawn {sides_ok} of {sides}")
