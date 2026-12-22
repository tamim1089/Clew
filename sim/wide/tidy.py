# COPY for houses of any width, written by sim/wide/build.py from sim/lab/tidy.py, md5 23f39a93b66f938ad4634e8a097ed21a. Do not edit here.
import os as _o, sys as _s; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import use
"""Tidy the found walls with facts about houses. Simulated. Three rules, each can be switched off:
DUP   two parallel walls never stand closer than DUP m: the one with fewer marks is dropped (default 0.35)
FREE  a wall shorter than FREE m that touches no other wall at either end is a piece of furniture seen from the front: it moves to the list of hard things (default 2.5)
COPY  a line 1.75 to 2.05 m from one with at least 1/COPY times its marks is its echo from the plot wall: dropped (default 0.5)
Usage: python tidy.py <folder with cached plans .npz>   table of settings;   tidy(D, W, DEPTH) from other code"""
import os, sys, json, glob
import numpy as np
XB = 0.05; DUP, FREE, COPY = (float(os.environ.get(k, d)) for k, d in (("DUP", 0.35), ("FREE", 2.5), ("COPY", 0.5)))


def runs(d, tol=0.15, gap=0.5, least=0.4):
    """Marks (along, across) to straight runs [across, start, end, marks]."""
    out = []; d = d[np.argsort(d[:, 1])] if len(d) else d; left = np.ones(len(d), bool)
    while left.any():
        h = np.array([left[np.abs(d[:, 1] - a) <= tol].sum() for a in np.unique(d[left, 1])]); at = np.unique(d[left, 1])[h.argmax()]; k = left & (np.abs(d[:, 1] - at) <= tol); left &= ~k; x = np.sort(d[k, 0]); at = float(np.median(d[k, 1]))
        for p in np.split(x, np.flatnonzero(np.diff(x) > gap) + 1):
            if p[-1] - p[0] >= least: out.append([at, float(p[0]), float(p[-1]), len(p)])
    return out


def over(a, b): return min(a[2], b[2]) - max(a[1], b[1])


def tidy(R, W, DEPTH, dup=None, free=None, copy=None):
    dup, free, copy = (DUP if dup is None else dup), (FREE if free is None else free), (COPY if copy is None else copy); R = {a: sorted(r, key=lambda q: -q[3]) for a, r in R.items()}; things = []
    for a in R:
        keep = []
        for r in R[a]:
            n = r[2] - r[1]
            if dup and any(abs(r[0] - k[0]) < dup and over(r, k) > .5 * n for k in keep): continue
            if copy and any(1.75 <= abs(r[0] - k[0]) <= 2.05 and r[3] < copy * k[3] and over(r, k) > .6 * n for k in keep): continue
            keep.append(r)
        R[a] = keep
    for _ in range(2):
        for a, b, far in (("x", "y", W), ("y", "x", DEPTH)):
            keep = []
            for r in R[a]:
                touch = [min([abs(e - 0), abs(e - far)] + [abs(e - q[0]) for q in R[b] if q[1] - .5 <= r[0] <= q[2] + .5]) < .5 for e in r[1:3]]; line = any(k is not r and abs(k[0] - r[0]) < .2 for k in R[a])     # a piece of a longer broken wall stays
                (things if free and r[2] - r[1] < free and not any(touch) and not line else keep).append(r if not free or r[2] - r[1] >= free or any(touch) or line else [a, *r])
            R[a] = keep
    return R, things


def score(R, T):
    """Metres of real inner wall covered, metres of real wall, metres drawn, metres drawn where no wall stands (0.3 m, ends 0.3 m)."""
    s = [0.0] * 4
    for a in "xy":
        g = np.arange(0, 32, 0.05)
        for t, seg in T[a]:
            real = np.zeros(len(g), bool); cov = real.copy()
            for p, q in seg: real |= (g >= p) & (g <= q)
            for r in R[a]:
                if abs(r[0] - t) <= .3: cov |= (g >= r[1] - .1) & (g <= r[2] + .1)
            s[0] += (real & cov).sum() * .05; s[1] += real.sum() * .05
        for r in R[a]:
            n = r[2] - r[1]; ok = np.zeros(len(g), bool); me = (g >= r[1]) & (g <= r[2])
            for t, seg in T[a]:
                if abs(r[0] - t) <= .3:
                    for p, q in seg: ok |= (g >= p - .3) & (g <= q + .3)
            s[2] += me.sum() * .05; s[3] += (me & ~ok).sum() * .05
    return s


if __name__ == "__main__":
    V = {os.path.basename(f)[:-4]: np.load(f) for f in sorted(glob.glob(sys.argv[1] + "/*.npz"))}; P = {v: (json.loads(str(z["meta"])), {a: runs(z[a]) for a in "xy"}, {a: runs(z[a + "2"]) for a in "xy"}) for v, z in V.items()}
    def table(name, f):
        q = {v: score(f(p), p[0]["T"]) for v, p in P.items()}; s = np.array(list(q.values())); print(f"{name:46s} shown {np.mean(s[:,0]/s[:,1]):.3f}  drawn wrong {s[:,3].sum():5.1f} of {s[:,2].sum():.0f} m ({s[:,3].sum()/s[:,2].sum():.3f})  villas with over 3 m wrong {(s[:,3] > 3).sum()}"); return q
    table("version 2", lambda p: p[2]); a = table("version 3", lambda p: p[1])
    for d, f, c in ((.6, 0, 0), (0, 2, 0), (0, 0, .35), (.6, 2, 0), (.6, 2, .35), (.6, 2.5, .35), (.6, 2, .6), (.8, 2, .35), (1.0, 2, .35), (.6, 3, .35)): b = table(f"tidy DUP {d} FREE {f} COPY {c}", lambda p: tidy(p[1], p[0]["W"], p[0]["DEPTH"], d, f, c)[0])
    b = {v: score(tidy(p[1], p[0]["W"], p[0]["DEPTH"])[0], p[0]["T"]) for v, p in P.items()}
    for v in P: print(v, "shown %.1f -> %.1f of %.1f m, wrong %.1f -> %.1f m" % (a[v][0], b[v][0], a[v][1], a[v][3], b[v][3]))
