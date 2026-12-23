"""Ibis check of claude_pos_error.py: the same echo error, but shared by all readings of one stop (a pole that sways), not fresh for every reading. python sim/lab/ibis_pos.py <side> <mm>"""
import os, sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v4 as F
R = F.R; T = "/tmp/claude-1000/s/314614984985/scratchpad/ibisband"; os.makedirs(T, exist_ok=True)
side, mm = sys.argv[1], float(sys.argv[2]); f = f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz"; d = dict(np.load(f))
_, place = np.unique(np.round(d["tx"][:, 0], 3), return_inverse=True); out = []
for seed in (1, 2, 3):
    e = np.random.default_rng(seed).normal(0, mm / 1000, place.max() + 1)[place]
    q = dict(d, H_hollow=(d["H_hollow"] * np.exp(4j * np.pi * np.outer(e, d["freqs"]) / 299792458.)).astype(np.complex64)); p = f"{T}/{os.path.basename(f)}"; np.savez(p, **q)
    with contextlib.redirect_stdout(io.StringIO()): a = R.load(p); M = R.lines(a, "C"); s, w = R.score(a, M)[:2]
    os.remove(p); out.append((s, w))
print(side, f"{mm:g} mm per stop ({place.max() + 1} stops):", " | ".join(f"shown {s:.2f} wrong {w:.2f}" for s, w in out), flush=True)
