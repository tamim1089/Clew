"""Bat: at 433 MHz, can period steadiness, overtones and line shape tell a sitting person from a swinging fan or a draught curtain? Calculated. One echo in free space plus noise.
Breathing variation: coefficient of variation of breathing frequency 20.8 +- 11.5 % across 65 subjects (Tobin 1988, abstract), drawn per person, floor 3 %."""
import numpy as np
FS, L = 8, 3e8 / 433.9e6; K = 4 * np.pi / L
def person(r, T):
    cv = max(.03, r.normal(.208, .115)); f0 = r.uniform(.18, .33); ed = [-r.uniform(0, 4)]
    while ed[-1] < T: ed.append(ed[-1] + max(.4, 1 + cv * r.standard_normal()) / f0)
    t = np.arange(int(T * FS)) / FS; ed = np.array(ed); i = np.searchsorted(ed, t, "right") - 1; u = (t - ed[i]) / (ed[i + 1] - ed[i]); ti = r.uniform(.35, .45)
    d = np.where(u < ti, .5 - .5 * np.cos(np.pi * u / ti), .5 + .5 * np.cos(np.pi * (u - ti) / (1 - ti))) * r.uniform(.004, .012)
    return np.exp(-1j * K * d)
def fan(r, T):
    n = int(T * FS); P = r.uniform(8, 14); ph = 2 * np.pi * np.cumsum(1 + .003 * r.standard_normal(n)) / (P * FS) + r.uniform(0, 6.3)
    th = np.radians(r.uniform(30, 60)) * np.sin(ph); g = r.uniform(0, 6.3); d = r.uniform(.05, .10) * np.cos(th + g)
    return 10 ** (r.uniform(-6, 6) / 20) * (1 + .5 * np.cos(th + g)) * np.exp(-1j * K * d)
def curtain(r, T):
    n = int(T * FS); f = np.fft.rfftfreq(n, 1 / FS); X = (r.standard_normal(len(f)) + 1j * r.standard_normal(len(f))) * ((f > .05) & (f < .4))
    d = np.fft.irfft(X, n); d *= .02 / d.std()
    return 10 ** (r.uniform(-15, -3) / 20) * np.exp(-1j * K * d)
def features(x, T, sig):
    n = len(x); w = np.hanning(n); N = 8 * n; y = np.fft.fft((x - x.mean()) * w, N); p = np.abs(y) ** 2
    f = np.arange(N // 2) * FS / N; p = p[:N // 2] + p[::-1][:N // 2]; floor = 2 * sig ** 2 * (w ** 2).sum()
    band = (f >= .08) & (f <= .6); idx = np.where(band)[0]; k = idx[np.argmax(p[idx])]; f0 = f[k]
    if p[k] < 9 * floor: return None
    e = lambda c, h: np.maximum(p[np.abs(f - c) <= h] - floor, 0).sum()
    sharp = e(f0, 2 / T) / (e(f0, max(.05, 6 / T)) + 1e-12)          # 1 = nothing but a clean line
    share = e(f0, .05) / (e(.34, .29) + 1e-12)                       # one clear line, or spread out
    over = (e(2 * f0, 2 / T) + e(3 * f0, 2 / T) + e(f0 / 2, 2 / T) + e(f0 * 1.5, 2 / T)) / (e(f0, 2 / T) + 1e-12)
    return [sharp, share, np.log10(over + 1e-3), f0]
# noise per look, set so that a plain breathing sine of 4 mm stands S dB over the floor after 120 s
def sigma(S):
    w = np.hanning(120 * FS); ref = K * .004 * w.sum() / 2            # line height of one side of the sine
    return ref / 10 ** (S / 20) / np.sqrt(2 * (w ** 2).sum())
def make(kind, T, n, seed, snr=None):
    r = np.random.default_rng(seed); out = []; miss = 0
    for _ in range(n):
        sig = sigma(snr if snr else r.uniform(12, 30))
        x = {"person": person, "fan": fan, "curtain": curtain}[kind](r, T)
        if kind == "person": x = x * np.exp(1j * r.uniform(0, 6.3))
        x = x + 30 * np.exp(1j * r.uniform(0, 6.3)) + sig * (r.standard_normal(len(x)) + 1j * r.standard_normal(len(x)))
        F = features(x, T, sig)
        if F is None: miss += 1
        else: out.append(F)
    return np.array(out), miss / n
def X(F): a = F[:, :3]; return np.c_[np.ones(len(a)), a, a ** 2, a[:, :1] * a[:, 1:2]]
for T in (120, 480):
    tr = {k: make(k, T, 500, s)[0] for k, s in (("person", 1), ("fan", 2), ("curtain", 3))}
    A = np.vstack([X(v) for v in tr.values()]); y = np.r_[np.ones(len(tr["person"])), np.zeros(len(tr["fan"]) + len(tr["curtain"]))]
    m, s = A.mean(0), A.std(0); m[0], s[0] = 0, 1; A = (A - m) / s; W = np.where(y == 1, .5 / y.mean(), .5 / (1 - y.mean())); b = np.zeros(A.shape[1])
    for _ in range(4000): q = 1 / (1 + np.exp(-A @ b)); b += .5 * A.T @ (W * (y - q)) / len(y)
    score = lambda F: ((X(F) - m) / s) @ b
    cut = np.quantile(score(tr["person"]), .10)                        # throws out 1 real person in 10 on the training draw
    print(f"--- {T // 60} minutes")
    for snr in (None, 14, 26):
        for kind, seed in (("person", 11), ("fan", 12), ("curtain", 13)):
            F, miss = make(kind, T, 500, seed, snr); said = (score(F) >= cut)
            word = f"thrown out {100 * (1 - said.mean()):4.1f} % of those heard" if kind == "person" else f"homes giving a false person {100 * said.mean() * (1 - miss):4.1f} %"
            med = np.median(F[:, :3], 0)
            print(f"noise {'12-30 dB' if snr is None else str(snr) + ' dB'} {kind:7s}: nothing heard {100 * miss:4.1f} %, {word}; middle sharp {med[0]:.2f} share {med[1]:.2f} overtones {10 ** med[2]:.2f}")
    # a sitting person and a swinging fan in the same home (one 86 m range cell, so one trace)
    r = np.random.default_rng(21); said = []
    for _ in range(500):
        sig = sigma(r.uniform(12, 30)); x = person(r, T) * np.exp(1j * r.uniform(0, 6.3)) + fan(r, T) * np.exp(1j * r.uniform(0, 6.3))
        F = features(x + sig * (r.standard_normal(len(x)) + 1j * r.standard_normal(len(x))), T, sig)
        said.append(F is not None and score(np.array([F]))[0] >= cut)
    print(f"person and swinging fan in one home: person reported {100 * np.mean(said):4.1f} %")
