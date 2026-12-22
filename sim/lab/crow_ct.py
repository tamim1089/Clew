"""Crow: walls from the loss on many lines between two units on opposite sides, 22 m out. Calculated, no tracing.
Straight lines at -60..60 degrees, front with back and west with east. A wall costs about 10 dB (each wall drawn 8 to 14), more on a slant (up to 3x).
Outer walls assumed known and taken off. Inner doors half shut (3 dB), half open. Upstairs: both units at first floor height, same sum on the upper plan.
width "thin" is a ray; a frequency gives the first Fresnel zone, averaged in amplitude, and the fit is told the width.
  python sim/lab/crow_ct.py tune          smoothing and limits on G502
  python sim/lab/crow_ct.py test          G503 with what tune saved (ct_frozen.json)"""
import sys, os, json, importlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, scipy.sparse as sp, proof_edge_rule as E, crane_controls as C
OUTF = "docs/debate/agents/crow/ct_frozen.json"; OFF = 22.0; W0 = 15.0; DC, DA = 0.1, 0.25
def plan(villa, floor):
    os.environ.update(HARD="1", VILLA=villa, SIDE="west"); import villa as V; importlib.reload(V)
    z = 0.1 if floor == 0 else 3.6
    return V.OUT["depth"], [w for w in V.WALLS if w.get("grp") == "in" and w["z"][0] <= z + 1.0 <= w["z"][1]]
def lines(D):
    P, Q = [], []
    for axis, L, other in ((0, W0, D), (1, D, W0)):                      # axis 0: units front and back; 1: west and east
        for th in np.radians(np.arange(-60, 61, 5)):
            for c in np.arange(-2, L + 2, 0.15):
                p = np.array([c - np.tan(th) * (other / 2 + OFF), -OFF]); q = np.array([c + np.tan(th) * (other / 2 + OFF), other + OFF])
                if axis: p, q = p[::-1], q[::-1]
                P.append(p); Q.append(q)
    return np.array(P), np.array(Q)
def shifted(P, Q, s):
    d = Q - P; n = np.c_[-d[:, 1], d[:, 0]] / np.linalg.norm(d, axis=1)[:, None]; return P + s * n, Q + s * n
def crossing(P, Q, i, at):
    """for lines and a wall plane coordinate i == at: other coordinate at the crossing and slant factor (nan if no crossing)"""
    d = Q - P
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (at - P[:, i]) / d[:, i]; y = P[:, 1 - i] + t * d[:, 1 - i]; k = np.minimum(np.linalg.norm(d, axis=1) / np.abs(d[:, i]), 3.0)
    ok = (t > 0) & (t < 1); return np.where(ok, y, np.nan), np.where(ok, k, 0)
def truth_loss(P, Q, walls, boxes, rng_w):
    L = np.zeros(len(P))
    for w, (db, shut) in zip(walls, rng_w):
        i = 0 if w["axis"] == "y" else 1; y, k = crossing(P, Q, i, w["at"])
        hit = (y >= w["a"]) & (y <= w["b"]); loss = np.full(len(P), db)
        for n, (d0, d1) in enumerate(w["doors"]): loss[(y >= d0) & (y <= d1)] = 3.0 if shut[n % len(shut)] else 0.0
        L += np.where(hit, loss * k, 0)
    for x0, x1, y0, y1, db in boxes:
        d = Q - P
        with np.errstate(divide="ignore", invalid="ignore"):
            tx = np.sort(np.c_[(x0 - P[:, 0]) / d[:, 0], (x1 - P[:, 0]) / d[:, 0]], axis=1); ty = np.sort(np.c_[(y0 - P[:, 1]) / d[:, 1], (y1 - P[:, 1]) / d[:, 1]], axis=1)
        L += db * (np.maximum(tx[:, 0], ty[:, 0]) < np.minimum(tx[:, 1], ty[:, 1]))
    return L
def matrix(P, Q, D):
    """unknowns: walls at constant x (column 0.1 m, piece 0.25 m along y), then walls at constant y"""
    blocks = []
    for i, across, along in ((0, W0, D), (1, D, W0)):
        nc, na = int(round(across / DC)), int(np.ceil(along / DA)); R, Cc, Vv = [], [], []
        for c in range(1, nc - 1):
            y, k = crossing(P, Q, i, (c + .5) * DC)
            r = np.flatnonzero((y >= 0) & (y < along)); R.append(r); Cc.append(c * na + (y[r] / DA).astype(int)); Vv.append(k[r])
        blocks.append((sp.csr_matrix((np.concatenate(Vv), (np.concatenate(R), np.concatenate(Cc))), shape=(len(P), nc * na)), nc, na))
    return sp.hstack([b[0] for b in blocks]).tocsr(), [(b[1], b[2]) for b in blocks]
def widths(f):
    if f is None: return [(0.0, 1.0)]
    F = np.sqrt(3e8 / f * (OFF + 7.5) / 2); s = np.linspace(-F, F, 9); w = np.exp(-.5 * (s / (F / 2)) ** 2); return list(zip(s, w / w.sum()))
def solve(A, shape, d, sig, lam1, lam2, iters=250):
    def smooth(m):
        g = np.zeros_like(m); o = 0
        for nc, na in shape:
            x = m[o:o + nc * na].reshape(nc, na); h = np.zeros_like(x); df = np.diff(x, axis=1); h[:, 1:] += df; h[:, :-1] -= df; g[o:o + nc * na] = h.ravel(); o += nc * na
        return g
    AT = A.T.tocsr(); v = np.random.default_rng(0).random(A.shape[1])
    for _ in range(15): v = AT @ (A @ v); n = np.linalg.norm(v); v /= n
    Lip = n / sig ** 2 + 4 * lam2; m = z = np.zeros(A.shape[1]); t = 1.0
    for _ in range(iters):
        g = AT @ (A @ z - d) / sig ** 2 + lam2 * smooth(z); new = np.maximum(z - (g + lam1) / Lip, 0); t2 = (1 + np.sqrt(1 + 4 * t * t)) / 2; z = new + (t - 1) / t2 * (new - m); m, t = new, t2
    return m
def images(m, shape, D):
    """[lanes, v] level for walls at constant x (lanes along y) and walls at constant y (lanes along x), on the wall rule's kind of grid"""
    out = []; o = 0
    for (nc, na), along, across in zip(shape, (D, W0), (W0, D)):
        x = m[o:o + nc * na].reshape(nc, na); o += nc * na
        u = np.arange(.5, along - .5, .1); v = np.arange(.6, across - .6, .03)
        A = np.array([np.interp(v, (np.arange(nc) + .5) * DC, x[:, min(int(q / DA), na - 1)]) for q in u]); out.append((u, v, A))
    return out
def on_marks(u, v, A, T):
    C_on = C.on_at(np.where(A > 0.05, A, -999.), T); return [(k, v[j]) for k, j in zip(*np.nonzero(C_on))]
def score(u, walls, axis, M, shift=0.0):
    W = [dict(w, axis="y") for w in walls if w["axis"] == axis]; return E.score(u, W, M, shift)
CASES = [("thin line, 1 dB", None, 1., False), ("thin line, 3 dB", None, 3., False), ("thin, 1 dB, furniture and floor", None, 1., True), ("thin, 3 dB, furniture and floor", None, 3., True),
         ("2.4 GHz wide, 1 dB", 2.4e9, 1., False), ("6 GHz wide, 1 dB", 6e9, 1., False), ("2.4 GHz wide, 3 dB, furniture and floor", 2.4e9, 3., True)]
def data(villa, floor, f, noise, clutter, kind=False):
    D, walls = plan(villa, floor); rng = np.random.default_rng([7, int(villa[1:]), floor]); P, Q = lines(D)
    rw = [(float(rng.uniform(8, 14)), rng.random(6) < .5) for _ in walls]
    boxes = []
    if clutter:
        for _ in range(10):
            x, y = rng.uniform(.5, W0 - 2), rng.uniform(.5, D - 2); w, h = (rng.uniform(.6, 2), rng.uniform(.4, .9)) if rng.random() < .5 else (rng.uniform(.4, .9), rng.uniform(.6, 2))
            boxes.append((x, x + w, y, y + h, rng.uniform(2, 9)))
    amp = 0; A = 0
    for s, wt in widths(f):
        p, q = shifted(P, Q, s); L = truth_loss(p, q, walls, boxes, rw); amp = amp + wt * (L if kind else 10 ** (-L / 20))
        a, shape = matrix(p, q, D); A = A + wt * a
    d = (amp if kind else -20 * np.log10(amp)) + noise * rng.standard_normal(len(P))
    if clutter: d = d - 20 * np.log10(np.abs(1 + .5 * np.exp(1j * rng.uniform(0, 2 * np.pi, len(P))))) 
    keep = np.asarray(A.sum(1)).ravel() > 0
    return D, walls, A.tocsr()[keep], shape, d[keep]
def rate(villa, floor, D, walls, m, shape, T):
    out = {}
    for axis, (u, v, A) in zip(("y", "x"), images(m, shape, D)):
        M = on_marks(u, v, A, T); s, w, drawn = score(u, walls, axis, M); out[axis] = (s, w, drawn, score(u, walls, axis, M, 1.0)[0], score(u, walls, axis, M, 2.5)[0])
    return out
def alive(r): return r[0] >= .5 and r[1] <= .3 and max(r[3], r[4]) < r[0] / 2
def show(name, floor, T, out):
    for axis, r in out.items():
        print(f"  {name:40s} {'ground' if not floor else 'upper '} {'front-back walls' if axis == 'y' else 'side-side walls '} limit {T:.1f} dB: shown {r[0]:.2f} wrong {r[1]:.2f} ({r[2]:.0f} m drawn) moved {r[3]:.2f}/{r[4]:.2f} {'ALIVE' if alive(r) else 'dead'}", flush=True)
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "wide":      # the kindest reading of width: everything picked again on G502 for each case, then G503 once
        for kind in (True, False):
            for f in (2.4e9, 6e9):
                name = f"{f/1e9:g} GHz wide, 1 dB, " + ("loss averaged in dB, fit exact" if kind else "averaged in amplitude")
                D, walls, A, shape, d = data("G502", 0, f, 1., False, kind); best = None
                for l1, l2 in ((.01, .3), (.01, 3.), (.01, 30.), (.1, 3.)):
                    m = solve(A, shape, d, 1., l1, l2, 400)
                    for T in (.3, .5, 1., 1.5, 2., 3., 4.):
                        o = rate("G502", 0, D, walls, m, shape, T); sc = np.mean([o[a][0] - o[a][1] for a in o])
                        if best is None or sc > best[0]: best = (sc, l1, l2, T, o)
                _, l1, l2, T, o = best; show("G502 " + name, 0, T, o)
                D, walls, A, shape, d = data("G503", 0, f, 1., False, kind); show("G503 " + name, 0, T, rate("G503", 0, D, walls, solve(A, shape, d, 1., l1, l2, 400), shape, T))
    elif mode == "tune":
        D, walls, A, shape, d = data("G502", 0, None, 1., False); best = None
        for l1 in (.01, .1, 1.):
            for l2 in (.3, 3., 30.):
                m = solve(A, shape, d, 1., l1, l2)
                for T in (1., 2., 3., 4., 5., 6., 8.):
                    o = rate("G502", 0, D, walls, m, shape, T); sc = np.mean([o[a][0] - o[a][1] for a in o])
                    if best is None or sc > best[0]: best = (sc, l1, l2, T)
        _, l1, l2, _ = best; F = {"l1": l1, "l2": l2, "T": {}}; print(f"G502, {len(d)} lines; smoothing picked: l1 {l1}, l2 {l2}")
        for name, f, noise, cl in CASES:
            D, walls, A, shape, d = data("G502", 0, f, noise, cl); m = solve(A, shape, d, noise, l1, l2); b = None
            for T in (.5, 1., 1.5, 2., 3., 4., 5., 6., 8.):
                o = rate("G502", 0, D, walls, m, shape, T); sc = np.mean([o[a][0] - o[a][1] for a in o])
                if b is None or sc > b[0]: b = (sc, T, o)
            F["T"][name] = b[1]; show(name, 0, b[1], b[2])
        json.dump(F, open(OUTF, "w"))
    else:
        F = json.load(open(OUTF))
        for name, f, noise, cl in CASES:
            for villa, floor in (("G503", 0), ("G503", 1), ("G502", 1)):
                D, walls, A, shape, d = data(villa, floor, f, noise, cl); m = solve(A, shape, d, noise, F["l1"], F["l2"]); T = F["T"][name]
                show(villa + " " + name, floor, T, rate(villa, floor, D, walls, m, shape, T))
