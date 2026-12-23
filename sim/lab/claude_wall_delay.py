"""How much too deep is an inner wall drawn, because the wave is slow inside the front wall? Calculated from the block recipe alone (straight on), no scan used.
Pulse = (through the front wall)^2 x echo of the inner wall, over the band, same window as the readings; its peak, minus the same pulse in air. Per villa and band, in metres of depth.
  slot.sh python sim/lab/claude_wall_delay.py"""
import os, sys, subprocess, numpy as np
if len(sys.argv) < 2:
    for v in ("G501", "G502", "G503", "G504"): print(subprocess.run([sys.executable, __file__, v], env=dict(os.environ, VILLA=v, HARD="1"), capture_output=True, text=True).stdout, end="", flush=True)
    sys.exit()
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import hollow as H, villa as V
v = sys.argv[1]; damp = V.HARD_INFO.get("damp_db", 0.); f = np.arange(.5e9, 4.81e9, .02e9); c = 299792458.; R = {}
for k in ("out", "in"):
    L, p = H.draw(k, v, damp); r, t = H.layers_many(L, f, p["period"], [0.], 6); R[k] = (r[:, 0], t[:, 0], sum(l[0] if np.isscalar(l[0]) else 0 for l in L))
th = V.EXT_T
def peak(X, I):
    x = X[I] * np.blackman(I.sum()); n = 1 << 15; P = abs(np.fft.ifft(x, n)); d = np.arange(n) * c / (n * (f[1] - f[0])) / 2; d = np.where(d > d[-1] / 2, d - d[-1], d); J = abs(d) < 1.5; return d[J][P[J].argmax()], 20 * np.log10(P[J].max() * n / np.blackman(I.sum()).sum())
for name, a, b in (("0.5 to 1.5", .5e9, 1.5e9), ("1.6 to 4.8", 1.6e9, 4.8e9)):
    I = (f >= a - 1) & (f <= b + 1); o = []
    for X in (R["out"][0], R["out"][1] ** 2, R["out"][1] ** 2 * R["in"][0]): o.append(peak(X, I))
    s = 1 if o[1][0] > 0 else -1
    print(f"{v} {name} GHz: front echo late by {s*o[0][0]:+.2f} m; through the front wall and back {s*o[1][0]:+.2f} m of depth, wall itself is {th:.2f} m, so too deep by {s*o[1][0]-th:+.2f} m; with the inner wall's own echo {s*o[2][0]-th:+.2f} m ({o[2][1]:.0f} dB)")
