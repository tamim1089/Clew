# Retrieve then verify: rank the true floor plan among procedural distractors using the radar detections.
# Rules fixed before scoring: pd = 0.5, pf = 0.05 per predicted wall cell (|dy| <= 0.10 m), independent cells.
import sys, json; sys.path.insert(0, "/home/hex/Clew/sim")
import numpy as np, oneside as O, villa as V
PD, PF, TOL = 0.5, 0.05, 0.10
HIT, MISS = np.log(PD / PF), np.log((1 - PD) / (1 - PF))

def detections(case, passes, gap, zt):
    H, tx, rx, f = O.load(case); O.STATICS[case], _ = O.facade_statics(H, tx, rx, f, case)
    M, ys, xc = O.wall_map(case, passes=passes)
    w, o, r = O.clean_walls(O.detect(M, ys), xc, rev_gap=gap)
    det = [[] for _ in xc]
    for y, a, b, *_ in w + o:
        for i in np.where((xc >= a - 1e-9) & (xc <= b + 1e-9))[0]: det[i].append(y)
    return xc, det

def plan_walls(p):
    """p: dict(depth, mids=[(y, x0, x1, doors)]). Returns list of (y, [(x0, x1) solid pieces])."""
    out = [(0.0, [(0.0, 15.0)]), (p["depth"], [(0.0, 15.0)])]
    for y, x0, x1, doors in p["mids"]:
        pieces, s = [], x0
        for d0, d1 in sorted(doors):
            if d0 > s: pieces.append((s, d0))
            s = max(s, d1)
        if s < x1: pieces.append((s, x1))
        out.append((y, pieces))
    return out

def score(p, xc, det):
    sc = 0.0
    for y, pieces in plan_walls(p):
        for i, x in enumerate(xc):
            if any(a <= x <= b for a, b in pieces):
                sc += HIT if any(abs(d - y) <= TOL for d in det[i]) else MISS
    return sc

def doors_rand(rng, x0, x1, n):
    ds = []
    for _ in range(n):
        w = rng.choice([0.9, 1.0, 1.2, 1.6]); c = rng.uniform(x0 + 0.3, x1 - w - 0.3)
        ds.append((round(c * 4) / 4, round(c * 4) / 4 + w))
    return ds

def random_plan(rng, depth_choices):
    D = float(rng.choice(depth_choices)); kind = rng.integers(3); yg = lambda lo, hi: float(np.round(rng.uniform(lo, hi) * 4) / 4)
    if kind == 0:
        mids = [(yg(2.5, D - 2.5), 0.0, 15.0, doors_rand(rng, 0, 15, rng.integers(1, 4)))]
    elif kind == 1:
        xs = float(np.round(rng.uniform(4, 11) * 2) / 2); y1, y2 = yg(2.5, D - 2.5), yg(2.5, D - 2.5)
        mids = [(y1, 0.0, xs, doors_rand(rng, 0, xs, rng.integers(0, 2))), (y2, xs, 15.0, doors_rand(rng, xs, 15, rng.integers(0, 2)))]
    else:
        y1 = yg(2.5, D / 2); y2 = yg(y1 + 1.5, D - 2.0)
        mids = [(y1, 0.0, 15.0, doors_rand(rng, 0, 15, rng.integers(1, 3))), (y2, 0.0, 15.0, doors_rand(rng, 0, 15, rng.integers(1, 3)))]
    return dict(depth=D, mids=mids)

def truth(floor):
    if floor == "ground": return dict(depth=12.0, mids=[(5.0, 0.0, 15.0, [(2.0, 3.0), (7.0, 8.6), (12.0, 13.0)])])
    return dict(depth=12.0, mids=[(6.0, 0.0, 15.0, [(3.0, 4.0), (8.0, 9.0), (12.5, 13.5)])])

def near_misses(t):
    (y, x0, x1, doors), = t["mids"]; out = {}
    for dy in (0.1, 0.2, 0.3, 0.5, 1.0):
        for s in (+1, -1): out[f"middle wall {s * dy:+.1f} m"] = dict(depth=t["depth"], mids=[(y + s * dy, x0, x1, doors)])
    for k in range(len(doors)):
        for dx in (0.5, 1.0):
            d2 = list(doors); d2[k] = (doors[k][0] + dx, doors[k][1] + dx)
            out[f"door {k} moved {dx} m"] = dict(depth=t["depth"], mids=[(y, x0, x1, d2)])
        out[f"door {k} removed"] = dict(depth=t["depth"], mids=[(y, x0, x1, doors[:k] + doors[k + 1:])])
    out["door added at 5.0"] = dict(depth=t["depth"], mids=[(y, x0, x1, doors + [(5.0, 6.0)])])
    for dD in (0.5, -0.5): out[f"back wall {dD:+.1f} m"] = dict(depth=t["depth"] + dD, mids=t["mids"])
    out["extra wall at y 9"] = dict(depth=t["depth"], mids=t["mids"] + [(9.0, 0.0, 15.0, [(7.0, 8.0)])])
    return out

if __name__ == "__main__":
    res = {}
    for floor, case, passes, gap, zt in (("ground", "A_bnd_dir", None, 2.0, 1.5), ("first", "A_bnd_mast_dir", (4.6,), 2.0, 4.8)):
        xc, det = detections(case, passes, gap, zt)
        t = truth(floor); st = score(t, xc, det)
        rng = np.random.default_rng(7)
        dist = np.array([score(random_plan(rng, [11.0, 11.5, 12.0, 12.5, 13.0]), xc, det) for _ in range(2000)])
        nm = {k: round(score(p, xc, det) - st, 1) for k, p in near_misses(t).items()}
        res[floor] = dict(true_score=round(st, 1), random_better=int((dist >= st).sum()), random_n=len(dist),
                          best_random_margin=round(float(st - dist.max()), 1), near_miss_minus_true=nm)
        print(floor, json.dumps(res[floor]), flush=True)
    json.dump(res, open("/home/hex/Clew/results/oneside/plan_id.json", "w"), indent=1)
