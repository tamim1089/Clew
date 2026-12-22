"""How many marks change between two sets of maps of one villa, at doorways, furniture faces, walls and elsewhere? Simulated, places from the true plan.
changed = marks of either set without a partner in the other (same place along the walk +-0.05 m, same height, depth +-0.10 m) / all marks of both. count = change of the number of marks. level = middle change of partners, dB.
Usage: VILLA=G501 HARD=1 PYTHONPATH=sim:sim/lab python edge_marks.py <name=folder> <name=folder> ...    all against the first"""
import sys, os, numpy as np, doors5_ceiling as C, doors5_vol as V5
v = os.environ["VILLA"]; T = V5.truth(); W, D = 15.0, T["D"]; X = C.Villa.__new__(C.Villa); X.v, X.T, X.D = v, T, D; S = [q.split("=") for q in sys.argv[1:]]; R = {}


def cls(side, M):
    """0 elsewhere, 1 wall, 2 furniture front face, 3 doorway (opening and 0.15 m of wall on both sides)"""
    u, y, z = M[:, 0], M[:, 1], M[:, 2]; o = np.zeros(len(M), int); u0 = np.unique(u.round(2)); at = np.searchsorted(u0, u.round(2))
    late = lambda n: np.broadcast_to(X.late(side, n, u0), u0.shape)[at]
    for d, a, b, ds in X.walls(side):
        k = (np.abs(y - d - late(d)) < .12) & (u > a) & (u < b); o[k] = 1
        for p, q, sh in ds: o[k & (u > p - .15) & (u < q + .15) & (z < 2.2)] = 3
    for t in T["things"]:
        bx = t["box"]
        if "door" in t["name"] or bx[4] > 1 or bx[2] < 0 or bx[0] < 0 or bx[1] > W: continue
        a, b, n, f = X.own(side, bx); o[(np.abs(y - n - late(n)) < .12) & (u > a) & (u < b) & (z > bx[4] - .05) & (z < bx[5] + .05) & (o != 3)] = 2
    return o


def lone(A, B):
    """for each mark of A: level change of its partner in B, or nan"""
    r = np.full(len(A), np.nan)
    for h in np.unique(A[:, 2].round(2)):
        i, j = np.flatnonzero(A[:, 2].round(2) == h), np.flatnonzero(B[:, 2].round(2) == h)
        if len(j) == 0: continue
        for k in range(0, len(i), 2000): g = i[k:k + 2000]; m = np.hypot((A[g, 0][:, None] - B[j, 0]) / .055, (A[g, 1][:, None] - B[j, 1]) / .105); m[(np.abs(A[g, 0][:, None] - B[j, 0]) > .055) | (np.abs(A[g, 1][:, None] - B[j, 1]) > .105)] = 99; b = m.argmin(1); ok = m[np.arange(len(g)), b] < 99; r[g[ok]] = 60 * (B[j[b[ok]], 3] - A[g[ok], 3])
    return r


for s in ("west", "east"):
    P = [f"{q[1]}/spray_{v}_h_{s}_cf0.3_rep.bin" for q in S]
    if not all(map(os.path.exists, P)): print(s, "missing", [p for p in P if not os.path.exists(p)]); continue
    M = [np.fromfile(p, np.float32).reshape(-1, 5) for p in P]; M = [m[(m[:, 1] > .4) & (m[:, 1] < 11)] for m in M]; K = [cls(s, m) for m in M]
    for i in range(1, len(M)):
        a, b = lone(M[0], M[i]), lone(M[i], M[0])
        for c, n in enumerate(("elsewhere", "wall", "furniture", "doorway")): ka, kb = K[0] == c, K[i] == c; R.setdefault((S[i][0], n), []).append((ka.sum(), kb.sum(), np.isnan(a[ka]).sum() + np.isnan(b[kb]).sum(), a[ka][~np.isnan(a[ka])]))
for (w, n), r in sorted(R.items(), key=lambda q: (q[0][1], q[0][0])): A, B, c = (sum(q[i] for q in r) for i in range(3)); l = np.concatenate([q[3] for q in r]); print(f"{n:10} {S[0][0]} against {w:6}: marks {A} and {B}, count {100 * (B / max(A, 1) - 1):+.1f} %, changed {100 * c / max(A + B, 1):.1f} %, level {np.median(l) if len(l) else np.nan:+.1f} dB, 10 to 90 % {np.percentile(l, 10) if len(l) else np.nan:+.1f} to {np.percentile(l, 90) if len(l) else np.nan:+.1f}")
