"""Practice only (G502, G503): after a wall is found on a lane, what lies behind it has lost that wall's passage twice, so the limit behind it drops by D dB. Depth by Badger's leading edge."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, proof_edge_rule as E, crane_controls as C, crane_factory as F
from scipy.ndimage import maximum_filter1d
def runs(on):
    band = maximum_filter1d(on.astype(np.uint8), 5, axis=1); keep = np.zeros_like(on)
    for j in range(on.shape[1]):
        k = np.flatnonzero(band[:, j])
        for g in np.split(k, np.flatnonzero(np.diff(k) > 2) + 1):
            if len(g) >= 8: keep[g, j] = True
    return on & keep
def side_marks(A, u, v, west, D, gap=.5, most=2):
    T = np.full(A.shape, F.LIMIT); out = {}; pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900); order = np.arange(len(v)) if west else np.arange(len(v))[::-1]; seen = np.zeros(A.shape, bool)
    for r in range(most + 1):
        on = runs(pk & (A > T)); new = on & ~seen; seen |= on
        if r == most or D == 0: break
        T = np.full(A.shape, F.LIMIT)
        for k in range(len(u)):                                     # every found wall lowers the limit behind it, at least gap m further
            for j in np.flatnonzero(on[k]):
                b = (v > v[j] + gap) if west else (v < v[j] - gap); T[k, b] -= 0; T[k, b] = np.minimum(T[k, b], F.LIMIT - D * sum(((v[i] < v[j] + 1e-9) if west else (v[i] > v[j] - 1e-9)) for i in np.flatnonzero(on[k])))
    n = int(round(E.WIN / .03)); step = -1 if west else 1; M = []
    for k, j in zip(*np.nonzero(seen)):
        e = [i for i in (j + step * i for i in range(n + 1)) if 0 <= i < len(v) and A[k, i] >= A[k, j] - E.DROP][-1]; M.append((k, v[e] + (E.HALF if west else -E.HALF)))
    return M
if __name__ == "__main__":
    for h in sys.argv[1:]:
        u, v, (Aw, Ae) = E.sides(h); W = C.plan(h); pass
        for D in (0, 4, 8, 12, 16, 20, 24):
            M = side_marks(Aw, u, v, True, D) + side_marks(Ae, u, v, False, D); s, w, d = E.score(u, W, M); m1, w1, _ = E.score(u, W, M, 1.); m2, w2, _ = E.score(u, W, M, 2.5)
            print(f"{h} D {D:2d} dB: shown {s:.2f} wrong {w:.2f} ({d:.1f} m) | moved 1.0 m {m1:.2f}/{w1:.2f}, 2.5 m {m2:.2f}/{w2:.2f}", flush=True)
