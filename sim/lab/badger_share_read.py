"""Judge a two-seed check by Badger's rule: per metre of depth, the difference of two runs in dB under the house face's echo (power mean over pairs).
Under -38 go, -38 to -35 marginal, above -35 stop. Simulated.   python sim/lab/badger_share_read.py <check .npz> "run a,run b" ["run c,run d" ...]"""
import sys, numpy as np
from scipy.signal.windows import blackmanharris
full = len(sys.argv) == 3 and sys.argv[2].endswith(".npz")         # two whole scans of one side: judged window by window
z = np.load(sys.argv[1]); tx, rx, f, dist = (z[q if full else f"pole|{q}"] for q in ("tx", "rx", "freqs", "dist")); Z = np.arange(-.3, 11., .02)
w = blackmanharris(len(f)); w /= w.mean(); n = 8192; dL = 299792458. / (n * (f[1] - f[0]))
i = ((np.sqrt((rx[:, 0] - tx[:, 0])**2 + (rx[:, 2] - tx[:, 2])**2 + (2 * float(dist))**2)[:, None] + 2 * Z[None]) / dL % n).astype(int) % n
each = lambda H: np.abs(np.take_along_axis(np.fft.ifft(H * w, n=n, axis=1), i, 1))**2
prof = lambda H: each(H).mean(0)
E = [(max(.6, a), a + 1) for a in range(10)]; db = lambda x: 10 * np.log10(x + 1e-30)
if full:
    b = np.load(sys.argv[2]); assert np.allclose(tx, b["tx"]) and np.allclose(rx, b["rx"]), "not the same places"
    A, B = z["H_hollow"], b["H_hollow"]; P, D = each(A), each(A - B); win = np.unique(tx[:, 0].round(2), return_inverse=True)[1]; T = []
    for k in range(win.max() + 1):
        face = P[win == k].mean(0)[(Z >= -.15) & (Z <= .25)].max(); d = D[win == k].mean(0) / face
        T.append([db(d[(Z >= lo) & (Z < hi)].max()) for lo, hi in E])
    for name, v in (("middle window", np.median(T, 0)), ("9 of 10 windows", np.percentile(T, 90, 0))):
        stop = next((E[k][0] for k, q in enumerate(v) if q > -35), None)
        print(f"{name:16}" + " ".join(f"{E[k][0]:g}m:{q:.0f}" for k, q in enumerate(v)) + (f" | stop at {stop:g} m" if stop else " | go to 10 m"))
    sys.exit()
for pair in sys.argv[2:]:
    a, b = pair.split(","); A, B = z[f"pole|{a}|H"], z[f"pole|{b}|H"]; face = prof(A)[(Z >= -.15) & (Z <= .25)].max()
    D = [db(prof(A - B)[(Z >= lo) & (Z < hi)].max() / face) for lo, hi in E]
    stop = next((E[k][0] for k, v in enumerate(D) if v > -35), None)
    print(f"{a} - {b}: " + " ".join(f"{E[k][0]:g}m:{v:.0f}" for k, v in enumerate(D)))
    print(f"   worst {max(D):.0f} dB under face; " + (f"stop at {stop:.1f} m" if stop else "no metre above -35") + f"; marginal metres {[int(E[k][0]) for k, v in enumerate(D) if -38 < v <= -35]}")
