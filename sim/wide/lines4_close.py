# COPY for houses of any width, written by sim/wide/build.py from sim/lab/lines4_close.py, md5 b591c49847cb3ca5ac006c6b5bc0a1d0. Do not edit here.
import os as _o, sys as _s; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import use
"""Close walls scored on their own (simulated). A metre of real wall is close when a parallel inner wall or the outer wall stands nearer than 2.5 m to it at that place. A pair of parallel walls counts as found only where two different lines are drawn, one within 0.3 m of each wall and each nearer to its own wall."""
import numpy as np
G = np.arange(0, 32, .05)


def on(seg, e=0.):
    m = np.zeros(len(G), bool)
    for p, q in seg: m |= (G >= p - e) & (G <= q + e)
    return m


def parts(R, T, W, DEPTH):
    """{name: [metres shown, metres real]} for close, other, pairs under 0.95 m, 0.95 to 1.7 m and 1.7 to 2.5 m."""
    S = {k: [0., 0.] for k in ("close", "other", "pair_under_0.95", "pair_0.95_1.7", "pair_1.7_2.5")}
    for a, size in (("x", DEPTH), ("y", W)):
        w = [(t, on(s)) for t, s in T[a]]; r = [(q[0], on([(q[1], q[2])], .1)) for q in R[a]]; cov = [np.any([m for at, m in r if abs(at - t) <= .3] or [np.zeros(len(G), bool)], 0) for t, _ in w]
        for i, (t, m) in enumerate(w):
            d = np.full(len(G), min(t, size - t))
            for j, (u, n) in enumerate(w):
                if j != i: d = np.where(n, np.minimum(d, abs(u - t)), d)
            for k, f in (("close", d < 2.5), ("other", d >= 2.5)): S[k][0] += (m & f & cov[i]).sum() * .05; S[k][1] += (m & f).sum() * .05
            for u, n in w[i + 1:]:
                g = abs(u - t)
                if not .3 < g < 2.5 or not (m & n).any(): continue
                own = lambda c, o: np.any([q for at, q in r if abs(at - c) <= .3 and abs(at - c) < abs(at - o)] or [np.zeros(len(G), bool)], 0); k = "pair_under_0.95" if g < .95 else "pair_0.95_1.7" if g < 1.7 else "pair_1.7_2.5"; S[k][0] += (m & n & own(t, u) & own(u, t)).sum() * .05; S[k][1] += (m & n).sum() * .05
    return S


def twice(R, near=.6):
    """Metres drawn next to another drawn line within near m. The usual score calls these right although one wall was drawn twice, so they are shown apart. (A true closet of 0.6 m is just outside.)"""
    return sum((on([(q[1], q[2])]) & on([(r[1], r[2])])).sum() * .05 for a in "xy" for i, q in enumerate(R[a]) for r in R[a][i + 1:] if abs(q[0] - r[0]) < near)


def text(L):
    """One line for a list of parts() results."""
    return " | ".join(f"{k} {sum(s[k][0] for s in L):.0f} of {sum(s[k][1] for s in L):.0f} m ({sum(s[k][0] for s in L) / max(sum(s[k][1] for s in L), .01):.2f})" for k in L[0])
