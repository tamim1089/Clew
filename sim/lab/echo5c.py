"""echo5c.py = echo5b.py with the copy predicted from the CLEANED echo times the measured one, P = D - A P D, in ROUNDS passes (Dragoset et al. 2010): with D times D the later copies come out with the wrong strength. ROUNDS=1 = echo5b.
echo5.py, second version of the prediction, on the small files of echo5_dump.py or inside a full scan (simulated).
New: (1) the copy is predicted from products of the echoes of ALL antenna height pairs of the pass, because its bounces lie at other heights than the first echo;
(2) every outer wall echo has a partner over the ground, way root(L^2 + (z1 + z2)^2), fitted as one line along the walk and as a line that follows the outer wall's strength;
(3) the strength of each part may change slowly along the walk, but only within a factor LOOSE of its middle value."""
import sys, itertools, numpy as np, echo5 as E
C0, DL, LG, XB = E.C0, E.DL, E.LG, E.XB; LOOSE = float(__import__("os").environ.get("LOOSE", 2)); ROUNDS = int(__import__("os").environ.get("ROUNDS", 3)); LEN = float(__import__("os").environ.get("LEN", 1.0))


def _once(Vs, C, zs, f, d, walls, ridge=1e-3, local=True, prod=True, ground=True):
    """Vs: list of complex (spot, way) pictures, one per height pair of ONE pass, all on the same spots. walls: [(distance, extra ways)]. Returns the false part of each."""
    P = np.exp(-2j * np.pi * np.outer(LG, f) / C0); band = DL * (f[1] - f[0]) / C0; w = np.hanning(len(f) + 2)[1:-1]; toL = lambda q: q @ P.conj().T; F = [v @ P * band for v in Vs]; K = F if C is None else [c @ P * band for c in C]; hot = LG > 2 * d + .5; out = []
    n = len(Vs[0]); i0 = int(np.argmin(abs(LG - 2 * d)))
    for m, (V, z) in enumerate(zip(Vs, zs)):
        ok = np.abs(V).sum(1) > 0; pick = np.ix_(np.flatnonzero(ok)[::2], np.flatnonzero(hot)[::2]); y = toL(F[m] * w)[pick].ravel(); groups = []
        near = V[:, i0 - 2:i0 + 3]; a0 = near[np.arange(n), np.abs(near).argmax(1)]; a0 = a0 / np.median(np.abs(a0[ok]))
        pr = [(a, b) for a, b in (itertools.combinations_with_replacement(range(len(Vs)), 2) if C is None else itertools.product(range(len(Vs)), repeat=2))] if prod else [(m, m)]
        for dist, extra in walls:
            B = 2 * (dist - d); ph = [np.exp(-2j * np.pi * f * (B + e) / C0) for e in extra]
            for a, b in pr: Q = K[a] * F[b]; groups.append([Q * p for p in ph])                             # one trip
            groups.append([F[m] * p for p in ph])                                                            # sent or heard through the back
            if B > 2 * d + .7: groups.append([np.ones((n, 1)) * p for p in ph])
            Q = F[m] * F[m]
            if C is None:
             for dist2, e2 in walls: groups.append([Q * F[m] * np.exp(-2j * np.pi * f * (B + 2 * (dist2 - d) + e) / C0) for e in (extra if len(extra) >= len(e2) else e2)])       # two trips
        if ground:
            for S in {0.0} | {sum(c) for k in (1, 2, 3) for c in itertools.combinations_with_replacement([q[0] for q in walls], k)}:
                L = np.sqrt((2 * (d + S)) ** 2 + (z[0] + z[1]) ** 2)
                if 2 * d + .7 < L < LG[-1] - 1: p = [np.exp(-2j * np.pi * f * (L + e) / C0) for e in (-.04, 0, .04, .2, .4)]; groups.append([np.ones((n, 1)) * q for q in p]); groups.append([a0[:, None] * q for q in p])
        cols = [c for g in groups for c in g]; Pp = P.conj().T[:, np.flatnonzero(hot)[::2]]; G = np.stack([((c * w)[ok][::2] @ Pp).ravel() for c in cols], 1); nr = np.linalg.norm(G, axis=0) + 1e-30; c = E.fit(G / nr, y, ridge) / nr; k = 0; parts = []
        for g in groups: parts.append(sum(q * a for q, a in zip(c[k:k + len(g)], g))); k += len(g)
        M = sum(parts)
        if local:                                                                                            # strength along the walk, robust, held near 1
            Y = toL(F[m] * w)[:, hot]; T = toL(M * w)[:, hot]; g = np.ones(n, complex); hw = int(LEN / XB / 2); tol = np.median(np.abs(Y - T)) + 1e-30
            Wm = np.abs(T) > np.quantile(np.abs(T), .85)                                                      # only depths where a false echo is due
            for x in np.flatnonzero(ok):
                s = slice(max(0, x - hw), x + hw + 1); t, u = T[s][Wm[s]], Y[s][Wm[s]]; q = 1.0 + 0j
                for _ in range(6): r = 1 / np.maximum(np.abs(u - q * t), tol); q = (r * t.conj() * u).sum() / ((r * np.abs(t) ** 2).sum() + 1e-30)
                g[x] = q if 1 / LOOSE < abs(q) < LOOSE else 1.0
            M = M * g[:, None]
        out.append(toL(M) * hot)
    return out


def predict(Vs, xs, zs, f, d, walls, rounds=ROUNDS, **o):
    M = _once(Vs, None, zs, f, d, walls, **o)
    for _ in range(rounds - 1): M = _once(Vs, [v - m for v, m in zip(Vs, M)], zs, f, d, walls, **o)
    return M


def rows(D):
    """Passes of a dump file: height pairs that share a pass, cut to common spots."""
    K = sorted(int(k[1:]) for k in D.files if k[0] == "V"); z = {k: D[f"z{k}"] for k in K}; done = []
    for k in K:
        if any(k in q for q in done): continue
        done.append([j for j in K if abs(z[j].mean() - z[k].mean()) < .32 and {*z[j]} & {*z[k]} or j == k])
    g = []
    for q in done:
        q = sorted(set(q)); hit = [h for h in g if set(h) & set(q)]
        for h in hit: g.remove(h); q = sorted(set(q) | set(h))
        g.append(q)
    return g


def clean(H, tx, rx, f, walls, d, **o):
    """Whole scan: take the predicted false echoes out of every pair."""
    out = H.astype(np.complex64).copy(); zz = np.round(np.c_[tx[:, 2], rx[:, 2]], 2); lv = np.unique(zz); band = DL * (f[1] - f[0]) / C0; xb = np.round((tx[:, 0] + rx[:, 0]) / 2 / XB).astype(int); xb -= xb.min(); n = xb.max() + 1
    for lo, hi in zip(lv[::2], lv[1::2]):                          # antenna rows come in pairs
        keys = [k for k in np.unique(zz, axis=0) if {*k} <= {lo, hi}]; Vs, S = [], []
        for key in keys:
            s = np.flatnonzero((zz == key).all(1)); o2 = np.round((tx[s] - rx[s]) ** 2 @ np.ones(3), 5); V = np.zeros((n, len(LG)), complex); c = np.zeros(n)
            for q in np.unique(o2): k = o2 == q; np.add.at(V, xb[s[k]], H[s[k]] @ E.basis(f, q, 1.0).T * np.sqrt(LG ** 2 + q)); np.add.at(c, xb[s[k]], 1)
            Vs.append(V / np.maximum(c, 1)[:, None]); S.append((s, o2))
        for M, (s, o2) in zip(predict(Vs, None, [tuple(k) for k in keys], f, d, walls, **o), S):
            for q in np.unique(o2): k = s[o2 == q]; r = np.sqrt(LG ** 2 + q); out[k] -= ((M[xb[k]] / r) @ np.exp(-2j * np.pi * np.outer(r, f) / C0) * band).astype(np.complex64)
    return out


if __name__ == "__main__" and sys.argv[1].endswith(".npz") and sys.argv[2].endswith(".npz"):      # python echo5b.py <in scan> <out scan> <garden m> <neighbour m or 0>   or   auto <side>
    z = dict(np.load(sys.argv[1])); tx, rx, f = z["tx"].astype(float), z["rx"].astype(float), z["freqs"]; d = float(-np.median(tx[:, 1])); H, mv = E.align(z["H"], tx, rx, f, d)
    z["H"] = clean(H, tx, rx, f, E.known(sys.argv[4]) if sys.argv[3] == "auto" else E.ways(float(sys.argv[3]), float(sys.argv[4])), d); np.savez(sys.argv[2], **z); print("done, pairs lined up by (median, 95 %) mm", *np.round(np.percentile(abs(mv) * 500, (50, 95)), 1))
elif __name__ == "__main__":                                       # python echo5b.py <dump.npz> <garden m> <neighbour m or 0> [villa side]
    D = np.load(sys.argv[1]); d = float(D["d"]); f = D["f"]
    if sys.argv[2] == "auto": WL = E.known(sys.argv[3])
    else: WL = E.ways(float(sys.argv[2]), float(sys.argv[3]))
    y = LG / 2 - d - E.CW
    for q in rows(D):
        x = [D[f"x{k}"] for k in q]; lo, hi = max(a[0] for a in x), min(a[-1] for a in x); Vs = [D[f"V{k}"][(a > lo - .01) & (a < hi + .01)].astype(complex) for k, a in zip(q, x)]; zs = [D[f"z{k}"] for k in q]
        ONLY = __import__('os').environ.get('ONLY'); 
        for name, o in (("old", dict(local=False, prod=False, ground=False)), ("ground", dict(local=False, prod=False)), ("+ heights", dict(local=False)), ("+ local", {})):
            if ONLY and ONLY not in name: continue
            Ms = predict(Vs, x[0], zs, f, d, WL, **o); P0 = np.exp(-2j * np.pi * np.outer(LG, f) / C0); tw = np.hanning(len(f) + 2)[1:-1]; dB = lambda S: 10 * np.log10(np.mean([(np.abs(((s @ P0) * tw) @ P0.conj().T) ** 2).mean(0) for s in S], 0)); a, b = dB(Vs), dB([v - m for v, m in zip(Vs, Ms)]); top = a.max(); P = [i for i in range(6, len(y) - 6) if a[i] == a[i - 5:i + 6].max() and .4 < y[i] < 9 and a[i] - top > -52]
            print([tuple(map(float, z)) for z in zs][0], f"{name:10s}", " ".join(f"{y[i]:.2f}:{a[i] - top:.0f}>{b[i - 1:i + 2].max() - top:.0f}" for i in P), flush=True)
