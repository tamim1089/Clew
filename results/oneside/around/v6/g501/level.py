import numpy as np, json, sys
src = dict(front=("boom",), west=("west",), east=("east",), back=("back",)); DX, DY = .5, .05
def run(f, name):
    z = np.load(f); m = json.loads(str(z["meta"])); W, D = m["W"], m["DEPTH"]; across = dict(west=lambda t: t, east=lambda t: W - t, front=lambda t: t, back=lambda t: D - t); P = {"share": [], "level": []}; first = []
    for s, ks in src.items():
        if "m_" + ks[0] not in z.files: continue
        d = z["m_" + ks[0]]; w, dep = (W, D) if s in ("front", "back") else (D, W); nx, ny = int(w / DX), int(dep / DY); hs = np.unique(np.round(d[:, 2], 2)); A = np.zeros((len(hs), nx, ny)); L = np.full((len(hs), nx, ny), np.nan)
        for h, a in enumerate(hs):
            q = d[np.round(d[:, 2], 2) == a]; i = (q[:, 0] / DX).astype(int).clip(0, nx - 1); j = np.floor(q[:, 1] / DY).astype(int).clip(0, ny - 1); np.add.at(A[h], (i, j), 1); lv = np.full((nx, ny), -np.inf); np.maximum.at(lv, (i, j), q[:, 3]); L[h] = np.where(np.isinf(lv), np.nan, lv)
        if s == "front" or s == "west": print(f"  {name} {s} level column: 5, 50, 95 % points", np.round(np.nanpercentile(d[:, 3], [5, 50, 95]), 2))
        ax = "x" if s in ("front", "back") else "y"; walls = [(across[s](t), sp) for t, sp in m["T"][ax]]; lo = np.nanmin(L)
        sh = np.array([[(A[:, i, max(j - 2, 0):j + 3].sum(1) > 0).mean() for j in range(ny)] for i in range(nx)]); lev = np.array([[np.mean(np.nan_to_num(np.nanmax(np.c_[L[:, i, max(j - 2, 0):j + 3], np.full(len(hs), lo)], 1), nan=lo)) for j in range(ny)] for i in range(nx)])
        lev = lev - np.median(lev, 0)[None] * 0
        for i in range(nx):
            p = (i + .5) * DX; T = sorted(e + .087 * n for n, e in enumerate(sorted(e for e, sp in walls if any(a <= p <= b for a, b in sp))))
            for j in range(int(.7 / DY), min(int(9 / DY), ny)):
                y = (j + .5) * DY; g = min([abs(y - t) for t in T] or [9]); c = 1 if g <= .05 else 0 if g > .35 else -1
                if c >= 0: P["share"].append((c, y, sh[i, j])); P["level"].append((c, y, lev[i, j])); first.append(bool(T) and y <= T[0] + .1)
    first = np.array(first)
    for k in P:
        q = np.array(P[k]); out = []
        for n, sel in (("all", slice(None)), ("walls behind another wall", None)):
            a = q if n == "all" else q[(q[:, 0] == 0) | ~first]; u = []
            for lo_ in np.arange(.7, 9, .5):                                                       # compared only at the same depth
                b = a[(a[:, 1] >= lo_) & (a[:, 1] < lo_ + .5)]; t, e = b[b[:, 0] == 1, 2], b[b[:, 0] == 0, 2]
                if len(t) and len(e): u.append((len(t), np.mean([(e < x).mean() + .5 * (e == x).mean() for x in t]), np.mean([(e >= x).mean() < .01 for x in t])))
            u = np.array(u); wgt = u[:, 0] / u[:, 0].sum(); out.append(f"{n}: beats an empty place {(wgt * u[:, 1]).sum():.2f}, over 99 % of the empty places {(wgt * u[:, 2]).sum():.2f}")
        print(f"  {name} {k:5s} |", " | ".join(out))
run("data/err/v6b/cache/G501.npz", "G501")
for v in ("G303", "G302", "G47", "G118"): run(f"data/err/v4/cache/{v}.npz", v + " (old edges)")
