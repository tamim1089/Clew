"""Walls and doorways from walking paths alone, no plan. Claim a wall between two neighbouring 0.6 m cells that are both walked in (at least M points each) and never crossed. Geometry only, G501 to G505 ground floor.
Usage: python sim/lab/ant_pathmap.py"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
src = open("sim/lab/bee_tracks.py").read().split("res = {}")[0]; exec(src)
import numpy as np
g = .6; tot = {}
for vid in (501, 502, 503, 504, 505):
    v = G.make(vid); D = v["OUT"]["depth"]; TS = segs(inner(v), D, D); nx, ny = int(15 / C), int(D / C); X, Y = np.meshgrid((np.arange(nx) + .5) * C, (np.arange(ny) + .5) * C, indexing="ij"); free = (X > .3) & (X < 14.7) & (Y > .3) & (Y < D - .3)
    for ax, at, a, b in TS:
        u, t = (X, Y) if ax == "x" else (Y, X); free &= ~((np.abs(t - at) <= C * .55) & (u >= a) & (u <= b))
    cells = np.argwhere(free); wr = np.random.default_rng(vid); walks = []
    while len(walks) < 100:
        a, b = (tuple(int(q) for q in cells[wr.integers(len(cells))]) for _ in range(2)); p = path(free, a, b)
        if p and len(p) > 15: walks.append((np.array(p) + .5) * C)
    gx, gy = int(15 / g), int(D / g); cen = lambda i, j: np.array(((i + .5) * g, (j + .5) * g))
    pairs = [((i, j), (i + di, j + dj)) for i in range(gx) for j in range(gy) for di, dj in ((1, 0), (0, 1)) if i + di < gx and j + dj < gy]
    P0 = np.array([cen(*a) for a, b in pairs]); Q0 = np.array([cen(*b) for a, b in pairs]); true = cross(P0, Q0, TS); index = {p: k for k, p in enumerate(pairs)}
    for n in (3, 12, 100):
        for sig in (0.0, 0.25):
            rng = np.random.default_rng([vid, n]); count = np.zeros((gx, gy), int); crossed = np.zeros(len(pairs), int)
            for w in walks[:n]:
                o = w[::3] + rng.normal(0, sig, w[::3].shape)
                fine = np.concatenate([np.linspace(o[t], o[t + 1], 8) for t in range(len(o) - 1)])
                c = np.clip((fine / g).astype(int), 0, (gx - 1, gy - 1))
                for i, j in np.clip((o / g).astype(int), 0, (gx - 1, gy - 1)): count[i, j] += 1
                for a, b in zip(map(tuple, c[:-1]), map(tuple, c[1:])):
                    k = index.get((a, b), index.get((b, a)))
                    if k is not None: crossed[k] += 1
            claim = np.array([count[a] > 0 and count[b] > 0 and crossed[k] == 0 for k, (a, b) in enumerate(pairs)])
            r = tot.setdefault((n, sig), np.zeros(4)); r += ((claim & true).sum(), claim.sum(), true.sum(), (true & (crossed > 0)).sum())
    print(f"G{vid} done")
for (n, sig), (hit, claimed, walls, broken) in sorted(tot.items()):
    print(f"{n:3d} walks, error {sig} m: wall places found {hit / walls:.2f}, claims right {hit / max(claimed, 1):.2f}, claims {int(claimed)}, true wall places a path 'walked through' {broken / walls:.2f}")
