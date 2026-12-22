"""How far do the outside echoes fall? python echo5c_band.py <dump of echo5_dump.py> <side>, with VILLA, HARD=1, SIDE. Simulated scan. Mean strength by depth behind the outer wall, dB of the outer wall before cleaning; depths as in echo5b (LG / 2 - d)."""
import sys, numpy as np, echo5 as E, echo5b, echo5c
D = np.load(sys.argv[1]); d, f = float(D["d"]), D["f"]; WL = E.known(sys.argv[2]); LG = E.LG; y = LG / 2 - d; P = np.exp(-2j * np.pi * np.outer(LG, f) / E.C0); w = np.hanning(len(f) + 2)[1:-1]; R = {}
print("standing distance", round(d, 3), "walls behind", [(round(float(q[0]), 2), len(q[1])) for q in WL])
for q in echo5c.rows(D):
    x = [D[f"x{k}"] for k in q]; lo, hi = max(a[0] for a in x), min(a[-1] for a in x); V = [D[f"V{k}"][(a > lo - .01) & (a < hi + .01)].astype(complex) for k, a in zip(q, x)]; zs = [D[f"z{k}"] for k in q]
    for n, M in (("raw", [0 * v for v in V]), ("echo5b", echo5b.predict(V, None, zs, f, d, WL)), ("5c, 2 passes", echo5c.predict(V, None, zs, f, d, WL, rounds=2)), ("5c, 3 passes", echo5c.predict(V, None, zs, f, d, WL, rounds=3))):
        R.setdefault(n, []).extend((np.abs(((v - m) @ P * w) @ P.conj().T) ** 2).mean(0) for v, m in zip(V, M))
top = np.mean(R["raw"], 0)[abs(y) < .5].max(); B = [(.5, 1), (1, 2), (2, 2.5), (2.5, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8)]
for n, S in R.items(): S = np.mean(S, 0); print(f"{n:13s}", " ".join(f"{a}-{b} m {10 * np.log10(S[(y > a) & (y < b)].mean() / top):6.1f}" for a, b in B), flush=True)
