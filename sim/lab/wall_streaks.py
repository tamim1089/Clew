"""False walls stand in streaks: a few spots along the outer wall are too strong at many depths. Does it help to take each spot's own excess off? Same saved places as wall_false_spots.py, plain outer wall, floor -70 dB. Simulated.
excess of a spot = middle over depth of (level minus the middle of that depth), depths within +-R m, the depth itself and 0.45 m around it left out. The saved places without a wall are used for it (a rule must take all depths; walls fill few of them).
PREDICTION 13:26, before the first run, share of wall places shown at 0.3 % / 1 % false: G501 0.20 / 0.31 becomes 0.35 / 0.45, G502 0.18 / 0.21 becomes 0.30 / 0.40. R = all depths chosen beforehand; R = 2 m only for information.
Usage: python sim/lab/wall_streaks.py"""
import os, pickle, numpy as np
FL = -70.; P = "/tmp/claude-1000/s/314614984985/scratchpad/wcb_"; Q = (.003, .01, .03)
def load(v):
    W, C = pickle.load(open(f"{P}{v}_0123.pkl", "rb")); return [t for t in W if t[3] == "plain" and t[5]], [t for t in C if t[3] == "plain" and t[5]]
raw = lambda t: max(t[4], FL) - max(t[5][0], FL)
def seen(t): return t[4] >= max(t[5][1], FL)
def score(v, R, wd=None):
    """two lists: how far each wall place and each place without a wall stands out"""
    W, C = load(v); E = {}
    for t in C: E.setdefault((t[0], t[6]), []).append((float(t[1]), raw(t) if t[4] > -900 else np.nan))
    E = {k: np.array(u) for k, u in E.items()}
    def ex(t, D):
        if R is None: return 0.
        u = E.get((t[0], t[6]))
        if u is None: return 0.
        m = np.ones(len(u), bool) if D is None else (np.abs(u[:, 0] - D) > .45) & (np.abs(u[:, 0] - D) < R); y = u[m, 1]; y = y[~np.isnan(y)]; return np.median(y) if len(y) > 3 else 0.
    c = np.array([raw(t) - ex(t, float(t[1])) if seen(t) else -99. for t in C]); w = np.array([raw(t) - ex(t, wd(v, t) if wd else None) if seen(t) else -99. for t in W]); return W, C, w, c
if __name__ == "__main__":
    for v in ("G501", "G502"):
        W, C = load(v); r = np.array([raw(t) if t[4] > -900 else np.nan for t in C]); k = np.array([f"{t[0]}{t[6]}" for t in C]); print(f"{v}: {len(set(k))} spots; excess of a spot, 5 / 50 / 95 %:", *(f"{x:.1f}" for x in np.percentile([np.nanmedian(r[k == i]) for i in set(k)], (5, 50, 95))), "dB")
        for nm, R in (("as it is", None), ("spot's excess off, all depths", 99.)):
            W, C, w, c = score(v, R); o = np.array([t[2] for t in W]); print(f"  {nm:32s}" + "   ".join(f"{q:.1%} false: {np.mean(w > max(np.quantile(c, 1 - q), 0)):.2f} (first {np.mean(w[o == 0] > max(np.quantile(c, 1 - q), 0)):.2f}, behind {np.mean(w[o > 0] > max(np.quantile(c, 1 - q), 0)):.2f})" for q in Q))
