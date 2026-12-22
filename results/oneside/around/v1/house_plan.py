"""One floor plan from radar walks along all four sides of a villa. Everything is simulated. FROZEN 2026-12-22 for the held-out villas G101 to G120.
A wall is drawn where one of these holds (nothing about the villa's inside is used):
  own    both height pairs of one side show it over at least 1.0 m, and it is not a predicted bounce (plan4.bounces)
  front  ground floor only: rule D of the street scan (many_looks.py, frozen earlier)
  cross  the two opposite sides both show it at the same place over at least 1.5 m
Walls along the street (x) come from front and back, walls running away from it (y) from west and east. Outer walls are left out: they are seen from outside.
Usage: VILLA=G101 HARD=1 python house_plan.py <street maps> <side maps> [0|1 floor]      one JSON line: per direction [m shown, m true, false marks, marks, m shown by luck]"""
import os, sys, json
os.environ.update(THIN="deep", BANDS="3", SEED="shield")
import numpy as np, many_looks as M, plan4 as P
A, V = P.A, P.V; F1 = 3.5; PAIRS = {0: (2.0, 2.55), 1: (5.5, 6.05)}; SPECS = ("pole:2.6", "boom:2.0", "boom:2.55")


def looks(folder, side, floor):
    """Marks of one side per height pair, in the side's own frame, without the lines the wall's foot and the slab edge make."""
    p = f"{folder}/spray_{os.environ['VILLA']}_h_{side}{'up' if floor else ''}_cf0.3_rep.bin"
    if not os.path.exists(p): return None
    D = np.fromfile(p, np.float32).reshape(-1, 5); far = V.EXT_T + (A.DEPTH if side in ("front", "back") else A.W); out = []
    for lo in PAIRS[floor]:
        hi = lo + (0.3 if lo in (2.0, 5.5) else 0.25); d = D[(D[:, 2] >= lo - 0.05) & (D[:, 2] <= hi + 0.05) & (D[:, 1] > 0.5) & (D[:, 1] < far - 0.6)]
        foot = lambda z: [float(np.hypot(A.DIST, z - h)) - A.DIST - c for h in ((0.0, F1) if floor else (0.0,)) for c in (0.0, P.C)]
        z = np.round(d[:, 2], 2); out.append(d[[not any(abs(q - y) <= M.TOL for q in foot(float(a))) for y, a in zip(d[:, 1], z)]] if len(d) else d)
    return out


def plan(front, sides, floor=0):
    """{"x": marks (along, across), "y": ...} in house coordinates, plus the marks of the street scan alone."""
    L = {s: looks(sides, s, floor) for s in (("west", "east", "back", "front") if floor else ("west", "east", "back"))}; L = {s: q for s, q in L.items() if q is not None}
    own = {s: P.along(s, P.bounces(M.fuse(q, 2, 1.0)[:, :2])) for s, q in L.items()}; none = np.zeros((0, 2)); cat = np.concatenate
    def house(s, d):
        e = d.copy(); e[:, :2] = P.along(s, d[:, :2]); return e[e[:, 1] > 0.02]
    street = none
    if floor == 0 and os.path.exists(f"{front}/spray_{os.environ['VILLA']}_h_boom_cf0.3_rep.bin"):
        D = [M.look(front, s) for s in SPECS]; street = M.fuse(D, 1, 1.5, 0.2, [M.shielded(d, M.YP[s.split(":")[0]]) for d, s in zip(D, SPECS)])[:, :2]; own["front"] = street; L["front"] = D
    def inside(d, ax):
        a, b = (A.W, A.DEPTH) if ax == "x" else (A.DEPTH, A.W); return d[(d[:, 0] > .05) & (d[:, 0] < a - .05) & (d[:, 1] > .35) & (d[:, 1] < b - .35)]
    out = {"street": inside(street, "x")}
    for ax, (p, q) in dict(x=("front", "back"), y=("west", "east")).items():
        parts = [own[s] for s in (p, q) if s in own]
        if p in L and q in L: parts.append(M.fuse([house(p, cat(L[p])), house(q, cat(L[q]))], 2, 1.5)[:, :2])
        out[ax] = inside(P.merge(parts), ax) if parts else none
    return out


def score(d, ax, floor=0):
    """As plan4.score, for either floor."""
    keep = P.truth, P.ZT, P.O.scene_objects
    if floor:
        z = P.ZT + F1; P.ZT = z; P.truth = lambda a: [(w["name"], w["at"], [(s, e) for s, e, z0, z1 in V.wall_pieces(w) if z0 <= z <= z1]) for w in V.WALLS if w["axis"] == a and w["name"].startswith("f_")]
        P.O.scene_objects = lambda lo, hi: keep[2](F1, 2 * F1)
    try: r = P.score(d, ax)
    finally: P.truth, P.ZT, P.O.scene_objects = keep
    return [float(q) for q in r]


if __name__ == "__main__":
    fl = int(sys.argv[3]) if len(sys.argv) > 3 else 0; R = plan(sys.argv[1], sys.argv[2], fl)
    print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], floor=fl, R={k: score(d, "x" if k == "street" else k, fl) for k, d in R.items()})))
