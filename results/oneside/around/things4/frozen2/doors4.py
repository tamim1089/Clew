"""Shared store for the doorway and furniture work: one pickle per villa with everything the rules may use (found walls, soft marks, frozen furniture faces) and, apart from it, the truth for scoring. Simulated.
Usage: VILLA=G41 HARD=1 PYTHONPATH=sim:sim/lab python doors4.py <street> <strict> <soft> <out folder>"""
import os, sys, json, pickle
import numpy as np
ROWS = (0.35, 0.50, 0.65, 1.50, 1.65, 1.80, 2.00, 2.15, 2.30, 2.55, 2.67, 2.80); SIDES = ("west", "east", "back")


def store(front, strict, soft):
    import lines as L, tidy as Y, things_fit as TF
    A, V = L.A, L.H.V; v = os.environ["VILLA"]; D0 = dict(L.H.plan(front, strict, 0)); D = L.plan(front, strict, soft, L.TH, 0); R, _ = Y.tidy({a: Y.runs(D[a]) for a in "xy"}, A.W, A.DEPTH); M = {}; M0 = {}
    for s in SIDES:
        q = [np.fromfile(p, np.float32).reshape(-1, 5) for k in ("foot", "low", "") if os.path.exists(p := f"{soft}/spray_{v}_h_{s}{k}_cf0.3_rep.bin")]; d = np.concatenate(q)
        for O, P in ((M, D), (M0, D0)): e = L.undo(d, s, P); O[s] = {z: e[np.abs(e[:, 2] - z) < .03][:, [0, 1, 3]] for z in ROWS}
    F = TF.clues(D, soft, strict, front); K = json.load(open(os.path.join(os.path.dirname(L.BACK), "things.json")))
    for f in F: f["p"] = float(1 / (1 + np.exp(-np.dot(K["w"], np.r_[1, (np.array(f["x"]) - K["mu"]) / K["sd"]]))))
    T = [dict(axis=w["axis"], at=w["at"], a=a, b=b, shut=any(f["name"] == f"door_{w['name']}_{i}" for f in V.FURNITURE)) for w in V.WALLS if w["name"].startswith("g_") for i, (a, b) in enumerate(w["doors"])]
    pieces = [dict(name=f["name"], cls=f["cls"], box=f["box"]) for f in V.FURNITURE if "door" not in f["name"] and f["box"][4] < 1.0 and f["box"][5] < 3.0 and f["box"][2] > 0 and f["box"][5] - f["box"][4] > 0.1]
    return dict(villa=v, W=A.W, DEPTH=A.DEPTH, R=R, D=D, M=M, M0=M0, F=F, truth=dict(doors=T, pieces=pieces, tables=[f for f in V.FURNITURE if f["cls"] == "table" and f["box"][4] < 1], walls=[(w["name"], w["axis"], w["at"], w["a"], w["b"]) for w in V.WALLS if w["name"].startswith("g_")], damp=getattr(V, "HARD_INFO", {}).get("damp_db")))


if __name__ == "__main__": pickle.dump(store(*sys.argv[1:4]), open(f"{sys.argv[4]}/{os.environ['VILLA']}.pkl", "wb"))
