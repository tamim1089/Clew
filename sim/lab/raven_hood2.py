"""Raven: facade average removal on the screen-5-cm scans, east and west. And two desk numbers."""
import sys
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, raven_lowrank as L, claude_p1_score4 as S4
class P:
    def __mod__(self, sk): return f"results/neon/raw_hollow_G502_{sk[0]}_hood05_fb40.npz"
L.D = P()
for k in ("off:none", "mean:none"): S4.score(L.get, k)
f = np.linspace(1.6e9, 4.8e9, 401)
for d in (0.001, 0.01, 0.03): print(f"template {d*1000:.0f} mm off in depth: what is left after subtracting is {10*np.log10(np.mean(np.abs(1-np.exp(-4j*np.pi*f*d/299792458.))**2)):+.1f} dB of the original")
