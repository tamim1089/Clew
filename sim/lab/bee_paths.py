"""Bee: what walking paths draw with no plan. Walk generator, track errors and gaps. Simulated geometry only, no radar.
Steps: `python sim/lab/bee_paths.py walks` makes 60 true walks per villa (G501-505 to test, G600-G639 to train) into the scratch folder."""
import sys, heapq, pickle, os; sys.path.insert(0, "sim")
import numpy as np, villa_gen as G
C = .2; CACHE = os.environ.get("CACHE", "/tmp/claude-1000/s/314614984985/scratchpad/bee/walks.pkl")
TEST = [501, 502, 503, 504, 505]; TRAIN = list(range(600, 640))

def world(vid):
    v = G.make(vid); D = v["OUT"]["depth"]; nx, ny = int(15 / C), int(D / C)
    X, Y = np.meshgrid((np.arange(nx) + .5) * C, (np.arange(ny) + .5) * C, indexing="ij")
    inside = (X > .2) & (X < 14.8) & (Y > .2) & (Y < D - .2); walls = inside & False; shut = inside & False; doors = []
    for w in v["WALLS"][4:]:
        if w["z"][0] > .1 or w["axis"] not in "xy": continue
        u, t = (X, Y) if w["axis"] == "x" else (Y, X); line = (np.abs(t - w["at"]) <= C * .55) & (u >= w["a"]) & (u <= w["b"])
        gap = inside & False
        for a, b in w.get("doors", []):
            gap |= line & (u > a) & (u < b); m = (a + b) / 2
            doors.append((m, w["at"]) if w["axis"] == "x" else (w["at"], m))
        walls |= line & ~gap; shut |= line
    furn = inside & False
    for f in v["FURNITURE"]:
        x0, x1, y0, y1, z0, _ = f["box"]
        if z0 < 1.: furn |= (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
    return dict(D=D, X=X, Y=Y, floor=inside & ~walls & ~furn, rooms=inside & ~shut, inside=inside, walls=walls, doors=np.array(doors))

def path(free, price, a, b):
    best = {a: 0}; prev = {}; h = [(0, a)]; nx, ny = free.shape
    while h:
        d, p = heapq.heappop(h)
        if p == b:
            out = [p]
            while p in prev: p = prev[p]; out.append(p)
            return out[::-1]
        if d > best[p]: continue
        x, y = p
        for dx, dy, s in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
            i, j = x + dx, y + dy
            if not (0 <= i < nx and 0 <= j < ny) or not free[i, j] or (dx and dy and not (free[i, y] and free[x, j])): continue
            n = d + s * price[i, j]; q = (i, j)
            if n < best.get(q, 1e9): best[q] = n; prev[q] = p; heapq.heappush(h, (n, q))
    return None

def walks(vid, n=60):
    from scipy.ndimage import binary_dilation, label
    W = world(vid); lab, _ = label(W["floor"]); big = lab == np.argmax(np.bincount(lab.ravel())[1:]) + 1
    near = binary_dilation(W["walls"] | ~W["floor"], iterations=2); price = 1 + 2. * near      # people keep about 0.4 m off walls
    cells = np.argwhere(big); rng = np.random.default_rng(vid); out = []
    while len(out) < n:
        a, b = (tuple(int(q) for q in cells[rng.integers(len(cells))]) for _ in range(2)); p = path(big, price, a, b)
        if p and len(p) > 15: out.append((np.array(p) + .5) * C)
    return out

def observe(W, true, sig, gaps, rng):
    """One walk as the radar might report it: points every 0.25 m, error smooth along the path (1.5 m), lost stretches. Returns pieces."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(true, axis=0).T))]; t = np.arange(0, s[-1], .25)
    p = np.stack([np.interp(t, s, true[:, k]) for k in (0, 1)], 1); rho = np.exp(-.25 / 1.5)
    e = np.zeros_like(p); e[0] = rng.normal(0, sig, 2)
    for i in range(1, len(p)): e[i] = rho * e[i - 1] + np.sqrt(1 - rho * rho) * rng.normal(0, sig, 2)
    keep = np.ones(len(p), bool)
    for c in range(0, len(p), 4):                                      # 1 m stretches
        if gaps == "random": q = .7
        else:                                                          # Ant's guess: heard 0.8 / 0.5 / 0.2 / 0.07 behind 0 / 1 / 2 / 3 walls
            x, y = p[min(c + 2, len(p) - 1)]; i = int(np.clip(x / C, 0, W["X"].shape[0] - 1)); j = int(np.clip(y / C, 0, W["X"].shape[1] - 1))
            lines = (W["walls"][:i, j], W["walls"][i + 1:, j], W["walls"][i, :j], W["walls"][i, j + 1:])
            k = min(int((np.diff(np.r_[0, l.astype(int)]) == 1).sum()) for l in lines); q = (.8, .5, .2, .07)[min(k, 3)]
        keep[c:c + 4] = rng.random() < q
    o = p + e
    return [o[g] for g in np.split(np.arange(len(p)), np.flatnonzero(np.diff(keep.astype(int))) + 1) if keep[g[0]] and len(g) > 2]

if __name__ == "__main__":
    pickle.dump({v: walks(v) for v in TEST + TRAIN}, open(CACHE, "wb")); print("walks saved", CACHE)
