"""Repeats inside the drawn hollow outer block of G502 (sim/hollow.py draw, the block the scans use), straight on, 1.6 to 4.8 GHz. Calculated."""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", VILLA="G502", SIDE="west")
import numpy as np, villa as V, hollow as H, block_shape as B
from scipy.signal.windows import blackmanharris
from scipy.signal import find_peaks
L, p = H.draw("out", "G502", V.HARD_INFO.get("damp_db", 0.)); f = np.linspace(1.6e9, 4.8e9, 401)
R = np.array([B.layers([(t, [(w, e(q)) for w, e in c]) for t, c in L], q, p["period"], 0.0, N=6)[0] for q in f]).conj()       # B.layers runs the other way in time (sim/hollow.py turns it too)
n = 8192; h = np.abs(np.fft.ifft(R * blackmanharris(401), n)); d = np.arange(n) * 299792458. / (2 * n * (f[1] - f[0]))
k0 = int(h[d < 1.0].argmax()); rel = 20 * np.log10(h / h[k0] + 1e-12); j = (d > d[k0] - .01) & (d < d[k0] + 2.5)
pk, _ = find_peaks(rel[j], height=-65)
print(f"block {p['t']} m, shell {p['shell']:.3f} m, plaster {p['plaster']:.3f} m; depth in air behind the front face : level against it")
print(" ".join(f"{d[j][i] - d[k0]:.2f} m {rel[j][i]:.1f} dB |" for i in pk))
for a, b in ((.3, .6), (.6, 1.0), (1.0, 1.5), (1.5, 2.5)):
    m = (d - d[k0] >= a) & (d - d[k0] < b); print(f"loudest between {a} and {b} m: {rel[m].max():.1f} dB")
