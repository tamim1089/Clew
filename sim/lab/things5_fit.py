"""Furniture: whole shapes of known size laid on the picture stacks of all sides and heights at once, then named. Simulated.
STATED PRIOR: the ten shapes have the exact sizes used by the villa maker (bed, bookshelf, chair, fridge, two sofas, two tables, wardrobe, washer). Real homes will not match them this well. Room type is not used.
For every shape, place (0.1 m steps) and turn: per side the echo along its front face over the usual level there, at heights the shape fills and at heights above it, and beyond its two ends; plus distance to the nearest found wall. A set of small trees (scikit-learn) per shape gives the score. Villas left out in turn.
Walls: WALLS=<folder of found walls>, else the true ones. ONLY=villas judged.
Usage: python things5_fit.py <stack folder> <out.json> [folds]"""
import sys, os, glob, json, collections
import numpy as np, doors5_ceiling as C
from scipy.ndimage import maximum_filter1d, uniform_filter
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
SHAPE = dict(bed_down=(1.9, 2., 0, .5), bookshelf=(.4, 2., 0, 2.), chair_metal=(.45, .45, 0, .9), dining_table=(1.5, 2.5, .72, .76), fridge=(.8, .8, 0, 1.8), low_table=(.8, 1.6, .4, .45), sofa_long=(.9, 3., 0, .8), sofa_side=(.8, 2.4, 0, .8), wardrobe=(.6, 1.4, 0, 2.2), washer=(.6, .6, 0, .85))
G = .05; W = 15.; WALLS = os.environ.get("WALLS"); BANDS = ((.3, .7), (1.4, 1.9), (1.95, 2.2), (2.25, 2.9))


def lines(V): return [(ax, r[0], r[1], r[2]) for ax, R in json.load(open(f"{WALLS}/{V.v}.json"))["walls"].items() for r in R] if WALLS else [(w["axis"], w["at"], w["a"], w["b"]) for w in V.T["walls"]]


def house(V, L):
    """Per side: (bands, nx, ny) level over the usual level around it, in the house's own grid, with the inner walls in front taken out; summed along the wall direction for fast means."""
    nx, ny = int(W / G), int(V.D / G); x = (np.arange(nx) + .5) * G; y = (np.arange(ny) + .5) * G; out = {}
    for s in C.SIDES:
        A = V.I[s][1]; n = A.shape[2]; own = (y, x) if s != "back" else (x, y); U = own[0]; dep = {"west": x, "east": W - x, "back": V.D - y}[s]; late = np.zeros((len(U), len(dep)))
        for ax, at, a, b in L:
            if (ax == "x") == (s == "back"): d = {"west": at, "east": W - at, "back": V.D - at}[s]; late += C.DELAY * ((U > a) & (U < b))[:, None] * (dep > d + .1)[None]
        B = []
        for lo, hi in BANDS:
            q = A[(V.z > lo) & (V.z < hi)].mean(0); q = maximum_filter1d(q, 3, axis=1); q = q - uniform_filter(q, (61, 25), mode="nearest"); k = np.clip(np.round((dep + late) / C.DY - .5).astype(int), 0, n - 1); i = np.clip((U / C.DU).astype(int), 0, A.shape[1] - 1); g = q[i[:, None], k]; g[:, dep > 12.2] = np.nan; B.append(g if s == "back" else g.T)
        out[s] = np.stack(B).astype(np.float32)
    return out


def cands(V, name):
    """(boxes n x 4, numbers n x f)"""
    H, L = V.H, V.L; a, b, z0, z1 = SHAPE[name]; BX, FE = [], []
    for w, l in {(a, b), (b, a)}:
        X, Y = np.meshgrid(np.arange(.15, W - w - .1, .1), np.arange(.15, V.D - l - .1, .1), indexing="ij"); X, Y = X.ravel(), Y.ravel(); f = []
        for s in C.SIDES:
            I = H[s]; ok = np.nan_to_num(I); al, n0, m0, ln = (Y, X if s == "west" else X + w, 0, l) if s != "back" else (X, Y + l, 0, w); M = ok if s != "back" else ok.transpose(0, 2, 1); cs = np.concatenate([np.zeros((4, M.shape[1], 1)), np.cumsum(M, 2)], 2); top = M.shape[2]
            def mean(p, q, off):
                i = np.clip(np.round(p / G).astype(int), 0, top); j = np.clip(np.round(q / G).astype(int), 0, top); sg = 1 if s == "west" else -1; k = np.clip((n0 / G + (off if sg > 0 else -off - 1)).round().astype(int), 0, M.shape[1] - 1); return (cs[:, k, j] - cs[:, k, i]) / np.maximum(j - i, 1)
            fr = np.max([mean(al, al + ln, o) for o in (-1, 0, 1)], 0); half = np.minimum(mean(al, al + ln / 2, 0), mean(al + ln / 2, al + ln, 0)); end = .5 * (mean(al - .5, al - .1, 0) + mean(al + ln + .1, al + ln + .5, 0)); bef = mean(al, al + ln, -7); dep = {"west": X, "east": W - X - w, "back": V.D - Y - l}[s]; F = np.concatenate([fr, half[:2], (fr - end)[:2], bef[:2], [dep]]); F[:, dep > 12.1] = np.nan; f.append(F)
        # nearest wall behind each of the four faces
        gap = np.full((4, len(X)), 2.)
        for ax, at, p, q in L + [("y", 0, 0, V.D), ("y", W, 0, V.D), ("x", 0, 0, W), ("x", V.D, 0, W)]:
            on = (Y + l / 2 > p) & (Y + l / 2 < q) if ax == "y" else (X + w / 2 > p) & (X + w / 2 < q); lo, hi = (X, X + w) if ax == "y" else (Y, Y + l); j = 0 if ax == "y" else 2; cut = on & (lo < at - .15) & (hi > at + .15)
            for e, d in ((j, lo - at), (j + 1, at - hi)): d = np.where(on & (d > -.2), d, 2.); gap[e] = np.minimum(gap[e], d)
            gap[j] = np.where(cut, -1, gap[j])
        f = np.stack(f); d0 = f[:, :4]; FE.append(np.concatenate([f.reshape(-1, len(X)), np.nanmax(d0, 0), np.nanmean(d0, 0), gap, [np.min(gap, 0), np.full(len(X), w > l)]]).T.astype(np.float32)); BX.append(np.stack([X, X + w, Y, Y + l], 1))
    return np.concatenate(BX), np.concatenate(FE)


def truth(V): return [(t["name"], t["box"]) for t in V.T["things"] if t["name"] in SHAPE]


def lab(V, name, B):
    y = np.zeros(len(B), np.int8); m = np.stack([B[:, 0] + B[:, 1], B[:, 2] + B[:, 3]], 1) / 2
    for n, b in truth(V):
        if n == name: d = np.hypot(m[:, 0] - (b[0] + b[1]) / 2, m[:, 1] - (b[2] + b[3]) / 2); y[d < .5] = -1; same = np.abs((B[:, 1] - B[:, 0]) - (b[1] - b[0])) < .06; y[(d < .16) & same] = 1
    return y


def choose(marks, cap, th):
    """Greedy, strongest first; a new shape may not lie on more than 0.2 of the smaller shape's area. cap: at most one of each name (a stated prior)."""
    out, had = [], collections.Counter()
    for p, n, b in marks:
        if p < th: break
        if cap and had[n]: continue
        ar = lambda q: (q[1] - q[0]) * (q[3] - q[2])
        if any(max(0, min(b[1], q[1]) - max(b[0], q[0])) * max(0, min(b[3], q[3]) - max(b[2], q[2])) > .2 * min(ar(b), ar(q)) for _, _, q in out): continue
        out.append((p, n, b)); had[n] += 1
    return out


def judge(M, VS, cap, th, tables=False):
    """[marks, right place, right place and name, pieces]; right: middles within 0.4 m, one mark per piece. Tables are left out of marks and pieces unless asked, as in rule 2."""
    t = np.zeros(4); per = collections.Counter(); conf = collections.Counter()
    for v in VS:
        T = [q for q in truth(VS[v]) if tables or "table" not in q[0]]; used = set(); t[3] += len(T)
        for p, n, b in choose(M[v], cap, th):
            if "table" in n and not tables: continue
            t[0] += 1; c = sorted((np.hypot((b[0] + b[1] - q[0] - q[1]) / 2, (b[2] + b[3] - q[2] - q[3]) / 2), k) for k, (_, q) in enumerate(T) if k not in used)
            if c and c[0][0] < .4: used.add(c[0][1]); t[1] += 1; t[2] += T[c[0][1]][0] == n; per[T[c[0][1]][0]] += 1; conf[T[c[0][1]][0], n] += 1
    return t, per, conf


if __name__ == "__main__":
    V = {os.path.basename(p)[:-4]: C.Villa(p) for p in sorted(glob.glob(sys.argv[1] + "/G*.npz"))}; vs = list(V); kf = int(sys.argv[3]) if len(sys.argv) > 3 else 9; M = {v: [] for v in vs}; rng = np.random.default_rng(0)
    for v in V.values(): v.L = lines(v); v.H = house(v, v.L)
    print(len(vs), "villas,", "found walls" if WALLS else "TRUE walls", flush=True)
    for name in SHAPE:
        D = {v: cands(V[v], name) for v in vs}; Y = {v: lab(V[v], name, D[v][0]) for v in vs}
        for f in range(kf):
            te = vs[f::kf]; tr = [v for v in vs if v not in te]; X, y = [], []
            for v in tr: k = Y[v]; neg = np.flatnonzero(k == 0); k = np.concatenate([np.flatnonzero(k == 1), rng.choice(neg, min(4000, len(neg)), replace=False)]); X.append(D[v][1][k]); y.append(Y[v][k])
            X, y = np.concatenate(X), np.concatenate(y); w = np.where(y == 1, 20. / max((y == 1).sum() / len(tr), 1), 1.); fit = lambda X, y, w, s: HGB(max_iter=120, learning_rate=.06, max_leaf_nodes=8, min_samples_leaf=40, l2_regularization=5., random_state=s).fit(X, y, sample_weight=w)
            m = fit(X, y, w, 0); hx = []                                      # second round: the wrong places it likes most
            for v in tr: q = m.predict_proba(D[v][1])[:, 1]; q[Y[v] != 0] = -1; hx.append(D[v][1][np.argsort(-q)[:800]])
            hx = np.concatenate(hx); X, y, w = np.concatenate([X, hx]), np.concatenate([y, np.zeros(len(hx), int)]), np.concatenate([w, np.ones(len(hx))]); ms = [fit(X, y, w, s) for s in (1, 2)]
            for v in te:
                q = np.mean([m.predict_proba(D[v][1])[:, 1] for m in ms], 0); B = D[v][0]; got = []
                for i in np.argsort(-q)[:3000]:
                    if q[i] < .02 or len(got) >= 8: break
                    if all(np.hypot(B[i, 0] + B[i, 1] - g[0] - g[1], B[i, 2] + B[i, 3] - g[2] - g[3]) / 2 > .5 for g in got): got.append(B[i]); M[v].append((float(q[i]), name, B[i].round(3).tolist()))
        print("done", name, flush=True)
    for v in M: M[v].sort(key=lambda t: -t[0])
    json.dump(M, open(sys.argv[2], "w")); J = {v: V[v] for v in os.environ.get("ONLY", "").split() or vs}; print("judged on", len(J), "villas; pieces without tables, as rule 2 counts")
    R = {v: [(p, n, (lambda x, y: [x, x + b[1] - b[0], y, y + b[3] - b[2]])(rng.uniform(.1, W - .1 - b[1] + b[0]), rng.uniform(.1, V[v].D - .1 - b[3] + b[2]))) for p, n, b in M[v]] for v in M}
    for cap in (False, True):
        for th in (.05, .1, .2, .3, .4, .5, .6, .7, .8): t, _, _ = judge(M, J, cap, th); c, _, _ = judge(R, J, cap, th); print("at most one of each name (prior)" if cap else "no count prior", f"over {th}: marks {t[0]:.0f}, right place {t[1] / max(t[0], 1):.2f} (random places {c[1] / max(c[0], 1):.2f}), pieces {t[1]:.0f} of {t[3]:.0f} = {t[1] / t[3]:.2f}, place and name {t[2]:.0f} = {t[2] / t[3]:.2f}")
        ths = np.arange(.02, .98, .01); q = [(judge(M, J, cap, th)[0], th) for th in ths]; best = max((x for x in q if x[0][0] and x[0][1] / x[0][0] >= .63), key=lambda x: x[0][1], default=None)
        if best: t, per, conf = judge(M, J, cap, best[1]); print("  at 0.63 right:", t.astype(int).tolist(), "over", round(best[1], 2), "found per kind", dict(per), "\n  wrong names (true, given):", {f"{a} as {b}": n for (a, b), n in conf.items() if a != b})
        t, per, _ = judge(M, J, cap, .3, True); print("  with tables, over 0.3:", t.astype(int).tolist(), dict(per), flush=True)
