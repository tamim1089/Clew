"""Does the echo cover metres? Rule in docs/debate/agents/ant/journey.md. A CALCULATION with interpolated wall loss on Wolf's old traced paths; not converged, nothing measured. Sizes and motions assumed.
Prior work: Wi-Vi (https://www.mit.edu/~fadel/papers/wivi-paper.pdf), static echo cancelled, motion read over time.
  ... ant_journey.py <folder with slim_G501.npz, slim_G503.npz> <out.jsonl>   (again until DONE)      ... ant_journey.py table <out.jsonl>"""
import sys, os, json, time, numpy as np; sys.path.insert(0, "sim/lab")
import wolf_people_far as W, ant_movers as M
RATE, DUR = 80, 20.0; W.RATE, W.T, W.n = float(RATE), DUR, int(RATE * DUR); W.t = t = np.arange(W.n) / RATE; M.t, M.n = t, W.n; n = W.n
NT = 21; SIG1 = W.SIG1 * np.sqrt(NT / 13); W.F = M.F = F = np.linspace(2.400e9, 2.4835e9, NT); C0 = W.C0; LAM = C0 / F.mean()
SIGMA = np.float32(SIG1 * np.sqrt(2) * np.sqrt(1e-6 / .025) * np.sqrt(2400))     # noise per look of 1/80 s, same energy bookkeeping as ant_track.py
UNITS = (1, 7); WIN, HOP, NF = 40, 20, 64; hann = np.hanning(WIN).astype(np.float32); taper = np.hanning(NT + 2)[1:-1].astype(np.float32)
fr = np.fft.fftfreq(NF, 1 / RATE); USE = np.flatnonzero(np.abs(fr) * LAM / 2 >= .15); NEG = np.array([int(np.argmin(np.abs(fr + fr[i]))) for i in range(NF)])
CASES = ("adult", "child", "dog", "curtain then chair", "curtain and chair alternating", "ceiling fan", "swinging door", "robot vacuum", "passer-by", "noise only", "cat")
ASIZE = lambda db: 10 ** (-14 / 20) * np.sqrt(4 * np.pi) * F / C0 * 10 ** (db / 20)          # as am in wolf_people_far, without its pattern factor
def loss(S, st, spot, low):
    """one-way wall-and-ground factor at a spot: traced path strength over free space, per antenna of both rows"""
    P = len(S["P"]); k0 = (st * 2 * P + (P if low else 0) + spot) * 16; sl = slice(*np.searchsorted(S["key"], [k0, k0 + 16])); ant = S["I"][sl, 1].astype(int)
    a = np.abs(S["a"][sl]) * np.abs(S["fac"][sl][:, 0]) * (W.FC / 2.44e9); X = np.r_[S["P"][spot], .2 if low else 1.2]
    g = np.array([np.sqrt(np.sum(a[ant == j] ** 2)) for j in range(16)]); free = C0 / 2.44e9 / (4 * np.pi * np.linalg.norm(S["ant"][st] - X, axis=1))
    return 20 * np.log10(g / free + 1e-9)
def free_echo(S, st, X, kappa, db):
    """[look, row, pair, tone] of one point at X[look,3]; kappa[look,16] = one-way loss in dB; phase follows the true distance"""
    A = S["ant"][st]; R = np.linalg.norm(A[None] - X[:, None], axis=2).astype(np.float32)                    # [look, 16]
    leg = (10 ** (kappa / 20)).astype(np.float32)[:, :, None] * (C0 / F / (4 * np.pi))[None, None].astype(np.float32) / R[:, :, None] * np.exp(-2j * np.pi / C0 * R[:, :, None] * F[None, None]).astype(np.complex64)
    y = np.empty((n, 2, 16, NT), np.complex64); am = ASIZE(db).astype(np.float32)
    for row in (0, 1):
        for p, (i, j) in enumerate((i, j) for i in W.TX for j in W.RX): y[:, row, p] = leg[:, i + 8 * row] * leg[:, j + 8 * row] * am
    return y
def journey_of(S, st, spot, case, r):
    P = S["P"]; d = np.linalg.norm(P - P[spot], axis=1); d[spot] = 1e9; q = int(d.argmin()); e = (P[q] - P[spot]) / d[q]
    db, v, z, low = dict(adult=(-11, 1.0, 1.0, False), child=(-14, .9, .7, False), dog=(-14, 1.2, .3, True), cat=(-19, .8, .2, True))[case]
    s = np.clip((t - 8.0) * v, 0, 3.0); here = (t >= 8.0) & (t <= 8.0 + 3.0 / v)          # stands still before and after
    X = np.c_[P[spot] + s[:, None] * e, np.full(n, z)]; w = np.clip(s / d[q], 0, 1)[:, None]
    k = (1 - w) * loss(S, st, spot, low)[None] + w * loss(S, st, q, low)[None]
    y = free_echo(S, st, X, k, db); ph = r.uniform(0, 6.28)
    for side in (0, np.pi):          # legs: swing round the body, about 1.8 steps a second, only while walking
        sw = np.where(here, .25 * np.sin(2 * np.pi * .9 * t + ph + side), 0); y += free_echo(S, st, X + np.c_[sw[:, None] * e, np.full(n, -.5 * z)], k, db - 8)
    return y
def traced(S, st, spot, parts, low=False):
    return M.looks_in(S, st, spot, low, parts) * np.float32(np.sqrt(n) / 2)
def scene(S, st, spot, case, seed):
    r = np.random.default_rng(seed); other = (spot + 3) % len(S["P"])
    if case in ("adult", "child", "dog", "cat"): return journey_of(S, st, spot, case, r)
    if case.startswith("curtain"):
        a = traced(S, st, spot, M.mover("curtain", r, None)[1]); b = traced(S, st, other, M.mover("chair", r, None)[1])
        first = (t < 10) if case == "curtain then chair" else ((t // 5) % 2 == 0); return np.where(first[:, None, None, None], a, b)
    ang = r.uniform(0, 6.28); e = np.array([np.cos(ang), np.sin(ang), 0]); side = np.array([-e[1], e[0], 0])
    if case == "ceiling fan":
        p = r.uniform(0, 6.28); return traced(S, st, spot, [(-18 - 6, M.rot(rad, 200 / 60, p + q * 2.094)) for q in range(3) for rad in (.15, .3, .45, .6)])
    if case == "swinging door":
        th = np.pi / 4 * (1 - np.cos(np.pi * np.clip(t - 6, 0, 1.5) / 1.5)) - np.pi / 4 * (1 - np.cos(np.pi * np.clip(t - 11, 0, 1.5) / 1.5))
        return traced(S, st, spot, [(-9, rad * ((np.cos(th) - 1)[:, None] * e + np.sin(th)[:, None] * side)) for rad in (.15, .35, .55, .75, .9)])
    if case == "robot vacuum":          # 0.3 m/s straight, over low paths
        X = np.c_[S["P"][spot] + (.3 * (t - 10))[:, None] * e[:2], np.full(n, .1)]; return free_echo(S, st, X, np.tile(loss(S, st, spot, True), (n, 1)), -14)
    if case == "passer-by":
        X = np.c_[r.uniform(2, 6) + 1.2 * np.clip(t - 7, 0, 5), np.full(n, -8.0), np.full(n, 1.0)]; return free_echo(S, st, X, np.zeros((n, 16)) + 20 * np.log10(np.sqrt(6.3)), -11)
    return np.zeros((n, 2, 16, NT), np.complex64)
def mapper(S, st, D):
    gx, gy = np.meshgrid(np.arange(-8, 23.1, .8), np.arange(-14, D + .1, .8)); cells = np.c_[gx.ravel(), gy.ravel(), np.ones(gx.size)]; inside = (cells[:, 0] >= 0) & (cells[:, 0] <= 15) & (cells[:, 1] >= 0)
    d = np.linalg.norm(cells[:, None] - S["ant"][st][None], axis=2) + .25; R = np.array([[d[:, i + 8 * q] + d[:, j + 8 * q] for i in W.TX for j in W.RX] for q in (0, 1)])
    A = [(np.exp(2j * np.pi / C0 * F[None, :, None] * R[q][:, None, :]) * taper[None, :, None]).astype(np.complex64).reshape(16 * NT, -1) for q in (0, 1)]
    norm = float((hann ** 2).sum() * 16 * (taper ** 2).sum())
    def slice_map(z, row):          # z: [looks, channels] in noise units
        Y = np.fft.fft(z * hann[:, None], NF, axis=0).astype(np.complex64); return np.abs(Y @ A[row]) ** 2 / norm
    return slice_map, inside
def slices(y, fn, inside, thr, row):
    out = []
    for i in range(0, n - WIN + 1, HOP):
        m = fn(y[i:i + WIN, row].reshape(WIN, -1), row); k, c = np.unravel_index(int(m[USE].argmax()), (len(USE), m.shape[1])); k = USE[k]; v = float(fr[k] * LAM / 2)
        ok = m[k, c] > thr and inside[c] and .4 <= abs(v) <= 2.0 and m[NEG[k], c] * 4 < m[k, c]
        out.append(round(v, 2) if ok else 0)
    return out
def journey(sl):
    """longest stretch in metres under the frozen rule"""
    best = dist = 0.0; last = 0; gap = 0
    for v in sl:
        if v and last and v * last > 0 and abs(v - last) <= .5 and gap <= 2: dist += abs(v) * .25; last = v; gap = 0
        elif v: dist = abs(v) * .25; last = v; gap = 0
        else: gap += 1
        best = max(best, dist)
    return best
def run(folder, out):
    t0 = time.time(); done = {tuple(json.loads(l)["id"]) for l in open(out)} if os.path.exists(out) else set()
    for v in os.environ.get("CLEW_VILLAS", "G501 G503").split():
        S = W.load(f"{folder}/slim_{v}.npz"); D = float(max(S["P"][:, 1].max() + .8, 11)); Mp = {st: mapper(S, st, D) for st in UNITS}
        thr = {}
        for st in UNITS:
            for row in (0, 1):
                pf = f"{out}.thr_{v}_{st}_{row}.npy"
                if not os.path.exists(pf):
                    if time.time() - t0 > 45: print("more to do"); return
                    fn = Mp[st][0]; np.save(pf, np.quantile([fn(W.noise_of([380, int(v[1:]), st, row, i], (WIN, 16 * NT)), row)[USE].max() for i in range(1000)], .999))
                thr[st, row] = float(np.load(pf))
        for spot in range(len(S["P"])):
            for case in CASES:
                if (v, case, spot) in done: continue
                if time.time() - t0 > 60: print("more to do"); return
                rec = dict(id=[v, case, spot], sl={})
                for st in UNITS:
                    y = scene(S, st, spot, case, [41, int(v[1:]), spot, CASES.index(case)]) / SIGMA
                    y += W.noise_of([42, int(v[1:]), spot, CASES.index(case), st], y.shape); y -= y.mean(0, keepdims=True)
                    for row, h in ((0, "2.8 m"), (1, "6 m")): rec["sl"][f"{h} unit {st}"] = slices(y, *Mp[st], thr[st, row], row)
                open(out, "a").write(json.dumps(rec) + "\n"); print(v, case, spot, flush=True)
    print("DONE")
def table(out):
    R = {tuple(r["id"]): r for r in map(json.loads, open(out))}.values()
    print("A CALCULATION with interpolated wall loss, old trace, 25 mW\nscene | runs | 2.8 m passes (longest stretch, middle, m) | 6 m passes (longest, m)")
    for c in CASES:
        X = [r for r in R if r["id"][1] == c]; cell = []
        for h in ("2.8 m", "6 m"):
            L = [max(journey(r["sl"][f"{h} unit {st}"]) for st in UNITS) for r in X]; cell.append(f"{np.mean([l >= 1.5 for l in L]):.2f} ({np.median(L):.1f})")
        print(f"{c} | {len(X)} | {cell[0]} | {cell[1]}")
if __name__ == "__main__":
    if sys.argv[1] == "table": table(sys.argv[2])
    else: run(sys.argv[1], sys.argv[2])
