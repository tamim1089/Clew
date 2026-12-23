"""Crane's doorway drop (sim/lab/crane_focus.py) on a real scan file with a made position error in depth added to every stop. Open doors only, median drop in dB. Simulated scan.
The error is applied as an extra range 2e on each echo row (fair for a far wall seen nearly head on).
  python3 sim/lab/lynx_focus_scan.py <scan.npz> [open|shut]"""
import sys, numpy as np; sys.path[:0] = ["sim", "sim/lab"]
import crane_focus as K
STATE = sys.argv[2] if len(sys.argv) > 2 else "open"
K.LS = (4., 8.); f = sys.argv[1]; s = K.Scan(f); q = np.load(f); H = q["H_hollow"].astype(complex); fr = q["freqs"].astype(float)
win = np.blackman(len(fr)); rng = np.random.default_rng(1)
xs = np.arange(s.xm.min() - 3, s.xm.max() + 3, .1); G = np.exp(-(s.xm[:, None] - xs[None, :]) ** 2); G /= np.sqrt((G ** 2).sum(1))[:, None]
for kind, mm in (("none", 0), ("slow", 10), ("slow", 20), ("white", 10), ("white", 20)):
    e = (G @ rng.standard_normal(len(xs)) if kind == "slow" else rng.standard_normal(len(H))) * mm * 1e-3
    s.P = np.fft.ifft(H * np.exp(-4j * np.pi * fr[None, :] / K.C * e[:, None]) * win / win.mean(), n=s.n, axis=1)
    D = K.doors(s)
    if not D: print("no door can be scored on this file"); break
    D = [d for d in D if d[3] == STATE]
    for floor in ("ground", "upstairs"):
        for z in sorted({d[4] for d in D if d[2] == floor}):
            v = np.array([d[5] for d in D if d[2] == floor and d[4] == z])
            print(f"{kind:5s} {mm:2d} mm {floor:8s} antennas {z} m: {len(v)} {STATE} doors, median drop 4 m {np.median(v[:, 0]):5.1f}, 8 m {np.median(v[:, 1]):5.1f} dB", flush=True)
