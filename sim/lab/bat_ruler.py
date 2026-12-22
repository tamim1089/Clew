"""Bat: can the front wall echo read a tripod's or hand's sway to 0.5 mm? Traced far file (G502 front, 2.3 and 2.8 m, 20 m out), sway pretended. Simulated.
A place = one sender and the 18 receivers beside it (5 cm apart). Sway dx along the house: the field is taken from between the traced receivers (cubic, receiver moved 2 dx, which moves the halfway point by dx).
Sway dy towards the house: every echo's path shortened by 2 dy (the traced file has one depth only, so this part is arithmetic, not traced; the leak does not move).
Reading: phase of the gated echo against the first look. Error = reading - dy, rms, after removing the mean. Usage: python bat_ruler.py"""
import numpy as np
from scipy.interpolate import CubicSpline
c = 299792458.0; z = np.load("results/neon/raw_hollow_G502_front_far20_pole.npz"); H, tx, rx, F = z["H_hollow"].astype(np.complex128), z["tx"].astype(float), z["rx"].astype(float), z["freqs"]
N = 2048; D = c / (F[1] - F[0]); d = np.arange(N) / N * D
def gate(lo, hi, soft=.3):          # smooth window in folded path length, m
    dd = (d - (lo + hi) / 2 + D / 2) % D - D / 2; h = (hi - lo) / 2; return np.clip((h + soft - np.abs(dd)) / soft, 0, 1) ** 2
def cut(Y, g, band):
    i = np.flatnonzero((F >= band[0]) & (F <= band[1])); w = np.zeros(401); w[i] = np.hanning(len(i) + 2)[1:-1]
    return np.fft.fft(np.fft.ifft(Y * w, N) * g)[..., :401][..., i], F[i]
WIN = dict(front=gate(5.6, 6.8), garden=gate(2.0, 3.1)); LEAK = gate(-1.2, 1.2)
def slow(r, n, fs, rms):
    f = np.fft.rfftfreq(n, 1 / fs); X = (r.standard_normal(len(f)) + 1j * r.standard_normal(len(f))) * ((f > .02) & (f < 2)); x = np.fft.irfft(X, n); return (x - x[0]) * rms / x.std()
places = []
for x in np.unique(tx[:, 0]):
    for h in np.unique(tx[:, 2]):
        m = np.flatnonzero((tx[:, 0] == x) & (tx[:, 2] == h) & (np.abs(rx[:, 2] - h) < .01)); o = rx[m, 0] - x; k = np.argsort(o); m, o = m[k], o[k]
        if len(m) >= 8: places.append((m, o))
leak = lambda Y: np.fft.fft(np.fft.ifft(Y, N) * LEAK)[..., :401]
def run(band, rms, mode, seed=1, n=120):
    r = np.random.default_rng(seed); out = {k: [] for k in ("front", "garden", "both")}
    for m, o in places:
        L = leak(H[m]); E = CubicSpline(o, H[m] - L, axis=0); dx = slow(r, n, 10, rms) if mode != "depth" else np.zeros(n); dy = slow(r, n, 10, rms) if mode != "side" else np.zeros(n)
        c0 = len(o) // 2; off = o[c0]
        Y = E(off + 2 * dx) * np.exp(4j * np.pi * F * dy[:, None] / c) + L[c0]
        est, wt = {}, {}
        for name, g in WIN.items():
            G, f = cut(Y, g, band); z0 = G @ np.conj(G[0]); est[name] = np.unwrap(np.angle(z0)) * c / (4 * np.pi * f.mean()); wt[name] = np.abs(G[0] ** 2).sum()
        est["both"] = (est["front"] * wt["front"] + est["garden"] * wt["garden"]) / (wt["front"] + wt["garden"])
        for k_ in out: e = est[k_] - dy; out[k_].append(1000 * np.std(e))
    return {k_: np.array(v) for k_, v in out.items()}
if __name__ == "__main__":
    # how good is reading between receivers: predict every other one from the ones beside it (10 cm apart, harder than used)
    err = []
    for m, o in places[::4]:
        L = leak(H[m]); E = H[m] - L; P = CubicSpline(o[::2], E[::2], axis=0)(o[3:-3:2])
        for f0 in (2.44e9, 3.2e9):
            i = np.argmin(np.abs(F - f0)); err.append(np.abs(np.angle(P[:, i] * np.conj(E[3:-3:2, i]))))
    print(f"{len(places)} places | check of reading between receivers 10 cm apart: phase off by middle {np.degrees(np.median(np.concatenate(err))):.1f} deg, 9 in 10 under {np.degrees(np.quantile(np.concatenate(err), .9)):.1f}")
    for bname, band in (("1.6 to 4.8 GHz", (1.6e9, 4.8e9)), ("2.3 to 2.7 GHz", (2.3e9, 2.7e9)), ("2.40 to 2.48 GHz", (2.4e9, 2.48e9))):
        for mode in ("depth", "side", "both"):
            for rms in ((.005,) if mode != "both" else (.0025, .005, .008)):
                o = run(band, rms, mode)
                print(f"{bname:17s} sway {mode:5s} {1000 * rms:3.1f} mm rms | error mm, middle place (1 in 10 over), places over 0.5 mm: " + " | ".join(f"{k} {np.median(v):.2f} ({np.quantile(v, .9):.2f}) {100 * np.mean(v > .5):.0f} %" for k, v in o.items()), flush=True)
