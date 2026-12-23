"""Otter, P2.5.12: level behind the ground floor windows minus beside them, at the garden depth and at each true inner wall depth. Stored far scans, simulated. Truth picks the lanes.
  python sim/lab/otter_win.py G502 west aim | G502 front aim | G501 front back10_over"""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
h, side, kind = sys.argv[1:4]; os.environ.update(HARD="1", VILLA=h, SIDE=side)
import numpy as np, crane_far_c as F, villa as V
p = f"results/neon/raw_hollow_{h}_{side}_far20_pole_{kind}.npz"; TMP = "/tmp/claude-1000/s/314614984985/scratchpad"
u, v, deep, flip, A0, A, z0, g = F.S.one(p, h, side); l = f"{TMP}/late_{os.path.basename(p)}"
if os.path.exists(l): os.remove(l)
A = np.where(np.isfinite(A), A, np.nan); gap = float(np.load(p)["dist"]) - 20
face = next(w for w in V.WALLS if w["name"] == ("facade" if side == "front" else side))
win = np.zeros(len(u), bool)
for a, b, zlo, zhi, *_ in face["windows"]:
    if zlo < 3: win |= (u > a) & (u < b)
W = F.S.walls_of(h, side)
def contrast(z, lanes):
    j = np.abs(v - z) <= .12; val = np.nanmax(np.where(j, A, np.nan)[:, j], 1)
    a, b = val[lanes & win], val[lanes & ~win]
    return (np.median(a) - np.median(b), len(a), len(b)) if len(a) >= 3 and len(b) >= 3 else None
free = np.array([not any(w["a"] < x < w["b"] and abs(w["at"] + .15 - gap) <= .35 for w in W) for x in u])
c = contrast(gap, free); print(f"{h} {side} {kind}: garden depth {gap:.2f} m, copy behind windows minus beside {'no lanes' if c is None else f'{c[0]:+.1f} dB ({c[1]} and {c[2]} lanes)'}")
out = []
for at in sorted(set(round(w["at"] + .15, 2) for w in W)):
    lanes = np.zeros(len(u), bool)
    for w in W:
        if abs(w["at"] + .15 - at) < .05: lanes |= (u > w["a"]) & (u < w["b"])
    d = contrast(at, lanes) if abs(at - gap) > .35 and at < v[-1] else None
    if d: out.append(f"{at:.1f} m {d[0]:+.1f}")
print("   true walls, same figure:", ", ".join(out) or "none with both kinds of lane")
