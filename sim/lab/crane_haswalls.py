"""Does the house have inner walls at all? Candidate numbers with no fixed level, set on G502 to G504 with all walls against the same maps with the wall echoes cut out (not a traced empty house). Simulated.
  python sim/lab/crane_haswalls.py set        candidates on the practice houses
  python sim/lab/crane_haswalls.py test G501 d100_noinner_fb40     the frozen one, on a new pair of raw files in results/neon"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings, claude_own_level as O, crane_controls as C; warnings.filterwarnings("ignore")

def straight(S):
    """share of lanes that lie in a run of 0.8 m or more in which the loudest echo stays at one depth (6 cm from lane to lane)"""
    j = S.argmax(1); ok = S.max(1) > -900; n = len(j); long = 0; start = 0
    for k in range(1, n + 1):
        if k == n or not ok[k] or not ok[k - 1] or abs(int(j[k]) - int(j[k - 1])) > 2:
            if k - start >= 8 and ok[start]: long += k - start
            start = k
    return long / max(ok.sum(), 1)

def peaks(col, n=3):
    j = np.flatnonzero((col[1:-1] >= col[:-2]) & (col[1:-1] > col[2:]) & (col[1:-1] > -900)) + 1; return j[np.argsort(col[j])[::-1][:n]]

def agree(Aw, Ae, shift=0):
    """share of lanes where one of the 3 strongest echoes from the west and one from the east lie within 0.4 m of each other"""
    hit = []
    for a, b in zip(Aw, Ae):
        p, q = peaks(a), peaks(b)
        if len(p) and len(q): hit.append(bool((np.abs(p[:, None] - q[None, :] - shift) <= 13).any()))
    return float(np.mean(hit))

def stand_out(S):
    """how far the loudest echo of a lane stands above the second one, median over lanes, dB"""
    d = [c[p[0]] - c[p[1]] for c in S for p in [peaks(c, 2)] if len(p) == 2]; return float(np.median(d))

def extra(Aw, Ae):
    return dict(both_sides=agree(Aw, Ae) - (agree(Aw, Ae, 33) + agree(Aw, Ae, -33) + agree(Aw, Ae, 83) + agree(Aw, Ae, -83)) / 4, stands_out=(stand_out(Aw) + stand_out(Ae)) / 2)

def numbers(Aw, Ae):
    A = np.where(np.maximum(Aw, Ae) > -900, np.maximum(Aw, Ae), np.nan); top = np.nanmax(A, 1)
    return dict(straight=(straight(Aw) + straight(Ae)) / 2, over_lane_median=float(np.nanmedian(top - np.nanmedian(A, 1))), lane_spread=float(np.nanpercentile(top, 90) - np.nanpercentile(top, 25)))

if __name__ == "__main__" and sys.argv[1] == "set":
    for h in ("G502", "G503", "G504"):
        u, v, Aw, Ae = O.maps(h); W = [w for w in C.plan(h) if w["axis"] == "y"]; n = len(u); near = np.zeros((n, len(v)), bool)
        for w in W: near |= ((u > w["a"]) & (u < w["b"]))[:, None] & (np.abs(v - w["at"]) <= .4)[None, :]
        for f in (1., .5, .25, 0.):
            cut = near & (np.arange(n) >= f * n)[:, None]
            print(h, f"walls in {f:.0%}", {k: round(x, 2) for k, x in {**numbers(np.where(cut, -999., Aw), np.where(cut, -999., Ae)), **extra(np.where(cut, -999., Aw), np.where(cut, -999., Ae))}.items()})

# FROZEN before any traced empty house and before G501 or G505 was looked at with this number.
# Line: the house has inner walls when over_lane_median is above 27 dB (west and east raw files).
# Practice with echoes cut: right on 5 of 6 (G502 with no walls reads 31.5 and is called "has walls"). G503 with half its walls reads 23.8 and would be called empty.
# Prediction: traced empty G501 and G503 read under 27; G501 and G505 with walls read over 27. One miss out of four: the number is dead.
LINE = 27.
if __name__ == "__main__" and sys.argv[1] == "test":
    import crane_factory as F
    h, tag = sys.argv[2], sys.argv[3]; maps = []
    for side in ("west", "east"):
        V, x, d, M, _ = F.ns["focus_side_fullband"](f"results/neon/raw_hollow_{h}_{side}_{tag}.npz", h, side)
        u = np.arange(.5, V.OUT["depth"] - .5, .1); v = np.arange(.6, 15. - .6, .03)
        col = lambda p, grid: np.interp(grid, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
        wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u])
        maps.append(np.nan_to_num(np.array([col(p, 15. - v if side == "east" else v) for p in u]) - wall[:, None], nan=-999.))
    q = numbers(*maps)["over_lane_median"]
    print(f"{h} {tag}: loudest echo over the lane's middle level {q:.1f} dB -> {'HAS inner walls' if q > LINE else 'NO inner walls'}")
