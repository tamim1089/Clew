"""Do worked-out antennas make a body too easy to place? One way, one row of 8 antennas: share of the energy that adds up in step at the best point within 1 m of the body (1 = perfect), and how far that point is from the body. All 8 traced against 2 of 8 traced and the rest worked out. Simulated.
Usage: python people_v4_focus.py <smoke.npz> ..."""
import sys, numpy as np
C, FC = 299792458.0, 3.2e9; F = np.arange(1.6e9, 4.8e9 + 1, 1.6e7); g = np.arange(-1, 1.01, .05); gx, gy = (q.ravel() for q in np.meshgrid(g, g))
for fn in sys.argv[1:]:
    Z = np.load(fn); ant = Z["ant"][0]; I = Z["I"]; P = Z["P"]; nb = len(P); out = []
    for b in range(nb):
        for z in (0, 8):
            r = []
            for have in (range(8), (1, 5)):
                H = np.zeros((8, len(F)), complex)
                for j in range(8):
                    q = min(have, key=lambda t: abs(t - j)); k = np.flatnonzero((I[:, 1] == z + q) & (I[:, 2] == b))
                    if not len(k): continue
                    a, t = Z["a"][k].astype(complex), Z["tau"][k]
                    if q != j: u = Z["verts"][k][:, 0].astype(float) - ant[z + q]; u /= np.linalg.norm(u, axis=1)[:, None]; R = t.real * C; d = np.linalg.norm(ant[z + q] + R[:, None] * u - ant[z + j], axis=1) - R; a = a * np.exp(-2j * np.pi * FC * d / C) * R / (R + d); t = t + d / C
                    H[j] = (a[:, None] * np.exp(-2j * np.pi * t[:, None] * (F - FC))).sum(0)
                if not np.abs(H).any(): r = None; break
                X = np.c_[P[b, 0] + gx, P[b, 1] + gy, np.full(len(gx), 1.2)]; D = np.linalg.norm(X[:, None] - ant[z:z + 8][None], axis=2); s = sum((H[j] * np.exp(2j * np.pi * D[:, j:j + 1] * F / C)).sum(1) for j in range(8)); p = np.abs(s) ** 2 / (H.size * (np.abs(H) ** 2).sum()); m = int(p.argmax()); r += [p[m], np.hypot(gx[m], gy[m])]
            if r: out.append(r + [(np.abs(H) ** 2).mean()])
    o = np.array(out); d = 10 * np.log10(o[:, 2] / o[:, 0]); w = o[:, 4] < np.quantile(o[:, 4], 1 / 3); q = lambda x: np.quantile(x, [.1, .5, .9]).round(2).tolist()
    print(fn, "links", len(o), "| in step, all traced 10 50 90 %", q(o[:, 0]), "two of eight", q(o[:, 2]), "| gain of two of eight dB", q(d), "weakest third", q(d[w]), "| best point off by m, all", q(o[:, 1]), "two", q(o[:, 3]), flush=True)
