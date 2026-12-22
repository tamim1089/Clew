"""Does an echo from INSIDE carry the outer wall's fingerprint in frequency? An inner wall's echo went through the outer hollow block twice, a copy over garden wall, ground or neighbour never did. Hollow blocks lose different amounts at different tones, so the two should differ in the shape of their spectrum.
Simulated scans at home with hollow blocks (profile_hollow), rows 2.0/2.3 and 2.9/3.2 m. Pieces = peaks in depth of the level over 1.5 m of walk. true = within 0.20 m of a true wall facing the side, false = more than 0.40 m from every one; between: left out.
Shape = power at 12 frequencies (3 per band part) in a window of +-0.25 m round the peak, over the plain outer wall's own, mean taken off, so loudness itself is NOT used. Linear rule (shrunk covariance) learned on four villas, tried on the fifth.
PREDICTION, 15:36, before the first run: a true piece beats a false one 0.65 of the time (0.5 = chance). GO ON only if the mean over the left-out villas is at least 0.80 AND at 0.60 of the true pieces kept at most 0.10 of the false ones stay. CONTROL: walls moved by 2.5 m must give about 0.5.
Usage: VILLA=G501 python sim/lab/block_print.py save ; python sim/lab/block_print.py judge"""
import os, sys, numpy as np
P = "results/oneside/around/v12/print_%s.npz"
if sys.argv[1] == "save":
    os.environ["HARD"] = "1"; os.environ.setdefault("SIDE", "back"); sys.path[:0] = ["sim", "sim/lab"]
    import both_rows as R; from both_rows import *
    from garden_sub import spec
    X, y, y2, lev, wall, where = [], [], [], [], [], []
    for side in SIDES:
        q = np.load(f"results/oneside/around/profile_hollow/{v}_{dict(front='boom').get(side, side)}.npz"); z, x, d, f, a = q["z"].astype(float), q["x"], q["d"], q["f"] * 1e9, float(q["dist"]); L = 15. if side in ("back", "front") else Dp; S = q["S"].astype(complex); F = tones(f)
        o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side)); ins = (x > .6) & (x < L - .6); plain = ins & ~near(x, o["windows"], .5) & ~near(x, o["doors"], .5); tell = ins & ~near(x, o["doors"], .3); has, at = truth(side, x)
        O = outer(S, d, F); T0 = O[:, plain]; T0 = (np.median(T0.real, 1) + 1j * np.median(T0.imag, 1))[:, None] * np.hanning(len(F) + 2)[1:-1][:, None]; T0 = np.broadcast_to(T0, (len(S), len(x), *F.shape)); G = np.arange(.45, min(d[-1] - .5, (Dp if side in ("back", "front") else 15.) - .6), DG)
        M = np.concatenate([match(S[:, :, k_], x, d[k_], F, T0, G[i:i + 25]) for i in range(0, len(G), 25) for k_ in [np.abs(d - G[i:i + 25].mean()) < .9]], 1) + 20 * np.log10((a + G) / a)[None]; M[~tell] = np.nan
        M = np.stack([np.nanmedian(M[max(0, i - 7):i + 8], 0) if tell[max(0, i - 7):i + 8].any() else np.full(len(G), np.nan) for i in range(len(x))]); M[~tell] = np.nan; pk = peaks(M) & (np.nan_to_num(M, nan=-999.) > -70)
        bins = [b for b in np.array_split(np.arange(2, len(F) - 2), 3)]; cut = lambda W: np.stack([(np.abs(W[..., b, :]) ** 2).mean(-2) for b in bins], -2).reshape(*W.shape[:-2], -1)      # tones to 3 a band part
        ref = np.median(cut(O[:, plain]).mean(0), 0)
        for j in np.nonzero(pk.any(0))[0]:
            g = np.abs(d - G[j]) < .25; W = spec(S[:, :, g] * np.hanning(g.sum())[:, None], d[g], F); C = cut(W).mean(0)
            for i in np.nonzero(pk[:, j])[0]:
                n = [k for k in range(max(0, i - 7), min(len(x), i + 8)) if tell[k]]; s = 10 * np.log10(C[n].mean(0) / ref); D = np.where(has[:, i], np.abs(at[:, i] - G[j]), 9.); D2 = np.where(has[:, i], np.abs(at[:, i] + 2.5 - G[j]), 9.)
                X.append(s - s.mean()); y.append(1 if D.min() <= .2 else 0 if D.min() > .4 else -1); y2.append(1 if D2.min() <= .2 else 0 if D2.min() > .4 else -1); lev.append(M[i, j]); wall.append(int(D.argmin()) if D.min() <= .2 else -1); where.append((SIDES.index(side), x[i], G[j]))
    y = np.array(y); np.savez(P % v, X=np.array(X), y=y, y2=np.array(y2), lev=np.array(lev), wall=np.array(wall), where=np.array(where)); print(v, "true", (y == 1).sum(), "false", (y == 0).sum(), "between", (y < 0).sum())
else:
    VS = [f"G50{k}" for k in range(1, 6)]; Q = {k: np.load(P % k) for k in VS}
    def auc(s, y): r = np.argsort(np.argsort(s)) + 1.; n = y.sum(); return (r[y == 1].sum() - n * (n + 1) / 2) / (n * (len(y) - n))
    for name, lab in (("true walls", "y"), ("CONTROL, walls moved 2.5 m", "y2")):
        A, K, B = [], [], []
        for t in VS:
            tr = [(Q[k]["X"][Q[k][lab] >= 0], Q[k][lab][Q[k][lab] >= 0]) for k in VS if k != t]; X = np.concatenate([a for a, _ in tr]); y = np.concatenate([b for _, b in tr]); m1, m0 = X[y == 1].mean(0), X[y == 0].mean(0); C = .5 * (np.cov(X[y == 1].T) + np.cov(X[y == 0].T)); C = .8 * C + .2 * np.trace(C) / len(C) * np.eye(len(C)); w = np.linalg.solve(C, m1 - m0)
            k = Q[t][lab] >= 0; s, yt = Q[t]["X"][k] @ w, Q[t][lab][k]; A.append(auc(s, yt)); K.append((s[yt == 0] > np.quantile(s[yt == 1], .4)).mean()); B.append(auc(Q[t]["lev"][k], yt))
        print(f"{name}: true beats false by shape, villa left out {np.round(A, 2)} mean {np.mean(A):.2f} | false kept at 0.60 true kept {np.round(K, 2)} mean {np.mean(K):.2f} | by loudness alone {np.round(B, 2)} mean {np.mean(B):.2f}")
    y = np.concatenate([Q[k]["y"] for k in VS]); X = np.concatenate([Q[k]["X"] for k in VS]); print("shape, true minus false, dB, 1.6 to 4.8 GHz:", np.round(X[y == 1].mean(0) - X[y == 0].mean(0), 1), "| spread inside each group", np.round(X[y == 0].std(0), 1))
