"""Mole, wave 2. Stored 20 m front scans, antennas above the garden wall, G501 to G505 (seen), and two sums. Simulated / calculated. No traces."""
import os, sys, contextlib, io; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_c as R, crane_far_score as S
T = "/tmp/claude-1000/s/314614984985/scratchpad"
def rows(f):
    d = dict(np.load(f)); out = []
    for h in sorted(set(np.round(d["tx"][:, 2], 2))):
        k = (np.round(d["tx"][:, 2], 2) == h) & (np.round(d["rx"][:, 2], 2) == h); e = dict(d, H_hollow=d["H_hollow"][k], tx=d["tx"][k], rx=d["rx"][k])
        p = f"{T}/w{int(h*100)}/{os.path.basename(f)}"; os.makedirs(os.path.dirname(p), exist_ok=True); np.savez(p, **e); out.append((h, R.load(p))); os.remove(p)
    return out
def pairs(x, y): return (x[:, None] > y[None]).sum() + .5 * (x[:, None] == y[None]).sum(), x.size * y.size
pool = {}; blank = []; ends = np.zeros(4)
for h in ("G501", "G502", "G503", "G504", "G505"):
    f = f"results/neon/raw_hollow_{h}_front_far20_pole_back10_over.npz"; (z1, a), (z2, b) = rows(f); u, v = a["u"], a["v"]
    one = np.zeros((3, 2)); nd = 0
    for w in S.walls_of(h, "front"):
        lanes = np.where((u > w["a"]) & (u < w["b"]))[0]; near = np.abs(v - w["at"]) <= .15
        if not len(lanes) or not near.any(): continue
        la = a["Az"][lanes][:, near].max(1); lb = b["Az"][lanes][:, near].max(1)
        door = np.zeros(len(lanes), bool)
        for d0, d1 in w["doors"]: door |= (u[lanes] >= d0) & (u[lanes] <= d1)
        s = la[~door & (la > -900)]; blank += list(s - np.median(s)) if len(s) > 5 else []
        if not door.any() or door.all(): continue
        nd += len(w["doors"])
        for i, dv in enumerate((lb - la, -la, -lb)):
            n, m = pairs(dv[door], dv[~door]); one[i] += n, m
    for i in range(3): pool[i] = pool.get(i, 0) + one[i]
    q = R.load(f); got = {}
    for k, p in R.lines(q, "C"): got.setdefault(k, []).append(p)
    span = (u.min(), u.max())
    for w in q["W"]:
        for k, x in enumerate(u):
            if not w["a"] < x < w["b"] or any(c <= x <= d for c, d in w["doors"]): continue
            i = 0 if min(x - span[0], span[1] - x) <= 2 else 2
            ends[i] += any(abs(w["at"] - p) <= .2 for p in got.get(k, [])); ends[i + 1] += 1
    print(f"{h} rows {z1:.2f} and {z2:.2f} m, {nd} doorways in front-facing ground walls: row difference {one[0][0]/one[0][1]:.2f}, weak on low row {one[1][0]/one[1][1]:.2f}, weak on high row {one[2][0]/one[2][1]:.2f}")
print("doorway lane against blank lane of the same wall, chance it ranks first (0.50 is a coin), five houses pooled:", " ".join(f"{pool[i][0]/pool[i][1]:.2f}" for i in range(3)), "(difference, low row, high row)")
b = np.array(blank); print(f"blank wall lanes, level against the wall's median: 10th to 90th percentile {np.percentile(b,10):.0f} to {np.percentile(b,90):+.0f} dB, {len(b)} lanes")
print(f"first and last 2 m of the walk: wall places with a line {ends[0]:.0f}/{ends[1]:.0f}; the rest {ends[2]:.0f}/{ends[3]:.0f}")

# sums: flat faces at 27 m, antenna at the heights the five scans used (2.46 to 3.64 m), no noise. Doorway 2.1 m high. From mole_far_rows.py
with contextlib.redirect_stdout(io.StringIO()):
    g = {}; exec(open("sim/lab/mole_far_rows.py").read(), g)
P, dips, narrow = g["P"], g["dips"], g["narrow"]
H = (2.46, 2.77, 2.96, 3.14, 3.57)
def show(name, **k): v = dips(h_rows=H, **k); print(f"sum {name}: dB weaker than whole wall by antenna height {H}:", " ".join(f"{x:.1f}" for x in v))
show("shut steel leaf", leaf=g["M"]); show("shut glass leaf", leaf=P.slab(6.3, .02, .008)[0]); show("open doorway", z=(0.0, 2.1)); show("shut wood leaf", leaf=P.R_DOOR)
s = P.R_IN * g["col"](0, 3.5, 2.46, 27.0); door = lambda hole: s + (P.R_DOOR - P.R_IN) * g["col"](0, 2.1, 2.46, 27.0) - (P.R_DOOR * g["col"](0, hole, 2.46, 27.0) if hole else 0)
print(f"sum at 2.46 m: a leaf with its lower 0.5 m gone differs from a whole leaf by {abs(P.db(g['peak'](door(0.5)) / g['peak'](door(0)))):.1f} dB")
n = narrow(0.1); print(f"sum: a 10 cm full-height gap beside a shut leaf changes the focused level by at most {abs(20*np.log10(1-n)):.1f} dB")
print("sum: a 13 mm metal strip on the floor, dB under block wall, by height:", " ".join(f"{-P.db(g['peak'](g['M']*g['col'](0, 0.013, h, 27.0)) / g['peak'](P.R_IN*g['col'](0, 3.5, h, 27.0))):.0f}" for h in H))
