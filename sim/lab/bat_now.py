"""Bat, RUN_NOW tonight: (1) metal front face against a whole block wall from 20 m; (2) does the wider breathing search fire on cats. Calculated, nothing measured.
Run: PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/bat_now.py"""
import numpy as np
import things_physics as P

# 1. face-on, one antenna height, focused in width (width taken as long as the wall), floor bounce in; antennas 24 m from the face (22 m to the outer wall, 2 m behind it)
P.A_DIST = 22.0; D = 2.0; R = P.A_DIST + D
ROWS = (2.3, 2.8, 4.5, 6.0)
def face(gam, z0, z1, h): return P.peak(P.echo(gam, -60, 60, 0.0, z0, z1, h, R), extra=P.T2)
print("echo of a front face against a whole block wall at the same place, dB; 24 m; rows", ROWS, "m")
for name, mat, w, z0, z1 in P.PIECES[:5] + [p for p in P.PIECES if p[0] in ("sofa, long side",)]:
    print(f"{name:16s}", " ".join(f"{P.db(face(P.R[mat], z0, z1, h) / P.inner(D, h)):6.1f}" for h in ROWS))

# 2. breathing search, same weighting and limit as bat_batch1.py; motion = breathing plus slow sway, half each (as people_sep.py); 120 s, 4 looks a second
T, fs = 120, 4; n = T * fs; t = np.arange(n) / fs; q = np.fft.rfftfreq(n, 1 / fs)
def motion(r, lo, hi):
    a = np.sin(2 * np.pi * r.uniform(lo, hi) * t * (1 + .03 * r.standard_normal()) + r.uniform(0, 6.28))
    b = np.fft.irfft(np.fft.rfft(r.standard_normal(n)) * np.where(q > 0, 1 / np.maximum(q, .05), 0) * (q < .5), n)
    s = a / np.linalg.norm(a) + b / np.linalg.norm(b); s -= s.mean(); return s / np.linalg.norm(s)
def search(fmax, rates):
    K = int(np.ceil(2 * fmax * T)); B = np.array([np.cos(np.pi * k * (np.arange(n) + .5) / n) for k in range(1, K + 1)]); B /= np.linalg.norm(B, axis=1)[:, None]; W = []
    for f in rates:
        r = np.random.default_rng(3); p = sum((B @ motion(r, f, f)) ** 2 for _ in range(200)) / 200; w = 10 * p / (1 + 10 * p); W.append(w / w.max())
    W = np.array(W); nw = np.sqrt(2 * (W ** 2).sum(1))
    stat = lambda Q: np.max((Q @ W.T - W.sum(1)) / nw, 1)
    thr = np.quantile(stat(np.random.default_rng(9).chisquare(1, (20000, K))), .999)
    def fires(A, lo, hi, N=3000):
        r = np.random.default_rng(11); Y = np.array([A * (B @ motion(r, lo, hi)) for _ in range(N)]) + np.random.default_rng(12).standard_normal((N, K))
        return 100 * np.mean(stat(Y ** 2) > thr)
    return fires
S = (("frozen 0.20-0.33", search(.4, np.arange(.20, .335, .0133))), ("wide 0.12-0.90", search(1.0, np.arange(.12, .91, .0133))))
lo, hi = 1.0, 100.0
for _ in range(14):
    mid = (lo + hi) / 2; lo, hi = (mid, hi) if S[0][1](mid, .20, .33, 1000) < 90 else (lo, mid)
A = hi
for name, f in S:
    print(f"{name}: calm person {f(A, .20, .33):.0f} %, panting at 0.42 Hz {f(A, .42, .42):.0f} %, cat 8 dB weaker {f(A * 10 ** (-8 / 20), .33, .6):.0f} %, cat as strong as a person {f(A, .33, .6):.0f} %, noise alone {f(0, .2, .3):.1f} %")
