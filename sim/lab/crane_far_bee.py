"""Repairs after Bee's second look, on stored G502 scans from 20 m, limit fixed. Simulated, practice house. python sim/lab/crane_far_bee.py fold|jitter|depth|rows"""
import os, sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v4 as F
V, R = F.V, F.R; part = sys.argv[1]; P = "results/neon/raw_hollow_G502_{}_far20_{}.npz"
def quiet(f):
    with contextlib.redirect_stdout(io.StringIO()): q = R.load(f); return q, R.lines(q, "C")
def drawn(q): return V.from_face(q, q["v"])
if part == "fold":
    for tag in ("pole", "pole_aim", "pole_fine"):
        q, M = quiet(P.format("west", tag)); d = drawn(q); A = q["Az"]; j = np.flatnonzero(np.abs(d + 3.69) <= .3)
        if not len(j): print(f"{tag}: the map does not reach -3.69 m (depths {d.min():.2f} to {d.max():.2f})"); continue
        col = np.where(A[:, j] > -900, A[:, j], np.nan).max(1)
        print(f"{tag}: at -3.69 +-0.3 m, loudest per lane: median {np.nanmedian(col):.1f} dB, {np.mean(col > -32):.0%} of lanes over -32")
if part == "jitter":
    for side in ("west", "front"):
        f = P.format(side, "pole_aim"); d = dict(np.load(f)); out = []
        for seed in (1, 2, 3):
            g = np.random.default_rng(seed); p = f"{V.OWN}/{os.path.basename(f)}"
            np.savez(p, **dict(d, tx=d["tx"] + g.normal(0, .005, d["tx"].shape), rx=d["rx"] + g.normal(0, .005, d["rx"].shape)))
            q, M = quiet(p); s, w, t, n = R.score(q, M); out.append(f"{s:.2f}/{w:.2f}")
        q, M = quiet(f); s, w = R.score(q, M)[:2]; print(f"{side}: no error {s:.2f}/{w:.2f}; 5 mm position error, 3 draws (shown/wrong): {' '.join(out)}")
if part == "depth":
    hit, n = np.zeros(8), np.zeros(8)
    for side in ("west", "front"):
        q, M = quiet(P.format(side, "pole_aim"))
        for k, places in enumerate(R.places(q)):
            for z in places:
                if V.unseen_depth(q, V.from_face(q, z)): continue
                b = min(int(V.from_face(q, z) // 2), 7); n[b] += 1; hit[b] += any(j == k and abs(p - z) <= .2 for j, p in M)
    print("shown by depth behind the face:", "; ".join(f"{2 * i} to {2 * i + 2} m {hit[i] / n[i]:.2f} of {n[i] * .1:.1f} m" for i in range(8) if n[i]))
if part == "drone":
    q, M = quiet(P.format("west", "drone"))
    for name, floors in (("upstairs", ("up",)), ("ground", ("ground",))):
        a, b, c = V.score(q, M, floors), V.score(q, M, floors, 1.), V.score(q, M, floors, 2.5)
        print(f"drone rows, {name} walls: shown {a[0] / max(a[1], 1):.2f} of {a[1] * .1:.1f} m; {1 - a[2] / max(a[3], 1):.2f} of {a[3] * .1:.1f} m drawn on them; walls moved 1.0/2.5 m {b[0] / max(b[1], 1):.2f}/{c[0] / max(c[1], 1):.2f}")
