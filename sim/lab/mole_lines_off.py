"""Mole P4.11.16: what the straight-line and length rules add. Same aimed G502 maps and limit (-32 dB) as rule C, against plain peaks per lane with no line rule. Simulated. Nothing tuned here.
Rules off: every local maximum above the limit, with the same garden-strip drop and 15 cm shift as rule C (only C.on_at swapped)."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_c as R
for side in ("west", "front"):
    q = R.load(f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz"); A = q["Az"]
    def peaks(X, lim):
        on = np.zeros(X.shape, bool); on[:, 1:-1] = (X[:, 1:-1] > lim) & (X[:, 1:-1] >= X[:, :-2]) & (X[:, 1:-1] > X[:, 2:]); return on
    rule = R.lines(q, "C"); old = R.S.C.on_at; R.S.C.on_at = peaks; M = R.lines(q, "C"); R.S.C.on_at = old
    for name, m in (("with line rules (rule C)", rule), ("rules off", M)):
        s, w, t, drawn = R.score(q, m)
        print(f"{side} {name}: shown {s:.2f} wrong {w:.2f}, {drawn:.1f} m drawn | walls moved 1.0 m {R.score(q, m, 1.)[0]:.2f}")
