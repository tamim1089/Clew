"""Fox: strength of the echo a 40 cm block pitch sends straight back at its side angles, against the face echo seen square on. CALCULATED (block_shape.py solver with its order column read out)."""
import sys, inspect, numpy as np; sys.path[:0] = ["sim", "sim/lab"]
import block_shape as B
src = inspect.getsource(B.layers); src = src.replace("return S[0][N, N], S[2][N, N]\n", "return S[0][:, N], S[2][N, N]\n").replace("def layers(", "def col("); ns = dict(vars(B)); exec(src, ns)
p, N = .4, B.N; L = B.hollow(period=p)
F = np.arange(1.6e9, 4.81e9, 50e6)
lay = lambda f: [(t, [(w, e(f)) for w, e in c]) for t, c in L]
face = np.mean([abs(ns["col"](lay(f), f, p, 0.)[0][N]) ** 2 for f in F])
for m in (1, 2, 3):
    v = []
    for f in F:
        s = m * 299792458.0 / f / (2 * p)
        v.append(abs(ns["col"](lay(f), f, p, np.degrees(np.arcsin(s)))[0][N - m]) ** 2)
    print(f"P1.1.10 order {m} (near {np.degrees(np.arcsin(m * .0937 / (2 * p))):.0f} deg at 3.2 GHz): {10 * np.log10(np.mean(v) / face):.1f} dB against the face echo square on (band mean, hollow block, pitch 40 cm)")
