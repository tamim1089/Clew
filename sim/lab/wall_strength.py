"""A wall at a known depth has a known strength (wall_missing.py: first walls -0.2 dB on G501 and +1.0 dB on G502 against the formula). Does it help to accept only echoes within +-B dB of that strength? Saved places of wall_ceiling_band.py, plain outer wall, 2.0/2.3 m row. Simulated.
should(depth, walls in front) = (through the outer wall twice, through each wall in front twice, reflection of the inner wall) over the outer wall's own echo, spreading (a + D)/a. OFF = error of the outer wall's loss in dB (0 = known exactly; a real device has to find it). Walls in front come from the plan, for the places without a wall too.
PREDICTION 13:28, before the first run: floor -70 dB, share of all wall places at 0.3 % / 1 % false: G501 0.20 / 0.31 becomes 0.30 / 0.38; G502 0.18 / 0.21 becomes 0.25 / 0.33. B is chosen on G501 out of 3, 4, 5, 6, 8 (best at 0.3 %) and used unchanged on G502.
Usage: python sim/lab/wall_strength.py save|table
SECOND TEST, TAG=mid (JOIN=mid in wall_ceiling_band.py): middle value over 1.5 m of walk in place of the mean over 2 m, because one bright spot 5.5 m along the west side of G502 came out as two walls of 2 m (wall_pieces.py). PREDICTION 13:40, before the run, 6 dB test, floor -70, all walls at 0.3 % / 1 % false: G501 0.35 / 0.35 stays 0.35 / 0.38, G502 0.20 / 0.31 becomes 0.30 / 0.36."""
import os, sys, pickle, numpy as np
TAG = os.environ.get("TAG", ""); P = "/tmp/claude-1000/s/314614984985/scratchpad/"
def save():
    import villa as V; from wall_budget import slab, g
    v = os.environ["VILLA"]; W, C = pickle.load(open(f"{P}wcb_{v}_0123{TAG}.pkl", "rb")); Dp = V.OUT["depth"]; f = np.linspace(1.6e9, 4.8e9, 321); amp = lambda x: 10 * np.log10(np.mean(abs(x) ** 2)); (ro, to), (ri, ti) = slab(f, *g("out"), .2), slab(f, *g("in"), .1); e = [amp((to * ti ** k) ** 2 * ri) - amp(ro) for k in range(6)]; dO = .2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1); dI = .1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1)
    pos = dict(west=lambda q: q, east=lambda q: 15. - q, back=lambda q: Dp - q, front=lambda q: q); X = {s: np.load(f"results/oneside/around/profile/{v}_{dict(front='boom').get(s, s)}.npz")["x"] for s in {t[0] for t in W + C}}; inn = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in"]; at = {w["name"]: w["at"] for w in V.WALLS}; out = []
    for wall, L in ((1, W), (0, C)):
        for t in L:
            if t[3] != "plain" or not t[5]: continue
            s, u = t[0], X[t[0]][t[6]]; F = sorted(pos[s](w["at"]) for w in inn if w["axis"] == ("x" if s in ("back", "front") else "y") and w["a"] < u < w["b"] and not any(d[0] < u < d[1] for d in w["doors"]))
            if wall: k, D = int(t[2]), pos[s](at[t[1]])
            else: k = sum(p + dO + dI * j < float(t[1]) for j, p in enumerate(F)); D = float(t[1]) - dO - dI * k
            out.append((wall, k, D, t[4], t[5][0], t[5][1], e[min(k, 5)] - 20 * np.log10((V.DISTS[s] + max(D, 0)) / V.DISTS[s]), ("west", "east", "back", "front").index(s), u))
    np.save(f"{P}ws_{v}{TAG}.npy", np.array(out)); print(v, len(out))
def share(v, B, q, FL=-70., OFF=0., need95=True, rank="over"):
    A = np.load(f"{P}ws_{v}{TAG}.npy"); w = A[:, 0] == 1; r = A[:, 3] - A[:, 6] - OFF; ov = np.maximum(A[:, 3], FL) - np.maximum(A[:, 4], FL); ok = (A[:, 3] > FL) & (np.abs(r) <= B); ok &= (A[:, 3] >= A[:, 5]) if need95 else True; y = np.where(ok, ov if rank == "over" else -np.abs(r), -99.); T = np.quantile(y[~w], 1 - q); T = max(T, 0) if rank == "over" else T; s = y > T; return s[w].mean(), s[w & (A[:, 1] == 0)].mean(), s[w & (A[:, 1] > 0)].mean(), ok[~w].mean()
if __name__ == "__main__":
    if sys.argv[1] == "save": save(); sys.exit()
    row = lambda *a, **k: "   ".join("{:.2f} ({:.2f}, {:.2f})".format(*share(*a[:2], q, **k)[:3]) for q in (.003, .01, .03))
    for FL in (-70., -80.):
        print(f"noise floor {FL:.0f} dB: all (first, behind) at 0.3 %, 1 %, 3 % false")
        for v in ("G501", "G502"):
            for B in (99, 8, 6, 5, 4, 3): print(f"  {v} B {B:2d} dB  {row(v, B, FL=FL)}")
    b = max((8, 6, 5, 4, 3), key=lambda B: share("G501", B, .003)[0]); print(f"chosen on G501: B = {b} dB. With the outer wall's loss wrong by OFF dB (twice through), floor -70:")
    for OFF in (-6, -3, 0, 3, 6): print(f"  OFF {OFF:+d}: G501 {row('G501', b, OFF=float(OFF))}   | G502 {row('G502', b, OFF=float(OFF))}")
