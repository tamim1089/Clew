"""Ground floor walls judged by a learned score (simulated). Every 0.5 m piece of every possible line gets a chance of being a wall, from all sides and heights; a second pass sees the first pass's chances along the same line, at the crossing walls and at the depths where a copy would come from.
All numbers are for villas left out of the fit (groups of 5), also inside the second pass.
Usage: python lines4_learn.py <cache folder> <out folder> <group number>     fits without that group, saves <out>/group<n>.npz
       python lines4_learn.py <cache folder> <out folder> table              all groups together: curves, close walls, per villa"""
import os, sys, json
from concurrent.futures import ProcessPoolExecutor
import numpy as np, lines4 as Q
from scipy.ndimage import uniform_filter1d as uf, maximum_filter1d as mf
DX, DY, ST = Q.DX, Q.DY, 5                                                             # ST steps of 0.1 m = one piece
O = dict(Q.BASE, front=1, foot=1., p1=(.5,)); GROUPS = ((0, 1), (1.9, 2.4), (2.4, 3)); SIDES = dict(x=("front", "back"), y=("west", "east")); OFF = .17                       # OFF m: the marks sit this much nearer than the simple sum, seen on the front and back of G501


class Villa(Q.Villa):
    """As lines4.Villa, but a kept grid is enough; the soft map file itself may be missing."""
    def __init__(s, v, cache):
        z = np.load(f"{cache}/{v}.npz"); s.m = json.loads(str(z["meta"])); s.v = v; s.W, s.DEPTH, s.DIST, s.C, s.GAP = (s.m[k] for k in ("W", "DEPTH", "DIST", "C", "GAP")); s.T = s.m["T"]; s.D0 = dict(x=z["x0"], y=z["y0"]); s.D3 = dict(x=z["x3"], y=z["y3"]); s.G = {}
        for side, ks in Q.KINDS.items():
            g = {}
            for k in ks:
                c, f = f"{cache}/grid_{v}_{k}.npz", f"{Q.SOFT}/spray_{v}_h_{k}_cf0.3_rep.bin"
                if not os.path.exists(c):
                    if not os.path.exists(f): continue
                    np.savez_compressed(c, **{f"{a:.2f}": x for a, x in s.grid(np.fromfile(f, np.float32).reshape(-1, 5), side).items()})
                with np.load(c) as q: g.update({float(a): q[a] for a in q.files})
            if g: s.G[side] = g


def garden(V, side):
    """(first, second, third) depth inside the house where the outer wall shows again by way of the garden wall. The echo passes the garden wall behind the radar: GAP - DIST deeper, less OFF; bounce between house and garden wall: GAP; both: the sum. The distance to the garden wall is measured on site, from the radar's own echo behind it."""
    g = V.m.get("GAPS", {}).get(side, 2.0); e = g - V.DIST; return e - OFF, g - OFF, g + e - OFF


def turn(V, side, M, fill=np.nan):
    """Map by own depth -> map by house coordinate."""
    ny = M.shape[1]; at = V.across(side, (np.arange(ny) + .5) * DY); j = np.floor(at / DY + 1e-6).astype(int); F = np.full_like(M, fill); ok = (j >= 0) & (j < ny); F[:, j[ok]] = M[:, ok]; return F


def shift(M, k):
    """Value at own depth index k(j) for every j, nan outside."""
    k = np.round(k).astype(int); ok = (k >= 0) & (k < M.shape[1]); F = np.full_like(M, np.nan); F[:, ok] = M[:, k[ok]]; return F


def ghost(V, per):
    """Best evidence of something at a fixed height (floor corner, ceiling panel) that would show at this depth, on 1.5 m pieces."""
    z = np.array(sorted(per)); S = np.array([uf(per[q], 15, 0) for q in z]); n, nx, ny = S.shape; g = np.full((nx, ny), -9., np.float32)
    for h in Q.HTS:
        for y in np.arange(.3, ny * DY, DY):
            d = np.hypot(V.DIST + y, z - h) - V.DIST; k = np.floor(d / DY).astype(int); ok = k < ny; j = int(np.median(k[z > 1.9]) if (z > 1.9).any() else np.median(k))
            if j < ny and ok.any(): g[:, j] = np.maximum(g[:, j], S[np.flatnonzero(ok), :, k[ok]].sum(0))
    return g


def first(V, tab):
    """{axis: (features (piece, across, n), label (piece, across): 1 wall, 0 none, -1 too near to say)}"""
    Es, per = Q.evidence(V, tab, O); out = {}
    for ax, pq in SIDES.items():
        F = []; w, D = V.size(pq[0]); nx, ny = int(np.ceil(w / DX)), int(np.ceil(D / DY)); at = (np.arange(ny) + .5) * DY; cen = np.arange(ST // 2, nx, ST); N = np.full((nx, ny), np.nan, np.float32); both = np.zeros((nx, ny), np.float32)
        for s in pq:
            if s not in Es: F += [N] * 26; continue
            e1, g1, h1 = garden(V, s)
            E = Es[s][0].astype(np.float32); M = mf(E, 3, axis=1); own = np.arange(ny); y = (own + .5) * DY; H = lambda lo, hi, T: sum([T[a] for a in T if lo <= a < hi] or [np.zeros((nx, ny))]).astype(np.float32)
            L = [mf(H(lo, hi, per[s]), 3, axis=1) for lo, hi in GROUPS]; R = np.mean([V.G[s][a] for a in per[s]], 0).astype(np.float32); dull = np.mean([q == 0 for q in per[s].values()], 0).astype(np.float32); m15 = uf(M, 15, axis=0); side_max = np.fmax(shift(mf(uf(E, 15, axis=0), 7, axis=1), own - 8), shift(mf(uf(E, 15, axis=0), 7, axis=1), own + 8))
            f = [uf(M, 5, axis=0), m15, uf(M, 41, axis=0), *[uf(q, 15, axis=0) for q in L], uf(R, 15, axis=0), np.repeat(R.mean(0)[None], nx, 0), dull, m15 - side_max, uf(E, 15, axis=0), ghost(V, per[s])]
            f += [shift(mf(m15, 5, axis=1), k) for k in (own - (g1 + OFF) / DY, (y + V.C) / 2 / DY, y / 2 / DY, own + 37, own - 37)]                           # where the source of a copy would stand
            f += [np.repeat(y[None].astype(np.float32), nx, 0), uf(mf(H(0, 1, {a: g.astype(np.float32) for a, g in V.G[s].items()}), 3, axis=1), 15, axis=0), np.cumsum(np.maximum(m15, 0), 1), mf(m15, 11, axis=0)]
            f += [shift(mf(m15, 5, axis=1), own - (e1 + OFF) / DY), *[np.repeat((y - q)[None].astype(np.float32), nx, 0) for q in (e1, g1, h1)], np.repeat(np.min([np.abs(y - q) for q in (e1, g1, h1)], 0)[None].astype(np.float32), nx, 0)]
            f = [turn(V, s, np.asarray(q, np.float32)) for q in f]; both += np.nan_to_num(f[1]); F += f
        q = V.D0[ax]; K = np.zeros((nx, ny), np.float32)
        if len(q): i, j = (q[:, 0] / DX).astype(int).clip(0, nx - 1), (q[:, 1] / DY).astype(int).clip(0, ny - 1); np.add.at(K, (i, j), 1)
        K = uf(K, 5, axis=1); F += [uf(K, 5, axis=0), uf(K, 21, axis=0), both, both - mf(both, 25, axis=1), np.repeat(at[None].astype(np.float32), nx, 0), np.repeat((np.minimum(np.arange(nx), nx - 1 - np.arange(nx)) * DX)[:, None].astype(np.float32), ny, 1), np.full((nx, ny), D, np.float32)]
        X = np.stack([q[cen] for q in F], -1).astype(np.float32); Yy = np.zeros(X.shape[:2], np.int8); p = (cen + .5) * DX
        for t, seg in V.T[ax]:
            on = np.zeros(len(p), bool)
            for a, b in seg: on |= (p > a) & (p < b)
            d = np.abs(at - t); near = np.zeros(len(p), bool)
            for a, b in seg: near |= (p > a - .3) & (p < b + .3)
            Yy[np.ix_(near, d <= .35)] = np.where(Yy[np.ix_(near, d <= .35)] == 1, 1, -1); Yy[np.ix_(on, d <= .15)] = 1
        Yy[:, (at < .5) | (at > D - .5)] = -1; out[ax] = (X, Yy)
    return out


def second(V, X, P):
    """Features of the first pass plus the first pass's chances around each piece. P: {axis: (piece, across)}."""
    out = {}
    for ax, pq in SIDES.items():
        p = P[ax].astype(np.float32); r = P["y" if ax == "x" else "x"].astype(np.float32); n, ny = p.shape; m = mf(p, 5, axis=1); y = np.arange(ny); L = np.log(p.clip(1e-3, .999) / (1 - p.clip(1e-3, .999))); Lm = mf(L, 5, axis=1)
        F = [p, m, L, *[uf(Lm, k, axis=0) for k in (3, 7, 13)], np.repeat(m.mean(0)[None], n, 0), np.repeat((m > .5).mean(0)[None], n, 0), p - mf(p, 41, axis=1), np.repeat(m.mean(0)[None], n, 0) - mf(np.repeat(m.mean(0)[None], n, 0), 41, axis=1)]
        for s in pq:
            own = V.across(s, (y + .5) * DY); F += [shift(mf(uf(m, 3, axis=0), 5, axis=1), V.across(s, o) / DY - .5) for g in (garden(V, s),) for o in (own - g[1] - OFF, (own + V.C) / 2, own / 2, own + g[1] + OFF, own - g[0] - OFF)]
        cross = np.zeros((n, ny), np.float32); c = mf(r, 5, axis=1)                                                                                       # crossing walls: chance of a wall of the other axis at this step, near this depth
        for i in range(n):
            j = slice(max(int(i * ST * DX / DY) - 2, 0), int((i + 1) * ST * DX / DY) + 3); q = c[:, j].max(1) if c[:, j].size else np.zeros(len(c)); cross[i] = mf(q, 3)[(np.arange(ny) * DY / (ST * DX)).astype(int).clip(0, len(q) - 1)]
        F += [cross]
        lo, hi = np.zeros_like(p), np.zeros_like(p); el, eh = np.ones_like(p), np.ones_like(p)                                                          # mean chance and end strength of the stretch between the crossing walls, to either side
        for d, A, Z in ((1, lo, el), (-1, hi, eh)):
            tot = np.zeros(ny); cnt = np.zeros(ny); end = np.ones(ny)
            for i in range(n)[::d]:
                new = cross[i] > .5; tot = np.where(new, 0, tot) + Lm[i]; cnt = np.where(new, 0, cnt) + 1; end = np.where(new, cross[i], end * 1); A[i] = tot / cnt; Z[i] = cnt
        F += [lo, hi, el, eh]; out[ax] = np.concatenate([X[ax][0], np.stack(F, -1)], -1)
    return out


def model(X, Yy, seed=0):
    """A quarter of the empty places, each counted four times: the same balance, about a third of the work."""
    from sklearn.ensemble import HistGradientBoostingClassifier as H
    k = (Yy == 1) | (Yy == 0) & (np.random.default_rng(seed).random(len(Yy)) < .25); return H(max_iter=250, learning_rate=.06, max_leaf_nodes=24, min_samples_leaf=40, l2_regularization=5., max_features=.4, early_stopping=False, random_state=seed).fit(X[k], Yy[k], sample_weight=np.where(Yy[k] == 1, 1., 4.))


def flat(D, L): return np.concatenate([D[v][a][0].reshape(-1, D[v][a][0].shape[-1]) for v in L for a in "xy"]), np.concatenate([D[v][a][1].ravel() for v in L for a in "xy"])


def guess(m, X): return {a: m.predict_proba(q.reshape(-1, q.shape[-1]))[:, 1].reshape(q.shape[:2]) for a, q in X.items()}


def dip(p, j, k):
    """Per piece: is there a clear dip of the chance between columns j and k? Without one the two are the same wall."""
    lo, hi = min(j, k), max(j, k); return p[:, lo:hi + 1].min(1) < .5 * np.minimum(p[:, max(j - 1, 0):j + 2].max(1), p[:, max(k - 1, 0):k + 2].max(1))


def draw(V, P, thr, gap=.55, far=.7):
    """Chances to walls: strongest line first, its pieces over thr. Nothing else within gap m (the score cannot tell nearer walls apart, and the smallest closet is 0.6 m), and up to far m only where the chance dips in between."""
    R = dict(x=[], y=[])
    for ax in "xy":
        p = mf(P[ax], 5, axis=1); L = np.where(p > thr, np.log(p.clip(1e-4, .9999) / (1 - p.clip(1e-4, .9999))) + 10, 0); free = np.ones_like(p, bool); g, h = round(gap / DY), round(far / DY); w = P[ax]; mid = uf(w, 7, axis=1)
        for _ in range(60):
            S = np.where(free & (p > thr), L, 0); n = np.zeros_like(S); m = np.zeros_like(S); run, r2 = np.zeros(S.shape[1]), np.zeros(S.shape[1])
            for i in range(len(S)): run = np.where(S[i] > 0, run + S[i], 0); r2 = np.where(S[i] > 0, r2 + mid[i], 0); n[i], m[i] = run, r2
            i, j = np.unravel_index(np.argmax(np.where(n > 0, n + 5 * m, 0)), n.shape)                                              # among equal columns the middle one
            if n[i, j] <= 0: break
            a = i
            while a > 0 and S[a - 1, j] > 0: a -= 1
            c = w[a:i + 1, max(j - 3, 0):j + 4].sum(0); at = (max(j - 3, 0) + float((c * np.arange(len(c))).sum() / max(c.sum(), 1e-9)) + .5) * DY; R[ax].append([at, a * ST * DX, min((i + 1) * ST * DX, V.size(SIDES[ax][0])[0]), int((i - a + 1) * 10)])
            for k in range(max(j - h, 0), min(j + h + 1, S.shape[1])): free[a:i + 1, k] &= (abs(k - j) > g) & dip(w[a:i + 1], j, k)
    return R


def curve(Vs, P, name, out=None, thr=(.05, .1, .2, .3, .4, .5, .6, .7, .8, .85, .9, .93, .95, .97, .98, .99, .995)):
    B = {}
    for t in thr:
        s = {v: Q.Y.score(draw(Vs[v], P[v], t), Vs[v].T) for v in P}; a = np.array(list(s.values())); B[t] = s; print(f"{name} chance over {t}: shown {a[:, 0].sum() / a[:, 1].sum():.3f}  wrong {a[:, 3].sum():.1f} of {a[:, 2].sum():.0f} m ({a[:, 3].sum() / max(a[:, 2].sum(), 1e-9):.4f})  worst villa {max(s, key=lambda v: s[v][3])} {a[:, 3].max():.1f} m", flush=True)
    return B


def load(a): v, cache, tab = a; V = Villa(v, cache); return v, first(V, tab)


if __name__ == "__main__":
    import lines4_close as C, time
    cache, out, what = sys.argv[1:4]; os.makedirs(out, exist_ok=True); names = sorted({f[:-4] for f in os.listdir(cache) if f[0] == "G"}, key=lambda v: int(v[1:])); Vs = {v: Villa(v, cache) for v in names}; folds = [names[i:i + 5] for i in range(0, len(names), 5)]
    if what != "table":
        f = folds[int(what)]; tr = [v for v in names if v not in f]; t0 = time.time(); T = Q.shares([Vs[v] for v in tr])                         # the left-out group gives nothing, not even to the background
        with ProcessPoolExecutor(int(os.environ.get("OMP_NUM_THREADS", 4))) as ex: D = dict(ex.map(load, [(v, cache, Q.table(T, v)) for v in names]))
        say = lambda *a: print(f"{time.time() - t0:.0f} s", *a, flush=True); say("features ready, left out", f); m = model(*flat(D, tr)); q = {v: guess(m, {a: D[v][a][0] for a in "xy"}) for v in f}; inner = {}; say("pass 1")
        for k in range(5): te = tr[k::5]; mk = model(*flat(D, [v for v in tr if v not in te]), seed=k); inner.update({v: guess(mk, {a: D[v][a][0] for a in "xy"}) for v in te})
        S = {v: {a: (x, D[v][a][1]) for a, x in second(Vs[v], D[v], inner[v]).items()} for v in tr}; m2 = [model(*flat(S, tr), seed=k) for k in range(3)]; P = {}
        for v in f:
            g = [guess(k, second(Vs[v], D[v], q[v])) for k in m2]
            for a in "xy": P[f"{v}_{a}_1"] = q[v][a].astype(np.float32); P[f"{v}_{a}_2"] = np.mean([h[a] for h in g], 0).astype(np.float32)
        np.savez_compressed(f"{out}/group{what}.npz", **P); say("saved"); sys.exit()
    P = {}
    for i, f in enumerate(folds):
        if not os.path.exists(f"{out}/group{i}.npz"): print("MISSING group", i, f); continue
        with np.load(f"{out}/group{i}.npz") as z: assert {k.split("_")[0] for k in z.files} == set(f), "groups do not match the villas in the cache folder"; P.update({k: z[k] for k in z.files})
    np.savez_compressed(out + "/chances.npz", **P); names = [v for v in names if f"{v}_x_1" in P]
    for n in "12":
        p = {v: {a: P[f"{v}_{a}_{n}"] for a in "xy"} for v in names}; B = curve(Vs, p, "pass " + n); ok = [t for t in B if sum(s[3] for s in B[t].values()) <= .01 * sum(s[2] for s in B[t].values())]; t = min(ok) if ok else max(B); print(f"pass {n}, chance over {t}: drawn twice {sum(C.twice(draw(Vs[v], p[v], t)) for v in names):.1f} m,", C.text([C.parts(draw(Vs[v], p[v], t), Vs[v].T, Vs[v].W, Vs[v].DEPTH) for v in names])); json.dump({str(t): s for t, s in B.items()}, open(f"{out}/curve{n}.json", "w"))
        if n == "2": [print(v, "shown %.2f of %.1f m, drawn %.1f, wrong %.1f" % (s[0] / s[1], s[1], s[2], s[3])) for v, s in B[t].items()]
