"""Furniture as front faces: the line evidence of lines.py on the soft foot-height maps (0.35, 0.5 and 0.65 m), with short stretches allowed and the found walls and their copies taken out. Simulated.
A face only says "something hard starts here, this wide". Its depth into the room is not seen and is drawn as DEEP. It has no name.
Usage: VILLA=G41 HARD=1 python things.py <street maps> <strict maps> <soft maps>    one JSON line; "share <folder>" as 4th and 5th argument writes the background share of this villa's foot scans"""
import os, sys, json
import numpy as np, lines as L, furniture as FU
P, A = L.P, L.A; SIDES = ("west", "east", "back"); DEEP = float(os.environ.get("DEEP", 0.5)); FTH = float(os.environ.get("FTH", 25)); FLEAST = float(os.environ.get("FLEAST", 0.5)); FMAX = float(os.environ.get("FMAX", 3.0)); WALLGAP = float(os.environ.get("WALLGAP", 0.3)); FBACK = os.path.join(os.path.dirname(L.BACK), "background_foot.npz")


def grids(folder, s, D0):
    f = f"{folder}/spray_{os.environ['VILLA']}_h_{s}foot_cf0.3_rep.bin"
    if not os.path.exists(f): return None
    d = np.fromfile(f, np.float32).reshape(-1, 5); w, D = (A.W, A.DEPTH) if s == "back" else (A.DEPTH, A.W); d = d[(d[:, 0] > 0) & (d[:, 0] < w) & (d[:, 1] > .3) & (d[:, 1] < D - .3)]; e = L.undo(d, s, D0); z = np.round(d[:, 2], 2); nx, ny = int(np.ceil(w / L.DX)), int(np.ceil(D / L.DY)); out = {}
    for a in np.unique(z):
        k = z == a; G = np.zeros((nx, ny), bool); i, j = (e[k, 0] / L.DX).astype(int).clip(0, nx - 1), np.floor(e[k, 1] / L.DY).astype(int)
        for q in (-1, 0, 1): ok = (j + q >= 0) & (j + q < ny); G[i[ok], (j + q)[ok]] = True
        out[f"{a:.2f}"] = G
    return out


def faces(folder, D0, th=None, least=None, table=None):
    """Front faces [side, own depth, from, to, evidence] and their boxes in house coordinates."""
    T = np.load(FBACK) if table is None and os.path.exists(FBACK) else (table or {}); out = []; th = th or FTH; least = least or FLEAST
    for s in SIDES:
        Gs = grids(folder, s, D0)
        if Gs is None: continue
        E = 0; D = A.DEPTH if s == "back" else A.W
        for a, G in Gs.items():
            ny = G.shape[1]; y = np.arange(ny); share = G.mean(0); p0 = np.array([np.median(share[(np.abs(y - c) * L.DY > .15) & (np.abs(y - c) * L.DY < 1.2)]) for c in y]).clip(.03, .45); b = np.zeros(ny)
            if a in (T.files if hasattr(T, "files") else T): b[:min(ny, 220)] = T[a][:ny]
            p0 = np.maximum(p0, b); dull = p0 > L.DULL; p0 = np.minimum(p0, .8); p1 = np.maximum(.5, p0 + .15); e = np.where(G, np.log(p1 / p0), np.log((1 - p1) / (1 - p0))); e[:, dull] = 0; E = E + e
        own = (np.arange(E.shape[1]) + .5) * L.DY; E[:, (own < .5) | (own > D - .5)] = 0; ax = "x" if s == "back" else "y"; m = P.along(s, D0[ax]) if len(D0[ax]) else np.zeros((0, 2)); X = (np.arange(E.shape[0]) + .5) * L.DX; known = []
        for v in np.unique(np.round(m[:, 1], 1)):
            k = np.abs(m[:, 1] - v) < .08
            if k.sum() * P.XB > 1: known.append((1e9, float(np.median(m[k, 1])), int(m[k, 0].min() / L.DX), int(m[k, 0].max() / L.DX) + 1))
        for i, x in enumerate(X):                                                    # the walls themselves, and what stands within WALLGAP of their far side
            for q in m[np.abs(m[:, 0] - x) < .15, 1]: E[i, np.abs(own - q) < WALLGAP] = -3
        for w, o, p, q in known:                                                     # copies of known walls
            for c in (o + P.GAP, o + L.REVG, 2 * o, 2 * o - P.C): E[max(p, 0):q, np.abs(own - c) < .12] = np.minimum(E[max(p, 0):q, np.abs(own - c) < .12], 0)
        S = []
        for v, j, a, b in L.stretches(E, th):
            if least <= (b - a) * L.DX <= FMAX: S.append((v, own[j], a * L.DX, b * L.DX))
        for v, o, a, b in S:
            if any(w >= v and p < o - .3 and min(abs(o - p - P.GAP), abs(o - 2 * p), abs(o - 2 * p + P.C)) < .12 and min(b, d) - max(a, c) > .5 * (b - a) for w, p, c, d in S): continue
            h = P.along(s, np.array([[a, o], [b, min(o + DEEP, D - .15)]])); (u0, u1), (c0, c1) = sorted(h[:, 0]), sorted(h[:, 1]); out.append(dict(side=s, own=round(float(o), 2), ev=round(float(v), 1), box=[round(float(q), 2) for q in ((u0, u1, c0, c1) if s == "back" else (c0, c1, u0, u1))]))
    out.sort(key=lambda f: -f["ev"]); keep = []
    for f in out:                                                                    # the same piece from two sides, or two depths of one piece: keep the stronger face
        b = f["box"]
        if not any(min(b[1], k["box"][1]) - max(b[0], k["box"][0]) > 0 and min(b[3], k["box"][3]) - max(b[2], k["box"][2]) > 0 for k in keep): keep.append(f)
    return keep


L.REVG = P.GAP - 0.1
if __name__ == "__main__":
    D = L.plan(*sys.argv[1:4], L.TH, 0); v = os.environ["VILLA"]
    if len(sys.argv) > 5:
        for s in SIDES:
            G = grids(sys.argv[3], s, D)
            if G: np.savez(f"{sys.argv[5]}/{v}{s}.npz", **{k: g.mean(0) for k, g in G.items()})
        sys.exit()
    for th in [float(t) for t in os.environ.get("FTHS", "15,25,40,60,90").split(",")]:
        for le in [float(t) for t in os.environ.get("FLS", "0.5").split(",")]: B = faces(sys.argv[3], D, th, le); r = FU.score(B); print(json.dumps(dict(status="simulated", villa=v, th=th, least=le, **r, B=B)))
