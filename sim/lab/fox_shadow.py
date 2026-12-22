"""Fox: is there a shadow on a wall line from 20 m? SIMULATED data. Wall level along x at its true depth, per antenna height (truth used: this is a test of the signal, not a detector).
  fox_shadow.py <tag>     G502 front, the wall at y = 5.55 m, bookshelf at x 5.88 to 7.63"""
import sys, inspect, numpy as np
sys.path[:0] = ["sim", "sim/lab"]
import things_score as T
src = inspect.getsource(T.focus_column)
for a, b in (("np.clip(0.6 * (a + d), 0.5, 2.0)", "np.clip(0.15 * (a + d), 0.5, 40.0)"),
             ("L = L + leg + np.float32(T_OUT) * (np.sqrt(np.float32(EPS_OUT - 1) + c * c) - c)",
              "cross = ant[:, 2:3] - (ant[:, 2:3] - z[None, :]) * np.float32(20.0) / Y\n        L = L + leg + np.float32(T_OUT) * (np.sqrt(np.float32(EPS_OUT - 1) + c * c) - c) * (1 + (cross < 2.0))")):
    assert src.count(a) == 1; src = src.replace(a, b)
ns = dict(T.__dict__); exec(src, ns)
S = T.load(f"results/neon/raw_hollow_G502_front_{sys.argv[1]}.npz", 1)
u = np.arange(0.4, 8.4, 0.1)
for h in np.unique(np.round(S["tx"][:, 2], 2)):
    m = (np.abs(S["tx"][:, 2] - h) < 0.01) & (np.abs(S["rx"][:, 2] - h) < 0.01)
    P, dL, f0 = T.compress(S["H"][m], S["f"]); tx, rx = S["tx"][m], S["rx"][m]; every = np.ones(len(tx), bool)
    def line(depth):
        d = np.arange(depth - 0.3, depth + 0.31, 0.02)
        return np.array([10 * np.log10(np.max(np.abs(ns["focus_column"]([P], dL, f0, tx, rx, S["a"], x, d, np.full(len(d), h), every)[0]) ** 2) + 1e-30) for x in u])
    w, a, b = line(5.55), line(4.3), line(6.8); shelf = (u > 6.0) & (u < 7.5); rest = (u < 5.5) | (u > 8.0)
    print(f"antenna {h:.1f} m: wall line median {np.median(w):.0f} dB, at 4.3 m {np.median(a):.0f}, at 6.8 m {np.median(b):.0f}: wall over its neighbours {np.median(w) - max(np.median(a), np.median(b)):+.0f} dB; "
          f"bookshelf stretch against the rest {np.median(w[shelf]) - np.median(w[rest]):+.1f} dB (rest spreads {np.percentile(w[rest], 10) - np.median(w[rest]):+.0f} to {np.percentile(w[rest], 90) - np.median(w[rest]):+.0f})")
