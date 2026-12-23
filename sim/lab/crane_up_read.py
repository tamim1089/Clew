"""Upstairs walls and upstairs doorways from a street scan at two heights: HIGH rows 5.4/5.9 m, MID rows 4.3/4.55 m. Simulated, seen houses, a look. Mark in docs/debate/NIGHT.md before the files existed.
Walls: the frozen rule (crane_far_v4, unchanged) on the HIGH file, upstairs places only. Doorways, read without truth: on a line drawn from HIGH, a place whose MID echo is 4 dB or more under the middle MID echo
along the same depth within 1.5 m of it is a gap. Truth then scores: how many gap calls lie in a true doorway, and (crane_door_low.views) how far each true doorway falls under the wall beside it at MID.
  python sim/lab/crane_up_read.py <mid file> <high file>"""
import sys, io, contextlib, warnings; sys.path[:0] = ["sim", "sim/lab"]; warnings.filterwarnings("ignore")
import numpy as np, crane_far_v4 as F, crane_door_low as D, crane_over as O
V, R = F.V, F.R; mid, high = sys.argv[1:3]; DROP, HALF, NEAR = 4., 1.5, .2
def load(f):
    with contextlib.redirect_stdout(io.StringIO()): q = R.load(f); q["heard"], _, _, q["law"] = V.heard(f)
    print(f"{f.split('/')[-1]}: rows {D.rows(f)} m, face {q['law']:+.1f} dB{'' if q['heard'] else ' NOT HEARD'}, wall type {q['type']}"); return q
qm = load(mid); low = {k: v for k, v in D.views(mid).items() if v[1] == "upstairs"}; qh = load(high); M = O.lines(qh)
a, m = O.union([(qh, M)], ("up",)), O.union([(qh, M)], ("up",), 1.)
print(f"UPSTAIRS WALLS (high rows): shown {a[0] / max(a[1], 1):.2f} of {a[1] * .1:.1f} m, wrong {a[2] / max(a[3], 1):.2f} of {a[3] * .1:.1f} m, moved 1 m {m[0] / max(m[1], 1):.2f}")
u, v, A = qm["u"], qm["v"], qm["Az"]
def lev(k, p): j = np.abs(v - p) <= NEAR; x = A[k, j].max() if j.any() else -999; return x if x > -900 else None
def door(k, p):
    for w in qh["W"]:
        if w["z"][0] > 3 and abs(w["at"] - p) <= .3 and w["a"] < u[k] < w["b"] and any(c <= u[k] <= e for c, e in w["doors"]): return w["name"]
calls, inside, length = [], [], 0
for k, p in M:
    x = lev(k, p); near = [y for j in range(len(u)) if abs(u[j] - u[k]) <= HALF and (y := lev(j, p)) is not None]
    if x is None or len(near) < 8: continue
    length += 1; inside.append(door(k, p) is not None)
    if np.median(near) - x >= DROP: calls.append((u[k], p, door(k, p)))
hit = sum(c[2] is not None for c in calls)
print(f"GAP CALLS: {len(calls) * .1:.1f} m on {length * .1:.1f} m of line; {hit / max(len(calls), 1):.2f} of them in a true doorway (chance {np.mean(inside) if inside else 0:.2f})")
for x, p, n in calls: print(f"   gap at x {x:5.1f} m, depth {p:5.2f} m: {n or 'no doorway there'}")
for t in ("open", "shut"):
    d = [x[2] for x in low.values() if x[0] == t]; print(f"true {t} upstairs doorways: {len(d)} views, {sum(x >= DROP for x in d)} at {DROP:.0f} dB or more, median {np.median(d) if d else float('nan'):+.1f} dB")
