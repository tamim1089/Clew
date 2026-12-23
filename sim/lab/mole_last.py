"""Mole, last pass. Stored 20 m files, simulated. Kill lines in docs/debate/agents/mole/check.md."""
import os, sys, glob; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_c as R, crane_far_score as S
files = [f"results/neon/raw_hollow_G502_{s}_far20_pole_aim.npz" for s in ("west", "front")] + sorted(glob.glob("results/neon/raw_hollow_G50?_front_far20_pole_back10_over.npz"))
print("P5.4.14 rule C: end = lane within 0.3 m of a wall's end, mid = the other lanes (all walls, both floors)")
tot = np.zeros(4)
for f in files:
    try:
        q = R.load(f); got = {}
        for k, p in R.lines(q, "C"): got.setdefault(k, []).append(p)
    except Exception as e:
        print(os.path.basename(f), "not read:", type(e).__name__); continue
    c = np.zeros(4)
    for w in q["W"]:
        for k, x in enumerate(q["u"]):
            if not w["a"] < x < w["b"] or any(a <= x <= b for a, b in w["doors"]): continue
            i = 0 if min(x - w["a"], w["b"] - x) <= .3 else 2
            c[i] += any(abs(w["at"] - p) <= .2 for p in got.get(k, [])); c[i + 1] += 1
    tot += c; print(f"  {os.path.basename(f)[11:-4]}: end {c[0]/max(c[1],1):.2f} of {int(c[1])}, mid {c[2]/max(c[3],1):.2f} of {int(c[3])}")
print(f"  ALL: end {tot[0]/tot[1]:.2f} ({int(tot[1])} lanes), mid {tot[2]/tot[3]:.2f} ({int(tot[3])} lanes)")
T = "/tmp/claude-1000/s/314614984985/scratchpad"
def row(f, h):
    d = dict(np.load(f)); k = (np.round(d["tx"][:, 2], 1) == h) & (np.round(d["rx"][:, 2], 1) == h); d.update(H_hollow=d["H_hollow"][k], tx=d["tx"][k], rx=d["rx"][k])
    p = f"{T}/m{int(h*10)}/{os.path.basename(f)}"; os.makedirs(os.path.dirname(p), exist_ok=True); np.savez(p, **d); q = R.load(p); os.remove(p); return q
offs = (-2., -1., -.5, -.3, -.2, -.1, 0., .1, .2, .3, .5, 1., 2.); auc = {o: np.zeros(2) for o in offs}
for side in ("west", "front"):
    f = f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz"; a, b = row(f, 2.3), row(f, 2.8); u, v = a["u"], a["v"]
    for w in S.walls_of("G502", side):
        lanes = np.where((u > w["a"]) & (u < w["b"]))[0]
        if not len(lanes) or not w["doors"]: continue
        door = np.zeros(len(lanes), bool)
        for d0, d1 in w["doors"]: door |= (u[lanes] >= d0) & (u[lanes] <= d1)
        for o in offs:
            near = np.abs(v - w["at"] - o) <= .15
            if not near.any() or not door.any() or door.all(): continue
            dv = b["Az"][lanes][:, near].max(1) - a["Az"][lanes][:, near].max(1); x, y = dv[door], dv[~door]
            auc[o] += ((x[:, None] > y[None]).sum() + .5 * (x[:, None] == y[None]).sum(), x.size * y.size)
print("P5.4.15 G502 door score (shut doorways against blank wall) by wall depth error:", "  ".join(f"{o:+.1f} m {auc[o][0]/auc[o][1]:.2f}" for o in offs))
