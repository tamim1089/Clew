"""How well must we know where each antenna was?  Simulated, practice house G502, aimed scans from 20 m, limit fixed, 3 draws each.   python sim/lab/claude_pos_error.py
Two ways to put the error in, and only the second is a fair test:
  file x, y, z   the position written in the file is off (crane_far_bee.py jitter did all three at once). The map builder (neon_hood_reconstruct.focus_side_fullband) never reads y, the way toward the
                 house, it uses one distance for all; and it sorts antennas by height rounded to 1 cm, so a height error of 5 mm breaks the groups that are added up. That is a fault of our program.
  echo           sender and receiver really stood e1 and e2 nearer the house than the program thinks, a fresh e1, e2 for every reading: each echo's path changes by e1 + e2 (straight ahead, slant left out)"""
import os, sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v4 as F
R = F.R; T = "/dev/shm/clew_pos"; os.makedirs(T, exist_ok=True); C0 = 299792458.
def run(f, d, how, mm, seed):
    g = np.random.default_rng(seed); q = dict(d); p = f"{T}/{os.path.basename(f)}"
    if how in "xyz":
        for k in ("tx", "rx"): e = np.zeros(d[k].shape); e[:, "xyz".index(how)] = g.normal(0, mm / 1000, len(e)); q[k] = d[k].astype(float) + e
    elif mm: q["H_hollow"] = (d["H_hollow"] * np.exp(2j * np.pi * np.outer(g.normal(0, mm / 1000, (len(d["tx"]), 2)).sum(1), d["freqs"]) / C0)).astype(np.complex64)
    np.savez(p, **q)
    with contextlib.redirect_stdout(io.StringIO()): a = R.load(p); M = R.lines(a, "C"); s, w = R.score(a, M)[:2]
    os.remove(p); return s, w
for side in ("west", "front"):
    f = f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz"; d = dict(np.load(f)); s, w = run(f, d, "echo", 0, 1); print(f"{side}: no error, shown {s:.3f} wrong {w:.3f}", flush=True)
    for how, mms in (("x", (5,)), ("y", (5,)), ("z", (5,)), ("echo", (1, 2, 3, 5, 8, 12))):
        for mm in mms:
            o = [run(f, d, how, mm, k) for k in (1, 2, 3)]
            print(f"{side} {'file ' + how if how in 'xyz' else how} {mm} mm: shown {' '.join(f'{a:.2f}' for a, _ in o)} | wrong {' '.join(f'{b:.2f}' for _, b in o)} | mean {np.mean([a for a, _ in o]):.3f} {np.mean([b for _, b in o]):.3f}", flush=True)
