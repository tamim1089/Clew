"""Lynx: is it the walls or the rule's fixed limit that goes with a narrow band? Sweeps rule C's limit and picks the best WITH the answer: a ceiling, never a result. All depths, simulated."""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings, crane_far_c as C; warnings.filterwarnings("ignore")
lo, hi, villa, side = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3], sys.argv[4]
name = f"raw_hollow_{villa}_{side}_far20_pole.npz"; z = dict(np.load(f"results/neon/{name}")); f = z["freqs"]; keep = (f >= lo * 1e9 - 1e3) & (f <= hi * 1e9 + 1e3)
z["H_hollow"] = z["H_hollow"][:, keep]; z["freqs"] = f[keep]; d = f"/tmp/claude-1000/s/314614984985/scratchpad/band/c_{lo}_{hi}_{villa}_{side}"; os.makedirs(d, exist_ok=True); np.savez(f"{d}/{name}", **z); q = C.load(f"{d}/{name}"); os.remove(f"{d}/{name}"); os.path.exists(late := f"/tmp/claude-1000/s/314614984985/scratchpad/late_{name}") and os.remove(late)
best = {}
for lim in range(-48, -13, 2):
    M = C.lines(q, "C", lim); s, w, t, dr = C.score(q, M); moved = C.score(q, M, 1.)[0]
    for cap in (.3, .5):
        if w <= cap and M and s > best.get(cap, (-1,))[0]: best[cap] = (s, w, lim, moved)
line = f"{lo:.3f} {hi:.3f} {villa} {side} | " + " | ".join(f"wrong<={c}: " + (f"shown {best[c][0]:.2f} (wrong {best[c][1]:.2f}, limit {best[c][2]}, walls moved {best[c][3]:.2f})" if c in best else "nothing") for c in (.3, .5))
print(line); open("docs/debate/agents/lynx/band_ceiling.txt", "a").write(line + "\n")
