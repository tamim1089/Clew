"""Bee: if one or two people walk inside, how many wrong house plans does their track rule out? Geometry only, no radar, no ray tracing.
True house = practice villa G501 to G505 ground floor (walls and doors). Walks go between random free points by the shortest path through doors.
The track is what a radar might report: every 0.5 m along the path, with Gaussian position error sigma and only a share `seen` of the points.
A plan is charged for every track step that crosses one of its walls outside a door. Rivals: the 200 generated plans of plan_library (G600 to G799).
Usage: python sim/lab/bee_tracks.py"""
import sys, heapq; sys.path.insert(0, "sim")
import numpy as np, villa_gen as G
C = 0.2
def inner(v): return [w for w in v["WALLS"][4:] if w["z"][0] < .1 and w["axis"] in "xy"]
def segs(walls, D, Dt):                      # wall pieces between doors, stretched to the true depth like plan_library
    out = []
    for w in walls:
        k = D / Dt; at = w["at"] * (k if w["axis"] == "x" else 1); sc = 1 if w["axis"] == "x" else k; a = w["a"] * sc
        for d0, d1 in sorted(w.get("doors", [])):
            if d0 * sc > a: out.append((w["axis"], at, a, d0 * sc))
            a = d1 * sc
        if w["b"] * sc > a: out.append((w["axis"], at, a, w["b"] * sc))
    return out
def cross(P, Q, S):                          # per wall piece: which steps cross it
    hit = np.zeros(len(P), bool)
    for ax, at, a, b in S:
        i, j = (1, 0) if ax == "x" else (0, 1)          # wall of axis x lies at y = at, runs along x
        s = (P[:, i] - at) * (Q[:, i] - at) < 0
        t = (at - P[:, i]) / np.where(s, Q[:, i] - P[:, i], 1); u = P[:, j] + t * (Q[:, j] - P[:, j]); hit |= s & (u > a) & (u < b)
    return hit
def path(free, a, b):
    best = {a: 0}; prev = {}; h = [(0, a)]
    while h:
        d, p = heapq.heappop(h)
        if p == b:
            out = [p]
            while p in prev: p = prev[p]; out.append(p)
            return out[::-1]
        if d > best[p]: continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            q = (p[0] + dx, p[1] + dy)
            if not (0 <= q[0] < free.shape[0] and 0 <= q[1] < free.shape[1]) or (dx and dy and not (free[p[0] + dx, p[1]] and free[p[0], p[1] + dy])) or not free[q]: continue
            n = d + (1.414 if dx and dy else 1)
            if n < best.get(q, 1e9): best[q] = n; prev[q] = p; heapq.heappush(h, (n, q))
    return None
lib = [G.make(s) for s in range(600, 800)]
res = {}
for vi, vid in enumerate((501, 502, 503, 504, 505)):
    v = G.make(vid); D = v["OUT"]["depth"]; T = inner(v); nx, ny = int(15 / C), int(D / C); X, Y = np.meshgrid((np.arange(nx) + .5) * C, (np.arange(ny) + .5) * C, indexing="ij")
    free = (X > .3) & (X < 14.7) & (Y > .3) & (Y < D - .3)
    for ax, at, a, b in segs(T, D, D):
        u, t = (X, Y) if ax == "x" else (Y, X); free &= ~((np.abs(t - at) <= C * .55) & (u >= a) & (u <= b))
    cells = np.argwhere(free); rng = np.random.default_rng(vid); walks = []
    while len(walks) < 12:
        a, b = (tuple(int(q) for q in cells[rng.integers(len(cells))]) for _ in range(2)); p = path(free, a, b)
        if p and len(p) > 15: walks.append((np.array(p) + .5) * C)
    R = [segs(inner(g), D, g["OUT"]["depth"]) for g in lib]; TS = segs(T, D, D)
    for n_walk in (2, 6, 12):
        for sig in (0.0, 0.3, 0.6):
            P = []; Q = []
            for w in walks[:n_walk]:
                pts = w[::3]; pts = pts + rng.normal(0, sig, pts.shape); P.append(pts[:-1]); Q.append(pts[1:])
            P = np.concatenate(P); Q = np.concatenate(Q)
            f0 = cross(P, Q, TS).sum(); f = np.array([cross(P, Q, s).sum() for s in R])
            res.setdefault((n_walk, sig), []).append((1 + (f < f0).sum(), (f <= f0).sum(), f0 / len(P), np.median(f) / len(P)))
for k, r in res.items():
    print(f"{k[0]:2d} walks, error {k[1]} m: rank of true plan in G501..G505 {[int(q[0]) for q in r]} of 201 | rivals as good or better {[int(q[1]) for q in r]} | steps through a wall: true plan {100 * np.mean([q[2] for q in r]):.0f} %, middle rival {100 * np.mean([q[3] for q in r]):.0f} %")
# can a walk show that a plan wall is missing from the house (removed) or new in it (added)?  A removed wall can only be shown by a walk through its place.
