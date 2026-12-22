"""P2: the standoff profiles were focused in four bands, each with its own taper. Their sum has side echoes of -9 dB at 16 cm and -19 dB at 32 cm from every wall, so a loud wall draws false ones beside it. The contact scan was focused with one smooth taper over the whole band. Here the standoff profiles get the same kind of taper (spectrum along depth, reweighted, gain at the band seams limited), then the same score. Simulated, G502.
Prediction written 19:32 before the run, at 20 % wrong: raw stays 0.00, yard lowered by 20 dB at least 0.2, by 30 dB and exact outside removed at least 0.35 (was 0.26 and 0.18).
Run: python claude_p2_clean.py [psf] <dB the yard is lowered> ...   60 = yard gone, 0 = as recorded"""
import sys, numpy as np; sys.path[:0] = ["sim", "sim/lab"]
from scipy.signal.windows import blackmanharris
import claude_p1_score4 as Q
FLOOR = .001; C0 = 299792458.; FT = np.linspace(1.6e9, 4.8e9, 401); load = np.load
def clean(S, d):
    """S: height, place, depth, band. Sum of bands with one Blackman-Harris taper in place of four Hann tapers."""
    st = d[1] - d[0]; n = 4 * len(d); fs = 1 / st; old = np.zeros(401)
    for b in range(4): old[b * 100:b * 100 + 101] += np.hanning(101)
    f = np.fft.fftfreq(n, st); best = np.full(n, np.nan)
    for k in range(-1, 3): m = (f + k * fs) * C0 / 2; best = np.where((m >= 1.6e9) & (m <= 4.8e9), m, best)   # which real tone sits at this place of the aliased spectrum
    o, w = np.interp(best, FT, old), np.interp(best, FT, blackmanharris(401)); G = np.where(np.isfinite(best), w / np.maximum(o, FLOOR), 0.); G *= old.sum() / blackmanharris(401).sum() # an echo keeps its level
    return np.fft.ifft(np.fft.fft(S.sum(3), n, axis=2) * G[None, None], axis=2)[:, :, :len(d)]
def yard_x(x):
    def yard(s, kind):
        R = load(Q.D + f"REAL_hollow_G502_{s}.npz"); S = R["S"].astype(complex); d = R["d"]; n = R["n"]; tp = 128 / 8 / 1.2 / (np.median(n[:, 5:-5].sum(0)) / .1); s2 = Q.O.KT * 10 ** (Q.O.NF_DB / 10) / (tp / 401 * Q.O.P_INST * Q.O.G_RX)
        S = S - load(Q.D + f"SHELL_fair_hollow_G502_{s}.npz")["S"] * (1 - np.clip((d - Q.dO - .4) / .1, 0, 1) * 10 ** (-x / 20))[None, None, :, None]   # the outer wall itself always goes: it sits at the edge of the stored depths and would smear
        T = clean(S, d); T = T + np.sqrt(s2 * 2 / 3 * n[:, :, None] * 38 / 2 * 4) * (Q.rng.standard_normal(T.shape) + 1j * Q.rng.standard_normal(T.shape)); p = (np.abs(T) ** 2).mean(0)
        return R["x"], d - Q.dO, Q.med(10 * np.log10(p + 1e-40) + 20 * np.log10(np.maximum(d + float(R["dist"]), .1)))
    yard.__name__ = f"{x:.0f} dB"; return yard
if sys.argv[1] == "psf":
    d = np.arange(511) * .03 - .3; S = np.zeros((1, 1, 511, 4), complex); D0 = 5.01
    for b in range(4): ff = FT[b * 100:b * 100 + 101]; S[0, 0, :, b] = np.hanning(101) @ np.exp(4j * np.pi * ff[:, None] * (d - D0) / C0)
    c = clean(S, d)[0, 0]; assert 20 * np.log10(np.abs(c[(np.abs(d - D0) > .25) & (d > .5) & (d < 14)]).max() / np.abs(c).max()) < -45, "side echoes too high"
    for nm, T in (("four tapers", S.sum(3)[0, 0]), ("one taper", c)): p = 20 * np.log10(np.abs(T) / np.abs(S.sum(3)).max() + 1e-9); print(nm, "one echo, dB at 0 to 1 m from it, strongest in each 8 cm:", " ".join(f"{p[(d - D0 >= a - .015) & (d - D0 < a + .065)].max():.0f}" for a in np.arange(0, 1., .08)))
for x in [float(a) for a in sys.argv[1:] if a != "psf"]: Q.score(yard_x(x), "clean depth")
