"""P1 dispute: is a wall above or below the outside echo at its own depth? Same files and same normalisation as neon_p1_audit.py, only the search window changes. Simulated, G502."""
import os, sys
os.environ.update(HARD="1", VILLA="G502"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
D = "results/oneside/around/profile_shell/"; Dp = V.OUT["depth"]
f = lambda t, k: t * (np.sqrt(V.HB_EPS * V.EPSF.get(k, 1.)) - 1); dO, dI = f(V.EXT_T, "out"), f(.1, "in")
near = lambda a, U, m: np.any([(a > u[0] - m) & (a < u[1] + m) for u in U] + [np.zeros(len(a), bool)], 0)
best = {w: {} for w in (.12, .20, .30)}
for s in ("west", "east", "back", "front"):
    R, X = np.load(D + f"REAL_hollow_G502_{s}.npz"), np.load(D + f"SHELL_fair_hollow_G502_{s}.npz"); x, d = R["x"], R["d"]
    pw = lambda A: np.mean(np.abs(A) ** 2, axis=(0, 3)); pr, px, pd = pw(R["S"]), pw(X["S"]), pw(R["S"] - X["S"]); p0 = np.nanmedian(pr[:, np.abs(d) < .25].max(1)); db = lambda p: 10 * np.log10(p / p0 + 1e-30)
    A, O = db(pd), db(px); ax = "x" if s in ("back", "front") else "y"; L = 15. if ax == "x" else Dp; place = dict(west=lambda u: u, east=lambda u: 15. - u, back=lambda u: Dp - u, front=lambda u: u)[s]
    W = [(w, place(w["at"])) for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ax]; o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(s, s)); tell = (x > .5) & (x < L - .5) & ~near(x, o.get("doors", []), .3)
    H = np.array([(x > w["a"]) & (x < w["b"]) & ~near(x, w["doors"], 0) & tell for w, p in W]); P = np.array([p for w, p in W]); od = np.array([(H & (P[:, None] < p - .02)).sum(0) for p in P]); at = P[:, None] + dO + dI * od
    print(f"== {s}  garden wall {V.GAPS[s]:.2f} m, depth step {d[1] - d[0]:.3f} m")
    for n, (w, p) in enumerate(W):
        i = np.flatnonzero(H[n])
        if len(i) < 3: continue
        out = []
        for win in best:
            m = np.array([[np.nanmax(A[q][np.abs(d - at[n, q]) <= win]), np.nanmax(O[q][np.abs(d - at[n, q]) <= win])] for q in i]); out.append(f"±{win:.2f}: wall {np.median(m[:, 0]):4.0f} outside {np.median(m[:, 1]):4.0f} margin {np.median(m[:, 0] - m[:, 1]):+4.0f}")
            for q, a in zip(i, m[:, 0] - m[:, 1]): best[win].setdefault((w["name"], round((x[q] if s in ("west", "front", "east", "back") else 0), 1)), {})[s] = (a, p)
        print(f"  {w['name']:12s} {p:5.2f} m deep, {len(i) * (x[1] - x[0]):.1f} m | " + " | ".join(out))
for win, B in best.items():
    v = [max(u.values()) for u in B.values()]; far = [max(u, key=lambda k: u[k][0]) for u in B.values() if len(u) == 2]; deep = np.mean([u[max(u, key=lambda k: u[k][0])][1] > min(z[1] for z in u.values()) for u in B.values() if len(u) == 2])
    print(f"window ±{win:.2f} m: {len(v)} wall places, best side at least 5 dB above the outside {np.mean([a[0] >= 5 for a in v]):.2f}, 10 dB {np.mean([a[0] >= 10 for a in v]):.2f}; better side is the far one {deep:.2f}")
