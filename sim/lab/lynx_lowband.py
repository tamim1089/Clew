"""Low band with the busy parts cut out: depth width (cm) and highest false peak (dB) before and after filling the gaps (lynx/holes.md method).
Test scene: 40 echoes, 30 dB spread, 20 draws (made up, not traced). Width: one echo. A scan file as argument: the same cuts on 200 of its own echo rows (low band cases only).
  python3 sim/lab/lynx_lowband.py [scan.npz]"""
import sys, numpy as np
N, C = 4096, 3e8
def fill(H, keep, lam=.02, its=150):
    n = H.shape[1]; X = np.where(keep, H, 0).astype(np.complex64)
    fwd = lambda x: np.fft.fft(x, axis=1)[:, :n]; back = lambda y: np.fft.ifft(y, n=N, axis=1) * N
    x = v = np.zeros((len(H), N), np.complex64); t = 1.; l = lam * np.abs(back(X)).max(1, keepdims=True)
    for _ in range(its):
        g = v + back(np.where(keep, X - fwd(v), 0)) / N; m = np.abs(g); xn = (g * np.maximum(1 - l / N / np.maximum(m, 1e-30), 0)).astype(np.complex64)
        tn = (1 + np.sqrt(1 + 4 * t * t)) / 2; v = (xn + (t - 1) / tn * (xn - x)).astype(np.complex64); x, t = xn, tn
    return np.where(keep, X, fwd(x))
def prof(H): return np.abs(np.fft.ifft(H * np.hanning(H.shape[1]), n=N, axis=1))
def run(lo, hi, cuts):
    f = np.arange(lo, hi + 1e-6, 2.5e6 if hi - lo > 9e8 else 2e6); n = len(f); step = f[1] - f[0]
    keep = np.ones(n, bool)
    for a, b in cuts: keep &= ~((f > a) & (f < b))
    one = np.ones((1, n)) + 0j; dz = C / (2 * N * step)
    out = [f"{keep.sum() * step / 1e6:.0f} MHz left of {(hi - lo) / 1e6:.0f}"]
    for name, H1 in (("cut", np.where(keep, one, 0)), ("filled", fill(one, keep))):
        p = prof(H1)[0]; p = np.roll(p, N // 2) / p.max(); c = int(p.argmax()); l = r = c
        while p[l] > .707: l -= 1
        while p[r] > .707: r += 1
        a, b = c, c
        while p[a - 1] < p[a] and a > 1: a -= 1
        while b < N - 2 and p[b + 1] < p[b]: b += 1
        side = max(p[:a].max(), p[b:].max())
        out.append(f"{name}: width {(r - l - 1) * dz * 100:.0f} cm, false {20 * np.log10(side + 1e-9):.0f} dB")
    rng = np.random.default_rng(1); T = np.arange(n) * step
    d = rng.uniform(2, 25, (20, 40)); amp = 10 ** (-rng.uniform(0, 30, (20, 40)) / 20) * np.exp(2j * np.pi * rng.random((20, 40)))
    H = np.stack([(amp[i, None, :] * np.exp(-2j * np.pi * np.outer(T, 2 * d[i] / C))).sum(1) for i in range(20)])
    full = prof(H); top = full.max(1)
    for name, X in (("cut", np.where(keep, H, 0) * n / keep.sum()), ("filled", fill(H, keep))):
        e = np.abs(prof(X) - full).max(1) / top
        out.append(f"40 echoes {name}: worst error {20 * np.log10(np.median(e)):.0f} dB under strongest")
    print("; ".join(out))
G = 1e9
if len(sys.argv) > 1:
    z = np.load(sys.argv[1]); f = z['freqs']; H = z['H_hollow'][::max(1, len(z['H_hollow']) // 200)].astype(np.complex64); full = prof(H); top = full.max()
    print(f"{sys.argv[1]}: {f[0] / G:.2f} to {f[-1] / G:.2f} GHz, {len(f)} tones, {len(H)} rows")
    for label, cuts in (("B", [(.96, 1.24), (1.4, 1.427)]), ("C", [(.96, 1.427)]), ("D", [(.7, 1.24), (1.4, 1.5)])):
        keep = np.ones(len(f), bool)
        for a, b in cuts: keep &= ~((f > a * G) & (f < b * G))
        for name, X in (("cut", np.where(keep, H, 0) * len(f) / keep.sum()), ("filled", fill(H, keep))):
            e = np.abs(prof(X) - full).max(1) / full.max(1)
            print(f"  {label} {name}: worst error in a row, median {20 * np.log10(np.median(e)):.0f} dB under its strongest echo")
    sys.exit()
for label, lo, hi, cuts in (
    ("A full 0.5-1.5", .5*G, 1.5*G, []),
    ("B no air, satnav, 1.4 ban", .5*G, 1.5*G, [(.96*G, 1.24*G), (1.4*G, 1.427*G)]),
    ("C drone: nothing sent 0.96-1.427", .5*G, 1.5*G, [(.96*G, 1.427*G)]),
    ("D also no phones 0.7-0.96, 1.427-1.5", .5*G, 1.5*G, [(.7*G, 1.24*G), (1.4*G, 1.5*G)]),
    ("E TV also out: 1.24-1.4 only", .5*G, 1.5*G, [(0, 1.24*G), (1.4*G, 2*G)]),
    ("F full 1.6-2.4", 1.6*G, 2.4*G, []),
    ("G 1.6-2.4, phones out", 1.6*G, 2.4*G, [(1.71*G, 1.785*G), (1.805*G, 1.88*G), (1.92*G, 2.2*G), (2.3*G, 2.4*G)])):
    print(label + ": ", end=""); run(lo, hi, cuts)
