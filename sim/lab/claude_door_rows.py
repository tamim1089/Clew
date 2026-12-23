"""Claude: Mole's door measure (row 2.8 m minus row 2.3 m, at the plan's wall depth) on scans Mole did not use. Same measure, same pass mark as agents/mole/check.md:
pooled AUC at least 0.70 and above 9 in 10 of the shifted-doorway placements. usage: claude_door_rows.py <villa> <side> <raw file> [half window m]"""
import os, sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_c as R, crane_far_score as S, crane_far_v3
T = "/tmp/claude-1000/s/314614984985/scratchpad"; villa, side, f = sys.argv[1:4]; half = float(sys.argv[4]) if len(sys.argv) > 4 else .15
d0 = dict(np.load(f)); print(villa, side, os.path.basename(f), "rows", sorted(set(np.round(d0["tx"][:, 2], 1))), "window", half)
def row(h):
    d = dict(d0); k = (np.round(d["tx"][:, 2], 1) == h) & (np.round(d["rx"][:, 2], 1) == h); d.update(H_hollow=d["H_hollow"][k], tx=d["tx"][k], rx=d["rx"][k])
    p = f"{T}/cdoor_{os.getpid()}_{int(h*10)}/{os.path.basename(f)}"; os.makedirs(os.path.dirname(p)); np.savez(p, **d); q = R.load(p); os.remove(p); os.rmdir(os.path.dirname(p)); return q
def pairs(dv, door): a, b = dv[door], dv[~door]; return (a[:, None] > b[None]).sum() + .5 * (a[:, None] == b[None]).sum(), a.size * b.size
a, b = row(2.3), row(2.8); u, v = a["u"], a["v"]; sh = np.r_[0., np.arange(.3, 30, .2)]; tot = np.zeros((len(sh), 2)); D = 0
for w in S.walls_of(villa, side):
    L = w["b"] - w["a"]; lanes = np.where((u > w["a"]) & (u < w["b"]))[0]; near = np.abs(v - w["at"]) <= half
    if not len(lanes) or not near.any() or not w["doors"]: continue
    dv = b["Az"][lanes][:, near].max(1) - a["Az"][lanes][:, near].max(1); x = u[lanes]
    for i, s in enumerate(sh):
        if i and s >= L - .3: continue
        y = (x - s - w["a"]) % L + w["a"]; door = np.any([(y >= p) & (y <= q) for p, q in w["doors"]], 0)
        if door.any() and (~door).any(): tot[i] += (n := pairs(dv, door))
        if i == 0 and door.any() and (~door).any(): D += len(w["doors"]); print(f"  {w['name']} at {w['at']:.2f}: {len(w['doors'])} doorways, {door.sum()} lanes, {(~door).sum()} blank; median {np.median(dv[door]):+.1f} against {np.median(dv[~door]):+.1f} dB, AUC {n[0]/n[1]:.2f}")
k = tot[1:, 1] > 0; ctl = tot[1:, 0][k] / tot[1:, 1][k]; auc = tot[0, 0] / max(tot[0, 1], 1)
print(f"  POOLED AUC {auc:.2f} on {D} doorways | {k.sum()} shifted placements: median {np.median(ctl):.2f}, below the true one {np.mean(ctl < auc):.2f} | {'PASS' if auc >= .7 and np.mean(ctl < auc) >= .9 else 'FAIL'}")
