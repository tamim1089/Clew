"""Loss of the outer wall from its own echo. The outside face and the inside face both answer; the inside face comes 0.2 x root(eps) later and has crossed the wall twice. Fit of a flat slab 0.2 m thick (eps, sigma) to the middle outer wall echo of each side, in the band parts and with the band windows of the small copy; free per band: strength, phase and a slope; free in common: the place of the wall to a few mm. From eps and sigma: K = first inner wall's echo against the outer wall's echo at the same distance (wall_budget.py), with a usual inner wall, eps 3.5, sigma 0.075, the same for every villa. The same echo with one touch of the ground, at root(a^2 + h^2) - a (known from outside), has its own strength in the fit; without it the errors were +8.8 dB on G501 and +4.3 dB on G502. Reads no plan inside the house. Simulated.
CAUTION: the simulated wall is a flat even slab, the same formula as fitted here. A real hollow block wall has webs and holes, so this must be shown on a real wall.
Usage: VILLA=G501 python sim/lab/wall_loss.py"""
import os, sys; os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
from wall_budget import slab
C0 = 299792458.; f0 = np.linspace(1.6e9, 4.8e9, 321); amp = lambda x: 10 * np.log10(np.mean(abs(x) ** 2)); EI, SI = 3.5, .075
def K_of(e, s): (ro, to), (ri, _) = slab(f0, e, s, .2), slab(f0, EI, SI, .1); return amp(to * to * ri) - amp(ro)
def fit(S, d, f, dg, lo=-.2):
    """S depth, band: middle outer wall echo. Returns eps, sigma, misfit in dB, misfit without an inside face"""
    g = (d > lo) & (d < dg + .15); N = 81; best = (9e9,); none = 9e9; Fs = [np.linspace(a, b, N + 2)[1:-1] for a, b in zip(f[:-1], f[1:])]; w = np.hanning(N + 2)[1:-1]; tot = (abs(S[g]) ** 2).sum(0)
    def mis(e, s, t):
        r = []
        for b, F in enumerate(Fs):
            R = (slab(F, e, s, .2)[0]) * w; k = np.exp(4j * np.pi * np.outer(d[g] - t, F) / C0); u = (F - F.mean()) / 4e8; q = np.exp(4j * np.pi * np.outer(d[g] - t - dg, F) / C0); A = np.stack([k @ R, k @ (R * u), q @ w, q @ (w * u)], 1); y = S[g, b]; c, *_ = np.linalg.lstsq(A, y, rcond=None); r.append((abs(y - A @ c) ** 2).sum() / tot[b])
        return np.array(r)
    ts = np.arange(-.02, .0201, .002); T = min(ts, key=lambda t: mis(3.2, .11, t).sum())
    for e in np.arange(2.4, 5.01, .1):
        for s in np.arange(.03, .241, .01):
            m = mis(e, s, T).mean()
            if m < best[0]: best = (m, e, s)
    e0, s0 = best[1:]
    for e in e0 + np.arange(-.08, .081, .02):
        for s in s0 + np.arange(-.009, .0091, .003):
            for t in T + np.arange(-.002, .0021, .001):
                m = mis(e, s, t).mean()
                if m < best[0]: best = (m, e, s)
    return best[1], best[2], 10 * np.log10(best[0]), 10 * np.log10(mis(best[1], 1.0, T).mean())
def sides(v, plain, folder="profile"):
    out = []
    for side in ("west", "east", "back"):
        q = np.load(f"results/oneside/around/{folder}/{v}_{side}.npz"); lo = q["z"].max(1) < 2.5; S = q["S"][lo][:, plain[side]].astype(complex)
        for i in range(len(S)): m = np.median(S[i].real, 0) + 1j * np.median(S[i].imag, 0); a_, h = float(q["dist"]), float(q["z"][lo][i].mean()); e, s, a, b = fit(m, q["d"], q["f"] * 1e9, np.hypot(a_, h) - a_); out.append((side, i, e, s, a, b, K_of(e, s)))
    return out
if __name__ == "__main__":
    import pickle; v = os.environ["VILLA"]; B = pickle.load(open(f"results/oneside/around/profile/rule/{v}.pkl", "rb")); R = sides(v, {s: B[s]["plain"] for s in ("west", "east", "back")}); K = B["truth"]["E"][0]
    for r in R: print(f"  {r[0]:5s} pair {r[1]}: eps {r[2]:.2f} sigma {r[3]:.3f}, misfit {r[4]:.0f} dB (no inside face {r[5]:.0f}), K {r[6]:.1f}, error {r[6] - K:+.1f} dB")
    k = np.median([r[6] for r in R]); print(f"{v}: K {k:.1f} dB (middle of {len(R)}), true {K:.1f}, ERROR {k - K:+.1f} dB")
