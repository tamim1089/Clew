"""Version 3 of the wall rule for the upper floor: lines.py on the soft upstairs maps, with the upstairs strict plan (house_plan3, UPCUT) and a background learned upstairs. Simulated.
Usage: VILLA=G41 HARD=1 UPCUT=1 python lines_up.py back <soft> <out folder>            this villa's share of marks
       ... BACK_TABLE=<table> python lines_up.py plan <street maps> <strict> <soft>    one JSON line per THS; UNION=0 leaves the strict plan out"""
import sys, os, json
import numpy as np, house_plan3
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TABLE = os.environ.get("UP_TABLE", os.path.join(ROOT, "results/oneside/around/v3/background_up.npz"))
if __name__ == "__main__": os.environ.setdefault("BACK_TABLE", TABLE); sys.modules["house_plan"] = house_plan3
import lines as L


def plan_up(front, strict, soft, tx=600.0, ty=300.0):
    """Frozen upstairs rule: walls facing the street from the back scan alone (evidence tx), walls running away from it from west and east (ty), added to the strict upstairs plan."""
    keep = L.TAB, L.H; L.TAB = np.load(TABLE) if "BACK_TABLE" not in os.environ else L.TAB; L.H = house_plan3
    try:
        D = house_plan3.plan(front, strict, 1); D0 = dict(D)
        for ax, (p, q), th, use in (("x", ("front", "back"), tx, ("back",)), ("y", ("west", "east"), ty, ("west", "east"))):
            dep = L.A.DEPTH if ax == "x" else L.A.W; m = L.marks(L.side_lines(soft, p, q, 1, D0, th, {s: L.evidence(soft, s, 1, D0) for s in use})); m = m[(m[:, 1] > .35) & (m[:, 1] < dep - .35)] if len(m) else m; D[ax] = L.P.merge([D0[ax], m])
    finally: L.TAB, L.H = keep
    return D


if __name__ == "__main__":
    if sys.argv[1] == "back":
        for s in ("west", "east", "back", "front"):
            G = L.hits(sys.argv[2], s, 1)
            if G: np.savez(f"{sys.argv[3]}/{os.environ['VILLA']}_{s}.npz", **{f"{k:.2f}": g.mean(0) for k, g in G.items()})
    elif sys.argv[1] == "score":
        D = plan_up(*sys.argv[2:5]); print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], floor=1, rule="up3", R={k: L.H.score(d, "x" if k == "street" else k, 1) for k, d in D.items()})))
    else:
        U = L.H.plan(sys.argv[2], sys.argv[3], 1); print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], floor=1, th=0, R={k: L.H.score(d, "x" if k == "street" else k, 1) for k, d in U.items()})))
        for th in [float(t) for t in os.environ.get("THS", "150,300,600").split(",")]:
            D = L.plan(*sys.argv[2:5], th, 1, os.environ.get("UNION", "1") == "1"); print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], floor=1, th=th, R={k: L.H.score(d, "x" if k == "street" else k, 1) for k, d in D.items()})))
