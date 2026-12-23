"""Claude: do the windows traced one by one give the same echoes as the whole scan? Compares saved windows of claude_far_windows.py with the stored aimed G502 scan at the same antenna places. Simulated.
Written before the first window was home: two runs of the simulator never agree fully (random rays), so a window passes if, over the depths of the house (face to 14 m behind it), the difference is at least 15 dB under the echoes themselves
in the middle pair, and the strongest inner echo agrees within 1 dB in at least 9 of 10 pairs.   python sim/lab/claude_far_windows_check.py G502 front"""
import sys, glob, os, numpy as np
villa, side = sys.argv[1:3]; z = np.load(f"results/neon/raw_hollow_{villa}_{side}_far20_pole_aim.npz"); H, tx, rx, f, a = z["H_hollow"], z["tx"].astype(float), z["rx"].astype(float), z["freqs"].astype(float), float(z["dist"])
key = {(round(p[0], 3), round(p[2], 2), round(q[0], 3), round(q[2], 2)): i for i, (p, q) in enumerate(zip(tx, rx))}
C0 = 299792458.; n = 4096; w = np.hanning(len(f)); d = np.arange(n) * C0 / (n * (f[1] - f[0])) / 2; fold = C0 / (f[1] - f[0]) / 2
rel = (d - a) % fold; inside = (rel > 1.2) & (rel < 14.); house = (rel < 14.) | (rel > fold - .5)
prof = lambda h: np.fft.ifft(h * w, n=n)
import re
for p in sorted(glob.glob(f"{sys.argv[3] if len(sys.argv) > 3 else 'results/neon/laptop'}/{villa}_{side}/w[0-9][0-9].npz")):
    q = np.load(p); k = int(re.search(r"w(\d+)", p)[1]); print(os.path.basename(p), "h", q["h"].shape, "hh", q["hh"].shape, f"{float(q['s']):.0f} s")
    if "tx" not in q.files: print("  places not stored in this window file"); continue
    out = []
    for i, r in enumerate(q["rx"]):
        for j, t in enumerate(q["tx"]):
            m = key.get((round(float(t[0]), 3), round(float(t[2]), 2), round(float(r[0]), 3), round(float(r[2]), 2)))
            if m is None: continue
            A, B = prof(q["hh"][i, j] * float(q["scale"])), prof(H[m]); e = lambda v, s: 10 * np.log10(np.sum(np.abs(v[s])**2) + 1e-60)
            out.append((e(A - B, house) - e(B, house), 20 * np.log10(np.abs(A[inside]).max() / np.abs(B[inside]).max()), e(A - B, inside) - e(B, inside)))
    o = np.array(out); print(f"  {len(o)} pairs | difference against the echoes, whole house: middle {np.median(o[:, 0]):.1f} dB | inner part only: middle {np.median(o[:, 2]):.1f} dB | strongest inner echo off by: middle {np.median(np.abs(o[:, 1])):.2f} dB, within 1 dB in {np.mean(np.abs(o[:, 1]) < 1):.2f}")
