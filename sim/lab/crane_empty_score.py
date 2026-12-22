"""Claude's frozen wall rule on the traced houses without inner walls: every metre it draws is wrong. Simulated. Run once: ... crane_empty_score.py G501 G503"""
import sys, hashlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_wall_rule as R, crane_factory as F
assert hashlib.sha256(open("sim/lab/claude_wall_rule.py", "rb").read()).hexdigest()[:16] == "93b795336bb97c44"
for h in sys.argv[1:]:
    maps = []
    for side in ("west", "east"):
        V, x, d, M, _ = F.ns["focus_side_fullband"](f"results/neon/raw_hollow_{h}_{side}_d100_noinner_fb40.npz", h, side)
        u = np.arange(.5, V.OUT["depth"] - .5, .1); v = np.arange(.6, 15. - .6, .03)
        col = lambda p, grid: np.interp(grid, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
        wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u])
        maps.append(np.nan_to_num(np.array([col(p, 15. - v if side == "east" else v) for p in u]) - wall[:, None], nan=-999.))
    lim, M = R.draw(u, v, *maps)
    print(f"{h} no inner walls: limit {lim:.1f} dB, {len(M)*.1:.1f} m of walls drawn that are not there")
