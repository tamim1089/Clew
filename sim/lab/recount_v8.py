"""Second count of the wall score of 2026-12-22 14:09, written without looking at tidy.score: takes the drawn walls from the result file and the true inner walls straight from the villa. Ground floor, inner walls, door openings do not count as wall. A true metre is shown if a drawn wall runs within 0.3 m of it (0.1 m past its ends); a drawn metre is wrong if no true wall stands within 0.3 m (0.3 m past the ends).
Prints only sums per villa. Usage: python sim/lab/recount_v8.py <json> <key>   (starts itself once per villa)"""
import os, sys, json, subprocess
F, K = sys.argv[1:3]
if len(sys.argv) == 3:
    t = [0.] * 4
    for v in json.load(open(F))[K]:
        r = json.loads(subprocess.run([sys.executable, "-W", "ignore", __file__, F, K, v], capture_output=True, text=True, env=dict(os.environ, VILLA=v, HARD="1", SIDE="back", PYTHONPATH="sim:sim/lab")).stdout.strip().split("\n")[-1]); t = [a + b for a, b in zip(t, r)]; print(f"  {v}: shown {r[0]:5.1f} of {r[1]:5.1f} m, wrong {r[2]:4.1f} of {r[3]:5.1f} m drawn")
    print(f"{K}: shown {t[0]:.1f} of {t[1]:.1f} m = {t[0] / t[1]:.3f}, wrong {t[2]:.1f} of {t[3]:.1f} m drawn = {t[2] / max(t[3], 1e-9):.3f}"); sys.exit()
import numpy as np, villa as V
o = json.load(open(F))[K][sys.argv[3]]; R = o[-1]; st = .02; g = np.arange(-1, 17, st) + st / 2; tot = np.zeros(4)
true = dict(x=[], y=[])
for w in V.WALLS:
    if w["grp"] in ("out", "bnd") or not w["z"][0] <= 1.5 < w["z"][1] or w["z"][0] > 1: continue
    m = (g > w["a"]) & (g < w["b"])
    for d in w["doors"] * (os.environ.get("DOORWALL") != "1"): m &= ~((g > d[0]) & (g < d[1]))
    true[w["axis"]].append((w["at"], m))
for a in "xy":
    for at, m in true[a]:
        c = np.zeros(len(g), bool)
        for r in R[a]:
            if abs(r[0] - at) <= .3: c |= (g > r[1] - .1) & (g < r[2] + .1)
        tot[0] += (m & c).sum() * st; tot[1] += m.sum() * st
    for r in R[a]:
        me = (g > r[1]) & (g < r[2]); ok = np.zeros(len(g), bool)
        for at, m in true[a]:
            if abs(r[0] - at) <= .3: n = int(round(.3 / st)); ok |= np.convolve(m, np.ones(2 * n + 1), "same") > .5
        tot[2] += (me & ~ok).sum() * st; tot[3] += me.sum() * st
print(json.dumps(tot.tolist()))
