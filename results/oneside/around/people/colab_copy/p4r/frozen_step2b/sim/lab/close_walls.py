"""Version 3 (frozen lines.py) on one villa with close walls or a corridor: saves the plan and prints, per real inner wall, the share drawn. Simulated.
Usage: VILLA=G301 HARD=1 PYTHONPATH=sim:sim/lab python close_walls.py <out.npz>        python close_walls.py table <folder>  adds the villas up"""
import sys, os, json, glob, numpy as np
G = np.arange(0, 16, .05)


def share(R, t, seg, tol=.3):                       # real metres of one wall, and which of them are drawn (same 0.3 m as tidy.score)
    real = np.zeros(len(G), bool); cov = real.copy()
    for p, q in seg: real |= (G >= p) & (G <= q)
    for r in R:
        if abs(r[0] - t) <= tol: cov |= (G >= r[1] - .1) & (G <= r[2] + .1)
    return real, real & cov


if sys.argv[1] == "table":
    import tidy as Y; near, far, hall, wrong, drawn = [0, 0], [0, 0], [0, 0], 0, 0
    for f in sorted(glob.glob(sys.argv[2] + "/G*.npz")):
        z = np.load(f); m = json.loads(str(z["meta"])); out = []; v = os.path.basename(f)[:-4]; R = {a: Y.runs(z[a]) for a in "xy"}; s = Y.score(R, m["T"]); wrong += s[3]; drawn += s[2]
        for a in "xy":
            size = m["DEPTH"] if a == "x" else m["W"]
            for t, seg in m["T"][a]:
                real, cov = share(R[a], t, seg); d = min(t, size - t); q = near if d < 2.5 else far; q[0] += cov.sum() * .05; q[1] += real.sum() * .05
                if d < 2.5: out.append(f"{'xy'.index(a) and 'side' or ('street' if t < size / 2 else 'back')} {d:.2f} m: {cov.sum() / max(real.sum(), 1):.2f}")
        X = m["T"]["x"]
        for i, (t, sg) in enumerate(X):
            for t2, sg2 in X[i + 1:]:
                if 1.1 < abs(t - t2) < 2.15:
                    a, b = share(R["x"], t, sg), share(R["x"], t2, sg2); both = a[0] & b[0]; hall[0] += (both & a[1] & b[1]).sum() * .05; hall[1] += both.sum() * .05; out.append(f"corridor {abs(t - t2):.2f} m wide: both walls on {(both & a[1] & b[1]).sum() / max(both.sum(), 1):.2f}")
        print(v, "|", "; ".join(out), f"| wrong {s[3]:.1f} of {s[2]:.1f} m drawn")
    r = lambda q: f"{q[0]:.0f} of {q[1]:.0f} m ({q[0] / max(q[1], .01):.2f})"
    print("walls nearer than 2.5 m:", r(near), "| all others:", r(far), "| corridors, both walls:", r(hall), f"| wrong {wrong:.0f} of {drawn:.0f} m drawn"); sys.exit()
import lines as L
A, P = L.A, L.P; D = L.plan("data/colab", "data/colab_sides", "data/err/soft0", L.TH, 0)
T = {a: [(float(t), [(float(p), float(q)) for p, q in s]) for n, t, s in P.truth(a)] for a in "xy"}
np.savez(sys.argv[1], x=D["x"], y=D["y"], meta=json.dumps(dict(W=A.W, DEPTH=float(A.DEPTH), T=T))); print(os.environ["VILLA"], "saved")
