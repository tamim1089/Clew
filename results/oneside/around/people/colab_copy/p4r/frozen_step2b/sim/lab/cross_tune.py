"""Tuning only: walls confirmed from opposite sides. own = the side's own rule (two height pairs, 1.0 m, bounce rule). cross = marks both sides show at one place (0.08 m grid growth) on a line of at least LX m.
Usage: VILLA=G41 HARD=1 python cross_tune.py"""
import os, json
os.environ.update(THIN="deep", BANDS="3", SEED="shield")
import numpy as np, many_looks as M, plan4 as P
A = P.A; S = os.environ.get("MAPS_SIDES", "data/colab_sides"); FR = os.environ.get("MAPS_FRONT", "data/pc1"); inside = lambda d, ax: d[(d[:, 0] > .05) & (d[:, 0] < (A.W if ax == "x" else A.DEPTH) - .05) & (d[:, 1] > .35) & (d[:, 1] < (A.DEPTH if ax == "x" else A.W) - .35)]


def house(s, d):
    e = d.copy(); e[:, :2] = P.along(s, d[:, :2]); return e[e[:, 1] > 0.02]


def walls(LX=1.0):
    L = {s: P.side_marks(S, s) for s in ("west", "east", "back")}; own = {s: P.along(s, P.bounces(M.fuse(L[s], 2, 1.0)[:, :2])) for s in L}
    specs = ["pole:2.6", "boom:2.0", "boom:2.55"]; D = [M.look(FR, s) for s in specs]; own["front"] = M.fuse(D, 1, 1.5, 0.2, [M.shielded(d, M.YP[s.split(":")[0]]) for d, s in zip(D, specs)])[:, :2]
    both = lambda a, b: M.fuse([a, b], 2, LX)[:, :2]; cat = np.concatenate
    cx = both(cat(D), house("back", cat(L["back"]))); cy = both(house("west", cat(L["west"])), house("east", cat(L["east"])))
    return own, inside(cx, "x"), inside(cy, "y")


if __name__ == "__main__":
    R = {}
    for LX in (1.0, 1.5, 2.0):
        own, cx, cy = walls(LX); X = inside(P.merge([own["front"], own["back"]]), "x"); Xb = inside(own["back"], "x"); Y = inside(P.merge([own["west"], own["east"]]), "y"); sc = lambda d, ax: P.score(d, ax)[:4]
        R.setdefault("x", {}).update({"own": sc(X, "x"), "back own": sc(Xb, "x"), f"cross {LX}": sc(cx, "x"), f"back own+cross {LX}": sc(P.merge([Xb, cx]), "x"), f"all+cross {LX}": sc(P.merge([X, cx]), "x")})
        R.setdefault("y", {}).update({"own": sc(Y, "y"), f"cross {LX}": sc(cy, "y"), f"own+cross {LX}": sc(P.merge([Y, cy]), "y")})
    print(json.dumps(dict(villa=os.environ["VILLA"], R=R)))
