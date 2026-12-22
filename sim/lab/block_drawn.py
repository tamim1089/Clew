"""24 blocks as sim/hollow.py draws them (dry, no plaster, 194 mm) against Stone's dry block with his 1 ns gate, dB at 1.6, 2.0, 3.2, 4.8 GHz (calculated against measured)."""
import sys; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, block_shape as B, hollow as Q
g = (1.6, 2., 3.2, 4.8); stone = np.array([-10.9, -11.3, -14.9, -14.8]); O = []
for n in range(24):
    p = Q.draw("out", f"test{n}", 0.)[1]; L = B.hollow(p["shell"], p["web"], p["period"], 0, B.eps(p["eps"], p["loss"]), None, .194); o = []
    for lo, hi in ((.5e9, 2e9), (3e9, 8e9)):
        f = np.arange(lo, hi + 1, .1e9); t = np.array([B.layers([(a, [(w, k(x)) for w, k in b]) for a, b in L], x, p["period"], N=6)[1] for x in f]).conj(); T = np.arange(-1.5e-9, 3e-9, .02e-9); E = np.exp(2j * np.pi * np.outer(T, f)); T0 = T[abs(E @ (t * np.hanning(len(f) + 2)[1:-1])).argmax()]; x = (T - T0) / .5e-9; w = np.where(abs(x) < 1, np.i0(6 * np.sqrt(np.clip(1 - x ** 2, 0, 1))) / np.i0(6), 0); G = np.exp(-2j * np.pi * np.outer(f, T)) @ ((E @ t) * .1e9 * .02e-9 * w); o += [float(np.interp(k * 1e9, f, 20 * np.log10(abs(G)))) for k in g if lo <= k * 1e9 <= hi]
    O.append(o)
O = np.array(O); print("Stone", stone, "| 24 drawn blocks: middle", np.round(np.median(O, 0), 1), "weakest", np.round(O.min(0), 1), "strongest", np.round(O.max(0), 1), "| mean over tones: middle", round(float(np.median(O.mean(1))), 1), "Stone", round(stone.mean(), 1))
