"""Fox: three 20 m rows repaired (moved-walls control for the peak count, the strip rule C drops, overlap of wall and copy levels). SIMULATED, G502 aimed pole files."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_c as C, crane_far_score as S
for s in ("west", "front"):
    q = C.load(f"results/neon/raw_hollow_G502_{s}_far20_pole_aim.npz"); v = q["v"]; A = q["Az"]; g = q["gap"]
    def peaks(shift):
        P = C.places(q, shift); hit = n = 0; lv = []
        for k, m in enumerate(P):
            col = A[k]; ip = np.flatnonzero((col[1:-1] >= col[:-2]) & (col[1:-1] >= col[2:]) & (col[1:-1] > -900)) + 1
            for z in m:
                if not (v.min() <= z <= v.max()): continue
                near = ip[np.abs(v[ip] - z) <= .2]; n += 1; hit += bool(len(near))
                if len(near): lv.append(col[near].max())
        return hit / n, n, np.array(lv)
    real, n, wall = peaks(0.); moved = [peaks(z) for z in (2.5, -2.5)]
    P = C.places(q); inside = sum(abs(z - d) <= S.B_GHOST for m in P for z in m for d in (g, 2 * g)); total = sum(map(len, P))
    copy = np.array([A[k, np.abs(v - g) <= .15].max() for k, m in enumerate(P) if not any(abs(z - g) <= .3 for z in m)])
    auc = float(np.mean(copy[:, None] > wall[None, :]))
    t = np.arange(-70, -5, .5); best = max(((np.mean(wall < x) + np.mean(copy >= x)) / 2, x) for x in t)
    print(f"{s}: peak within 0.2 m of true walls {real:.2f} of {n}; walls moved +2.5 m {moved[0][0]:.2f} of {moved[0][1]}, -2.5 m {moved[1][0]:.2f} of {moved[1][1]}")
    print(f"  true wall places inside the strips rule C drops (within {S.B_GHOST} m of {g:.2f} and {2*g:.2f} m): {inside} of {total}")
    print(f"  wall peak levels 10/50/90 %: {np.percentile(wall, [10, 50, 90]).round(1)}; copy {np.percentile(copy, [10, 50, 90]).round(1)}; copy louder than a wall place in {auc:.2f} of pairs; best level cut {best[1]:.1f} dB sorts {best[0]:.2f} right")
