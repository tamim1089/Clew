"""Furniture as blocks from the foot-height scans (0.35 to 0.65 m) of all sides. Simulated.
1. Echoes that every house gives (bounces between house wall, plot wall and columns) sit at the same depth from the walked side in most villas: those depths are learned on other
   villas (tuning set, never the villa itself) and dropped. 2. Marks near a wall the plan found, or on a long line, are walls or their bounces: dropped. 3. What is left is grouped into blobs.
A blob is only "something hard stands here": its size is what the radar saw of it, its name is unknown.
Usage: VILLA=G41 HARD=1 python furniture.py hist|score <street maps> <side maps>     hist: one line per villa for the depths file (results/oneside/around/depths.jsonl)
env SHARE (a depth is common if this share of the other villas has it), NMIN (dots per blob), STRONG (strongest dot at least this, 0 to 1), LMAX (longest line kept, m)"""
import os, sys, json
import numpy as np, house_plan as H
P, A, V = H.P, H.A, H.V; ME = os.environ["VILLA"]; SIDES = ("west", "east", "back", "front"); DB = 0.05; DEPTHS = os.path.join(P.A.O.ROOT if hasattr(P.A, "O") else os.getcwd(), "results/oneside/around/depths.jsonl")
SHARE, NMIN, LMAX, WALL = (float(os.environ.get(k, d)) for k, d in (("SHARE", 0.6), ("NMIN", 25), ("LMAX", 2.6), ("WALL", 0.3))); STRONG = float(os.environ.get("STRONG", 0.4))


def side_dots(folder, s):
    p = f"{folder}/spray_{ME}_h_{s}foot_cf0.3_rep.bin"
    return np.fromfile(p, np.float32).reshape(-1, 5) if os.path.exists(p) else None


def hist(d):
    """Depths (bins) where this side shows something over at least 0.4 m of the walk."""
    k = (d[:, 1] / DB).astype(int); return sorted(int(b) for b in np.unique(k[k > 0]) if len(np.unique(np.round(d[k == b, 0], 1))) >= 4)


def blobs(front, sides, nmin=NMIN, strong=STRONG):
    F = H.plan(front, sides, 0); T = [json.loads(l) for l in open(DEPTHS)]; T = [t for t in T if t["villa"] != ME]; K = []
    for s in SIDES:
        d = side_dots(sides, s)
        if d is None: continue
        have = [set(t["D"][s]) for t in T if s in t["D"]]; k = (d[:, 1] / DB).astype(int)
        common = {b for b in np.unique(k) if np.mean([bool({b - 1, b, b + 1} & h) for h in have]) >= SHARE} if have else set()
        d = d[~np.isin(k, list(common))]
        long = [b for b in np.unique((d[:, 1] / 0.1).astype(int)) if len(np.unique(np.round(d[np.abs(d[:, 1] - (b + .5) * .1) < 0.1][:, 0], 1))) * 0.1 > LMAX]
        d = d[~np.isin((d[:, 1] / 0.1).astype(int), long)]
        uv = P.along(s, d[:, :2]); xy = uv if s in ("back", "front") else uv[:, ::-1]; K.append(np.c_[xy, d[:, 2], d[:, 3], np.full(len(d), SIDES.index(s))])
    D = np.concatenate(K); D = D[(D[:, 0] > .4) & (D[:, 0] < A.W - .4) & (D[:, 1] > .4) & (D[:, 1] < A.DEPTH - .4)]
    for ax, (al, ac) in dict(x=(0, 1), y=(1, 0)).items():
        w = F[ax]
        if len(w) and len(D): D = D[~np.array([(np.abs(w[:, 1] - r[ac]) < WALL).any() and (np.abs(w[np.abs(w[:, 1] - r[ac]) < WALL][:, 0] - r[al]) < 0.3).any() for r in D])]
    out = []; left = np.ones(len(D), bool)
    while left.any():                                                                         # blobs: dots chained within 0.3 m
        i = np.flatnonzero(left)[0]; g = [i]; left[i] = False; q = [i]
        while q:
            r = D[q.pop()]; n = np.flatnonzero(left & (np.hypot(D[:, 0] - r[0], D[:, 1] - r[1]) < 0.3)); left[n] = False; g += list(n); q += list(n)
        b = D[g]; e = [b[:, 0].min(), b[:, 0].max(), b[:, 1].min(), b[:, 1].max()]
        if len(b) >= nmin and b[:, 3].max() >= strong and max(e[1] - e[0], e[3] - e[2]) <= LMAX: out.append(dict(box=[round(float(z), 2) for z in e], dots=len(b), sides=sorted({SIDES[int(z)] for z in b[:, 4]}), strong=round(float(b[:, 3].max()), 2)))
    return out


def score(B):
    """A blob is right if its middle is within 0.4 m of a real piece of furniture. Luck: the same blobs with the house mirrored left-right, front-back and both."""
    F = [f for f in V.FURNITURE if "door" not in f["name"] and f["box"][4] < 1.0 and f["box"][5] < 3.0 and f["box"][2] > 0 and f["box"][5] - f["box"][4] > 0.1]
    near = lambda x, y, f: float(np.hypot(max(f["box"][0] - x, x - f["box"][1], 0), max(f["box"][2] - y, y - f["box"][3], 0)))
    C = [((b["box"][0] + b["box"][1]) / 2, (b["box"][2] + b["box"][3]) / 2) for b in B]; hit = lambda c: any(near(*c, f) < 0.4 for f in F)
    luck = np.mean([hit(c) for x, y in C for c in ((A.W - x, y), (x, A.DEPTH - y), (A.W - x, A.DEPTH - y))]) if C else 0.0
    return dict(things={f["name"][2:].rstrip("0123456789_"): any(near(*c, f) < 0.4 for c in C) for f in F}, n_things=len(F), found=sum(any(near(*c, f) < 0.4 for c in C) for f in F), blobs=len(B), right=sum(hit(c) for c in C), luck=round(float(luck), 3))


if __name__ == "__main__":
    if sys.argv[1] == "hist": print(json.dumps(dict(villa=ME, D={s: hist(d) for s in SIDES if (d := side_dots(sys.argv[3], s)) is not None})))
    else: B = blobs(sys.argv[2], sys.argv[3]); print(json.dumps(dict(status="simulated", villa=ME, **score(B), B=B)))
