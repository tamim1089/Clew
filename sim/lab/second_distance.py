"""Desk count, no scan (calculated 2026-12-22): how many true ground floor wall metres lie at the depth of a false echo, seen from the two sides a wall is parallel to, and what a second walk nearer to the house changes. Fixed depths: g, 2g, n, n+g. Depths that move with the standing distance a: a (radar's own echo), 2g-a, g-a, n-a, 2n-a, n-2a, n+g-a, 2n-g-2a. A true wall never moves.
'First' = no other true wall in front of the place from that side. Learning villas only (G501 to G505). Usage: python sim/lab/second_distance.py [width m]"""
import sys, numpy as np
sys.path[:0] = ["sim", "sim/lab"]; import lines4_echo as E
TOL = float(sys.argv[1]) if len(sys.argv) > 1 else .2; g_ = np.arange(0, 16, .05) + .025; on = lambda s: np.any([(g_ > p) & (g_ < q) for p, q in s] or [np.zeros(len(g_), bool)], 0)
def depths(g, a, n):
    fix = [g, 2 * g] + ([n, n + g] if n else []); mov = [a, g - a, 2 * g - a] + ([n - a, 2 * n - a, n - 2 * a, n + g - a, 2 * n - g - 2 * a] if n else []); return [q for q in fix if q > .3], [q for q in mov if q > .3]
tot = np.zeros((2, 6)); 
for v in ("G501", "G502", "G503", "G504", "G505"):
    H = E.house(v); W, D = H["W"], H["DEPTH"]; r = np.zeros((2, 6))
    for ax, sides, L in (("x", ("front", "back"), D), ("y", ("west", "east"), W)):
        T = [(t, on(s)) for t, s in H["T"][ax]]
        for t, m in T:
            now = np.zeros((2, len(g_)), bool); two = now.copy(); fixed = now.copy(); 
            for s in sides:
                d = t if s in ("front", "west") else L - t; g, a, n = H["GAPS"][s], H["DISTS"][s], H["NB"].get(s); first = ~np.any([k for u, k in T if (u < t - .05 if s in ("front", "west") else u > t + .05)] or [np.zeros(len(g_), bool)], 0); hit = lambda q: any(abs(d - c) <= TOL for c in q)
                f, mv = depths(g, a, n); f2, mv2 = depths(g, a - .6, n); clear1, clear2 = not hit(f + mv), not hit(f + mv2)
                for k, w in ((0, np.ones(len(g_), bool)), (1, first)): now[k] |= w & clear1; two[k] |= w & (clear1 or clear2); fixed[k] |= w & (not hit(f))
            for k in (0, 1): r[k] += [m.sum() * .05, (m & now[k]).sum() * .05, (m & two[k]).sum() * .05, (m & fixed[k]).sum() * .05, 0, 0]
    tot += r; print(v, *(f"| {n}: free of false echoes now {q[1] / q[0]:.2f}, with a second walk 0.6 m nearer {q[2] / q[0]:.2f}, only fixed ones counted {q[3] / q[0]:.2f}" for n, q in zip(("from at least one side", "and first in line there"), r)))
print("all", *(f"| {n}: now {q[1] / q[0]:.2f}, second walk {q[2] / q[0]:.2f}, only fixed {q[3] / q[0]:.2f} of {q[0]:.0f} m" for n, q in zip(("from at least one side", "and first in line there"), tot)))
