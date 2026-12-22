"""The two extra score rows for the radar's own echo: finished profiles of a villa in, profiles in the same format out. CALCULATED on simulated scans; BEST CASE for the fit, because copy and filter come from the same outer wall echo.
  row 2: panel tilted up 10 degrees and one filter for all sides taken out (form 'quiet' of own_body_four.py, chosen on G501)      row 3: no tilt, no fit
Metal plate 45 x 40 cm, 5 mm random sway of the panel, receiver noise 70 dB under the outer wall in the data the filter is fitted on.
Sway and noise are used for making and fitting the copy; in the output both are gone again, so that a row differs from the plain scan only by what is left of the copy and by what the fit took from the house.
WHAT USES THE TRUTH: building the copy needs the reflection of the outer wall (villa.py: material and thickness), as the physics does. THE FIT uses only the scan, the standing distance, the antenna heights and the plate; no plan, no wall loss. Side length = the length of the walk in the file, 0.4 m off at both ends.
    rows(files, villa) -> {2: {name: S}, 3: {name: S}}, S as in the files (sums, not divided by n)
Usage: VILLA=G501 python own_body_rows.py west east back [boom]   ->  results/oneside/around/profile_own2 and profile_own3 (same file names, all other fields unchanged, marks own_body, own_body_note)"""
import os, sys, zlib; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ("..", ".")]; os.environ.setdefault("HARD", "1")
import numpy as np, own_body_tilt as T
C = .299792458; DD, WIDE, TILT, SWAY, NOISE = .2, .6, 10., .005, -70.
def offsets(z):                                       # height of sender and receiver from the middle of their own panel; heights closer than 0.35 m belong to one panel
    u = np.unique(np.round(z, 2)); part = np.split(u, np.flatnonzero(np.diff(u) > .35) + 1); mid = {h: q.mean() for q in part for h in q}; return [(h1 - mid[h1], h2 - mid[h2]) for h1, h2 in np.round(z, 2)]
def wallecho(P, d): e = P[:, :, np.abs(d) < .1]; return np.take_along_axis(e, np.abs(e).argmax(2)[:, :, None], 2)[:, :, 0]
def copy(P, m, tilt, wall):
    """The wall echo twice, summed over the plate. Needs the true wall reflection for each band part."""
    x, d, f, a, k = (m[q] for q in ("x", "d", "f", "a", "k")); r = wallecho(P, d); med = np.median(np.abs(r), 1); out = np.zeros_like(P); src = np.where(d[None, None, :, None] < WIDE, P, 0)
    for p, off in enumerate(m["off"]):
        H = T.height(a, tilt, *off)
        for b in range(4):
            rng = np.random.default_rng(zlib.crc32(f"{m['key'][p]} {b}".encode())); s = (T.F >= f[b]) & (T.F <= f[b + 1]); fc = (f[b] + f[b + 1]) / 2; gain = np.sqrt(np.mean(abs(H[s]) ** 2)) * fc / C / (2 * a) * np.exp(2j * np.pi * rng.random()) * np.exp(-4j * np.pi * fc * .02 / C); B = 0
            for u in np.linspace(-.225, .225, 19):
                i = np.clip(np.interp(x + u / 2, x, np.arange(len(x))), 0, len(x) - 1); lo = np.floor(i).astype(int); hi = np.minimum(lo + 1, len(x) - 1); t = (i - lo)[:, None]
                B = B + .025 * np.exp(-2j * np.pi * fc / C * u * u / (2 * a)) * ((r[p, lo, b][:, None] * (1 - t) + r[p, hi, b][:, None] * t) / med[p, b] * wall[b]) * (src[p, lo, :, b] * (1 - t) + src[p, hi, :, b] * t)
            out[p, :, k:, b] = B[:, :P.shape[2] - k] * gain
    return out
def fit(D, M, tilt):
    """One complex number for each height pair and band part, over all sides. Sees scans and distances only."""
    E = [np.zeros_like(q) for q in D]
    for key in sorted({q for m in M for q in m["key"]}):
        for b in range(4):
            use = [(i, m["key"].index(key)) for i, m in enumerate(M) if key in m["key"]]; tot = sum(len(M[i]["at"]) for i, _ in use); at0 = 0; t, Z, Y, w, full = [], [], [], [], []
            for i, p in use:
                q, m = D[i], M[i]; ok, at, k = m["ok"], m["at"], m["k"]; r = wallecho(q, m["d"])[p, :, b]; s = (T.F >= m["f"][b]) & (T.F <= m["f"][b + 1]); kn = np.sqrt(np.mean(abs(T.height(m["a"], tilt, *m["off"][p])[s]) ** 2)) / (2 * m["a"])
                base = np.zeros(q.shape[1:3], complex); base[:, k:] = np.where(m["d"][None] < WIDE, q[p, :, :, b], 0)[:, :q.shape[2] - k] * (r / np.median(abs(r[ok])))[:, None] * kn; full.append(base)
                g = base[ok][:, at]; ph = (r / abs(r))[ok]; z = np.zeros((g.size, tot), complex); z[:, at0:at0 + len(at)] = np.kron(ph[:, None], np.eye(len(at))); at0 += len(at); y = q[p][ok][:, at, b].ravel(); t.append(g.ravel()); Z.append(z); Y.append(y); w.append(np.full(len(y), 1 / np.sqrt(np.median(abs(y) ** 2))))
            t, Y, w = map(np.concatenate, (t, Y, w)); s = abs(t * w).max() / w.max(); A = np.c_[t / s, np.concatenate(Z)]; u = w.copy()
            for _ in range(12): h = np.linalg.lstsq(A * u[:, None], Y * u, rcond=1e-6)[0]; res = abs(Y - A @ h) * w; u = w / np.sqrt(np.maximum(res, .2 * np.median(res)))
            for (i, p), base in zip(use, full): E[i][p, :, :, b] = base / s * h[0]
    return E
def rows(files, seed=1, parts=False):
    import villa as V; from wall_budget import slab, g
    P, M, n = [], [], []
    for i, q in enumerate(files):
        x, d, f, a = q["x"], q["d"], q["f"], float(q["dist"]); N = np.maximum(q["n"], 1e-9)[:, :, None, None]; P.append(q["S"] / N); n.append(N)
        M.append(dict(x=x, d=d, f=f, a=a, k=int(round(a / (d[1] - d[0]))), at=np.flatnonzero(abs(d - a) < DD), ok=(x > x[0] + .4) & (x < x[-1] - .4), off=offsets(q["z"]), key=[f"{h1:.2f} {h2:.2f}" for h1, h2 in np.round(q["z"], 2)]))
    f = M[0]["f"]; wall = [np.sqrt(np.mean(abs(slab(np.linspace(f[b], f[b + 1], 9) * 1e9, *g("out"), .2)[0]) ** 2)) for b in range(4)]; fc = (f[:-1] + f[1:]) / 2; Q, e1, c2, c3 = [], [], [], []
    for i, (p, m) in enumerate(zip(P, M)):
        rng = np.random.default_rng(100 * seed + i); e = np.exp(-4j * np.pi * rng.normal(0, SWAY, len(m["x"]))[None, :, None, None] * fc / C); top = np.sqrt(np.median((abs(wallecho(p, m["d"])[:, m["ok"]]) ** 2).mean((0, 2)))); no = (rng.normal(size=p.shape) + 1j * rng.normal(size=p.shape)) / np.sqrt(2) * top * 10 ** (NOISE / 20)
        c = copy(p, m, TILT, wall) * e ** 2; e1.append(e); c2.append(c); c3.append(copy(p, m, 0., wall) * e); Q.append(p * e + c + no)
    E = fit(Q, M, TILT); left = [(c - x) * np.conj(e) for c, x, e in zip(c2, E, e1)]; out = {2: [((p + l) * N).astype(np.complex64) for p, l, N in zip(P, left, n)], 3: [((p + c) * N).astype(np.complex64) for p, c, N in zip(P, c3, n)]}
    return (out, P, M, left, c3) if parts else out
if __name__ == "__main__":
    v, names = os.environ["VILLA"].split("_")[0], sys.argv[1:]; R = "results/oneside/around/profile"; files = [dict(np.load(f"{R}/{v}_{s}.npz", allow_pickle=False)) for s in names]; out, P, M, left, c3 = rows(files, parts=True)
    db = lambda q, m: 10 * np.log10(np.median((abs(q[:, m["ok"]][:, :, m["at"]]) ** 2).mean((0, 2, 3))))
    for s, p, m, l, c in zip(names, P, M, left, c3): top = 10 * np.log10(np.median((abs(wallecho(p, m["d"])[:, m["ok"]]) ** 2).mean((0, 2)))); print(f"{v} {s:6s} depth {m['a']:.2f} m, dB under the outer wall: scan {db(p, m) - top:6.1f} | row 2 leaves {db(l, m) - top:6.1f} (best case) | row 3 adds {db(c, m) - top:6.1f}")
    for r in (2, 3):
        os.makedirs(f"{R}_own{r}", exist_ok=True)
        for s, q, S in zip(names, files, out[r]): np.savez_compressed(f"{R}_own{r}/{v}_{s}.npz", **{**q, "S": S}, own_body=r, own_body_note=("tilt 10 degrees, one filter, best case", "no tilt, no fit")[r - 2])
