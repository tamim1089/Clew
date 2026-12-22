"""The solid-wall scan with the radio noise switched off: would any amount of power or time bring the walls back? Same scoring, depth under 10 m, lower limits. Simulated."""
import sys, functools; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v3 as V3, crane_far_c as R
for tag in ("pole_even", "pole"):
    old = V3.S.ns["focus_side_fullband"]; V3.S.ns["focus_side_fullband"] = functools.partial(old, add_thermal_noise=False)
    q, _ = V3.face(f"results/neon/raw_hollow_G502_west_far20_{tag}.npz"); V3.S.ns["focus_side_fullband"] = old
    qq = dict(q, W=[w for w in q["W"] if w["at"] < 10]); ok = lambda M: [(k, p) for k, p in M if V3.from_face(q, p) < 10 and not V3.unseen_depth(q, V3.from_face(q, p))]
    print(tag, "without noise:")
    for lim in (-32, -40, -46, -52, -60):
        M = ok(R.lines(q, "C", lim)); a = V3.score(qq, M, ("ground", "up")); m = V3.score(qq, M, ("ground", "up"), 2.5); c = ok(R.lines(q, "C", lim, R.walls_cut(q)))
        print(f"  {lim}: shown {a[0] / a[1]:.2f}, wrong {a[2] / a[3] if a[3] else 0:.2f} of {a[3] * .1:.1f} m | cut {len(c) * .1:.1f} m | moved 2.5 m {m[0] / m[1]:.2f}")
