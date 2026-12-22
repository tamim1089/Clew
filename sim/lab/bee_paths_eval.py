"""Bee: draw floor, doorways and rooms from walking paths alone; compare with luck. Simulated geometry. Needs `bee_paths.py walks` first.
Usage: python sim/lab/bee_paths_eval.py train | test random|ant"""
import sys, pickle, warnings; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, bee_paths as B
from scipy.ndimage import gaussian_filter, map_coordinates, binary_dilation, label
warnings.filterwarnings("ignore"); C = B.C; MODEL = B.CACHE.replace("walks", "model"); NS = (5, 12, 25, 50); SIGS = (.3, .6, 1.0)
WK = pickle.load(open(B.CACHE, "rb"))
disk = lambda r: (lambda k: k[0] ** 2 + k[1] ** 2 <= (r / C) ** 2 + .1)(np.mgrid[-int(r / C) - 1:int(r / C) + 2, -int(r / C) - 1:int(r / C) + 2])

def raster(W, pieces):                      # per grid: how many walks passed each cell, and their mean direction
    sh = W["X"].shape; dens = np.zeros(sh); dc = np.zeros(sh); ds = np.zeros(sh)
    for walk in pieces:
        one = np.zeros(sh, bool)
        for o in walk:
            k = min(5, len(o)); o = np.stack([np.convolve(np.pad(o[:, i], (k // 2, k - 1 - k // 2), "edge"), np.ones(k) / k, "valid") for i in (0, 1)], 1)
            d = np.diff(o, axis=0); th = np.arctan2(d[:, 1], d[:, 0])
            for t in (0, .5):
                q = ((o[:-1] + t * d) / C).astype(int); ok = (q[:, 0] >= 0) & (q[:, 0] < sh[0]) & (q[:, 1] >= 0) & (q[:, 1] < sh[1])
                one[q[ok, 0], q[ok, 1]] = True
                np.add.at(dc, (q[ok, 0], q[ok, 1]), np.cos(2 * th[ok])); np.add.at(ds, (q[ok, 0], q[ok, 1]), np.sin(2 * th[ok]))
        dens += one
    return dens, dc, ds

def look(W, dens, dc, ds, n):
    """Candidate cells and their features: a patch of walk counts turned into the walking direction."""
    D = gaussian_filter(dens, .8); gc, gs = gaussian_filter(dc, 3), gaussian_filter(ds, 3); w = gaussian_filter(dens, 3)
    cells = np.argwhere(D > .08)
    i, j = cells.T; th = .5 * np.arctan2(gs[i, j], gc[i, j]); coh = np.hypot(gc[i, j], gs[i, j]) / (4 * w[i, j] + 1e-9)
    a = np.arange(-1.2, 1.21, .3) / C; b = np.arange(-1.5, 1.51, .3) / C; A, Bb = (q.ravel() for q in np.meshgrid(a, b, indexing="ij"))
    px = i[:, None] + np.cos(th)[:, None] * A - np.sin(th)[:, None] * Bb; py = j[:, None] + np.sin(th)[:, None] * A + np.cos(th)[:, None] * Bb
    P = map_coordinates(D, [px, py], order=1); top = P.max(1, keepdims=True) + 1e-9
    F = np.c_[P / top, coh, np.log(D[i, j] + .05), np.log(top[:, 0]), np.full(len(i), np.log(n))]
    return (cells + .5) * C, F, th

def peaks(xy, p, thr):
    out = []
    for k in np.argsort(-p):
        if p[k] < thr: break
        if all(np.hypot(*(xy[k] - xy[m])) > .9 for m in out): out.append(k)
    return out

def match(found, true):
    used = set(); hit = 0
    for f in found:
        d = np.hypot(*(true - f).T)
        for k in np.argsort(d):
            if d[k] > .5: break
            if k not in used: used.add(k); hit += 1; break
    return hit

def sample(vid, n, sig, gaps, seed):
    W = B.world(vid); rng = np.random.default_rng(seed); pick = rng.permutation(60)[:n]
    pieces = [B.observe(W, WK[vid][k], sig, gaps, rng) for k in pick]
    return W, pieces

def rooms_found(W, drawn, doors, th):
    true, k = label(W["rooms"]); cut = drawn.copy()
    for (x, y), t in zip(doors, th):
        for s in np.arange(-.9, .91, .1):
            i, j = int((x - np.sin(t) * s) / C), int((y + np.cos(t) * s) / C)
            if 0 <= i < cut.shape[0] - 1 and 0 <= j < cut.shape[1] - 1: cut[i:i + 2, j:j + 2] = False
    got, m = label(cut); size = np.bincount(got.ravel()); hit = tot = 0
    for r in range(1, k + 1):
        R = (true == r) & W["floor"]
        if R.sum() * C * C < 1.5: continue
        tot += 1; ov = np.bincount(got[R], minlength=m + 1)[1:]
        hit += bool(m) and (ov / (size[1:] + R.sum() - ov)).max() >= .5
    return hit, tot

if sys.argv[1] == "train":
    from sklearn.neural_network import MLPClassifier
    rng = np.random.default_rng(0); X = []; Y = []
    for vid in range(600, 630):
        for n in NS:
            for sig in SIGS:
                W, pieces = sample(vid, n, sig, "random" if (n + vid) % 3 else "ant", vid * 100 + n); xy, F, _ = look(W, *raster(W, pieces), n)
                y = np.hypot(*(xy[:, None] - W["doors"][None]).transpose(2, 0, 1)).min(1) < .4
                keep = y | (rng.random(len(y)) < .12); X.append(F[keep].astype(np.float32)); Y.append(y[keep])
    X = np.concatenate(X); Y = np.concatenate(Y); sel = rng.permutation(len(Y))[:60000]
    M = MLPClassifier((48,), alpha=1e-3, batch_size=256, max_iter=25, random_state=0).fit(X[sel], Y[sel])
    thr = {}
    for n in NS:
        for sig in SIGS:
            S = np.zeros((19, 3))
            for vid in range(630, 640):
                W, pieces = sample(vid, n, sig, "random", vid * 100 + n); xy, F, _ = look(W, *raster(W, pieces), n); p = M.predict_proba(F)[:, 1]
                for a, t in enumerate(np.arange(.05, .99, .05)):
                    f = xy[peaks(xy, p, t)]; S[a] += (match(f, W["doors"]), len(f), len(W["doors"]))
            f1 = 2 * S[:, 0] / (S[:, 1] + S[:, 2]); thr[n, sig] = float(np.arange(.05, .99, .05)[np.argmax(f1)])
    pickle.dump((M, thr), open(MODEL, "wb")); print("model saved; positives", int(Y.sum()), "of", len(Y))
else:
    gaps = sys.argv[2]; M, thr = pickle.load(open(MODEL, "rb"))
    print(f"gaps: {gaps}. Villas G501-G505, 3 draws each. Free floor seen / drawn cells that are not free; doorways found (of all) and false per house; luck = same number of random marks on walked floor (and anywhere inside); rooms found (luck: same cuts at random)")
    for n in NS:
        for sig in SIGS:
            S = np.zeros(13); found_by = []
            for vi, vid in enumerate(B.TEST):
                for d in range(3):
                    W, pieces = sample(vid, n, sig, gaps, vid * 1000 + n * 10 + d); dens, dc, ds = raster(W, pieces); xy, F, th = look(W, dens, dc, ds, n)
                    k = peaks(xy, M.predict_proba(F)[:, 1], thr[n, sig]); f = xy[k]; drawn = binary_dilation(dens > 0, disk(.3)) & W["inside"]
                    rng = np.random.default_rng(d + vid); walked = (np.argwhere(drawn) + .5) * C; anyw = (np.argwhere(W["inside"]) + .5) * C
                    lw = np.mean([match(walked[rng.integers(len(walked), size=len(k))], W["doors"]) for _ in range(100)]); la = np.mean([match(anyw[rng.integers(len(anyw), size=len(k))], W["doors"]) for _ in range(100)])
                    rh, rt = rooms_found(W, drawn, f, th[k]); ri = rng.integers(len(xy), size=len(k)); lr, _ = rooms_found(W, drawn, xy[ri], rng.uniform(0, np.pi, len(k)))
                    S += ((drawn & W["floor"]).sum(), W["floor"].sum(), (drawn & ~W["floor"]).sum(), drawn.sum(), match(f, W["doors"]), len(W["doors"]), len(k), lw, la, rh, rt, lr, 1)
                    found_by.append(match(f, W["doors"]) / len(W["doors"]))
            m = S[-1]
            print(f"{n:2d} walks {sig} m: floor {S[0]/S[1]:.0%} seen, {S[2]/S[3]:.0%} of drawn wrong | doors {S[4]/S[5]:.0%} found ({S[4]/m:.1f} of {S[5]/m:.1f}), {(S[6]-S[4])/m:.1f} false; luck {S[7]/S[5]:.0%} ({S[8]/S[5]:.0%}) | rooms {S[9]/m:.1f} of {S[10]/m:.1f}, luck {S[11]/m:.1f}", flush=True)
