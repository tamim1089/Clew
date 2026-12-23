"""Claude: scores a laptop scan (claude_far_laptop.py) with the frozen far rule exactly as it is (crane_far_v4.main, wall type read by itself). Simulated, truth only scores.
  python sim/lab/claude_back10_score.py results/neon/raw_hollow_G501_front_far20_pole_back10.npz      'test' instead of a file: the same places picked out of the stored G502 street scan, to try the step itself"""
import sys, numpy as np; sys.path[:0] = ["sim", "sim/lab"]
f = sys.argv[1]; MEM = {}; _load = np.load
if f == "test":
    z = dict(_load("results/neon/raw_hollow_G502_front_far20_pole_aim.npz")); tx, rx = z["tx"].astype(float), z["rx"].astype(float); mid, gap = (tx[:, 0] + rx[:, 0]) / 2, np.abs(tx[:, 0] - rx[:, 0]); keep = np.zeros(len(tx), bool)
    for h in (2.3, 2.8):
        I = np.nonzero((np.abs(tx[:, 2] - h) < .01) & (np.abs(rx[:, 2] - h) < .01))[0]
        for m in np.arange(mid.min(), mid.max() + 1e-6, .1):
            n = I[np.abs(mid[I] - m) < .013]
            if len(n): keep[n[np.argmax(gap[n])]] = True
    f = "results/neon/raw_hollow_G502_front_far20_pole_b10test.npz"; np.savez_compressed(f, **{k: (v[keep] if k in ("H_hollow", "tx", "rx") else v) for k, v in z.items()}); print("test file", keep.sum(), "pairs")
import crane_far_v4 as V4; V4.V.main([f])
