"""Take out the error left on each antenna pair, using the house's own outer wall as the known target. The wall is the strongest echo and stands at the same place in every sweep of one pair, so whatever the pair adds
shows up the same way in all of them. Per pair: move the wall echo to zero delay, average over the walk, keep +-reach metres around it, compare with the smooth shape of an ideal flat echo, divide the sweep by the ratio.
Cost: a real wall closer than about `reach` to the outer wall can be weakened."""
import numpy as np
C0 = 299792458.0
def selfcal(H, f, tx, rx, wall=0.0, reach=1.6):
    H = np.asarray(H, np.complex64); f = np.asarray(f, float); img = tx.copy(); img[:, 1] = 2 * wall - img[:, 1]; d = np.linalg.norm(rx - img, axis=1)          # path of the mirror echo off the flat wall
    key = np.round(np.c_[tx[:, 2], rx[:, 2], rx[:, 0] - tx[:, 0]], 2); _, u = np.unique(key, axis=0, return_inverse=True); u = u.ravel(); out = H.copy(); nf = len(f); N = 8 * nf; dr = C0 / (N * (f[1] - f[0])) / 2
    r = np.fft.fftfreq(N) * N * dr; gate = np.where(abs(r) < reach, 0.5 + 0.5 * np.cos(np.pi * r / reach), 0); ng = np.where(abs(r) < 0.12, 1.0, 0); mags = []
    for k in range(u.max() + 1):
        m = np.where(u == k)[0]; Z = H[m] * np.exp(2j * np.pi * f * d[m, None] / C0); good = np.any(Z != 0, 0); a = Z.mean(0); p = np.fft.ifft(a, n=N); s = np.fft.fft(p * gate)[:nf]                 # what this pair shows near the wall
        q = np.polyfit(f[good] / 1e9 - 3.2, s[good] / (abs(s[good]).mean() + 1e-30), 2); ideal = np.polyval(q, f / 1e9 - 3.2) * abs(s[good]).mean()                                                       # an ideal pair: smooth over the band
        g = np.where(good, s / ideal, 1); g = np.where(abs(g) < 0.3, 1, g); out[m] = H[m] / g; mags.append(np.std(np.angle(g[good])))
    return out, float(np.degrees(np.mean(mags)))
if __name__ == "__main__":
    import sys, time
    z = np.load(sys.argv[1]); f = z["freqs"].astype(float); H = z["H"]; tx, rx = z["tx"].astype(float), z["rx"].astype(float); print(H.shape, "tx y", np.unique(tx[:, 1].round(2))[:4], "x step", np.unique(tx[:, 0].round(2))[:4])
    g = np.random.default_rng(3); nf = len(f); key = np.round(np.c_[tx[:, 2], rx[:, 2], rx[:, 0] - tx[:, 0]], 2); _, u = np.unique(key, axis=0, return_inverse=True); u = u.ravel(); n = u.max() + 1; xk = np.linspace(0, nf - 1, 32)
    e = np.array([np.interp(np.arange(nf), xk, g.standard_normal(32)) * 0.5 / 8.686 + 1j * np.interp(np.arange(nf), xk, g.standard_normal(32)) * np.radians(4) for _ in range(n)]); B = H * np.exp(e[u]); print("sweeps per pair", np.bincount(u).min(), np.bincount(u).max())
    img = tx.copy(); img[:, 1] *= -1; d = np.linalg.norm(rx - img, axis=1); w = np.hanning(nf); r = np.arange(nf) * C0 / (nf * (f[1] - f[0])) / 2; al = np.exp(2j * np.pi * f * d[:, None] / C0); db = lambda a: 10 * np.log10(a)
    P = lambda X: np.mean(abs(np.fft.ifft(X * al * w, axis=1)) ** 2, 0); prof = {}
    t = time.time(); C, ph = selfcal(B, f, tx, rx); C0_, ph0 = selfcal(H, f, tx, rx); print("phase ripple taken out: %.1f deg with errors, %.1f deg on the clean scan, %.1f s" % (ph, ph0, time.time() - t))
    sc = lambda X: X * (np.vdot(X, H) / np.vdot(X, X))
    for a, b in ((0.3, 1.5), (1.5, 3), (3, 6), (6, 12)):
        k = (r > a) & (r < b); print("%4.1f to %4.1f m behind the wall: echoes %.1f dB, error added %.1f dB, left after calibration %.1f dB, damage to a clean scan %.1f dB" % (a, b, db(P(H)[k].mean()), db(P(H - B)[k].mean()), db(P(H - sc(C))[k].mean()), db(P(H - sc(C0_))[k].mean())))
