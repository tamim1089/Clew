"""One floor plan from the scans of all four sides (simulated), scored on inner walls only (outer walls are visible from outside).
Marks from street and back draw walls along the street (axis x); marks from west and east draw walls running away from it (axis y).
Usage: VILLA=G41 HARD=1 python sim/lab/plan4.py <front maps folder> <side maps folder>     prints one JSON line
Env: LEN (m, shortest line), MODE 2 = both height pairs must agree, 1 = any;  FILL=1 fills between the outermost marks of a line; SAVE=<file> writes the marks"""
import os, sys, json
import numpy as np, many_looks as M, villas20_score as S, outside_filter as F, around as A
V, O = S.V, S.O; ZT = 2.7; XB = O.XBIN; LEN = float(os.environ.get("LEN", "1.5")); MODE = int(os.environ.get("MODE", "2")); C = V.EXT_T * (np.sqrt(V.HB_EPS) - 1)


def side_marks(folder, side):
    """Marks of one side pass in the side's frame."""
    p = f"{folder}/spray_{os.environ['VILLA']}_h_{side}_cf0.3_rep.bin"
    if not os.path.exists(p): return None
    D = np.fromfile(p, np.float32).reshape(-1, 5); L = []
    far = V.EXT_T + (A.W if side != "back" else A.DEPTH)
    for lo in (2.0, 2.55):
        d = D[(D[:, 2] >= lo - 0.05) & (D[:, 2] <= M.PAIR[lo] + 0.05) & (D[:, 1] > 0.5) & (D[:, 1] < far - 0.6)]
        foot = lambda z: [float(np.hypot(-A.DIST, z)) - A.DIST - C, float(np.hypot(-A.DIST, z)) - A.DIST]     # ground line at the foot of the wall
        zz = np.round(d[:, 2], 2); L.append(d[[not any(abs(q - y) <= M.TOL for q in foot(float(z))) for y, z in zip(d[:, 1], zz)]] if len(d) else d)
    return L


def fuse(L):
    os.environ["THIN"] = "deep"; return M.fuse(L, MODE, LEN)[:, :2]


GAP = 2.0                                                          # house to plot wall, measured outside with a tape


def lines(d):
    """Marks grouped by depth: [(depth, indices)], strongest first."""
    out = []; left = np.arange(len(d))
    while len(left):
        y = d[left, 1]; n = [np.sum(np.abs(y - q) <= 0.08) for q in y]; k = left[np.abs(y - y[int(np.argmax(n))]) <= 0.12]; out.append((float(np.median(d[k, 1])), k)); left = np.setdiff1d(left, k)
    return out


def bounces(d):
    """Drop lines that sit where an echo of a nearer, found wall must repeat: once more between house and plot wall (+GAP), or twice between
    the outer wall and that inner wall (2 p less the wall delay). The nearer line must have at least half as many marks. No knowledge of the villa is used."""
    L = lines(d); bad = np.zeros(len(d), bool)
    for q, k in L:
        for p, m in L:
            if p < q - 0.3 and len(m) >= 0.5 * len(k) and min(abs(q - p - GAP), abs(q - 2 * p + C), abs(q - 2 * p)) <= 0.12: bad[k] = True
    return d[~bad]


def fill(d):
    """Join the marks of each line from its first to its last (the frozen fill rule, tolerance 0.08 m)."""
    out = []; left = np.ones(len(d), bool); x, y = d[:, 0], d[:, 1]
    while left.any():
        c = [len(np.unique(np.round(x[left][np.abs(y[left] - v) <= 0.08] / XB))) for v in y[left]]; v = y[left][int(np.argmax(c))]; k = left & (np.abs(y - v) <= 0.08)
        g = np.arange(x[k].min(), x[k].max() + 1e-6, XB); out.append(np.c_[g, np.full(len(g), np.median(y[k]))]); left &= ~k
    return np.concatenate(out) if out else d


def truth(axis):
    """Inner ground-floor walls along one axis at height ZT: (name, at, spans)."""
    return [(w["name"], w["at"], [(a, b) for a, b, z0, z1 in V.wall_pieces(w) if z0 <= ZT <= z1]) for w in V.WALLS if w["axis"] == axis and w["name"].startswith("g_")]


def score(d, axis):
    """d: marks (along the wall, across it) in house coordinates. Returns metres shown, metres true, false marks, marks, metres shown with the walls moved (luck)."""
    W = truth(axis); obj = O.scene_objects(0.0, 3.5); L = A.W if axis == "x" else A.DEPTH; g = np.arange(XB / 2, L, XB)
    # outer walls and the stairs count as real for the false share
    outer = [w["at"] for w in V.WALLS if w["axis"] == axis and not w["name"].startswith(("g_", "f_"))]
    def cov(sh): return sum(sum(np.any((np.abs(d[:, 0] - x) <= XB * 0.6) & (np.abs(d[:, 1] - at - sh) <= S.TOL)) for x in g if any(a <= x <= b for a, b in sp)) for _, at, sp in W) * XB if len(d) else 0.0
    tot = sum(sum(any(a <= x <= b for a, b in sp) for x in g) for _, _, sp in W) * XB; bad = 0
    for s, q in d:
        on = any(abs(q - at) <= S.TOL_GHOST and any(a - 0.05 <= s <= b + 0.05 for a, b in sp) for _, at, sp in W) or any(abs(q - o) <= S.TOL_GHOST for o in outer)
        x, y = (s, q) if axis == "x" else (q, s); on = on or any(b[0] - .3 <= x <= b[1] + .3 and b[2] - .25 <= y <= b[3] + .25 and b[4] <= ZT + .3 and b[5] >= ZT - .3 for _, b in obj); bad += not on
    return [round(cov(0), 2), round(tot, 2), int(bad), len(d), round(float(np.mean([cov(s) for s in (-1.2, -0.8, -0.5, 0.5, 0.8, 1.2)])), 2)]


def along(side, d):
    """Side frame to (along, across) in house coordinates."""
    return np.c_[d[:, 0], dict(west=d[:, 1], east=A.W - d[:, 1], back=A.DEPTH - d[:, 1], front=d[:, 1])[side]]


def merge(parts):
    p = [q for q in parts if len(q)]
    return np.unique(np.round(np.concatenate(p) / [XB, 0.02]), axis=0) * [XB, 0.02] if p else np.zeros((0, 2))


if __name__ == "__main__":
    fr, sd = sys.argv[1:3]; os.environ.update(BANDS="3", SEED="shield", THIN="deep"); specs = ["pole:2.6", "boom:2.0", "boom:2.55"]
    D = [M.look(fr, s) for s in specs]; front = M.fuse(D, 1, 1.5, 0.2, [M.shielded(d, M.YP[s.split(":")[0]]) for d, s in zip(D, specs)])[:, :2]     # frozen rule D
    sm = {s: side_marks(sd, s) for s in ("west", "east", "back")}; cut = bounces if os.environ.get("BOUNCE", "1") == "1" else (lambda d: d); P = {s: along(s, cut(fuse(L))) for s, L in sm.items() if L is not None}; P["front"] = front
    if os.environ.get("FILL") == "1": P = {s: fill(d) if len(d) else d for s, d in P.items()}
    ends = lambda d, L: d[(d[:, 0] > 0.05) & (d[:, 0] < L - 0.05)]; P = {s: ends(d, A.W if s in ("front", "back") else A.DEPTH) for s, d in P.items()}
    P = {s: d[(d[:, 1] > 0.35) & (d[:, 1] < (A.DEPTH if s in ("front", "back") else A.W) - 0.35)] for s, d in P.items()}     # the outer walls are known from outside: not drawn, not scored
    X, Y = merge([P["front"], P.get("back", front[:0])]), merge([P.get("west", front[:0]), P.get("east", front[:0])])
    R = {s: score(d, "x" if s in ("front", "back") else "y") for s, d in P.items()}; R["x_both"], R["y_both"] = score(X, "x"), score(Y, "y")
    if os.environ.get("SAVE"): json.dump(dict(status="simulated", villa=os.environ["VILLA"], width=A.W, depth=A.DEPTH, x=X.tolist(), y=Y.tolist()), open(os.environ["SAVE"], "w"))
    print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], len=LEN, mode=MODE, R=R)))
