"""Both-heights wall rule (simulated): a piece of wall counts when the low antenna row (2.0 to 2.3 m) and the high row (2.9 to 3.2 m) both have it. Copies by way of the garden wall lie at other strengths or depths for the two rows, a real wall does not move. Where a known copy depth of one row covers the place, the other row decides alone; where both are covered, that side says nothing.
Nothing is fitted; the settings below were set before any new map was opened. Walls count from 0.5 m behind every outer wall (lines.py starts at 2.3 m).
Usage: HARD=1 VILLA=G501 PYTHONPATH=sim:sim/lab python lines4_two.py <soft folder> <out json>        G400 to G440 are refused."""
import os, sys, json, numpy as np
from scipy.ndimage import uniform_filter1d as uf
import lines4 as Q, lines4_plan as W, lines4_close as C, lines4_stand as S
LOW, HIGH = (1.95, 2.4), (2.8, 3.3); OFF, WIDE = .17, .15; SOFTEN, STEEP, NEED, FLOOR, LIMIT = .05, 3., 1., -.3, .5; ST, DY, DX = 5, .05, .1
KIND = dict(front=("front", "boom"), west=("west",), east=("east",), back=("back",))


def copies(gap, dist, nb):
    """Depths (m) where a row shows a copy: (low row, high row). gap: house to garden wall, dist: house to antennas, nb: house to neighbour or None. All three can be measured on site."""
    e = gap - dist; return [e - OFF, gap - OFF, gap + e - OFF, 2 * gap - OFF], [] if nb is None else [nb - OFF, nb - dist - OFF, nb - 2 * dist - OFF]


def row(d, lohi, nx, ny):
    """(piece, depth): share of heights and 0.1 m steps with a mark within 0.1 m, for one row; None when the row was not scanned."""
    z = np.round(d[:, 2], 2); k = (z >= lohi[0]) & (z <= lohi[1]); hs = np.unique(z[k])
    if not len(hs): return None
    A = np.zeros((len(hs), nx, ny), bool); j = np.floor(d[k, 1] / DY).astype(int); i = np.floor(d[k, 0] / DX).astype(int); h = np.searchsorted(hs, z[k])
    for o in (-2, -1, 0, 1, 2): ok = (j + o >= 0) & (j + o < ny) & (i < nx); A[h[ok], i[ok], (j + o)[ok]] = True
    M = A.mean(0); return np.stack([M[a:a + ST].mean(0) for a in range(0, nx, ST)])


def lift(s):
    """Log of the share against the usual share 0.25 to 1 m nearer and deeper, over 1.5 m along the wall."""
    m = uf(s, 3, axis=0); n = m.shape[1]; b = np.stack([np.median(m[:, [q for q in range(max(j - 20, 8), min(j + 21, n)) if abs(q - j) >= 5]], 1) for j in range(n)], 1); return np.log((m + SOFTEN) / (b + SOFTEN))


def side(d, w, dep, cl, ch):
    """(evidence of one side by own depth, the two rows)."""
    nx, ny = int(np.ceil(w / DX)), int(np.ceil(dep / DY)); y = (np.arange(ny) + .5) * DY; R = [row(d, q, nx, ny) for q in (LOW, HIGH)]
    if any(r is None for r in R): raise SystemExit("a row is missing: heights in the map are " + str(np.unique(np.round(d[:, 2], 2))))
    hid = [np.any([np.abs(y - c) <= WIDE for c in cc if c > .3] or [np.zeros(ny, bool)], 0) for cc in (cl, ch)]; L, H = map(lift, R); E = np.where(hid[0] & hid[1], 0, np.where(hid[0], H, np.where(hid[1], L, np.minimum(L, H)))); E[:, y < .5] = 0; E[:, y > dep - .3] = 0; return np.maximum(E, FLOOR), R


def chances(M, W_, D, gaps, dists, nb, one=None):
    """{axis: chance (piece, across)} from the marks of every side; one: only this row (for comparison)."""
    P = {}
    for ax, pq in dict(x=("front", "back"), y=("west", "east")).items():
        w, dep = (W_, D) if ax == "x" else (D, W_); ny = int(np.ceil(dep / DY)); tot = 0
        for s in pq:
            if s not in M: continue
            cl, ch = copies(gaps[s], dists[s], nb.get(s))
            if one is None: E = side(M[s], w, dep, cl, ch)[0]
            else: r = row(M[s], one, int(np.ceil(w / DX)), ny); E = np.maximum(lift(r), FLOOR); y = (np.arange(ny) + .5) * DY; E[:, (y < .5) | (y > dep - .3)] = 0
            if s in ("back", "east"): at = dep - (np.arange(ny) + .5) * DY; j = np.floor(at / DY + 1e-6).astype(int); F = np.zeros_like(E); ok = (j >= 0) & (j < ny); F[:, j[ok]] = E[:, ok]; E = F
            tot = tot + E
        P[ax] = 1 / (1 + np.exp(-STEEP * (tot - NEED)))
    return P


class House:
    def __init__(s, W_, D): s.v, s.W, s.DEPTH = "house", W_, D
    def size(s, side): return (s.W, s.DEPTH) if side in ("back", "front") else (s.DEPTH, s.W)


def report(name, P, T, W_, D):
    w = W.solve(House(W_, D), P, LIMIT); q = [float(x) for x in Q.Y.score(w, T)]; t = float(C.twice(w)); p = C.parts(w, T, W_, D); print(f"{name}: shown {q[0]:.1f} of {q[1]:.1f} m ({q[0] / q[1]:.2f}), wrong {q[3]:.1f} of {q[2] - t:.1f} m ({q[3] / max(q[2] - t, .01):.2f}), twice {t:.1f} | {C.text([p])}"); return dict(score=q, twice=t, parts={k: [float(x) for x in v] for k, v in p.items()}, walls={a: [[float(x) for x in r] for r in w[a]] for a in w})


def main():
    v = os.environ["VILLA"]; assert not 400 <= int(v[1:]) <= 440, "final test villa, not to be opened"; so, out = sys.argv[1:3]
    import lines as Lz; P_, A, V = Lz.P, Lz.A, Lz.H.V; W_, D = float(A.W), float(A.DEPTH); T = {a: [[float(t), [[float(p), float(q)] for p, q in s]] for _, t, s in P_.truth(a)] for a in "xy"}; M = {}
    for s, ks in KIND.items():
        for k in ks:
            f = f"{so}/spray_{v}_h_{k}_cf0.3_rep.bin"
            if os.path.exists(f): d = np.fromfile(f, np.float32).reshape(-1, 5); w, dep = (W_, D) if s in ("front", "back") else (D, W_); M[s] = d[(d[:, 0] > 0) & (d[:, 0] < w) & (d[:, 1] > .2) & (d[:, 1] < dep)]; break
        else: raise SystemExit(f"{v}: no soft map from {s}")
    a = (M, W_, D, V.GAPS, V.DISTS, {k: float(n["d"]) for k, n in V.OUT["neighbours"].items()}); J = {n: report(f"{v} {n}", chances(*a, one=o), T, W_, D) for n, o in (("both heights", None), ("low row alone", LOW), ("high row alone", HIGH))}; json.dump(J, open(out, "w"))


if __name__ == "__main__": main()
