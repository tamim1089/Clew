"""A wall reaches the floor, an air duct or a beam does not: a line that only the soft maps found must also show at foot height (0.35 to 0.65 m). Simulated.
Score of a line: share of its length with a foot-height mark at its depth (0.2 m either way), best of the sides that look at it, less the middle share 0.3 to 0.75 m in front and behind.
Lines the strict map has as well are kept without the check. LEASTF is the smallest score that counts as a wall (default 0.10: the duct in G114 had -0.15, the weakest real wall of 80 had 0.23)."""
import os
import numpy as np, things as TH, tidy as Y
LEASTF = float(os.environ.get("LEASTF", 0.10)); P, A = TH.P, TH.A


def foot_score(r, ax, G):
    dep = A.DEPTH if ax == "x" else A.W; a, b = int(r[1] / .1), max(int(r[2] / .1), int(r[1] / .1) + 1); best = None
    for s in ("back",) if ax == "x" else ("west", "east"):
        if G.get(s) is None: continue
        M = np.mean([g for g in G[s].values()], 0); j = int((r[0] if s == "west" else dep - r[0]) / .05); near = [M[a:b, j + k].mean() for k in range(-4, 5) if 0 <= j + k < M.shape[1]]; far = [M[a:b, j + k].mean() for k in (*range(-14, -6), *range(7, 15)) if 0 <= j + k < M.shape[1]]
        q = float(max(near) - np.median(far)); best = q if best is None else max(best, q)
    return best


def floor_check(R, D0, soft):
    """Runs {axis: [at, from, to, marks]} without the lines that hang in the air, and those lines on their own."""
    G = {s: TH.grids(soft, s, D0) for s in ("west", "east", "back")}; keep, air = {}, []
    for ax in R:
        old = Y.runs(D0[ax]); keep[ax] = []
        for r in R[ax]:
            strict = any(abs(r[0] - q[0]) < .2 and q[3] > .3 * r[3] for q in old); f = None if strict or r[2] - r[1] < 2 else foot_score(r, ax, G); (air if f is not None and f < LEASTF else keep[ax]).append(r)
    return keep, air
