"""Claude: how long does the outer wall's own echo ring? Straight at the wall, its reflection at every tone (sim/hollow.py, the table the scans use), turned into depth behind the face. No house, no trace. CALCULATED.
Compared with the echo seen 1.16 to 1.36 m behind the face in all six stored scans of G901, G902, G903 (sim/lab/claude_wrap_check.py)."""
import os, sys, numpy as np
sys.path[:0] = ["sim", "sim/lab"]; import hollow as Q, villa as V
f = np.linspace(1.6e9, 4.8e9, 401); C0 = 299792458.; N = 16384; wrap = C0 / 2 / (f[1] - f[0]); x = np.arange(N) / N * wrap; w = np.hanning(401)
def prof(r): p = np.abs(np.fft.ifft(r * w, N)); return 20 * np.log10(p / p[(x < .3) | (x > wrap - .3)].max() + 1e-12)
def peaks(L): return [(round(float(x[i]), 2), round(float(L[i]))) for i in range(1, N // 6) if L[i] > L[i - 1] and L[i] >= L[i + 1] and x[i] > .3 and L[i] > -60 and x[i] < 2.6]
for g in ("G901", "G902", "G903"):
    L, p = Q.draw("out", g, 0.); print(g, "outer block, shell %.0f mm, web period %.0f mm, web %.0f mm" % (1e3 * p["shell"], 1e3 * p["period"], 1e3 * p["web"]))
    for name, ff in (("every tone", f), ("every 2nd tone, filled in (as in the scans)", f[::2])):
        r = np.concatenate([Q.layers_many(L, ff[i:i + 20], p["period"], [0.], 6)[0][:, 0] for i in range(0, len(ff), 20)]).conj()
        if len(ff) < len(f): r = np.interp(f, ff, r.real) + 1j * np.interp(f, ff, r.imag)
        print("  ", name, peaks(prof(r)))
