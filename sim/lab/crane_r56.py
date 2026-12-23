"""Numbers for audit rows of R56 and R57. Simulated, seen houses, truth only scores.
  python sim/lab/crane_r56.py"""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_over as O
F, R, V = O.F, O.R, O.V
def quiet(): return contextlib.redirect_stdout(io.StringIO())
for h in ("G501", "G502", "G505"):
    with quiet(): q = R.load(f"results/neon/raw_hollow_{h}_front_far20_pole_back10.npz"); q["heard"] = V.heard(f"results/neon/raw_hollow_{h}_front_far20_pole_back10.npz")[0]
    for name, x in (("tape", q), ("own depth", dict(q, gap=q["g"]))):
        a = V.score(x, O.lines(x), O.G); print(f"P9.8.2 {h} rule C, strips from {name} {x['gap']:.2f} m: shown {a[0] / a[1]:.2f}, wrong {a[2] / max(a[3], 1):.2f}")
qa, qb = O.load("G501", "front"), O.load("G501", "back"); A, B = O.lines(qa, 8.), O.lines(qb, 8.); All = R.places(qa); n = sum(map(len, All))
for name, X, Y in (("street-side lines", A, B), ("back-side lines", B, A)):
    M = [(k, p) for k, p, r in O.agree(qa, X, Y)]; hit = sum(any(abs(z - p) <= .2 for j, p in M if j == k) for k, m in enumerate(All) for z in m)
    print(f"P4.5.3 G501 agreeing {name}: {len(M) * .1:.1f} m, shown {hit / n:.2f}, wrong {np.mean([not any(abs(z - p) <= .3 for z in All[k]) for k, p in M]):.2f}")
for h in ("G501", "G502", "G504"):
    qa, qb = O.load(h, "front"), O.load(h, "back"); a, b = O.union([(qa, O.lines(qa))]), O.union([(qb, O.lines(qb))]); u = O.union([(qa, O.lines(qa)), (qb, O.lines(qb))])
    print(f"P4.5.3 {h} wall places seen from both faces (same limit): {(a[0] + b[0] - u[0]) * .1:.1f} of {u[1] * .1:.1f} m")
for s in ("west", "front"):
    d = np.load(f"results/neon/raw_hollow_G502_{s}_far20_pole_aim.npz"); t, r = d["tx"], d["rx"]; ax = 1 if s == "west" else 0
    mid = np.round(np.c_[(t[:, ax] + r[:, ax]) / 2, (t[:, 2] + r[:, 2]) / 2] / .025).astype(int); close = np.abs(r[:, ax] - t[:, ax]) <= .1
    print(f"P3.7.19 G502 {s}: {len(mid)} pairs, {close.sum()} close; different midpoints (2.5 cm cells): all {len(set(map(tuple, mid)))}, close only {len(set(map(tuple, mid[close])))}")
