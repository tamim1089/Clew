"""Wall rule without learning: one measured quantity (echo over a blind zero level, added along the wall), one limit. Simulated scans. Uses the scans, distances to garden wall and neighbour, walking distance, and what is visible from outside (windows, doors, AC units, corners). No plan of the inside.
Level: echo with the outer wall's pattern, 2 m along the walk, dB under the MIDDLE of the plain outer wall along the side (so a loud window does not weaken a wall behind it), as in wall_ceiling_band.py."""
import os, sys; os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
from garden_sub import *; from up_subtract import subtract; from up_subtract_test import match
from second_distance_depths import depths
v, Dp = os.environ["VILLA"], V.OUT["depth"]; SIDES = ("west", "east", "back", "front"); PROM, WIN, DG = 3., .15, .02; dO = .2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1)
CACHE = "/tmp/claude-1000/s/314614984985/scratchpad/walls/plain"; near = lambda x, U, m: np.any([(x > u[0] - m) & (x < u[1] + m) for u in U] + [np.zeros(len(x), bool)], 0)
UN = {s: [] for s in SIDES}
for u in V.FURNITURE:                                       # outdoor AC units, visible
    if u["cls"] == "unit": b = u["box"]; k = "front" if b[2] < 0 else "back" if b[3] > Dp else "west" if b[0] < 0 else "east"; UN[k].append((b[0], b[1]) if k in ("front", "back") else (b[2], b[3]))
def side_map(side, row):
    """row 'main' 2.0/2.3 m or 'foot' 0.35/0.65 m -> dict: x, G depths, M level, pk level where an echo stands alone in depth (else -999), use = places that can tell, plain, L, copies"""
    fn = f"results/oneside/around/profile/{v}_{side + 'foot' if row == 'foot' else dict(front='boom').get(side, side)}.npz"; c = f"{CACHE}/{v}_{side}_{row}.npz"; q = np.load(fn); z, x, d, f, a, g = q["z"].astype(float), q["x"], q["d"], q["f"] * 1e9, float(q["dist"]), V.GAPS[side]; lo = z.max(1) < 2.5; z = z[lo]; L = 15. if side in ("back", "front") else Dp; nb = V.OUT["neighbours"].get(side)
    o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side)); inside = (x > .6) & (x < L - .6); wi = [u for u in o["windows"] if u[2] - .2 < z.max() and u[3] + .2 > z.min()]; plain = inside & ~near(x, wi, .5) & ~near(x, o["doors"], .5); win = inside & near(x, wi, .3) & ~near(x, o["doors"], .5)
    if os.path.exists(c) and os.path.getmtime(c) > os.path.getmtime(fn): w = np.load(c); G, M = w["G"], w["M"]
    else:
        S = q["S"][lo].astype(complex); F = tones(f); R0 = S
        if z.max() <= V.BOUNDARY_H - .1: S = clean(S, x, d, f, z, a, g)[0]
        elif nb:
            for D in (nb["d"] - a, nb["d"], 2 * nb["d"] - a):
                if D < d[-1] - .5: S = S - subtract(S, x, d, f, D, 1, 0, (0,))
        T0 = outer(R0, d, F)[:, plain]; T0 = (np.median(T0.real, 1) + 1j * np.median(T0.imag, 1))[:, None] * np.hanning(len(F) + 2)[1:-1][:, None]; T0 = np.broadcast_to(T0, (len(S), len(x), *F.shape)); G = np.arange(.3, d[-1] - .3, DG); M = np.concatenate([match(S[:, :, k_], x, d[k_], F, T0, G[i:i + 25]) for i in range(0, len(G), 25) for k_ in [np.abs(d - G[i:i + 25].mean()) < .9]], 1); os.makedirs(CACHE, exist_ok=True); np.savez(c, G=G, M=M)
    n = int(.5 / DG); E_ = np.zeros((len(x), 1), bool); top = np.c_[E_, (M[:, 1:-1] >= M[:, :-2]) & (M[:, 1:-1] >= M[:, 2:]), E_]; lb = np.stack([M[:, max(0, j - n):j + 1].min(1) for j in range(len(G))], 1); la = np.stack([M[:, j:j + n + 1].min(1) for j in range(len(G))], 1)
    use = inside.copy()
    if row == "foot": use &= ~near(x, UN[side], .3) & (x > 1.2) & (x < L - 1.2)
    return dict(side=side, row=row, x=x, G=G, M=M, pk=np.where(top & (M - lb >= PROM) & (M - la >= PROM), M, -999.), use=use, plain=plain, win=win, inside=inside, L=L, copies=[c_ for c_ in sum(depths(g, a, (nb or {}).get("d")), []) if c_ < G[-1]])
def best(A, h=int(round(WIN / DG))): return np.stack([A[:, max(0, j - h):j + h + 1].max(1) for j in range(A.shape[1])], 1)
def zero(m, LV=None, near_copy=.25, lift=2.):
    """Blind zero level per depth, and the usual distance from middle to 95 % line. Lower quarter along the walk; away from known copy depths never more than the neighbouring depths + lift, so a wall as long as the side does not hide itself."""
    B = (best(m["M"]) if LV is None else LV)[m["use"]]; q, mid, hi = np.percentile(B, (25, 50, 95), axis=0); G = m["G"]; N = np.array([np.median(q[(np.abs(G - g) >= .3) & (np.abs(G - g) <= 1.2)]) for g in G]); cop = np.min([np.abs(G - c) for c in m["copies"]] or [np.full(len(G), 9.)], 0) <= near_copy; return np.where(cop, q, np.minimum(q, N + lift)) + np.median(mid - q), float(np.median(hi - mid)), cop
