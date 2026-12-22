"""The solid-wall scan again with nothing drawn nearer than 1.2 m behind the face (the block's own echo zone), limits -32 to -48 dB, radio noise on. Both floors, strips as usual. Simulated. Limit tried on this scan itself: not a test."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import crane_far_v3 as V3, crane_far_c as R
for tag in ("pole_even", "pole"):
    q, _ = V3.face(f"results/neon/raw_hollow_G502_west_far20_{tag}.npz")
    ok = lambda M: [(k, p) for k, p in M if V3.from_face(q, p) >= 1.2 and not V3.unseen_depth(q, V3.from_face(q, p))]
    print(tag)
    for lim in (-32, -40, -41, -42, -43, -44, -46, -48):
        M = ok(R.lines(q, "C", lim)); a = V3.score(q, M, ("ground", "up")); g = V3.score(q, M, ("ground",)); c = ok(R.lines(q, "C", lim, R.walls_cut(q))); m1, m2 = (V3.score(q, M, ("ground", "up"), z) for z in (1., 2.5))
        print(f"  {lim}: shown {a[0] / a[1]:.2f} of all (ground walls {g[0] / g[1]:.2f}), wrong {a[2] / a[3] if a[3] else 0:.2f} of {a[3] * .1:.1f} m | cut {len(c) * .1:.1f} m | moved {m1[0] / m1[1]:.2f}, {m2[0] / m2[1]:.2f}", flush=True)
