"""How well must we know where each antenna was?  Crane's test (crane_far_bee.py jitter) at smaller errors: every reading gets its own random error on all three axes,
for sender and receiver, limit fixed. Simulated, practice house G502, aimed scans from 20 m.   python sim/lab/claude_pos_error.py 0.5 1 2 3 5"""
import os, sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v4 as F
R = F.R; T = "/dev/shm/clew_pos"; os.makedirs(T, exist_ok=True)
for side in ("west", "front"):
    f = f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz"; d = dict(np.load(f))
    for mm in [0.] + [float(a) for a in sys.argv[1:]]:
        out = []
        for seed in (1, 2, 3) if mm else (1,):
            g = np.random.default_rng(seed); p = f"{T}/{os.path.basename(f)}"
            np.savez(p, **dict(d, tx=d["tx"] + g.normal(0, mm / 1000, d["tx"].shape), rx=d["rx"] + g.normal(0, mm / 1000, d["rx"].shape)))
            with contextlib.redirect_stdout(io.StringIO()): q = R.load(p); M = R.lines(q, "C"); s, w = R.score(q, M)[:2]
            os.remove(p); out.append((s, w))
        print(f"{side} {mm:g} mm: shown {' '.join(f'{s:.2f}' for s, _ in out)} | wrong {' '.join(f'{w:.2f}' for _, w in out)} | mean {np.mean([s for s, _ in out]):.3f} {np.mean([w for _, w in out]):.3f}", flush=True)
