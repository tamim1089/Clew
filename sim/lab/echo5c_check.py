"""Made-up walk with a known answer, for echo5b (ROUNDS=1) against echo5c. NOT a scan. D = P / (1 - A P): all orders of the copy by way of the garden wall; P = outer wall, inner walls over part of the walk, and random rest."""
import sys, numpy as np, echo5 as E, echo5b, echo5c
f = np.linspace(1.6e9, 4.8e9, 401); d, g = 2.54, 2.79; n = 120; LG, C0 = E.LG, E.C0; rng = np.random.default_rng(0); w = np.hanning(403)[1:-1]; Pm = np.exp(-2j * np.pi * np.outer(LG, f) / C0)
line = lambda y, a: a * np.exp(-2j * np.pi * f * 2 * (d + y) / C0)
for A in (.1, .3, .5):
    T, D = [], []
    for z in range(3):
        wob = 1 + .15 * np.convolve(rng.normal(size=n + 20), np.ones(20) / 20 ** .5, "valid")[:n]; P = wob[:, None] * line(0, 1.)[None]
        for y, a, lo, hi in ((.2, .15, 0, n), (3.4, .002, 20, 60), (5.2, .002, 50, 110)): P[lo:hi] += line(y, a)
        P = P + sum(np.outer(rng.normal(size=n) + 1j * rng.normal(size=n), line(y, 2e-4)) for y in np.arange(.5, 9, .15)); c = -A * np.exp(-2j * np.pi * f * 2 * (g - d) / C0); T.append(P); D.append(P / (1 - c * P))
    V = [E.toL(q) if hasattr(E, "toL") else q @ Pm.conj().T for q in D]; zs = [(2., 2.), (2., 2.3), (2.3, 2.3)]; y = LG / 2 - d
    out = {"raw": [0 * v for v in V], "echo5b": echo5b.predict(V, None, zs, f, d, E.ways(g, 0))}
    for r in (1, 2, 3, 4): out[f"5c rounds {r}"] = echo5c.predict(V, None, zs, f, d, E.ways(g, 0), rounds=r)
    prof = lambda S: np.mean([(np.abs(((s @ Pm) * w) @ Pm.conj().T) ** 2) for s in S], 0); t = [q @ Pm.conj().T for q in T]; top = prof(V).mean(0).max()
    for k, M in out.items():
        e = prof([v - m - q for v, m, q in zip(V, M, t)]); S = prof([v - m for v, m in zip(V, M)]); b = lambda p, q: 10 * np.log10(e[:, (y > p) & (y < q)].mean() / top); wall = 10 * np.log10(S[25:55][:, abs(y - 3.4) < .06].mean() / prof(t)[25:55][:, abs(y - 3.4) < .06].mean())
        print(f"A {A} {k:12s} false part left, dB of the outer wall: 2.5 to 3.2 m {b(2.5, 3.2):6.1f}, 5.3 to 6 m {b(5.3, 6):6.1f}, 7.9 to 8.7 m {b(7.9, 8.7):6.1f} | real wall at 3.4 m changed by {wall:+.1f} dB", flush=True)
