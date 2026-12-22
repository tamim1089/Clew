"""Metres of false wall near the neighbour's copies, before and after the frozen subtraction (up_subtract.py, version 1), with the frozen ground floor rule (lines.py with house_plan3). Simulated; the floor plan is used for scoring only.
After: a mark at depth y, antenna height h, place x is dropped when it lies within 0.35 m of a copy (d - a, d, 2 d - a; the map stands up to 0.2 m nearer than the profile), over the neighbour's stretch, and the profile's level there falls by CUT dB or more when the copy is taken out. Other marks stay.
Before and after differ in nothing else. False: no wall, outer wall, stairs or object there (plan4.score). A metre is one place along the wall times one 0.3 m strip in depth.
NOT a proof for the subtraction: with CUT=-999 (all marks near a copy dropped) the table moves as much, see upper.md 2026-12-22. Always run that control beside it.
Usage: VILLA=G502 HARD=1 PYTHONPATH=sim:sim/lab python neighbour_metres.py <street maps> <strict maps> <soft maps>"""
import os, sys, json, numpy as np
from up_subtract import subtract, tones
from scan_small import wide
import lines as L
H, P, A, V = L.H, L.P, L.A, L.H.V; v = os.environ["VILLA"]; CUT = float(os.environ.get("CUT", 10)); NEARC = .35; ON = [0]; looks0 = H.looks; CP, FALL, N = {}, {}, {}
for s in ("west", "east", "back"):
    nb = V.OUT["neighbours"].get(s); f = f"results/oneside/around/profile/{v}_{s}.npz"
    if not nb or not os.path.exists(f): continue
    q = np.load(f); S, x = wide(q["S"], q["x"]); S = S.astype(complex); d, a, n = q["d"], float(q["dist"]), nb["d"]; C = [c for c in (n - a, n, 2 * n - a) if c < d[-1] - .5]; Y = S
    for D in C: Y = Y - subtract(Y, x, d, q["f"] * 1e9, D, 1, 0, (0,))
    CP[s] = (C, nb["a"], nb["b"]); FALL[s] = (x, d, q["z"].mean(1), np.abs(S.sum(-1)), np.abs(Y.sum(-1)))
def looks(folder, s, floor):
    q = looks0(folder, s, floor)
    if not ON[0] or q is None or s not in CP: return q
    C, na, nb = CP[s]; x, d, z, B, Y = FALL[s]; out = []
    for m in q:
        keep = np.ones(len(m), bool)
        for i, (u, y, h) in enumerate(m[:, :3]):
            c = min(C, key=lambda c: abs(c - y))
            if abs(c - y - .1) > NEARC or not na < u < nb: continue
            r, j = int(np.argmin(abs(z - h))), int(np.argmin(abs(x - u))); k = np.flatnonzero(abs(d - y - .1) < .2); t = k[np.argmax(B[r, j, k])]; keep[i] = 20 * np.log10((B[r, j, t] + 1e-12) / (Y[r, j, t] + 1e-12)) < CUT
        N.setdefault((s, folder), []).append((len(m), int((~keep).sum()))); out.append(m[keep])
    return out
H.looks = looks
def false(d, ax):
    """yes/no per mark, as plan4.score"""
    W = P.truth(ax); obj = P.O.scene_objects(0., 3.5); outer = [w["at"] for w in V.WALLS if w["axis"] == ax and not w["name"].startswith(("g_", "f_"))]; F = []
    for s, q in d:
        x, y = (s, q) if ax == "x" else (q, s); F.append(not (any(abs(q - at) <= P.S.TOL_GHOST and any(a - .05 <= s <= b + .05 for a, b in sp) for _, at, sp in W) or any(abs(q - o) <= P.S.TOL_GHOST for o in outer) or any(b[0] - .3 <= x <= b[1] + .3 and b[2] - .25 <= y <= b[3] + .25 and b[4] <= P.ZT + .3 and b[5] >= P.ZT - .3 for _, b in obj)))
    return np.array(F, bool)
m_ = lambda d: len(np.unique(np.c_[np.floor(d[:, 0] / P.XB), np.floor(d[:, 1] / .3)], axis=0)) * P.XB if len(d) else 0.
R = {}
for nm in ("before", "after"):
    ON[0] = nm == "after"; D = L.plan(*sys.argv[1:4], L.TH)
    for ax in "xy":
        d = D[ax]; F = false(d, ax) if len(d) else np.zeros(0, bool); sc = P.score(d, ax); r = dict(shown=sc[0], true=sc[1], drawn=round(m_(d), 1), false=round(m_(d[F]), 1))
        for s in [s for s in CP if (s == "back") == (ax == "x")]:
            o = np.abs(P.along(s, d)[:, 1]) if len(d) else np.zeros(0); C, na, nb = CP[s]; near = np.array([min(abs(c - y - .1) for c in C) <= NEARC and na < u < nb for u, y in zip(d[:, 0], o)], bool); r[f"false near copies of {s}"] = round(m_(d[F & near]), 1)
            a = V.DISTS[s]; g = np.array([min(abs(np.hypot(a, h) - a - y) for h in (2., 2.15, 2.3, 2.9, 3.05, 3.2)) <= .15 for y in o], bool); r[f"false at the ground line of {s}"] = round(m_(d[F & g]), 1)
        R[f"{nm} {ax}"] = r
print(json.dumps(dict(status="simulated", villa=v, cut=CUT, street=os.path.exists(f"{sys.argv[1]}/spray_{v}_h_boom_cf0.3_rep.bin"), marks_dropped={f"{k[0]} {os.path.basename(k[1])}": [sum(q[0] for q in w), sum(q[1] for q in w)] for k, w in N.items()}, R=R), indent=1))
