"""Crow: controls for the frozen wall rule (claude_wall_rule.py, not changed, no limit picked). Simulated, west and east, garden removed, front-to-back walls.
  mirror   the same drawn lines mirrored west for east (also what swapped west and east echoes would draw)
  anywhere the same number of marks in each lane, at random depths, 1000 draws
  shuffled the drawn depths of one lane given to another lane at random, 1000 draws
Usage: MAPS=<folder for AwAe maps> python sim/lab/crow_ctrl.py G501 G505 G502 G503 G504"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_own_level as O, proof_edge_rule as E, crane_controls as C, claude_wall_rule as R
rng = np.random.default_rng(1)
for h in sys.argv[1:]:
    u, v, Aw, Ae = O.maps(h); W = C.plan(h); _, M = R.draw(u, v, Aw, Ae); s, w, d = E.score(u, W, M)
    mir = E.score(u, W, [(k, 15. - p) for k, p in M])
    lanes = np.array([k for k, _ in M]); depth = np.array([p for _, p in M])
    def many(f):
        a = np.array([E.score(u, W, f())[:2] for _ in range(1000)]); return f"shown {a[:, 0].mean():.2f} (95 % under {np.quantile(a[:, 0], .95):.2f}) wrong {a[:, 1].mean():.2f}"
    anyw = many(lambda: list(zip(lanes, rng.uniform(v[0], v[-1], len(M)))))
    def shuf():
        perm = rng.permutation(len(u)); return list(zip(perm[lanes], depth))
    print(f"{h}: rule shown {s:.2f} wrong {w:.2f} | mirrored {mir[0]:.2f}/{mir[1]:.2f} | anywhere {anyw} | shuffled lanes {many(shuf)}", flush=True)
