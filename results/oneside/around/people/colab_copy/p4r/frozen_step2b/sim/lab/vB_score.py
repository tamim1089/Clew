# Held-out villa B: wall scores (same detector, no retuning) and plan identification with the same library rules.
import os, sys, json; os.environ["VILLA"] = "B"
sys.path.insert(0, "/home/hex/Clew/sim"); sys.path.insert(0, "/home/hex/Clew/sim/lab")
import numpy as np, oneside as O, villa as V, planid as P
from rows import per_wall, ghost
assert any(w["name"] == "g_y4.25" for w in V.WALLS)
TB = {"ground": dict(depth=12.0, mids=[(4.25, 0.0, 8.0, [(3.0, 4.0)]), (6.5, 8.0, 15.0, [(10.5, 11.5)])]),
      "first": dict(depth=12.0, mids=[(7.0, 0.0, 15.0, [(2.0, 3.0), (6.0, 7.0), (11.0, 12.0)])])}
def near_B(floor, t):
    out = {}
    for k, m in enumerate(t["mids"]):
        for dy in (0.25, 0.5, 1.0):
            for s in (1, -1):
                mm = list(t["mids"]); mm[k] = (m[0] + s * dy, *m[1:]); out[f"wall {k} {s * dy:+.2f} m"] = dict(depth=12.0, mids=mm)
    if floor == "ground":
        out["one wall at 4.25"] = dict(depth=12.0, mids=[(4.25, 0.0, 15.0, [(3.0, 4.0), (10.5, 11.5)])])
        out["one wall at 6.5"] = dict(depth=12.0, mids=[(6.5, 0.0, 15.0, [(3.0, 4.0), (10.5, 11.5)])])
        for dx in (1.0, -1.0):
            out[f"split moved {dx:+.0f} m"] = dict(depth=12.0, mids=[(4.25, 0.0, 8.0 + dx, [(3.0, 4.0)]), (6.5, 8.0 + dx, 15.0, [(10.5, 11.5)])])
        out["villa A layout"] = P.truth("ground")
    else:
        out["villa A layout"] = P.truth("first")
    return out
res = {}
for floor, case, passes, zt in (("ground", "A_bnd_dir_vB", None, 1.5), ("first", "A_bnd_mast_dir_vB", (4.6,), 4.8)):
    xc, det = P.detections(case, passes, 2.0, zt)
    H, tx, rx, f = O.load(case); M, ys, _ = O.wall_map(case, passes=passes)
    w, o, r = O.clean_walls(O.detect(M, ys), xc, rev_gap=2.0)
    t = TB[floor]; st = P.score(t, xc, det)
    rng = np.random.default_rng(7)
    plans = [P.random_plan(rng, [11.0, 11.5, 12.0, 12.5, 13.0]) for _ in range(2000)]
    sc = np.array([P.score(p, xc, det) for p in plans]); top = np.argsort(-sc)[:3]
    res[floor] = dict(per_wall=per_wall(w, xc, zt), false=ghost(w, xc, zt), true_score=round(st, 1),
                      random_better=int((sc >= st).sum()), best_random_minus_true=round(float(sc.max() - st), 1),
                      top3=[(round(float(sc[k] - st), 1), str(plans[k])) for k in top],
                      near_minus_true={k: round(P.score(p, xc, det) - st, 1) for k, p in near_B(floor, t).items()})
    print(floor, json.dumps(res[floor], default=str), flush=True)
json.dump(res, open("/home/hex/Clew/results/oneside/villaB.json", "w"), indent=1, default=str)
