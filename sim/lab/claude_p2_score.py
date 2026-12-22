"""P2: score of the four-side map against how many dB the yard echo is lowered. Needs the exact outside (villa without inner walls and furniture), so it is an upper limit for any screen that only lowers the yard. Simulated, G502, allowed distance.
The outside echo deeper than 0.5 m behind the outer face is scaled by X dB, the outer wall itself stays. Prediction written 19:25 before the run: 0 dB 0.00, 10 dB 0.00, 20 dB below 0.05, 30 dB 0.10 to 0.18, all at 20 % wrong; 0.00 at 10 % wrong for every X."""
import sys, numpy as np; sys.path[:0] = ["sim", "sim/lab"]
import claude_p1_score4 as Q
X = [float(a) for a in sys.argv[1:]]; load = np.load
class part:
    def __init__(s, f, x): s.f, s.x = f, x
    def __getitem__(s, k):
        q = load(s.f)
        if k != "S": return q[k]
        S = q["S"].astype(complex); d = load(s.f.replace("SHELL_fair_hollow", "REAL_hollow"))["d"] - Q.dO; w = np.clip((d - .4) / .1, 0, 1) * (1 - 10 ** (-s.x / 20)); ax = [i for i, n in enumerate(S.shape) if n == len(d)][0]; return S * w.reshape([-1 if i == ax else 1 for i in range(S.ndim)])
for x in X:
    Q.np.load = lambda f, *a, _x=x, **k: part(f, _x) if "SHELL" in str(f) else load(f, *a, **k)
    def yard(s, kind): return Q.yard(s, "fair_hollow")
    yard.__name__ = f"{x:.0f} dB"; Q.score(yard, "yard lowered")
