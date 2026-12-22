"""Bee's walk ranking (bee_mapmatch.py) with a track that only exists where the walker is heard. Simulated levels (ant_heard.py, G501 saved echoes), calculated scaling, geometry.
Per 0.6 m step: a radar hears the walker with the share of G501 pairs that have the same number of inner walls between them; a point exists when two radars hear. Error when it exists: 0.25 m per axis, 5 % of points thrown 1 to 3 m (the v4 detector's still people: median 0.3 m, 5 % at 1 to 3 m). The path is kept continuous over unheard points (best case). Usage: python sim/lab/ant_walkrank.py 501 SEED"""
import sys
src = open("sim/lab/bee_tracks.py").read().split("res = {}")[0]; exec(src)
vid, seed = int(sys.argv[1]), int(sys.argv[2]); v = G.make(vid); D = v["OUT"]["depth"]; T = inner(v); TS = segs(T, D, D); rng = np.random.default_rng([vid, seed])
nx, ny = int(15 / C), int(D / C); X, Y = np.meshgrid((np.arange(nx) + .5) * C, (np.arange(ny) + .5) * C, indexing="ij"); free = (X > .3) & (X < 14.7) & (Y > .3) & (Y < D - .3)
for ax, at, a, b in TS:
    u, t = (X, Y) if ax == "x" else (Y, X); free &= ~((np.abs(t - at) <= C * .55) & (u >= a) & (u <= b))
cells = np.argwhere(free); wr = np.random.default_rng(vid); walks = []
while len(walks) < 12:
    a, b = (tuple(int(q) for q in cells[wr.integers(len(cells))]) for _ in range(2)); p = path(free, a, b)
    if p and len(p) > 15: walks.append(((np.array(p) + .5) * C)[::3])
A = 2.2
def places(n):
    side = lambda s, L, m: [(q, -A) if s == 0 else (q, D + A) if s == 1 else (-A, q) if s == 2 else (15 + A, q) for q in (np.linspace(1.2, L - 1.2, m) if m > 2 else L * (np.arange(m) + .5) / m)]
    m = (9, 9, 7, 7) if n == 32 else (2, 2, 2, 2)
    return np.array([q for s, L, k in zip(range(4), (15, 15, D, D), m) for q in side(s, L, k)])
def walls_between(pts, pos): return np.stack([np.minimum(sum(cross(pts, np.repeat(c[None], len(pts), 0), [w]).astype(int) for w in TS), 3) for c in pos], 1)
P1 = {0: [.34, .00, .00, .00], 20: [.72, .06, .01, .00]}
def heard(w, units, extra, need=2):
    k = walls_between(w, places(units)); p = np.array(P1[extra])[k]; u = rng.random((len(w) // 3 + 1, units)).repeat(3, 0)[:len(w)]      # a radar's luck holds for 3 steps
    return (u < p).sum(1) >= need
def noisy(w):
    o = w + rng.normal(0, .25, w.shape); far = rng.random(len(w)) < .05; r = rng.uniform(1, 3, far.sum()); t = rng.uniform(0, 6.283, far.sum()); o[far] += np.c_[r * np.cos(t), r * np.sin(t)]; return o
def tracks(units, extra, n, two=False, bee=False):
    W = [w.copy() for w in walks[:n]]
    if two:                                                     # two people at once: names swap with chance 1 in 2 when they are within 1 m
        for i in range(0, n - 1, 2):
            a, b = W[i], W[i + 1]; L = min(len(a), len(b))
            near = np.hypot(*(a[:L] - b[:L]).T) < 1.0
            for t in range(1, L):
                if near[t] and not near[t - 1] and rng.random() < .5: a[t:L], b[t:L] = b[t:L].copy(), a[t:L].copy()
    out = []; seen = tot = 0
    for w in W:
        ok = np.ones(len(w), bool) if bee else heard(w, units, extra); tot += len(w); seen += ok.sum()
        if ok.sum() < 2: continue
        i, j = np.flatnonzero(ok)[[0, -1]]; o = w + rng.normal(0, .6, w.shape) if bee else noisy(w); out.append((o[i:j + 1], ok[i:j + 1], .6 if bee else .3))
    return out, seen / tot
g = .4; gx, gy = int(15 / g), int(D / g); S = np.stack(np.meshgrid((np.arange(gx) + .5) * g, (np.arange(gy) + .5) * g, indexing="ij"), -1).reshape(-1, 2).astype(np.float32); n_ = len(S)
off = [(i, j) for i in range(-3, 4) for j in range(-3, 4) if i * i + j * j <= 9]; ij = np.stack(np.divmod(np.arange(n_), gy), 1)
prev = np.empty((len(off), n_), int); ok_ = np.zeros((len(off), n_), bool)
for k, (i, j) in enumerate(off):
    q = ij - (i, j); inside = (q[:, 0] >= 0) & (q[:, 0] < gx) & (q[:, 1] >= 0) & (q[:, 1] < gy); prev[k] = np.where(inside, q[:, 0] * gy + q[:, 1], 0); ok_[k] = inside
plans = [TS] + [segs(inner(q), D, q["OUT"]["depth"]) for q in lib]
BAR = []
for pl in plans:
    free_ = np.zeros((len(off), n_), bool)
    for k in range(len(off)): free_[k] = ok_[k] & ~cross(S[prev[k]], S, pl)
    BAR.append(free_)
def cost(bar_, emit):
    bar = np.where(bar_, 0, np.inf).astype(np.float32); tot = 0.
    for e in emit:
        c = e[0].copy()
        for t in range(1, len(e)):
            c = (c.take(prev) + bar).min(0) + e[t]
            if not np.isfinite(c).any(): c = e[t].copy()
        tot += c.min()
    return tot
import time; t0 = time.time()
for name, args in (("Bee as given: all points, 0.6 m, 3 walks", dict(units=32, extra=0, n=3, bee=True)), ("honest, 32 radars at once, 3 walks", dict(units=32, extra=0, n=3)), ("honest, 8 radars, 3 walks", dict(units=8, extra=0, n=3)),
                   ("honest, 8 radars +20 dB, 3 walks", dict(units=8, extra=20, n=3)), ("honest, 32 radars, 12 walks", dict(units=32, extra=0, n=12)), ("honest, 32 radars, 12 walks, two people", dict(units=32, extra=0, n=12, two=True))):
    if time.time() - t0 > 55: print(f"G{vid} seed {seed} | {name} | skipped, time"); continue
    obs, share = tracks(**args)
    emit = [np.where(m[:, None], ((o[:, None, :].astype(np.float32) - S[None]) ** 2).sum(-1) / np.float32(2 * s ** 2), np.float32(0)) for o, m, s in obs]
    if not emit: print(f"G{vid} seed {seed} | {name} | heard {share:.2f} | no track"); continue
    f = np.array([cost(b, emit) for b in BAR]); r = 1 + (f[1:] < f[0]).sum(); tie = (f[1:] <= f[0] + 1).sum()
    print(f"G{vid} seed {seed} | {name} | heard {share:.2f} | rank {r} | rivals within 1: {tie}")
