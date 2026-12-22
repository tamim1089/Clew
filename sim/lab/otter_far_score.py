"""Scores my prediction for the low band from 20 m (docs/debate/agents/otter/far_low.md). Frozen before any low band far file exists. Simulated.
  python sim/lab/otter_far_score.py <villa> <west|east> <low.npz> [full.npz]
Maps as crane_far_score.py makes them (range read modulo the tone step, face delay added). Measure: median level of the map at the planned wall (+0.10 m, within 0.12 m)
minus the same with the walls moved 1.0 m (mean of both directions), by how many inner walls stand in front. Truth only scores.
Verdict on 'one in front': dead if low is under 6 dB or less than 3 dB above the full band."""
import sys, os, numpy as np
sys.path[:0] = ["sim", "sim/lab"]
villa, side = sys.argv[1:3]; os.environ.update(HARD="1", VILLA=villa, SIDE=side)
g = dict(__name__="x", __file__="sim/lab/crane_far_score.py"); exec(open("sim/lab/crane_far_score.py").read().split("def draw(")[0], g)
C = g["C"]


def margins(path):
    u, v, deep, flip, _, A, z0, gd = g["one"](path, villa, side)
    W = [w for w in C.plan(villa) if w["axis"] == "y"]; res, offs = {}, []
    for move in (0.0, 1.0, -1.0):
        for w in W:
            pos = w["at"] + (-0.10 if flip else 0.10) + move; at = np.abs(v - pos) < .12
            if not at.any(): continue
            for i in np.flatnonzero((u > w["a"]) & (u < w["b"]) & ~C.near(u, w["doors"], 0)):
                fr = sum(o is not w and o["a"] < u[i] < o["b"] and (o["at"] > w["at"] if flip else o["at"] < w["at"]) for o in W)
                res.setdefault((min(fr, 2), move), []).append(A[i][at].max())
                if move == 0 and fr == 0:
                    d = (w["at"] - v) if flip else (v - w["at"]); k = (d > -.35) & (d < .65); offs.append(d[k][A[i][k].argmax()])
    out = {}
    for n in (0, 1, 2):
        if (n, 0.0) in res:
            ctl = [np.median(res[n, m]) for m in (1.0, -1.0) if (n, m) in res]
            out[n] = (float(np.median(res[n, 0.0]) - np.mean(ctl)), len(res[n, 0.0]) * .1)
    return out, float(np.median(offs)) if offs else float("nan"), z0


runs = [margins(p) for p in sys.argv[3:5]]
for name, (m, off, z0) in zip(("low ", "full"), runs):
    print(f"{villa} {side} {name} | " + " | ".join(f"{n} in front ({l:.1f} m): {x:+.1f} dB" for n, (x, l) in m.items()) + f" | walls with nothing in front read {off * 100:+.0f} cm (predicted +10, holds 5 to 15) | face late {z0 * 100:.0f} cm")
if len(runs) == 2 and all(1 in r[0] for r in runs):
    lo, fu = runs[0][0][1][0], runs[1][0][1][0]
    print(f"one in front: low {lo:+.1f}, full {fu:+.1f} dB -> {'DEAD' if lo < 6 or lo - fu < 3 else 'holds'}")
