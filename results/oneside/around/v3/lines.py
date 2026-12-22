"""Walls by adding evidence along a line before deciding (track before detect, used in sonar and radar to find weak tracks). Simulated data, no knowledge of the villa.
Every possible wall line (depth in 5 cm steps) is walked in 10 cm steps at six antenna heights and from both opposite sides. A mark there counts for the line, a missing mark counts against it, each weighted by how
often this same scan has marks at nearby depths (its own background). A stretch is a wall when its total beats TH. The maps must be made without the row check and the coherence limit (tools/err_sides.sh soft).
Usage: VILLA=G104 HARD=1 PYTHONPATH=sim:sim/lab python lines.py <street maps> <side maps, strict> <side maps, soft>   then an optional floor, 0 or 1; prints one JSON line"""
import os, sys, json
import numpy as np, house_plan3 as H
P, A, M = H.P, H.A, H.M; DX, DY, TOL = 0.1, 0.05, 0.05; P1 = float(os.environ.get("P1", 0.5)); CLIP = float(os.environ.get("CLIP", 0.03)); LEAST = float(os.environ.get("LEAST", 1.0)); SEP = float(os.environ.get("SEP", 0.35))


WALL_DY = 0.1 * (np.sqrt(H.V.HB_EPS) - 1)                    # an inner wall makes everything behind it look this much deeper


def undo(d, side, D):
    """Move marks back by the delay of the walls already accepted in front of them (strict plan D), so the bounces do not count as walls."""
    if D is None: return d
    ax = "x" if side in ("front", "back") else "y"; m = P.along(side, D[ax]); e = d.copy(); m = m[np.argsort(m[:, 1])]
    for i in np.unique(np.floor(d[:, 0] / DX)):
        k = np.flatnonzero(np.floor(d[:, 0] / DX) == i); y = np.sort(m[np.abs(m[:, 0] - (i + .5) * DX) < DX, 1]); y = y[np.r_[True, np.diff(y) > .3]] if len(y) else y
        n = sum((d[k, 1] > q + .3).astype(int) for q in y) if len(y) else 0; e[k, 1] = d[k, 1] - n * WALL_DY
    return e


BACK = os.environ.get("BACK_TABLE", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "results/oneside/around/v3/background.npz"))      # share of the wall's length with a mark, by antenna height and depth, middle of all practice scans
TAB = np.load(BACK) if os.path.exists(BACK) else None


def hits(folder, side, floor=0, D0=None):
    """{antenna height: yes/no grid (step along, depth in the side's own frame)}, or None without a scan."""
    q = H.looks(folder, side, floor)
    if q is None: return None
    d = np.concatenate(q); w, D = (A.W, A.DEPTH) if side in ("front", "back") else (A.DEPTH, A.W); d = d[(d[:, 0] > 0) & (d[:, 0] < w) & (d[:, 1] < D - .3)]; z = np.round(d[:, 2], 2); e = undo(d, side, D0); nx, ny = int(np.ceil(w / DX)), int(np.ceil(D / DY)); out = {}
    for a in np.unique(z):
        k = z == a; G = np.zeros((nx, ny), bool); i, j = (e[k, 0] / DX).astype(int).clip(0, nx - 1), np.floor(e[k, 1] / DY).astype(int)
        for s in (-1, 0, 1): ok = (j + s >= 0) & (j + s < ny); G[i[ok], (j + s)[ok]] = True
        out[round(float(a), 2)] = G
    return out


def evidence(folder, side, floor=0, D0=None):
    """Log odds per (step along, depth in house coordinates), or None without a scan."""
    Gs = hits(folder, side, floor, D0)
    if Gs is None: return None
    E = 0; y = None
    for a, G in Gs.items():
        ny = G.shape[1]; y = np.arange(ny); share = G.mean(0); p0 = np.array([np.median(share[(np.abs(y - c) * DY > .15) & (np.abs(y - c) * DY < 1.2)]) for c in y]).clip(CLIP, .45)
        if TAB is not None:
            t = [k for k in TAB.files if abs(float(k) - a) < .03]; b = np.zeros(ny)
            if t: b[:min(ny, len(TAB[t[0]]))] = TAB[t[0]][:ny]
            p0 = np.maximum(p0, b)
        dull = p0 > DULL; p0 = np.minimum(p0, .8); p1 = np.maximum(P1, p0 + .15); e = np.where(G, np.log(p1 / p0), np.log((1 - p1) / (1 - p0))); e[:, dull] = 0; E = E + e
    own = (y + .5) * DY; D = A.DEPTH if side in ("front", "back") else A.W; E[:, (own < .5) | (own > D - .6)] = 0
    at = P.along(side, np.c_[np.zeros(len(y)), own])[:, 1]; F = np.zeros_like(E); j = np.floor(at / DY + 1e-6).astype(int); ok = (j >= 0) & (j < E.shape[1]); F[:, j[ok]] = E[:, ok]; return F


TRIPS = [tuple(map(float, b.split("-"))) for b in os.environ.get("TRIPS", "3.6-3.93,5.7-5.93").split(",")]      # outer wall heard again after two and three trips to the plot wall 2.0 m away
DULL = float(os.environ.get("DULL", 0.3))


def stretches(E, th):
    """Best stretches of every line, strongest first; a weaker one within SEP m of a stronger one over the same steps is dropped."""
    S = []
    for j in range(E.shape[1]):
        e = E[:, j].copy()
        while True:
            c = np.r_[0, np.cumsum(e)]; lo = np.minimum.accumulate(c); b = int(np.argmax(c - lo)); v = c[b] - lo[b]
            if v < th: break
            a = int(np.argmin(c[:b + 1])); S.append((v, j, a, b)); e[a:b] = -1e6
    S.sort(reverse=True); keep = []
    for v, j, a, b in S:
        free = np.ones(b - a, bool)
        for _, k, p, q in keep:
            if abs(k - j) * DY < SEP: free[max(p - a, 0):max(q - a, 0)] = False
        for r in np.split(np.flatnonzero(free), np.flatnonzero(np.diff(np.flatnonzero(free)) > 1) + 1):
            if len(r) * DX >= LEAST and (len(r) == b - a or E[a + r[0]:a + r[-1] + 1, j].sum() >= th): keep.append((v, j, a + int(r[0]), a + int(r[-1]) + 1))
    return keep


def marks(keep):
    x = [np.c_[np.arange(a * DX + .025, b * DX, P.XB), np.full(len(np.arange(a * DX + .025, b * DX, P.XB)), (j + .5) * DY)] for _, j, a, b in keep]; return np.concatenate(x) if x else np.zeros((0, 2))


NEED = float(os.environ.get("NEED", 800)); FARM = float(os.environ.get("FARM", 100))        # in those bands a line counts only when it is this strong, or when the opposite side sees it too
VETO = float(os.environ.get("VETO", 0.3)); NEAR = float(os.environ.get("NEAR", 2.3)); WEAK = float(os.environ.get("WEAK", 0.3)); BTOL = float(os.environ.get("BTOL", 0.18)); TWO = int(os.environ.get("TWO", 1))


def real_lines(E, own, th, known=()):
    """Stretches of one side without the ones a nearer, at least WEAK times as strong line must repeat (once more to the plot wall: + GAP, twice: 2 p, 2 p less the wall delay)."""
    S = sorted(stretches(E, th), key=lambda s: own[s[1]]); keep = []
    for v, j, a, b in S:
        y = own[j]; hide = np.zeros(b - a, bool)
        for w, o, p, q in [(w, own[k], p, q) for w, k, p, q in S] + list(known):
            if NEAR <= o < y - .3 and w >= WEAK * v * min(1, (min(b, q) - max(a, p)) / (b - a)) and min(abs(y - o - P.GAP), abs(y - 2 * o + P.C), abs(y - 2 * o)) <= BTOL: hide[max(p - a, 0):max(q - a, 0)] = True
        if y >= NEAR and hide.mean() < .5: keep.append((v, j, a, b))
    return keep


def side_lines(soft, p, q, floor, D0, th, E=None):
    """Accepted stretches of two opposite sides. The other side adds its evidence; where it sees nothing it takes VETO times that away."""
    E = E or {s: evidence(soft, s, floor, D0) for s in (p, q)}; E = {s: e for s, e in E.items() if e is not None}; out = []
    for s, e in E.items():
        ny = e.shape[1]; own = np.abs(P.along(s, np.c_[np.zeros(ny), (np.arange(ny) + .5) * DY])[:, 1]); o = [E[t] for t in E if t != s]
        ax = "x" if s in ("front", "back") else "y"; m = P.along(s, D0[ax]) if D0 is not None and len(D0[ax]) else np.zeros((0, 2)); known = []
        for y in np.unique(np.round(m[:, 1], 1)):
            k = np.abs(m[:, 1] - y) < .08
            if k.sum() * P.XB > 1: x = m[k, 0] / DX; known.append((1e9, float(np.median(m[k, 1])), int(x.min()), int(x.max()) + 1))          # walls of the strict map repeat too
        for v, j, a, b in real_lines(e, own, 15.0, known):
            if (b - a) * DX < LEAST: continue
            f = max(o[0][a:b, (j + k) % ny].sum() for k in (-2, -1, 0, 1, 2)) if o else 0.0; t = v + (f if f > 0 else VETO * f)
            if any(p < own[j] < q and v < n * NEED for (p, q), n in zip(TRIPS, (2, 1))) and f < FARM: continue
            if t >= th: out.append((t, j, a, b))
    return out


def plan(front, strict, soft, th, floor=0, union=True):
    D = H.plan(front, strict, floor); D0 = dict(D)
    for ax, (p, q) in dict(x=("front", "back"), y=("west", "east")).items():
        w, dep = (A.W, A.DEPTH) if ax == "x" else (A.DEPTH, A.W); m = marks(side_lines(soft, p, q, floor, D0, th)); m = m[(m[:, 1] > .35) & (m[:, 1] < dep - .35)] if len(m) else m
        D[ax] = P.merge([D[ax], m]) if union else m
    return D


TH = float(os.environ.get("TH", 300))
if __name__ == "__main__":
    fl = int(sys.argv[4]) if len(sys.argv) > 4 else 0; D = plan(*sys.argv[1:4], TH, fl); print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], floor=fl, R={k: H.score(d, "x" if k == "street" else k, fl) for k, d in D.items()})))
