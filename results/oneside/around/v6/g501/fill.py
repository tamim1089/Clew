import numpy as np, json
z = np.load("data/err/v6b/cache/G501.npz"); m = json.loads(str(z["meta"])); W, D = m["W"], m["DEPTH"]; G = m["GAPS"]; NB = {"east": 4.85, "back": 6.34}; DIST = m["DIST"]; DX, DY = .1, .05
across = dict(west=lambda t: t, east=lambda t: W - t, front=lambda t: t, back=lambda t: D - t); KS = dict(front=("boom", "frontfoot"), west=("west", "westlow", "westfoot"), east=("east", "eastlow", "eastfoot"), back=("back", "backlow", "backfoot"))
def grids(s):
    w, dep = (W, D) if s in ("front", "back") else (D, W); nx, ny = int(w / DX), int(dep / DY); out = {}
    for k in KS[s]:
        if "m_" + k not in z.files: continue
        d = z["m_" + k]
        for a in np.unique(np.round(d[:, 2], 2)):
            q = d[np.round(d[:, 2], 2) == a]; g = np.zeros((nx, ny), bool); i = (q[:, 0] / DX).astype(int).clip(0, nx - 1); j = np.floor(q[:, 1] / DY).astype(int)
            for o in (-1, 0, 1): ok = (j + o >= 0) & (j + o < ny); g[i[ok], (j + o)[ok]] = True
            out.setdefault(round(float(a), 2), np.zeros((nx, ny), bool)); out[round(float(a), 2)] |= g
    return dict(sorted(out.items()))
fam_tot = {}; allE = []
for s in ("front", "west", "east", "back"):
    g = grids(s); ax = "x" if s in ("front", "back") else "y"; hs = list(g); ny = next(iter(g.values())).shape[1]; nx = next(iter(g.values())).shape[0]; y = (np.arange(ny) + .5) * DY
    walls = sorted((across[s](t), sp) for t, sp in m["T"][ax]); print(f"\n{s}: antenna heights {hs}"); near = np.zeros((nx, ny), bool)
    for d, sp in walls:
        on = np.zeros(nx, bool); p = (np.arange(nx) + .5) * DX
        for a, b in sp: on |= (p >= a) & (p <= b)
        n = np.array([sum(e < d - .3 and any(a <= q <= b for a, b in sq) for e, sq in walls) for q in p])                       # walls crossed on the way, each 0.087 m
        j = np.round((d + .087 * n) / DY - .5).astype(int); r = []
        for h in hs: r.append(np.mean([g[h][i, max(j[i] - 3, 0):j[i] + 4].any() for i in np.flatnonzero(on)]))
        for i in np.flatnonzero(on): near[i, max(j[i] - 6, 0):j[i] + 7] = True
        print(f"  true wall {d:5.2f} m, {on.sum() * DX:4.1f} m long: per height", " ".join("%.2f" % q for q in r), "| mean %.2f" % np.mean(r))
    M = np.mean([np.array([q[:, max(j - 3, 0):j + 4].any(1) for j in range(ny)]).T for q in g.values()], 0); lim = int(9 / DY); E = np.where(near, np.nan, M); prof = np.nanmean(E, 0)          # same 0.35 m window as for the true walls
    per = [np.nanmean(np.where(near, np.nan, np.array([q[:, max(j - 3, 0):j + 4].any(1) for j in range(ny)]).T)[:, 10:lim]) for q in g.values()]
    print("  empty depths 0.5 to 9 m, same window: per height", " ".join("%.2f" % q for q in per), "| mean %.2f; by depth band 0.5-2 %.2f, 2-4 %.2f, 4-6.5 %.2f, 6.5-9 %.2f" % (np.mean(per), *[np.nanmean(prof[int(a / DY):int(b / DY)]) for a, b in ((.5, 2), (2, 4), (4, 6.5), (6.5, 9))]))
    e, gp = G[s] - DIST - .17, G[s] - .17; base = [e, gp, e + gp + .0, 2 * gp, 2 * gp + e]; lad = (.30, .55, .85); td = [d for d, _ in walls]
    F = {"garden wall copies": base, "layers behind the outer wall": lad, "layers behind the copies": [b + l for b in base for l in lad], "copy of an inner wall by the garden wall": [d + b for d in td for b in (e, gp)], "layers behind an inner wall": [d + l for d in td for l in lad], "double of an inner wall": [2 * d + .17 for d in td], "neighbour house": [NB[s] - k * DIST - .17 for k in (0, 1, 2)] if s in NB else [], "layers behind the neighbour copies": [NB[s] - k * DIST - .17 + l for k in (0, 1, 2) for l in lad] if s in NB else []}
    raw = np.mean([q for q in g.values()], 0); full = np.nanmean(np.where(near, np.nan, raw), 0); k = np.arange(10, lim); w = np.nan_to_num(full[k]); used = np.zeros(len(k), bool); line = []
    for n, q in F.items(): c = np.any([np.abs(y[k] - v) <= .1 for v in q] or [np.zeros(len(k), bool)], 0); new = c & ~used; used |= c; line.append((n, w[c].sum() / w.sum(), c.mean())); fam_tot.setdefault(n, []).append(line[-1][1:])
    line.append(("any of these", w[used].sum() / w.sum(), used.mean())); fam_tot.setdefault("any of these", []).append(line[-1][1:]); print("  share of the empty marks within 0.1 m (share of depth it covers = chance):", "; ".join("%s %.2f (%.2f)" % q for q in line)); pk = [i for i in k if full[i] >= .6 and full[i] == np.nanmax(full[max(i - 4, 0):i + 5])]; print("  full empty depths:", [(round(float(y[i]), 2), round(float(full[i]), 2), "explained" if used[i - 10] else "NOT explained") for i in pk])
    if s in NB:
        print("  neighbour at", NB[s], "m:", "; ".join(f"expected {v:.2f}, strongest within 0.2 m at {y[a + int(np.nanargmax(np.nan_to_num(full[a:b])))]:.2f} with share {np.nanmax(full[a:b]):.2f}, median of 0.6 m around {np.nanmedian(full[max(a - 8, 0):b + 8]):.2f}" for v in F["neighbour house"] for a, b in [(int((v - .2) / DY), int((v + .2) / DY) + 1)]))
print("\nmean of four sides, share of empty marks (chance):", "; ".join(f"{n} {np.mean([q[0] for q in v]):.2f} ({np.mean([q[1] for q in v]):.2f})" for n, v in fam_tot.items()))
