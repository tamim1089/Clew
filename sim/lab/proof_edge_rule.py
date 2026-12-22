"""Leading edge rule, written after G503 failed and before G504 was scanned. Simulated.
Crane's detection is unchanged (same level image, same on_at, same -32.5 dB). Only the drawn depth changes: take the
shallowest sample (from the face it was seen from) within WIN m before each peak that is within DROP dB of it, then
add HALF (half an inner wall). First try, a walk that stops at the first dip, gave 0.03 on G503 (dips inside the echo).
WIN, DROP and HALF were chosen looking at G502 and G503, so those two are practice; G504 is the only test.
  python sim/lab/proof_edge_rule.py G502 G503        practice
  python sim/lab/proof_edge_rule.py G504             once"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, crane_controls as C

LIMIT, DROP, HALF, WIN = F.LIMIT, 10.0, 0.08, 0.45


def sides(house):
    u = v = None; out = []
    for side in ("west", "east"):
        V, x, d, M, _ = F.ns["focus_side_fullband"](f"results/neon/raw_hollow_{house}_{side}_d100_noext_fb40.npz", house, side)
        u = np.arange(.5, V.OUT["depth"] - .5, .1); v = np.arange(.6, 15. - .6, .03)
        col = lambda p, grid: np.interp(grid, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
        wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u])
        out.append(np.array([col(p, 15. - v if side == "east" else v) for p in u]) - wall[:, None])
    return u, v, [np.nan_to_num(a, nan=-999.) for a in out]


def marks(u, v, Aw, Ae, edge):
    A = np.maximum(Aw, Ae); on = C.on_at(A, LIMIT); out = []
    for k, j in zip(*np.nonzero(on)):
        pos = v[j]
        if edge:
            west = Aw[k, j] >= Ae[k, j]; S, step = (Aw, -1) if west else (Ae, 1); n = int(round(WIN / .03))
            span = [j + step * i for i in range(n + 1) if 0 <= j + step * i < len(v)]
            e = [i for i in span if S[k, i] >= S[k, j] - DROP][-1]
            pos = v[e] + (HALF if west else -HALF)
        out.append((k, pos))
    return out


def score(u, walls, M, shift=0.0):
    W = [w for w in walls if w["axis"] == "y"]; at = np.array([w["at"] for w in W]) + shift
    has = np.array([(u > w["a"]) & (u < w["b"]) & ~C.near(u, w["doors"], 0) for w in W])
    tot = has.sum()
    if not M: return 0., 0., 0.
    wrong = np.mean([not (has[:, k].any() and np.abs(at[has[:, k]] - p).min() <= .3) for k, p in M])
    got = {k: np.array([p for kk, p in M if kk == k]) for k, _ in M}
    hit = sum(bool((np.abs(got[k] - at[n]) <= .2).any()) for n in range(len(W)) for k in np.flatnonzero(has[n]) if k in got)
    return hit / tot, float(wrong), len(M) * .1


if __name__ == "__main__":
    for house in sys.argv[1:]:
        u, v, (Aw, Ae) = sides(house); walls = C.plan(house)
        for name, edge in (("peak (Crane)", False), ("leading edge", True)):
            M = marks(u, v, Aw, Ae, edge)
            s, w, d = score(u, walls, M); m = score(u, walls, M, 2.5)[0]
            print(f"{house} {name:13s}: shown {s:.2f} wrong {w:.2f} ({d:.1f} m drawn), walls moved 2.5 m shown {m:.2f}", flush=True)
