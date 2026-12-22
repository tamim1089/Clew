"""Models and page files for the practice villas, each from a fit that never saw the villa. Simulated. Usage: ONE4=1 python things4_leftout.py <store> <model folder> <out folder> [threshold faces] [threshold doorways]
Also writes model.json fitted on all of them (for new villas) and prints the left-out doorway and furniture tables."""
import sys, os, json, subprocess
import numpy as np, things4 as T4, things4_house as H, doors4_find as D
if __name__ == "__main__":
    st, md, out = sys.argv[1:4]; th, dth = (float(q) for q in (sys.argv[4:6] or (.35, .3))); os.makedirs(md, exist_ok=True); os.makedirs(out, exist_ok=True); CS = T4.load(st); vs = list(CS); T = T4.table(CS.values()); F = {v: T4.faces(C, T) for v, C in CS.items()}; cs = {}
    for v, C in CS.items():
        cs[v] = D.label(C, D.cands(C, T)); [c.__setitem__("v", v) for c in cs[v]]
        for f in F[v]: f["i"], f["v"], f["h"] = T4.owner(C, f), v, H.hx(C, f)
    TD = {v: CS[v]["truth"]["doors"] for v in vs}
    def fitall(us):
        fs = [f for u in us for f in F[u]]; real = [f for f in fs if f["i"] >= 0 and CS[f["v"]]["truth"]["pieces"][f["i"]]["name"] not in T4.OTHER]; t = [c for u in us for c in cs[u] if c["y"] or not c["part"]]; X = np.array([c["x"] for c in t], float); y = np.array([float(c["y"]) for c in t])
        return dict(status="simulated", villas=us, face=T4.learn(np.array([f["x"] for f in fs]), np.array([float(f["i"] >= 0) for f in fs]), H.LAM), height=T4.learn(np.array([f["h"] for f in real]), np.array([float(CS[f["v"]]["truth"]["pieces"][f["i"]]["box"][5] > H.TALL) for f in real]), 1.0), table={str(k): q.tolist() for k, q in T.items()}, th=th, door=dict(T4.learn(X, y, 5.0), kind=D.kind_fit([c for u in us for c in cs[u]], TD), th=dth))
    res = {}; B = {}
    for v in vs:
        K = fitall([u for u in vs if u != v]); P = T4.prob(np.array([f["x"] for f in F[v]]), K["face"]); [f.__setitem__("p", float(p)) for f, p in zip(F[v], P)]; p = D.score(np.array([c["x"] for c in cs[v]], float), K["door"]); [c.__setitem__("po", D.is_open(K["door"]["kind"], c)) for c in cs[v]]; res[v] = (cs[v], p, TD[v]); B[v] = {t: H.boxes(CS[v], F[v], K["height"], t) for t in (.25, .3, .35, .4, .5, .6)}
        G = [dict(gap=k["gap"], kind="open" if k["po"] >= .5 else "shut", p=round(k["p"], 2)) for k in D.pick(cs[v], p, dth)]; b = B[v][th]
        json.dump(dict(status="simulated", villa=v, boxes=[q["box"] + [q["height"]] for q in b], doorways=[g["gap"] for g in G], box_detail=b, doorway_detail=G, fitted_on="the other practice villas, this one left out", note="Found by the radar rules only. Depth is measured when depth_seen is true, else drawn as at most 0.6 m. Height is a class: low 0.8 m, tall 1.9 m."), open(f"{out}/{v}.json", "w"))
    json.dump(fitall(vs), open(f"{md}/model.json", "w")); N = sum(sum(p["name"] not in T4.OTHER for p in C["truth"]["pieces"]) for C in CS.values()); print(len(vs), "practice villas, each left out of its own fit:", *vs); D.table(res, (.1, .2, .3, .4, .5, .6))
    for t in (.25, .3, .35, .4, .5, .6): H.summary([r for v in vs for r in H.judge(CS[v], B[v][t])], N, f"score over {t}")
