"""AFTER seeing the house: the depth shift swept, each time with the same shift scored against walls moved 2.5 m, the front-back mirror and swapped sides. Simulated. Run: ... <G5xx>"""
import sys, numpy as np; sys.path[:0] = ["sim", "sim/lab"]; import crane_factory as F
v_ = sys.argv[1]; fs = [f"results/neon/raw_hollow_{v_}_{s}_d100_noext_fb40.npz" for s in ("west", "east")]
keep = F.ns["focus_side_fullband"]; cache = {}
def once(f, villa, side):
    if f not in cache: cache[f] = keep(f, villa, side)
    return cache[f]
F.ns["focus_side_fullband"] = once; u, v, A0, walls = F.load(v_, fs); C = F.C
def join(shift, swap=False):
    A = []
    for s, f in zip(("west", "east"), fs):
        _, x, d, m, _ = cache[f]; col = lambda p, g: np.interp(g, d, m[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
        wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u]); own = s if not swap else ("east" if s == "west" else "west"); depth = 15. - v if own == "east" else v
        A.append(np.array([col(p, depth + shift) for p in u]) - wall[:, None])
    return np.nan_to_num(np.fmax(*A), nan=-999.)
assert np.allclose(join(0.), A0)
W = [w for w in walls if w["axis"] == "y"]; e = u[0] + u[-1]
mir = [dict(w, a=e - w["b"], b=e - w["a"], doors=[(e - q[1], e - q[0]) for q in w["doors"]]) for w in walls]; mov = [dict(w, at=w["at"] + 2.5) for w in walls]
for c in (-.094, 0., .05, .094, .15, .20, .25, .30, .40):
    A = join(c); r = F.score(u, v, A, walls, F.LIMIT, u > -1)
    cs = [F.score(u, v, a, w, F.LIMIT, u > -1) for a, w in ((A, mov), (A, mir), (join(c, True), walls))]
    print(f"{v_} shift {100 * c:+5.1f} cm: shown {r[0]:.2f} wrong {r[1]:.2f}, {r[2]:.1f} m | walls moved {cs[0][0]:.2f}/{cs[0][1]:.2f}, mirror {cs[1][0]:.2f}/{cs[1][1]:.2f}, swapped {cs[2][0]:.2f}/{cs[2][1]:.2f}")
