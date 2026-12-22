"""Does the weight of the straight-through part matter for our walls? Same places as edge_exact.py, sheets of our wall materials: library, corrected and full weights against each other (no exact answer for these materials). Simulated.
Physical check: past the edge the total must not jump. Places 1 degree on either side of the straight line and of the mirror line."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edge_exact as X, numpy as np
name = dict(zip("012", ("library", "corrected", "full")))[os.environ.get("EDGE_FIX", "0")]; phis = np.arange(7.5, 360, 7.5); out = {}
for mat, th in (("plasterboard", .0125), ("wood", .04), ("chipboard", .018), ("glass", .012), ("brick", .1), ("concrete", .2)):
    J = []; S = []
    for a0 in (60., 90., 120.):
        for pol in "VH":
            q = np.array([180 + a0 - 1, 180 + a0 + 1, 180 - a0 - 1, 180 - a0 + 1]); g, n, geo = X.run(a0, q, 3., 2., 0, pol, mat=mat, th=th); fr = np.array([X.part(3., 2., 0, np.radians(b - a0)) for b in q]); J += [abs(g[0] - g[1]), abs(g[2] - g[3])]; m, _, _ = X.run(a0, q[2:], 3., 2., 0, pol, mat=mat, th=th, los=False); J[-1] = abs(m[0] - m[1])
            a, _, _ = X.run(a0, phis, 3., 2., 0, pol, mat=mat, th=th); S.append(a)
    J = np.array(J).reshape(-1, 2); out[mat] = np.concatenate(S); print(f"{name:9} {mat:12} {th * 1e3:5.1f} mm: jump of the total at the straight line {J[:, 0].mean():.2f} (largest {J[:, 0].max():.2f}), at the mirror line {J[:, 1].mean():.2f} ({J[:, 1].max():.2f})", flush=True)
np.savez(os.environ["OUT"], **out)
