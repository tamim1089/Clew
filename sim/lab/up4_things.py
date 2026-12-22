"""Furniture on the upper floor: things.py one floor up, on the soft maps of the scans at 3.85 and 4.15 m (kind upfoot). The score per face is the one fitted downstairs (v3/things.json), its "old blob" clue set to 0. Simulated.
Usage: VILLA=G41 HARD=1 python up4_things.py share <soft> <folder>;   ... faces <plan npz folder> <soft> <share folder>     one JSON line per villa with every face, its score and whether a real piece stands there"""
import sys, os, json, glob
import numpy as np, house_plan3 as H3
sys.modules["house_plan"] = H3
import lines as L, things as T
P, A, V = L.P, L.A, H3.V; v = os.environ["VILLA"]; F1 = 3.5; W = json.load(open(os.path.join(os.path.dirname(L.BACK), "things.json")))


def grids(folder, s, D0):
    f = f"{folder}/spray_{v}_h_{s}upfoot_cf0.3_rep.bin"
    if not os.path.exists(f): return None
    d = np.fromfile(f, np.float32).reshape(-1, 5); w, D = (A.W, A.DEPTH) if s == "back" else (A.DEPTH, A.W); d = d[(d[:, 0] > 0) & (d[:, 0] < w) & (d[:, 1] > .3) & (d[:, 1] < D - .3)]; e = L.undo(d, s, D0); z = np.round(d[:, 2] - F1, 2); nx, ny = int(np.ceil(w / L.DX)), int(np.ceil(D / L.DY)); out = {}
    for a in np.unique(z):
        k = z == a; G = np.zeros((nx, ny), bool); i, j = (e[k, 0] / L.DX).astype(int).clip(0, nx - 1), np.floor(e[k, 1] / L.DY).astype(int)
        for q in (-1, 0, 1): ok = (j + q >= 0) & (j + q < ny); G[i[ok], (j + q)[ok]] = True
        out[f"{a:.2f}"] = G
    return out


T.grids = grids
def pieces(): return [f for f in V.FURNITURE if "door" not in f["name"] and F1 <= f["box"][4] < F1 + 1 and f["box"][5] < F1 + 3 and f["box"][2] > 0 and f["box"][5] - f["box"][4] > .1]


def clues(D, soft, table):
    """things_fit.clues without the old blobs, upstairs."""
    L.TRIPS, P.GAP = [], 99.0; GR = {s: grids(soft, s, D) for s in T.SIDES}; out = []; T.FTH = 15.0; DT = {}
    for s in T.SIDES:
        f = f"{soft}/spray_{v}_h_{s}upfoot_cf0.3_rep.bin"
        if os.path.exists(f): d = np.fromfile(f, np.float32).reshape(-1, 5); DT[s] = L.undo(d, s, D)
    for f in T.faces(soft, D, 15.0, 0.4, table):
        b, s, o = f["box"], f["side"], f["own"]; a0, b0 = (b[0], b[1]) if s == "back" else (b[2], b[3]); m = D["x" if s == "back" else "y"]; h = P.along(s, m) if len(m) else np.zeros((0, 2)); mid = (a0 + b0) / 2
        w = np.unique(np.round(h[np.abs(h[:, 0] - mid) < .3, 1], 1)); w = w[np.r_[True, np.diff(w) > .25]] if len(w) else w; d = DT[s]; k = (d[:, 0] > a0) & (d[:, 0] < b0) & (np.abs(d[:, 1] - o) < .1); c = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2); two = 0
        g = [G[int(a0 / .1):int(b0 / .1) + 1, max(int(o / .05) - 1, 0):int(o / .05) + 2].any(1).mean() for G in GR[s].values()]
        for q in T.SIDES:
            if q == s or GR[q] is None: continue
            al, ac = (c[0], c[1]) if q == "back" else (c[1], c[0]); own = (A.DEPTH - ac) if q == "back" else (A.W - ac if q == "east" else ac)
            e = [G[max(int((al - .4) / .1), 0):int((al + .4) / .1) + 1, max(int((own - .5) / .05), 0):int((own + .5) / .05)] for G in GR[q].values()]; two = max(two, float(np.mean([x.any(1).mean() if x.size else 0 for x in e])))
        gx = min([abs(o - q) for q in w] + [9]); x = [float(np.log(f["ev"])), float(np.median(d[k, 3])) if k.any() else 0, o, b0 - a0, float((w > o + .3).any()), float((w < o - .3).sum()), float(np.min(g)), 0.0, two, float(gx < .9)]
        out.append(dict(box=b, side=s, ev=f["ev"], x=x, score=round(float(1 / (1 + np.exp(-(W["w"][0] + ((np.array(x) - W["mu"]) / W["sd"]) @ np.array(W["w"][1:]))))), 3)))
    return out


if __name__ == "__main__":
    if sys.argv[1] == "share":
        for s in T.SIDES:
            G = grids(sys.argv[2], s, None)
            if G: np.savez(f"{sys.argv[3]}/{v}_{s}.npz", **{k: g.mean(0) for k, g in G.items()})
    else:
        import up4 as U
        Z = np.load(f"{sys.argv[2]}/{v}.npz"); D = {k: Z[k] for k in ("x", "y")}; F = pieces(); near = lambda x, y, b: float(np.hypot(max(b[0] - x, x - b[1], 0), max(b[2] - y, y - b[3], 0)))
        B = clues(D, sys.argv[3], U.table(sys.argv[4], skip=v))
        for f in B:
            b = f["box"]; c = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2); f["hit"] = [q["name"] for q in F if near(*c, q["box"]) < .4]; f["luck"] = float(np.mean([any(near(*z, q["box"]) < .4 for q in F) for z in ((A.W - c[0], c[1]), (c[0], A.DEPTH - c[1]), (A.W - c[0], A.DEPTH - c[1]))]))
        print(json.dumps(dict(status="simulated", villa=v, pieces=[q["name"] for q in F], faces=B)))
