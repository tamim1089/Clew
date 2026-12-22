"""A limit taken from each scan instead of one fixed number. Written after G504 showed nothing at -32.5 dB. Simulated.
R = the 75th percentile, over positions along the wall, of the strongest level 0.6 m or deeper. Limit = R - K.
Edge rule, fixed outer wall (no truth in the picture). West and east of G502, G503, G504 are practice; K is chosen on them.
  python sim/lab/proof_rel_limit.py"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, proof_edge_rule as E, crane_controls as C, proof_fixed_wall as W


def limit(Aw, Ae, v, K):
    A = np.maximum(Aw, Ae); deep = (v > 0.6) & (v < v[-1] - 0.3)
    return float(np.percentile(A[:, deep].max(1), 75)) - K


if __name__ == "__main__":
    W.use(W.MID)
    for house in ("G502", "G503", "G504"):
        u, v, (Aw, Ae) = E.sides(house); walls = C.plan(house); moved = [dict(w, at=w["at"] + 2.5) for w in walls]; row = []
        for K in (4, 6, 8, 10, 12):
            E.LIMIT = limit(Aw, Ae, v, K); M = E.marks(u, v, Aw, Ae, True)
            s, w, _ = E.score(u, walls, M); row.append(f"K={K}: {s:.2f}/{w:.2f} (moved {E.score(u, moved, M)[0]:.2f})")
        print(house, f"R {limit(Aw, Ae, v, 0):.1f} dB |", " | ".join(row), flush=True)
