"""Bat: ten open test rows answered by calculation, each control swept. Nothing traced. Usage: python bat_batch1.py"""
import numpy as np
c = 299792458.0
# ---- 1, 2: which breathing speeds the frozen detector keeps (slow cosines to FMAX = 0.4 Hz, 120 s, 4 looks a second; rate weights as people_wsep.weights, E 10)
def run(fmax, rates):
    T, fs = 120, 4; n = T * fs; t = np.arange(n) / fs; K = int(np.ceil(2 * fmax * T)); B = np.array([np.cos(np.pi * k * (np.arange(n) + .5) / n) for k in range(1, K + 1)]); B /= np.linalg.norm(B, axis=1)[:, None]; q = np.fft.rfftfreq(n, 1 / fs); W = []
    for f in rates:
        r = np.random.default_rng(3); p = np.zeros(K)
        for _ in range(200):
            a = np.sin(2 * np.pi * f * t * (1 + .03 * r.standard_normal()) + r.uniform(0, 6.28)); b = np.fft.irfft(np.fft.rfft(r.standard_normal(n)) * np.where(q > 0, 1 / np.maximum(q, .05), 0) * (q < .5), n)
            for x in (a - a.mean(), b - b.mean()): p += .5 * (B @ (x / np.linalg.norm(x))) ** 2 / 200
        w = 10 * p / (1 + 10 * p); W.append(w / w.max())
    W = np.array(W); r = np.random.default_rng(5)
    def score(f):          # weighted signal over the spread of weighted noise, best rate; mean over phases
        out = []
        for ph in r.uniform(0, 6.28, 40):
            a = np.sin(2 * np.pi * f * t + ph); a -= a.mean(); s = (B @ a) ** 2; out.append(max(w @ s / np.sqrt((w ** 2).sum()) for w in W))
        return np.mean(out)
    N = np.random.default_rng(9).chisquare(1, (20000, K))          # noise alone: the level passed once in 1000 looks-at-a-spot, best of all rates
    thr = np.quantile(np.max([(N @ w - w.sum()) / np.sqrt(2 * (w ** 2).sum()) for w in W], 0), .999)
    score.thr = thr; score.null = max(w.sum() / np.sqrt((w ** 2).sum()) for w in W)
    return score, K
for name, fmax, rates in (("frozen: to 0.4 Hz, rates 0.20-0.33", .4, np.arange(.20, .335, .0133)), ("wide: to 1.0 Hz, rates 0.12-0.90", 1.0, np.arange(.12, .91, .0133))):
    score, K = run(fmax, rates); ref = score(.25); print(f"{name}: noise alone passes {score.thr:.2f} spreads once in 1000, {len(rates)} rates")
    print(f"{name}: " + ", ".join(f"{f:.2f} Hz ({60 * f:.0f}/min) {10 * np.log10(score(f) / ref):+.1f} dB" for f in (.12, .15, .18, .25, .33, .38, .42, .5, .7, .9)))
# ---- 3, 4, 5: straight lines blocked by metal (plan view, 32 places 1 m outside, house 15 x D)
def blocked(box, P, D):
    x0, x1, y0, y1 = box; out = []
    for side, L, m in (("f", 15., 9), ("b", 15., 9), ("w", D, 7), ("e", D, 7)):
        for q in np.linspace(1.2, L - 1.2, m):
            A = np.array(dict(f=(q, -1.), b=(q, D + 1.), w=(-1., q), e=(16., q))[side]); s = np.linspace(0, 1, 600)[:, None]; X = P + s * (A - P); out.append(((X[:, 0] > x0) & (X[:, 0] < x1) & (X[:, 1] > y0) & (X[:, 1] < y1)).any())
    return np.array(out)
def hide(name, w, d, gaps, D=12.):
    r = np.random.default_rng(1)
    for g in gaps:
        clear = []
        for _ in range(600):
            P = np.array([r.uniform(1.5, 13.5), r.uniform(1.5, D - 1.5)]); o = r.integers(4); u = np.array([(1, 0), (-1, 0), (0, 1), (0, -1)][o]); cen = P + u * (g + d / 2); hw, hd = (d / 2, w / 2) if o < 2 else (w / 2, d / 2)
            clear.append(32 - blocked((cen[0] - hw, cen[0] + hw, cen[1] - hd, cen[1] + hd), P, D).sum())
        clear = np.array(clear); print(f"{name:26s} person {g:.1f} m behind: clear places of 32, middle {np.median(clear):.0f}, 1 in 10 worst {np.quantile(clear, .1):.0f}, least {clear.min()}; under half clear {100 * np.mean(clear < 16):.0f} %")
hide("fridge 0.7 x 0.7 m", .7, .7, (.1, .3, .8)); hide("metal shield 1.2 x 0.05 m", 1.2, .05, (.1, .3, .8)); hide("car 4.5 x 1.8 m", 4.5, 1.8, (.3, 1.0))
# ---- 6: two visits: what is left of a still thing when the antenna comes back delta off, against a still person
F = np.linspace(1.6e9, 4.8e9, 401)
left = {d: 10 * np.log10(np.mean(np.abs(1 - np.exp(4j * np.pi * F * d / c)) ** 2)) for d in (1e-4, 3e-4, 1e-3, 5e-3)}
print("antenna off by mm -> still echo left, dB:", {f"{1000 * k:g}": round(v) for k, v in left.items()})
for R in (3., 6.):
    for G in (.2, .4, .6): print(f"  person -11 dBsm at {R:.0f} m against an inner wall (reflects {G}) at the same depth: {20 * np.log10(np.sqrt(10 ** -1.1) * 2 / (np.sqrt(4 * np.pi) * G * R)):.0f} dB")
# ---- 7: floor bounce for a low body (two ways in, same two back), mean over the band, vertical polarisation
def floor(h, a, R, er=5.24):
    d = np.hypot(R, a - h); rr = np.hypot(R, a + h); cosi = (a + h) / rr; root = np.sqrt(er - 1 + cosi ** 2); G = (er * cosi - root) / (er * cosi + root)
    return 10 * np.log10(np.mean(np.abs(1 + G * d / rr * np.exp(-2j * np.pi * F * (rr - d) / c)) ** 4))
for h in (.1, .2, .3):
    v = [floor(h, a, R, er) for a in (.35, .6, 2.0) for R in (2, 3, 5, 8) for er in (3., 5.24, 9.)]; print(f"floor bounce, body {h} m up, antennas 0.35/0.6/2 m, 2 to 8 m, three floor types: {min(v):+.1f} to {max(v):+.1f} dB, middle {np.median(v):+.1f}")
# ---- 8: vest plate 25 x 30 cm against the body, turned away from us by an angle
for f in (1.6e9, 3.2e9, 4.8e9):
    lam = c / f; A = .25 * .30; s0 = 4 * np.pi * A ** 2 / lam ** 2; out = []
    for deg in (0, 10, 20, 30, 45, 60):
        th = np.radians(deg); x = 2 * np.pi * .25 / lam * np.sin(th); out.append(f"{deg} deg {10 * np.log10(s0 * np.sinc(x / np.pi) ** 2 * np.cos(th) ** 2 + 1e-9) - 4:+.0f}")
    print(f"plate at {f / 1e9} GHz, dBsm (reflects -4 dB), body is -11: " + ", ".join(out))
# ---- 9: neighbour folded in by the 8 MHz tone step
print(f"repeat distance {c / (2 * (F[1] - F[0])):.2f} m one way")
for Rn in (20., 25.):
    for R in (3., 8.):
        print(f"  neighbour at {Rn:.0f} m folds to {Rn - 18.74:.1f} m, against our person at {R:.0f} m: {-40 * np.log10(Rn / R) - 2 * 6:+.0f} to {-40 * np.log10(Rn / R) - 2 * 17:+.0f} dB (one more wall on the way, 6 to 17 dB each way)")
# ---- 10: looks a second needed to follow a walker without folding
for f in (1.6e9, 3.2e9, 4.8e9):
    print(f"{f / 1e9} GHz: looks a second needed at 0.5, 1, 2 m/s: " + ", ".join(f"{4 * v * f / c:.0f}" for v in (.5, 1, 2)) + f" | 4 looks a second follows up to {4 / 4 * c / f * 100:.1f} cm/s")
