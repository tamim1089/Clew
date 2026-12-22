"""Bee: the same walk test as bee_tracks.py, but each plan is asked for its best door-respecting path near the noisy track (map matching, Viterbi).
A plan's cost = smallest sum of squared distances (in error sigmas) between the track and any path that crosses no wall. Geometry only, no radar.
Usage: python sim/lab/bee_mapmatch.py 501 0.6"""
import sys
src = open("sim/lab/bee_tracks.py").read().split("res = {}")[0]; exec(src)
vid, sig = int(sys.argv[1]), float(sys.argv[2]); NW = int(sys.argv[3]) if len(sys.argv) > 3 else 12; SHALLOW = len(sys.argv) > 4; v = G.make(vid); D = v["OUT"]["depth"]; T = inner(v); rng = np.random.default_rng(vid)
nx, ny = int(15 / C), int(D / C); X, Y = np.meshgrid((np.arange(nx) + .5) * C, (np.arange(ny) + .5) * C, indexing="ij"); free = (X > .3) & (X < 14.7) & (Y > .3) & (Y < D - .3)
for ax, at, a, b in segs(T, D, D):
    u, t = (X, Y) if ax == "x" else (Y, X); free &= ~((np.abs(t - at) <= C * .55) & (u >= a) & (u <= b))
cells = np.argwhere(free); walks = []
while len(walks) < 12:
    a, b = (tuple(int(q) for q in cells[rng.integers(len(cells))]) for _ in range(2)); p = path(free, a, b)
    if p and len(p) > 15: walks.append((np.array(p) + .5) * C)
def behind(p):      # fewest inner walls between a point and any of the four outer walls, straight line
    ends = [(p[0], -.1), (p[0], D + .1)]      # front and back only
    return min(sum(int(cross(p[None], np.array(e)[None], [q]).sum()) for q in segs(T, D, D)) for e in ends)
obs = []
for w in walks[:NW]:
    w = w[::3]; keep = np.array([behind(p) <= 0 for p in w]) if SHALLOW else np.ones(len(w), bool); o = w + rng.normal(0, sig, w.shape)
    for seg in np.split(np.arange(len(w)), np.flatnonzero(np.diff(keep.astype(int))) + 1):
        if keep[seg[0]] and len(seg) > 2: obs.append(o[seg])
pts = sum(len(o) for o in obs)
g = .4; gx, gy = int(15 / g), int(D / g); S = np.stack(np.meshgrid((np.arange(gx) + .5) * g, (np.arange(gy) + .5) * g, indexing="ij"), -1).reshape(-1, 2); n = len(S)
off = [(i, j) for i in range(-3, 4) for j in range(-3, 4) if i * i + j * j <= 9]; ij = np.stack(np.divmod(np.arange(n), gy), 1)
prev = np.empty((len(off), n), int); ok = np.zeros((len(off), n), bool)
for k, (i, j) in enumerate(off):
    q = ij - (i, j); inside = (q[:, 0] >= 0) & (q[:, 0] < gx) & (q[:, 1] >= 0) & (q[:, 1] < gy); prev[k] = np.where(inside, q[:, 0] * gy + q[:, 1], 0); ok[k] = inside
emit = [((o[:, None, :] - S[None]) ** 2).sum(-1) / (2 * max(sig, .2) ** 2) for o in obs]
def cost(walls):
    bar = np.full((len(off), n), np.inf)
    for k in range(len(off)): bar[k][ok[k] & ~cross(S[prev[k]], S, walls)] = 0.
    tot = 0.
    for e in emit:
        c = e[0].copy()
        for t in range(1, len(e)): c = (c[prev] + bar).min(0) + e[t]
        tot += c.min()
    return tot
f0 = cost(segs(T, D, D)); R = [segs(inner(q), D, q["OUT"]["depth"]) for q in lib]; f = np.array([cost(r) for r in R])
# edits of the true plan: one wall taken out, one wall added (a full piece 3 to 6 m, no door)
rem = [cost(segs(T[:i] + T[i + 1:], D, D)) - f0 for i in range(len(T))]; er = np.random.default_rng(1); add = []
for k in range(40):
    ax = "xy"[er.integers(2)]; L = er.uniform(3, 6); p = er.uniform(0, max((D if ax == "y" else 15.) - L, .1)); add.append(cost(segs(T, D, D) + [(ax, er.uniform(1.5, (D if ax == "x" else 15.) - 1.5), p, p + L)]) - f0)
print(f"G{vid} error {sig} m, {NW} walks{' only with no inner wall between them and the front or back wall' if SHALLOW else ''}, {pts} track points: rank of true plan {1 + (f < f0).sum()} of 201, rivals as good {(f <= f0 + 1).sum()}, best rival minus true {f.min() - f0:+.0f} | removed wall noticed (true plan better by >3) {sum(r > 3 for r in rem)}, removed wall preferred {sum(r < -3 for r in rem)} of {len(rem)} | added wall rejected {sum(a > 3 for a in add)} of 40")
