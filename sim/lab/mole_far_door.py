"""Mole: "open doorway" / "shut door or wall" / "not known" on each 0.1 m of a wall line, from 20 m. Simulated. FROZEN before any far20_low file of G502 west or front existed.
  mole_far_door.py <villa> <west|front> [low tag, default low_aim]
Lines: Crane's frozen rule C (crane_far_c.py, unchanged) on the side's pole file. Pole lines on a doorway are the lintel, so the pole says "a wall runs here" whether the door is open or shut.
The low rows (1.2, 1.5 m, through the garden wall) say what is under it. Lines are grouped by depth (gap over 0.12 m starts a new one, 0.8 m of line at least).
value = strongest low-row echo within 0.15 m of the line, dB against the face in the same lane; reference = 75th percentile on that line; drop = reference - value, 3 lanes median.
  open doorway       drop >= 9 dB over one run of 0.6 to 1.6 m (calculated: open 11 to 15 dB, shut wood 3 to 6, at 1.5 and 1.2 m)
Changed 2026-12-22 before any far20_low file existed: the first freeze used 14 dB, taken from doubled numbers (Finch's check).
  shut door or wall  drop < 6 dB
  not known          everything else, and the whole line when its reference is under -34 dB (the low rows do not see that wall)
KILL LINE for the officer: of the lanes called open doorway, 9 in 10 must lie in a truly open doorway. Under 5 in 10, or no call at all: the rule is dead.
PREDICTION: right share of the open calls 0.2 (0 to 0.5); open doorway lanes found 0.3; 9 in 10 is NOT reached. Chance it is reached: 5 %."""
import sys, os, hashlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
import crane_far_c as CC
h, side = sys.argv[1:3]; tag = sys.argv[3] if len(sys.argv) > 3 else "low_aim"
assert side in ("west", "front")
print("sha256", hashlib.sha256(open(__file__, "rb").read()).hexdigest()[:16])
pole = CC.load(f"results/neon/raw_hollow_{h}_{side}_far20_pole.npz"); M = CC.lines(pole, "C")
u, v = pole["u"], pole["v"]
low = CC.load(f"results/neon/raw_hollow_{h}_{side}_far20_{tag}.npz"); A = low["Az"]; assert A.shape == pole["Az"].shape
groups = []
for p in sorted(set(p for _, p in M)):
    if not groups or p - groups[-1][-1] > .12: groups.append([])
    groups[-1].append(p)
calls = []
for g in groups:
    lanes = sorted({k for k, p in M if g[0] <= p <= g[-1]})
    if len(lanes) < 8: continue
    d = float(np.median([p for k, p in M if g[0] <= p <= g[-1]])); at = np.abs(v - (d + .15)) <= .15
    run = [lanes[0]]
    for k in lanes[1:] + [None]:
        if k is not None and k - run[-1] <= 15: run.append(k); continue
        ks = np.arange(run[0], run[-1] + 1); val = A[ks][:, at].max(1); run = [k]
        val = np.maximum(val, -60.); val = np.array([np.median(val[max(i - 1, 0):i + 2]) for i in range(len(val))])
        ref = np.percentile(val, 75); drop = ref - val; c = np.where(drop < 6, "wall", "?")
        if ref < -34: c[:] = "?"
        else:
            i = 0
            while i < len(ks):
                j = i
                while j < len(ks) and drop[j] >= 9: j += 1
                if 6 <= j - i <= 16: c[i:j] = "open"
                i = max(j, i + 1)
        calls += [(d, int(k), str(x)) for k, x in zip(ks, c)]
        print(f"line {d:5.2f} m, {u[ks[0]]:.1f} to {u[ks[-1]]:.1f} m along, low reference {ref:.0f} dB:", "".join(dict(open="O", wall="#")[x] if x != "?" else "." for x in c))

import villa as V
W = CC.S.walls_of(h, side); shut = {f["name"] for f in V.FURNITURE}
def truth(d, x):
    near = [w for w in W if w["a"] < x < w["b"] and abs(w["at"] - d) <= .3]
    if not near: return "no wall"
    for w in near:
        for i, (a, b) in enumerate(w["doors"]):
            if a <= x <= b: return "shut door" if f"door_{w['name']}_{i}" in shut else "open doorway"
    return "solid"
n = {}
for d, k, c in calls: n[truth(d, u[k]), c] = n.get((truth(d, u[k]), c), 0) + 1
for t in ("open doorway", "shut door", "solid", "no wall"):
    print(f"truth {t:12s}: called open {n.get((t,'open'),0):3d}, shut door or wall {n.get((t,'wall'),0):3d}, not known {n.get((t,'?'),0):3d} lanes of 0.1 m")
o = sum(v_ for (t, c), v_ in n.items() if c == "open"); r = n.get(("open doorway", "open"), 0)
print(f"right share of open calls: {r}/{o}" + (f" = {r / o:.2f}" if o else " (no call)"), "|", "DEAD" if not o or r / o < .5 else "not good enough for an officer" if r / o < .9 else "reaches 9 in 10 on this file")
