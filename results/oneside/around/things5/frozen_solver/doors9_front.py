"""Second version of the wall solver that uses only walking places in front. Each 0.1 m strip is solved from the pairs whose middle lies within REACH = 0.4 m of it; the score reads strips at least 0.1 m inside a doorway, so no place more than 0.3 m beside the doorway is used for them. Everything else (row weights, layers, score, marks) is the frozen doors6_wall.py, unchanged. Simulated.
  python doors9_front.py score <scan folder> <out.json>    frozen scorer with this solver (VILLA, JOINT=1)
  python doors9_front.py share <scan folder>               how much of each doorway's strips comes from places in front and beside, frozen solver
  python doors9_front.py test                              computed wall, both solvers"""
import os, sys, runpy
import numpy as np, doors6_solve as S
C0 = S.C0; REACH = .4; NEAR = 1.2; FROZEN = S.joint


def parts(rows, d, u, late, eps, t, layers, basis, weights, pick):
    """Sums of the frozen joint() kept apart for groups of pairs: pick(mid) -> group number per pair, -1 = left out. Returns {group: (A, b)}, n."""
    n = len(u); late = np.zeros(n) + late; q = np.arange(u[0], u[-1] + basis, basis); B = np.clip(1 - np.abs(u[:, None] - q) / basis, 0, None); N = n + len(layers) * len(q); out = {}
    for i, (H, tx, rx, f, dz) in enumerate(rows):
        wt = 1. if weights is None else weights[i]
        if wt <= 0: continue
        mid = (tx + rx) / 2; p = pick(mid); m = (p >= 0) & (mid > u[0] - 1.5) & (mid < u[-1] + 1.5)
        if not m.any(): continue
        Hm, a, c, mid, z, p = H[m], tx[m], rx[m], mid[m], dz[m], p[m]; near = np.abs(mid[:, None] - u).argmin(1); base = 2 * d + 2 * t * (np.sqrt(eps) - 1) + 2 * late[near]; Y, ft = S.gate(Hm, f, base); h = np.interp(ft, f, np.hanning(len(f))); G = []
        for o in (0.,) + tuple(layers): r1, l1, c1 = S.path(a, 0., u, d + o, eps, t); r2, l2, c2 = S.path(c, 0., u, d + o, eps, t); dl = l1 + l2 + z[:, None] ** 2 / (2 * (r1 + r2)) + 2 * late - base[:, None]; G.append((dl, np.where(np.abs(dl) < S.GATE, np.cos(np.pi / 2 * np.clip(dl / S.GATE, -1, 1)) ** 2, 0) * (c1 + c2) / 2 / np.sqrt(r1 * r2 * (r1 + r2))))
        for g in np.unique(p):
            s = p == g; A, b = out.setdefault(int(g), (np.zeros((N, N), complex), np.zeros(N, complex)))
            for j, fq in enumerate(ft):
                k = 2 * np.pi * fq / C0; M = [w[s] * np.exp(-1j * k * dl[s]) * h[j] * np.sqrt(k) for dl, w in G]; M = np.concatenate([M[0]] + [x @ B for x in M[1:]], 1); A += wt * M.conj().T @ M; b += wt * M.conj().T @ Y[s, j]
    return out, n


def damped(A, n, damp): lam = damp * np.trace(A[:n, :n]).real / n; R = np.full(len(A), lam); R[n:] = lam * .1; return A + np.diag(R)


def joint(rows, d, u, late=0, eps=1., t=0., damp=.03, layers=(), basis=1., weights=None):
    """Same call as the frozen joint(). Pairs are sorted into 0.1 m bins of their middle; strip i is solved from the bins within REACH, together with the strips within NEAR of it."""
    P, n = parts(rows, d, u, late, eps, t, layers, basis, weights, lambda m: np.floor((m - u[0] + 2) / .1).astype(int)); c = {g: u[0] - 2 + (g + .5) * .1 for g in P}; out = np.zeros(n, complex); full = np.trace(sum(p[0] for p in P.values())[:n, :n]).real / n
    for i, x in enumerate(u):
        use = [g for g, m in c.items() if abs(m - x) <= REACH - .05 + 1e-9]
        if not use: continue
        A = sum(P[g][0] for g in use); b = sum(P[g][1] for g in use); s = np.r_[np.flatnonzero(np.abs(u - x) < NEAR), np.arange(n, len(b))]; k = np.sum(s < n); A = A[np.ix_(s, s)]; A = A + 1e-9 * full * np.eye(len(s)); out[i] = np.linalg.solve(damped(A, k, damp), b[s])[np.flatnonzero(s == i)[0]]
    return out


def split(rows, d, u, m, w, damp=.03, **k):
    """Strips inside a doorway (frozen solver): (share of places in front, share of places beside, level in dB from all, from front pairs with the side pairs taken out of the data). Shares add to 1; one can be negative when the two work against each other."""
    P, n = parts(rows, d, u, k.get("late", 0), k.get("eps", 1.), k.get("t", 0.), k.get("layers", ()), 1., k.get("weights"), lambda x: (np.abs(x - m) > w / 2 + .3).astype(int)); A = damped(sum(p[0] for p in P.values()), n, damp); i = np.flatnonzero(np.abs(u - m) < w / 2 - .1); g = [np.linalg.solve(A, P[q][1])[i] if q in P else np.zeros(len(i), complex) for q in (0, 1)]; a = g[0] + g[1]; e = np.vdot(a, a).real; assert np.isfinite(e); return np.vdot(a, g[0]).real / e, np.vdot(a, g[1]).real / e, 10 * np.log10(e / len(i))


if __name__ == "__main__" and sys.argv[1] == "score":
    S.joint = joint; sys.argv = ["doors6_wall.py"] + sys.argv[2:]; print("solver: only places in front, reach", REACH, flush=True); runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "doors6_wall.py"), run_name="__main__")
if __name__ == "__main__" and sys.argv[1] == "share":
    import oneside as O, villa as V, doors5_vol as T, doors6_wall as D
    v = os.environ["VILLA"]; t = T.truth(); own = lambda s, at: dict(west=at, east=15. - at, back=t["D"] - at, front=at)[s]; SC = {s: D.scans(sys.argv[2], v, s) for s in D.SIDES}; A = {"open": [], "shut": [], "solid": []}
    for w in t["walls"]:
        for s in (("west", "east") if w["axis"] == "y" else ("back", "front")):
            d = own(s, w["at"]); lo = [h for h in SC[s] if h <= 1.85]
            if d > 12.2 or not lo: continue
            fr = [(own(s, q["at"]), q["a"], q["b"]) for q in t["walls"] if q["axis"] == w["axis"]]; u = np.arange(w["a"] + S.CELL / 2, w["b"], S.CELL); late = D.DELAY * sum(((u > p) & (u < q)).astype(float) for z, p, q in fr if z < d - .1) + np.zeros(len(u)); dd = d - .05 + SC[s][lo[0]][4]; md = lambda h, o: np.median(np.abs(S.solve(*SC[s][h][:4], dd + o, u, late, V.HB_EPS, V.EXT_T)[0]) ** 2)
            see = np.array([10 * np.log10(md(h, 0.) / np.percentile([md(h, o) for o in (-.45, -.35, -.25, .25, .35, .45)], 25)) for h in lo]); wt = np.clip((see - 2) / 4, 0, 1)
            if wt.sum() < .5: continue
            rows = [SC[s][h][:4] + (D.DZ[s, h],) for h in lo]; ds = [((q["a"] + q["b"]) / 2, q["b"] - q["a"], "shut" if q["shut"] else "open") for q in t["doors"] if q["axis"] == w["axis"] and abs(q["at"] - w["at"]) < .1 and w["a"] <= q["a"] and q["b"] <= w["b"] + .1]; free = [(m, 1.1, "solid") for m in np.arange(w["a"] + .9, w["b"] - .9, 1.1) if all(abs(m - q[0]) > (q[1] + 1.1) / 2 + .2 for q in ds)]
            for m, wd, n in ds + free[:4]:
                r = split(rows, dd, u, m, wd, late=late, eps=V.HB_EPS, t=V.EXT_T, layers=S.LAYERS, weights=wt); A[n].append(r[:2])
                if n != "solid": print(f"{n} {w['name']} at {m:.2f} m, {wd:.2f} m wide, from {s}, {dd:.1f} m from the antennas: front {r[0]:.2f} beside {r[1]:.2f}", flush=True)
    for n, q in A.items(): q = np.array(q).reshape(-1, 2); print(n, len(q), "views, beside share: middle", np.round(np.median(q[:, 1]), 2), "from", np.round(q[:, 1].min(), 2), "to", np.round(q[:, 1].max(), 2)) if len(q) else None
if __name__ == "__main__" and sys.argv[1] == "test":
    f = np.linspace(1.6e9, 4.8e9, 401)[::4]; P = np.array([(a, b) for a in np.arange(0, 8.01, .4) for b in np.arange(.025, 8, .05) if abs(a - b) <= .45]); u = np.arange(.05, 8, .1); rng = np.random.default_rng(0)
    for d in (5., 8., 11.):
        R = []
        for z in (.35, .65, 1.5, 1.8): H = S.tile_wall(P[:, 0], P[:, 1], z, f, d, 0, 8, [(2., 3.1, 2.1, 0.), (5., 6.1, 2.1, .56)]); s = np.sqrt((np.abs(H) ** 2).mean()); R.append((H + s * (rng.normal(size=H.shape) + 1j * rng.normal(size=H.shape)) / 2 ** .5, P[:, 0], P[:, 1], f, np.zeros(len(P))))
        for n, J in (("all places (frozen)", FROZEN), ("only in front", joint)):
            r = 20 * np.log10(np.abs(J(R, d, u, layers=S.LAYERS)) + 1e-12); w = np.median(np.r_[r[(u > .8) & (u < 1.8)], r[(u > 3.4) & (u < 4.8)]]); q = lambda a, b: np.median(r[(u > a) & (u < b)]) - w; print(f"{d} m, {n}: hole {q(2.15, 2.95):.1f}, leaf {q(5.15, 5.95):.1f} (true -5.0), scatter on solid {np.std(r[(u > 3.4) & (u < 4.8)]):.1f} dB", flush=True)
        print(f"{d} m, frozen solver, beside share: hole {split(R, d, u, 2.55, 1.1, layers=S.LAYERS)[1]:.2f}, leaf {split(R, d, u, 5.55, 1.1, layers=S.LAYERS)[1]:.2f}, solid {split(R, d, u, 4.1, 1.1, layers=S.LAYERS)[1]:.2f}", flush=True)
