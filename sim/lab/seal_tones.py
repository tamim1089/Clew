"""Seal, P8.7.10 and P8.9.5: take tones out of the saved G502 west and east scans, then score with Crane's frozen rule (imported untouched). Simulated.
Bands and refill are those of results/oneside/around/reality/fill.py. Run one variant: seal_tones.py <variant> <scratch dir>
Kill lines, written 2026-12-22 before the first run: tones switched off matter if shown drops over 0.10 or wrong goes over 0.30.
Half the tones are no good if the kept-tone map is wrong by more than -19 dB (about 1 dB on an echo)."""
import sys, os
sys.path[:0] = ["sim", "sim/lab", "results/oneside/around/reality"]
import numpy as np, fill as Fi
var, out = sys.argv[1], sys.argv[2]
B = [(1.559, 1.610), (1.805, 1.880), (2.110, 2.170), (2.400, 2.4835), (2.500, 2.690), (3.300, 3.800)]
if var == "part":  # refill is slow, so fill a slice of pairs per call: seal_tones.py part <dir> <west|east> <first>
    s, a = sys.argv[3], int(sys.argv[4]); q = np.load(f"results/neon/raw_hollow_G502_{s}_d100_noext_fb40.npz"); f = q["freqs"].astype(float)
    T = q["H_hollow"][a:a + 279].astype(np.complex64); T[:, np.any([(f >= x * 1e9) & (f <= y * 1e9) for x, y in B], 0)] = 0
    np.save(f"{out}/{s}_{a:04d}.npy", Fi.fill(T, f)); print("done", s, a, flush=True); sys.exit()
import crane_factory as F
files, errs = [], []
for s in ("west", "east"):
    src = f"results/neon/raw_hollow_G502_{s}_d100_noext_fb40.npz"
    q = dict(np.load(src)); H = q["H_hollow"].astype(np.complex64); f = q["freqs"].astype(float); T = H
    if var != "base":
        if var.startswith("every2"):
            bad = np.arange(len(f)) % 2 == 1
        else:
            bad = np.any([(f >= a * 1e9) & (f <= b * 1e9) for a, b in (B[-1:] if "n78" in var else B)], 0)
        T = H.copy(); T[:, bad] = 0
        if var == "every2_line":
            T[:, 1:-1:2] = (T[:, 0:-2:2] + T[:, 2::2]) / 2
        elif var == "fill":
            T = np.concatenate([np.load(f"{out}/{s}_{a:04d}.npy") for a in range(0, len(H), 279)])
        w = np.hanning(len(f)); r = np.arange(len(f)) * 299792458. / (len(f) * (f[1] - f[0])) / 2; k = (r > 3) & (r < 14)
        P = lambda X: np.mean(abs(np.fft.ifft(X[::8] * w, axis=1)) ** 2, 0)[k].mean()
        errs.append((10 * np.log10(P(H - T) / P(H)), bad.sum()))
        q["H_hollow"] = T; src = f"{out}/{var}_{s}.npz"; np.savez(src, **q)
    files.append(src)
u, v, A, walls = F.load("G502", files)
sh, wr, m = F.score(u, v, A, walls, F.LIMIT, u > -1)
print(f"{var}: shown {sh:.2f} wrong {wr:.2f} drawn {m:.1f} m" + "".join(f" | tones off {n}, depth 3 to 14 m error {e:.1f} dB" for e, n in errs), flush=True)
if var != "base":
    for x in files: os.remove(x)
