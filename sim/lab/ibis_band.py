"""Ibis second look at lynx_band.py: same cut and rule C, plus how much of each drawing sits where the full band draws.
python sim/lab/ibis_band.py <lo> <hi> <villa> <side>   (prints only)"""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, time, warnings, crane_far_c as C; warnings.filterwarnings("ignore")
lo, hi, villa, side = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3], sys.argv[4]; t0 = time.time()
name = f"raw_hollow_{villa}_{side}_far20_pole.npz"; z = dict(np.load(f"results/neon/{name}")); f = z["freqs"]; keep = (f >= lo*1e9-1e3) & (f <= hi*1e9+1e3)
z["H_hollow"] = z["H_hollow"][:, keep]; z["freqs"] = f[keep]
if len(sys.argv) > 5: z["H_hollow"] = z["H_hollow"] * (np.cos(np.pi * (z["rx"][:, 0] - z["tx"][:, 0])) ** 2)[:, None].astype(np.float32); print("taper on column 0", end=" ")
d = "/tmp/claude-1000/s/314614984985/scratchpad/ibisband"; np.savez(f"{d}/{name}", **z); q = C.load(f"{d}/{name}"); os.remove(f"{d}/{name}")
late = f"/tmp/claude-1000/s/314614984985/scratchpad/late_{name}"
if os.path.exists(late) and os.path.getmtime(late) >= t0: os.remove(late)
M = C.lines(q, "C"); s, w, t, dr = C.score(q, M); cut = C.lines(q, "C", cut=C.walls_cut(q))
if len(sys.argv) <= 5: np.save(f"{d}/{villa}_{side}_{lo}_{hi}.npy", np.array([(k, p) for k, p in M], float))
full = f"{d}/{villa}_{side}_1.6_4.8.npy"; if_taper = len(sys.argv) > 5; same = ""
if os.path.exists(full):
    F = np.load(full).reshape(-1, 2)
    near = lambda A, B: np.mean([any(k == j and abs(p - r) <= .2 for j, r in B) for k, p in A]) if len(A) else 0
    same = f"| of full's marks kept {near(F, M):.2f}, own marks in full {near(M, F):.2f}"
print(f"{lo} {hi} {villa} {side} tones {keep.sum()} shown {s:.2f} wrong {w:.2f} drawn {len(M)*.1:.1f} m cut {len(cut)*.1:.1f} m {same} ({time.time()-t0:.0f} s)")
