# COPY for houses of any width, written by sim/wide/build.py from sim/lab/lines4_echo.py, md5 a5b948ee2ba66334ea0295311753441c. Do not edit here.
import os as _o, sys as _s; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import use
"""Ground floor walls from the raw echo (simulated): every 0.5 m piece at every depth gets a chance of being a wall from the complex echo itself (small copies of scan_small.py), then the best set of pieces is chosen for the whole floor (lines4_plan.py).
Per side and antenna row: level under the outer wall, frequency shape against the outer wall, agreement with phase over the height pairs, what lies nearer, and the distance to every known copy depth (an input, no switch). The side that stands nearer comes first.
Usage: PYTHONPATH=sim:sim/lab python lines4_echo.py features <profile folder> <out folder> <villa> ...      G400 to G440 are refused
       python lines4_echo.py places <out folder> <villa> ...         separation per place, each villa left out in turn
       python lines4_echo.py score <out folder> <out json> <villa> ...   both passes, each villa left out in turn, limit chosen on the others"""
import os, sys, json, subprocess, numpy as np
from scipy.ndimage import uniform_filter1d as uf, maximum_filter1d as mf, median_filter
DY, PC, OUTER, INNER = .05, .5, .14, .087                                              # across step, piece, extra depth read behind the outer wall and behind each inner wall
ROWS = dict(low=(1.9, 2.4), high=(2.8, 3.3), mid=(1.4, 1.9), foot=(.3, .7)); SCANS = dict(west=("west", "westlow", "westfoot"), east=("east", "eastlow", "eastfoot"), back=("back", "backlow", "backfoot"), front=("boom", "frontlow", "frontfoot")); AX = dict(x=("front", "back"), y=("west", "east"))
NAMES = ["level", "over 2 m level", "contrast", "peak", "shape distance", "phase pairs"]
BAND = ("shape distance",)                    # only used WITH_BAND=1, and then only to take walls away (see left_out)
CLEAN = os.environ.get("CLEAN") == "1"            # high row: the neighbour's copies taken out first (up_subtract.py version 1, frozen, as in up_subtract_score.py)
ZONE = .10                                     # no wall is drawn this near to a neighbour copy of the nearer side, those metres are counted by themselves
GARDEN_ERR = 1.                                # dB, random error of the garden wall's shape per band part and metre of wall, as if measured on site
WITH = os.environ.get("WITH_BAND") == "1"
dB = lambda q: 20 * np.log10(np.maximum(q, 1e-9))


def wide(S, x):
    """Copy of scan_small.wide, which cannot be imported without loading a villa: files with a place every 0.1 m to the older form, every 0.2 m."""
    if x[1] - x[0] > .15: return S, x
    i = np.arange(2, len(x) - 2, 2); return sum(c * S[:, i + k] for k, c in zip(range(-2, 3), (1 / 3, 2 / 3, 1, 2 / 3, 1 / 3))), x[i]


def neighbour_out(S, x, d, f, a, n):
    from up_subtract import subtract
    S = S.astype(complex)
    for D in (n - a, n, 2 * n - a):
        if D < d[-1] - .5: S = S - subtract(S, x, d, f, D, 1, 0, (0,))
    return S


def row_features(S, d, G):
    """S (pair, place, depth, band), G (place, band) shape of the garden wall in dB -> {name: (place, depth)}, all relative to the outer wall at the same place."""
    near = np.abs(d) < .2; A = np.sqrt((np.abs(S) ** 2).mean(0)); raw = dB(A); A = A / np.maximum(uf(A[:, near].max(1), 5, axis=0)[:, None], 1e-15); b = dB(A); lv = b.mean(-1); T = S.sum(-1); one = T.sum(0)
    ref = np.maximum(uf(np.abs(one[:, near]).max(1), 5, axis=0), 1e-15)[:, None]; run = lambda q, k: uf(q.real, k, axis=0) + 1j * uf(q.imag, k, axis=0); far = np.stack([np.median(lv[:, [q for q in range(max(j - 33, 0), min(j + 34, len(d))) if abs(q - j) >= 8]], 1) for j in range(len(d))], 1)
    mid = lambda q: q - q.mean(-1, keepdims=True); cs = mid(uf(raw, 5, axis=0)) - 2 * mid(uf(raw[:, near].max(1), 5, axis=0))[:, None] - mid(G)[:, None]                                # shape over 1 m of wall against the outer wall's echo squared times the garden wall, which is what a copy looks like
    return dict(zip(NAMES, [lv, dB(np.abs(run(one, 11)) / ref), lv - far, lv - mf(lv, 11, axis=1), np.sqrt((cs ** 2).mean(-1)), np.abs(one) / np.maximum(np.abs(T).sum(0), 1e-15)]))


def copies(g, a, n):
    """Known copy depths as read in the profile: garden wall, neighbour."""
    G = [g, 2 * g, g - a, 2 * g - a]; N = [] if n is None else [n, n - a, 2 * n - a, n - 2 * a, n + g, n + g - a]; return [q for q in G if q > .3], [q for q in N if q > .3]


def features(prof, v, H):
    """H: facts of the house {W, DEPTH, GAPS, DISTS, NB, T}. -> {axis: (X (piece, across, n), Y, order, own depth of the nearer side, distance to the nearest copy)}"""
    out = {}
    for ax, pq in AX.items():
        w, D = (H["W"], H["DEPTH"]) if ax == "x" else (H["DEPTH"], H["W"]); nx, ny = int(np.ceil(w / PC)), int(np.ceil(D / DY)); at = (np.arange(ny) + .5) * DY; side = {}
        for s in pq:
            own = at if s in ("front", "west") else D - at; F = []; err = np.random.default_rng([int(v[1:]), ord(s[0])]).normal(0, GARDEN_ERR, (int(max(w, D)) + 2, 4))
            for r, (lo, hi) in ROWS.items():
                S = None
                for k in SCANS[s]:
                    f = f"{prof}/{v}_{k}.npz"
                    if not os.path.exists(f): continue
                    q = np.load(f); m = (q["z"][:, 0] >= lo - .01) & (q["z"][:, 1] <= hi + .01)
                    if m.any(): (S, x), d, tag = wide(q["S"][m], q["x"]), q["d"], (int(q["rays"]), str(q["ray_share"]), str(q["seams"])); H.setdefault("set", set()).add(tag)
                    if m.any() and r == "high" and CLEAN and H["NB"].get(s): S = neighbour_out(S, x, d, q["f"] * 1e9, float(q["dist"]), H["NB"][s])
                    if m.any(): break
                if S is None: F += [np.full((nx, ny), np.nan)] * (len(NAMES) + 2); continue
                f = row_features(S, d, err[np.clip(x, 0, None).astype(int)]); f["loudest nearer"] = np.maximum.accumulate(np.where((d > .5)[None], f["level"], -90), 1); f["inner copy"] = np.where((d > H["GAPS"][s] + .5)[None], np.stack([f["level"][:, np.abs(d - (t - H["GAPS"][s])).argmin()] for t in d], 1), -90)
                j = np.array([np.abs(d - (o + OUTER)).argmin() for o in own]); P = [np.flatnonzero(np.abs(x - (i + .5) * PC) <= .26) for i in range(nx)]
                for n, q in f.items(): q = mf(q, 3, axis=1) if n in ("level", "over 2 m level", "contrast", "peak") else q; F.append(np.stack([q[p].mean(0) if len(p) else np.full(len(d), np.nan) for p in P])[:, j])
            cg, cn = copies(H["GAPS"][s], H["DISTS"][s], H["NB"].get(s)); dist = [np.min([np.abs(own + OUTER - c) for c in q] or [np.full(ny, 3.)], 0) for q in (cg, cn)]; F += [np.repeat(q[None], nx, 0) for q in (own, *dist)]; side[s] = np.stack(F, -1).astype(np.float32)
        H.setdefault("zone", {})[ax] = [bool(z) for z in [any(abs((t if near0 else D - t) + OUTER - c) <= ZONE for c in ((n, n - H["DISTS"][s], 2 * n - H["DISTS"][s]) if n else ())) for t in at for near0 in [t <= D / 2] for s in [pq[0] if near0 else pq[1]] for n in [H["NB"].get(s)]]]
        a, b = side[pq[0]], side[pq[1]]; first = (at <= D / 2)[None, :, None]; X = np.concatenate([np.where(first, a, b), np.where(first, b, a)], -1); Y = np.zeros((nx, ny), np.int8); O = np.zeros((nx, ny), np.int8); p = (np.arange(nx) + .5) * PC
        for i in range(nx):
            on = sorted(t for t, sp in H["T"][ax] if any(u <= p[i] <= e for u, e in sp))
            for t in on: Y[i, np.abs(at - t) <= .4] = -1
            for k, t in enumerate(on): Y[i, np.abs(at - t) <= .13] = 1; O[i, np.abs(at - t) <= .13] = min(k, len(on) - 1 - k) + 1
        Y[:, (at < .4) | (at > D - .4)] = -1; n = X.shape[-1] // 2; out[ax] = (X, Y, O, np.repeat(np.minimum(at, D - at)[None], nx, 0), np.minimum(X[..., n - 2], X[..., n - 1]))
    return out


def house(v):
    """Facts of one villa, read in a process of its own because villa.py chooses the house when it is loaded."""
    assert not 400 <= int(v[1:]) <= 440, "final test villa, not to be opened"
    c = "import sys;sys.path.insert(0,%r);import use;import json,lines as L" % os.path.dirname(os.path.abspath(__file__)) + "\nP,A,V=L.P,L.A,L.H.V\nprint('@'+json.dumps(dict(W=float(A.W),DEPTH=float(A.DEPTH),GAPS={k:float(q) for k,q in V.GAPS.items()},DISTS={k:float(q) for k,q in V.DISTS.items()},NB={k:float(q['d']) for k,q in V.OUT['neighbours'].items()},T={a:[[float(t),[[float(p),float(q)] for p,q in s]] for _,t,s in P.truth(a)] for a in 'xy'})))"
    r = subprocess.run([sys.executable, "-W", "ignore", "-c", c], env=dict(os.environ, VILLA=v, HARD="1"), capture_output=True, text=True); assert r.returncode == 0, r.stderr[-400:]; return json.loads(r.stdout.split("@")[-1])


def columns():
    """Names of the inputs in order, nearer side then farther side."""
    return [f"{s} {n}" for s in ("near", "far") for n in [f"{r} {m}" for r in ROWS for m in NAMES + ["loudest nearer", "inner copy"]] + ["own depth", "to garden copy", "to neighbour copy"]]


def load(o, v):
    z = np.load(f"{o}/{v}.npz", allow_pickle=False); c = columns(); keep = [i for i, n in enumerate(c) if WITH or not n.endswith(BAND)]; assert z["x0"].shape[-1] == len(c), "features of an older form"
    return json.loads(str(z["house"])), {a: (z[f"{a}0"][..., keep], *(z[f"{a}{k}"] for k in range(1, 5))) for a in "xy"}


def fit(X, y, seed=0):
    from sklearn.ensemble import HistGradientBoostingClassifier as HG
    k = (y == 1) | (y == 0) & (np.random.default_rng(seed).random(len(y)) < .5); return HG(max_iter=200, learning_rate=.05, max_leaf_nodes=12, min_samples_leaf=80, l2_regularization=10., max_features=.3, early_stopping=False, random_state=seed).fit(X[k], y[k], sample_weight=np.where(y[k] == 1, 1., 2.))


def flat(L): return np.concatenate([q[a][0].reshape(-1, q[a][0].shape[-1]) for q in L for a in "xy"]), np.concatenate([q[a][1].ravel() for q in L for a in "xy"])
def guess(m, q): return {a: m.predict_proba(q[a][0].reshape(-1, q[a][0].shape[-1]))[:, 1].reshape(q[a][1].shape) for a in "xy"}


def second(q, P, H):
    """The echo features plus the first pass's chances along the line, at crossing walls and at the source of a copy."""
    out = {}
    for a, o in (("x", "y"), ("y", "x")):
        lo = lambda p: np.log(p.clip(1e-3, .999) / (1 - p.clip(1e-3, .999))); L = mf(lo(P[a]), 5, axis=1); n, ny = L.shape; c = mf(P[o], 7, axis=1); X = np.zeros((n, ny)); D = H["DEPTH"] if a == "x" else H["W"]
        for i in range(n): r = c[:, max(int(i * PC / DY) - 2, 0):int((i + 1) * PC / DY) + 3].max(1); X[i] = mf(r, 3)[(np.arange(ny) * DY / PC).astype(int).clip(0, len(r) - 1)]
        lf, rt = np.zeros_like(L), np.zeros_like(L)
        for A, order in ((lf, range(n)), (rt, range(n - 1, -1, -1))):
            t = np.zeros(ny); k = np.zeros(ny)
            for i in order: new = X[i] > .5; t = np.where(new, 0, t) + L[i]; k = np.where(new, 0, k) + 1; A[i] = t / k
        s = np.repeat(np.sort(L, 0)[n // 2:].mean(0)[None], n, 0); F = [lo(P[a]), L, *[uf(L, k, axis=0) for k in (3, 5, 9)], s, s - mf(s, 31, axis=1), L - mf(L, 31, axis=1), X, lf, rt]
        for sd in AX[a]:
            g = int(round(H["GAPS"][sd] / DY)); F.append(np.pad(L, ((0, 0), (g, 0)), constant_values=-7)[:, :ny] if sd in ("front", "west") else np.pad(L, ((0, 0), (0, g)), constant_values=-7)[:, g:])
        out[a] = (np.concatenate([q[a][0], np.stack(F, -1).astype(np.float32)], -1), *q[a][1:])
    return out


def beats(s, q, sel=None):
    """How often a true place scores over an empty one at the same depth (0.5 m bands): {order: value}, and over the places at known copy depths."""
    r = {}
    for name, f in (("nothing in front", lambda o: o == 1), ("one wall in front", lambda o: o == 2), ("all", lambda o: o > 0)):
        u = []
        for a in "xy":
            _, Y, O, dep, cd = q[a]
            for lo in np.arange(.4, 8, .5):
                b = (dep >= lo) & (dep < lo + .5); t = s[a][b & (Y == 1) & f(O)]; e = s[a][b & (Y == 0)]; c = s[a][b & (Y == 0) & (cd < .12)]
                t, e, c = (z[np.isfinite(z)] for z in (t, e, c))
                if len(t) and len(e) > 20: u.append((len(t), np.mean([(e < x).mean() + .5 * (e == x).mean() for x in t]), np.mean([(c < x).mean() + .5 * (c == x).mean() for x in t]) if len(c) > 10 else np.nan))
        if u: u = np.array(u); k = np.isfinite(u[:, 2]); r[name] = (np.average(u[:, 1], weights=u[:, 0]), np.average(u[k, 2], weights=u[k, 0]) if k.any() else np.nan, int(u[:, 0].sum()))
    return r


def only(q):
    """The same features without the band ones."""
    c = [n for n in columns() if WITH or not n.endswith(BAND)]; k = [i for i, n in enumerate(c) if not n.endswith(BAND)]; return {a: (q[a][0][..., k], *q[a][1:]) for a in "xy"}


lower = lambda A, B: {a: np.minimum(A[a], B[a]) for a in "xy"}


def chances(Tr, q):
    """Pass 1. With band features: the lower of a model without and a model with them, so they can take a wall away and never add one."""
    P = guess(fit(*flat([only(t) for t in Tr])), only(q)); return lower(P, guess(fit(*flat(Tr)), q)) if WITH else P


def left_out(D, names, two=True):
    """Chances for every villa from models that never saw it: (pass 1, pass 2)."""
    P1, P2 = {}, {}
    for v in names:
        tr = [u for u in names if u != v]; P1[v] = chances([D[u][1] for u in tr], D[v][1])
        if two and len(tr) > 1:
            inner = {u: chances([D[w][1] for w in tr if w != u], D[u][1]) for u in tr}; G = []
            for f in (only, lambda q: q) if WITH else (only,):
                S = [second(f(D[u][1]), inner[u], D[u][0]) for u in tr]; g = [guess(fit(*flat(S), seed=k), second(f(D[v][1]), P1[v], D[v][0])) for k in range(3)]; G.append({a: np.mean([h[a] for h in g], 0) for a in "xy"})
            P2[v] = lower(*G) if WITH else G[0]
    return P1, P2


def main():
    what, o = sys.argv[1], sys.argv[3 if sys.argv[1] == "features" else 2]
    if what == "features":
        os.makedirs(o, exist_ok=True)
        for v in sys.argv[4:]: H = house(v); q = features(sys.argv[2], v, H); tags = sorted(map(str, H.pop("set"))); H["scan settings"] = tags; H["clean"] = CLEAN; np.savez_compressed(f"{o}/{v}.npz", house=json.dumps(H), **{f"{a}{k}": x for a in "xy" for k, x in enumerate(q[a])}); print(v, "settings", tags, {a: q[a][0].shape for a in q}, "true pieces", {a: int((q[a][1] == 1).any(1).sum()) for a in q}, flush=True)
        return
    print("WITH the band features" if WITH else "WITHOUT the band features (the score that counts)"); names = sys.argv[3:] if what == "places" else sys.argv[4:]; assert len({os.path.realpath(f"{o}/{v}.npz") for v in names}) == len(names), "the same villa twice"; D = {v: load(o, v) for v in names}; sets = {str(D[v][0]["scan settings"]) for v in names}; seen = np.all([np.isfinite(D[v][1]["x"][0]).any((0, 1)) & np.isfinite(D[v][1]["y"][0]).any((0, 1)) for v in names], 0); c = [n for n in columns() if WITH or not n.endswith(BAND)]; print("rows and sides used, home for every villa:", sorted({" ".join(n.split()[:2]) for n, k in zip(c, seen) if k and n.split()[1] in ROWS}))
    for v in names:
        for a in "xy": D[v][1][a][0][..., ~seen] = np.nan
    print("cleaned" if all(D[v][0]["clean"] for v in names) else "as scanned" if not any(D[v][0]["clean"] for v in names) else "MIXED cleaned and not"); print("scan settings", sets, "" if len(sets) == 1 else "MIXED: do not use this result")
    say = lambda n, r: print(f"  {n:28s}", " | ".join(f"{k} {x[0]:.2f}, against copy depths {x[1]:.2f} ({x[2]} places)" for k, x in r.items()))
    if what == "places":
        P1, _ = left_out(D, names, False) if len(names) > 1 else ({}, {}); near = lambda v: {a: (*D[v][1][a][:4], D[v][1][a][0][..., c.index("near to neighbour copy")]) for a in "xy"}
        for v in names:
            print(v, "| a true place beats an empty one at the same depth (0.5 = chance), nearer side")
            for n in c:
                if n.startswith(("near low", "near high")) and n.endswith(("level", "contrast", "tilt", "shape distance", "phase pairs")): say(n, beats({a: D[v][1][a][0][..., c.index(n)] for a in "xy"}, D[v][1]))
            say("near high level, by NEIGHBOUR", beats({a: D[v][1][a][0][..., c.index("near high level")] for a in "xy"}, near(v)))
            if v in P1: say("LEARNED on the other villas", beats(P1[v], D[v][1])); say("LEARNED, copies by NEIGHBOUR", beats(P1[v], near(v)))
        return
    import lines4 as Q, lines4_plan as W, lines4_close as C, lines4_two as R
    P1, P2 = left_out(D, names); LIM = (.3, .5, .7, .8, .9, .95, .97, .98, .99, .995); J = {}; hid = lambda v, a, t: D[v][0]["zone"][a][min(int(t / DY), len(D[v][0]["zone"][a]) - 1)]; OUTT = {v: {a: [w_ for w_ in D[v][0]["T"][a] if not hid(v, a, w_[0])] for a in "xy"} for v in names}
    for P in (P1, P2):
        for v in names:
            for a in "xy": P[v][a] = np.where(np.array(D[v][0]["zone"][a])[None], 0, P[v][a])                # cannot tell, never drawn
    length = lambda T: sum(e - b for a in "xy" for _, sp in T[a] for b, e in sp); every, free = (sum(length(q) for q in z) for z in ([D[v][0]["T"] for v in names], OUTT.values())); print(f"cannot tell zone ({100 * ZONE:.0f} cm round neighbour copies): {every - free:.1f} of {every:.1f} real metres lie in it, they count as not shown below")
    for n, P in (("pass 1", P1), ("pass 2", P2)):
        w = {(v, t): W.solve(R.House(D[v][0]["W"], D[v][0]["DEPTH"]), {a: P[v][a].astype(np.float32) for a in "xy"}, t) for v in names for t in LIM}; S = {k: np.array([*map(float, Q.Y.score(x, D[k[0]][0]["T"])), C.twice(x)]) for k, x in w.items()}; bad = lambda s: s[3] / max(s[2] - s[4], 1e-9)
        for t in LIM: s = sum(S[v, t] for v in names); print(f"  {n}, limit {t}: shown {s[0] / s[1]:.3f}, wrong {s[3]:.1f} of {s[2] - s[4]:.0f} m ({bad(s):.3f})")
        for aim in (.01, .05, .2):
            pick = {v: next((t for t in LIM if bad(sum(S[u, t] for u in names if u != v)) <= aim), LIM[-1]) for v in names}; s = sum(S[v, pick[v]] for v in names); print(f"LEFT OUT {n}, aim {aim}: shown {s[0] / s[1]:.3f}, wrong {s[3]:.1f} of {s[2] - s[4]:.0f} m ({bad(s):.3f}); real metres outside the zone shown {sum(float(Q.Y.score(w[v, pick[v]], OUTT[v])[0]) for v in names) / max(sum(float(Q.Y.score(w[v, pick[v]], OUTT[v])[1]) for v in names), 1e-9):.3f} |", C.text([C.parts(w[v, pick[v]], D[v][0]["T"], D[v][0]["W"], D[v][0]["DEPTH"]) for v in names])); J[f"{n} {aim}"] = {v: [pick[v], *map(float, S[v, pick[v]]), w[v, pick[v]]] for v in names}
    json.dump(J, open(sys.argv[3], "w"), default=float)


if __name__ == "__main__": main()
