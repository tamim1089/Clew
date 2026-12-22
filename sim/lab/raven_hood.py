"""Raven: facade-mean removal on Claude's screen-5-cm-from-the-wall scans (front and back, G502, simulated). Does the filter cost walls on two other sides?"""
import sys
sys.path[:0] = ["sim", "sim/lab"]
import raven_lowrank as L, claude_p1_score4 as S4
class P:
    def __mod__(self, sk): return f"results/neon/raw_hollow_G502_{sk[0]}_hood05_fb40.npz"
L.D = P()
for k in ("off:none", "mean:none"): S4.score(L.get, k)
