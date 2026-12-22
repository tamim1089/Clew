"""Lynx: Crane's frozen rule C on parts of the 401 tones (1.6 to 4.8 GHz, 8 MHz apart). Simulated scans, nothing retuned.
One band and one file a run:  python sim/lab/lynx_band.py <lo GHz> <hi GHz> <villa> <side>    -> one line, appended to docs/debate/agents/lynx/band_runs.txt"""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings, crane_far_c as C; warnings.filterwarnings("ignore")
lo, hi, villa, side = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3], sys.argv[4]; DEEP = 6.0
name = f"raw_hollow_{villa}_{side}_far20_pole.npz"; z = dict(np.load(f"results/neon/{name}")); f = z["freqs"]; keep = (f >= lo * 1e9 - 1e3) & (f <= hi * 1e9 + 1e3)
z["H_hollow"] = z["H_hollow"][:, keep]; z["freqs"] = f[keep]
taper = len(sys.argv) > 5          # weight the listening places down toward the ends of the 0.9 m row (cos squared), for side echoes
if taper: z["H_hollow"] = z["H_hollow"] * (np.cos(np.pi * (z["rx"][:, 0] - z["tx"][:, 0]) / 1.0) ** 2)[:, None].astype(np.float32)
d = f"/tmp/claude-1000/s/314614984985/scratchpad/band/{lo}_{hi}_{int(len(sys.argv) > 5)}"; os.makedirs(d, exist_ok=True); np.savez(f"{d}/{name}", **z)
q = C.load(f"{d}/{name}"); os.remove(f"{d}/{name}"); os.path.exists(late := f"/tmp/claude-1000/s/314614984985/scratchpad/late_{name}") and os.remove(late)
def one(DEEP):
    pl = lambda shift=0.: [[x for x in m if x - shift < DEEP] for m in C.places(q, shift)]
    def score(M, shift=0.):
        P = pl(shift); got = {}
        for k, p in M: got.setdefault(k, []).append(p)
        n = sum(map(len, P)); hit = sum(any(abs(a - p) <= .2 for p in got.get(k, [])) for k, m in enumerate(P) for a in m)
        wrong = [not any(abs(a - p) <= .3 for a in P[k]) for k, p in M]
        return hit / max(n, 1), float(np.mean(wrong)) if M else 0.
    sh = lambda M: [(k, p) for k, p in M if p < DEEP]
    M = sh(C.lines(q, "C")); s, w = score(M); moved = [score(M, m)[0] for m in (1., 2.5)]; cut = len(sh(C.lines(q, "C", cut=C.walls_cut(q)))) * .1
    return f"shown {s:.2f} wrong {w:.2f} drawn {len(M)*.1:5.1f} m moved1 {moved[0]:.2f} moved2.5 {moved[1]:.2f} cut {cut:4.1f} m"
line = f"{lo:.3f} {hi:.3f} {villa} {side} tones {keep.sum():3d}{" taper" if taper else ""} | all depths: {one(99.)} | under 6 m: {one(6.)}"
print(line); open("docs/debate/agents/lynx/band_runs.txt", "a").write(line + "\n")
