"""As a radar sees it: peak of the wall crossed twice (T squared), depth = delay / 2. Many drawn blocks, for a spread. Calculated."""
import sys, numpy as np; exec(open("sim/lab/ant_delay.py").read().split("for kind, dmp in")[0])
F = np.arange(1.6e9, 4.801e9, 40e6); d = np.arange(-.1, 1.0, .002)
def peak(T, tt, lo=1.6, hi=4.8):
    k = (F >= lo * 1e9 - 1) & (F <= hi * 1e9 + 1); E = np.exp(4j * np.pi * np.outer(d, F[k]) / c0) @ (np.hanning(k.sum()) * T[k] ** 2 * np.exp(4j * np.pi * F[k] * tt / c0) * np.exp(-4j * np.pi * F[k] * tt / c0)); return 100 * (d[np.abs(E).argmax()] - tt)
import time; t0 = time.time()
for kind in ("out", "in"):
    res = []
    for v in ["G502"] + [f"A{i:02d}" for i in range(40)]:
        if time.time() - t0 > (40 if kind == "out" else 75): break
        L, p = H.draw(kind, v, 0.); tt = p["t"] + 2 * p["plaster"]; T = np.array([B.layers([(a, [(w, e(f)) for w, e in cc]) for a, cc in L], f, p["period"], 0, N=4) for f in F])[:, 1].conj()
        res.append([peak(T, tt), peak(T, tt, 1.6, 3.2), peak(T, tt, 3.2, 4.8)])
    r = np.array(res); print(f"{kind}: {len(r)} drawn blocks, two-way. G502 whole band {r[0, 0]:.1f} cm (low half {r[0, 1]:.1f}, high half {r[0, 2]:.1f}). All blocks, whole band: median {np.median(r[:, 0]):.1f}, 10th to 90th {np.percentile(r[:, 0], 10):.1f} to {np.percentile(r[:, 0], 90):.1f} cm; low half median {np.median(r[:, 1]):.1f}, high half {np.median(r[:, 2]):.1f}")
