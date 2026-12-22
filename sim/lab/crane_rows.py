"""Fox's height rule on G502: how much does each drawn mark fade from the 0.8 m row to the 2.0 m row? Level per row against the outer wall at the same spot. Truth only sorts the marks. Simulated. No arguments."""
import sys, inspect; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, crane_controls as C
base = "results/neon/raw_hollow_G502_%s_%s.npz"
u, v, A, walls = F.load("G502", [base % (s, "d100_noext_fb40") for s in ("west", "east")])
src = F.src; a = 'a_dist = float(q["dist"])'; assert a in src
ns = dict(F.ns); exec(src.replace(a, a + '\n    m = np.isclose(tx[:,2], ZT, atol=.05) & np.isclose(rx[:,2], ZT, atol=.05); H, tx, rx = H[m], tx[m], rx[m]'), ns)
ROWS = (0.5, 0.8, 1.2, 1.5, 2.0, 2.3); L = {}
for s in ("west", "east"):
    for z in ROWS:
        ns["ZT"] = z; _, x, d, M, _ = ns["focus_side_fullband"](base % (s, "low_v1_base" if z < 1.9 else "d100_noext_fb40"), "G502", s)
        col = lambda p, grid: np.interp(grid, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
        wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u]); own = 15. - v if s == "east" else v
        L[s, z] = np.array([col(p, own) for p in u]) - wall[:, None]
per = {s: np.array(L[s, 2.0], copy=True) for s in ("west", "east")}
side_map = {}
for s in ("west", "east"):
    _, x, d, M, _ = F.ns["focus_side_fullband"](base % (s, "d100_noext_fb40"), "G502", s)
    col = lambda p, grid: np.interp(grid, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
    side_map[s] = np.nan_to_num(np.array([col(p, 15. - v if s == "east" else v) - col(p, np.arange(-.15, .25, .03)).max() for p in u]), nan=-999.)
on = C.on_at(A, F.LIMIT); W = [w for w in walls if w["axis"] == "y"]
def heights(i, j):
    s = "west" if side_map["west"][i, j] >= side_map["east"][i, j] else "east"
    return s, [float(np.nanmax(L[s, z][i, max(0, j - 4):j + 5])) for z in ROWS]
kind = {}
for i, j in zip(*np.nonzero(on)):
    near_w = min([abs(w["at"] - v[j]) for w in W if w["a"] < u[i] < w["b"] and not C.near(np.array([u[i]]), w["doors"], 0)[0]] + [9])
    if near_w <= .3: k = "right wall marks"
    elif u[i] < 2.7 and v[j] > 14: k = "fridge"
    elif v[j] > 13: k = "doorway g_y_street0 (shut)"
    else: k = "doorway g_y_back0 (shut)"
    s, h = heights(i, j); kind.setdefault((k, s), []).append(h)
print("level against the outer wall at the same spot, dB, median; rows", ROWS)
for (k, s), h in sorted(kind.items()):
    h = np.array(h); fade = h[:, 1] - h[:, 4]
    print(f"{k:28s} {s:4s} {len(h)*.1:4.1f} m | " + " ".join(f"{x:6.1f}" for x in np.nanmedian(h, 0)) + f" | fades 0.8 to 2.0 by {np.nanmedian(fade):+.1f} dB (10 to 90 %: {np.nanpercentile(fade,10):+.1f} to {np.nanpercentile(fade,90):+.1f}); over 5 dB at {np.nanmean(fade > 5):.0%} of places")
