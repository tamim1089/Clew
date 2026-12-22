"""Upper floor walls, version 7 in the making (simulated): up5.py, unchanged, plus the copies of neighbour houses. A neighbour d m from this side of the house (measured outside, V.OUT) shows inside the plan at depth k d - m a - c x 0.17 m (a: antenna distance of that side) (k round trips house to neighbour, m passes at the antenna, c outer wall crossings). At those depths this side cannot tell: its evidence FOR a wall is taken away there, the other sides still count.
Usage: VILLA=G501 HARD=1 NO=5 python up7.py <cache folder> "bounces,half width,strict plan 0|1" ...   strict plan 0 leaves the old strict plan out"""
import sys, numpy as np, up5 as M
L, P, U, V = M.L, M.P, M.U, M.L.H.V
SET = (200, 150, 0, .35)


def bands(side, kmax):
    q = ((getattr(V, "OUT", None) or {}).get("neighbours") or {}).get(side)
    return (q, sorted({round(k * q["d"] - m * M.dist(side) - c * P.C, 2) for k in range(1, kmax + 1) for m in range(3) for c in range(3)})) if q else (None, [])


def mask(E, kmax, h):
    """Evidence of each side without gains at its neighbour's copies; also the share of depth this blinds (0.35 m to 10 m)."""
    out, blind = {}, {}
    for s, e in E.items():
        if e is None: continue
        q, B = bands(s, kmax); e = e.copy(); ny = e.shape[1]; own = np.abs(P.along(s, np.c_[np.zeros(ny), (np.arange(ny) + .5) * L.DY])[:, 1]); at = np.zeros(ny, bool)
        for b in B: at |= np.abs(own - b) <= h
        if q: i = (np.arange(len(e)) + .5) * L.DX; r = (i > q["a"] - 1) & (i < q["b"] + 1); e[np.ix_(r, at)] = np.minimum(e[np.ix_(r, at)], 0)
        out[s] = e; k = (own > .35) & (own < 10); blind[s] = round(float(at[k].mean()), 2)
    return out, blind


def draw(X, kmax, h, strict):
    E, F, D = X.E, X.F, X.D0; X.E, blind = mask(E, kmax, h) if kmax else (E, {}); X.F = mask(F, kmax, h)[0] if kmax else F
    if not strict: X.D0 = {k: np.zeros((0, 2)) for k in D}
    R = M.plan(X, M.feet(X, M.cut(X, M.lines(X, *SET), 20), 0)); X.E, X.F, X.D0 = E, F, D
    return R, blind


if __name__ == "__main__":
    X = M.Villa(sys.argv[1], "all", True)
    for spec in sys.argv[2:]:
        k, h, st = spec.split(","); R, b = draw(X, int(k), float(h), int(st)); print(U.line(R, rule="up7 " + spec, blind=b), flush=True)
