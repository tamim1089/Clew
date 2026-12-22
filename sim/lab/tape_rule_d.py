"""Does rule D (many_looks.py, frozen) survive wrong outside measurements? Simulated. Street distances and edge heights get a normal error (sd in metres, 3 draws),
or the wall delay is off by 30 percent, or the nearest street building was never measured. The maps stay as they are, so errors inside the map step are not tested.
Usage: VILLA=G41 HARD=1 BANDS=3 SEED=shield THIN=deep python tape_rule_d.py data/pc1 pole:2.6,boom:2.0,boom:2.55"""
import os, sys, json, numpy as np, many_looks as M
V, G = M.S.V, M.F.G; beh, zs = G.outside(); T = V.EXT_T; sp = sys.argv[2].split(",")


def score(b, h, t=T):
    G.outside = lambda: (list(b), list(h)); V.EXT_T = t; D = [M.look(sys.argv[1], s) for s in sp]; V.EXT_T = T
    return M.F.stats(M.fuse(D, 1, 1.5, 0.2, [M.shielded(d, M.YP[s.split(":")[0]]) for d, s in zip(D, sp)]), M.ZT)[:3]


rng = np.random.default_rng(int(os.environ["VILLA"][1:])); out = {"no error": score(beh, zs)}
for sd in (0.05, 0.10, 0.20): out[f"tape and photo off by {100*sd:.0f} cm (sd)"] = np.mean([score(np.array(beh) + rng.normal(0, sd, len(beh)), np.array(zs) + rng.normal(0, sd, len(zs))) for _ in range(3)], 0).round(3).tolist()
out["wall delay 30% too small"] = score(beh, zs, 0.7 * T); out["wall delay 30% too big"] = score(beh, zs, 1.3 * T)
near = min(beh, key=abs); out["nearest street building missed"] = score([b for b in beh if b != near], zs); print(json.dumps(dict(villa=os.environ["VILLA"], **out)))
