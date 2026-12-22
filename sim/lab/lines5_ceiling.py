"""Ceiling for walls with this scan, from the plans alone: share of inner wall metres that from at least one side have at most one inner wall in front AND stand more than GAP m from every copy and copy partner in at least two rows. Usage: python lines5_ceiling.py G501 G502"""
import sys, numpy as np, lines4_echo as E
ROW = dict(foot=.5, low=1.65, mid=2.15, high=3.05); OUT, IN = .17, .087
def lines(g, a, n, h): D = [0.] + [q for k in (1, 2) for q in (k * g, k * g - a)] + ([n, n - a, 2 * n - a] if n else []); return [np.hypot(a + q, h) - a for q in D] + [q for q in D if q > .3]
def count(v, gap, front=1, need=2, top=99.):
    H = E.house(v); good = all_ = 0
    for ax, sides in E.AX.items():
        W = H["DEPTH"] if ax == "x" else H["W"]
        for t, sp in H["T"][ax]:
            for p, q in sp:
                for u in np.arange(p + .05, q, .1):
                    all_ += 1; ok = False
                    for s in sides:
                        o = [w[0] for w in H["T"][ax] if any(b < u < e for b, e in w[1])]; near = s in ("front", "west"); k = sum(z < t for z in o) if near else sum(z > t for z in o); d = (t if near else W - t) - .05 + OUT + IN * k
                        if k <= front and d < top and sum(min(abs(d - c) for c in lines(H["GAPS"][s], H["DISTS"][s], H["NB"].get(s), h)) > gap for h in ROW.values()) >= need: ok = True
                    good += ok
    return good / all_, all_ / 10
if __name__ == "__main__":
    for v in sys.argv[1:]: print(f"{v}: {count(v, 0)[1]:.1f} m of inner wall |", "; ".join(f"{t} {count(v, **k)[0]:.3f}" for t, k in (("at most one in front, any depth", dict(gap=0)), ("AND 0.15 m clear in two rows", dict(gap=.15)), ("first in line and clear in two rows", dict(gap=.15, front=0)), ("one in front, 0.10 m clear", dict(gap=.10)), ("0.20 m clear", dict(gap=.2)), ("0.15 m clear in one row", dict(gap=.15, need=1)), ("clear in all four", dict(gap=.15, need=4)))), flush=True)
