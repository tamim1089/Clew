"""Are the false lines left after the confirmed-line rule mirror images? Share of false cells within 0.12 m of (a) the street fronts mirrored by the house front, depth |b| - C,
(b) the foot of the house front (ground line), (c) both, next to the same number of lines at random depths; and how much true wall those bands would cover."""
import sys, json, os
import numpy as np, many_looks as M, ghost_who as G
S, O, V, XC, ZT = M.S, M.S.O, M.S.V, M.S.XC, M.ZT; specs = sys.argv[2].split(","); D = [M.look(sys.argv[1], s) for s in specs]; d = M.fuse(D, 1, float(sys.argv[3]), float(sys.argv[4]))
W = S.facing(ZT); ins = set(S.INSIDE.tolist()); ob = O.scene_objects(0.0, 3.5); C = V.EXT_T * (np.sqrt(V.HB_EPS) - 1); beh, _ = G.outside(); T, B = [], []
for x, y, z in d[:, :3]:
    a = int(np.clip((x + 1.0) / O.XBIN, 0, len(XC) - 1))
    if y <= 0.3 or a not in ins: continue
    good = any(a in b and abs(y - q) <= S.TOL_GHOST for _, q, b in W) or any(b[0] - .3 <= XC[a] <= b[1] + .3 and b[2] - .25 <= y <= b[3] + .25 and b[4] <= z + .3 and b[5] >= z - .3 for _, b in ob); (T if good else B).append(y)
T, B = np.array(T), np.array(B); mir = [abs(b) - k * C for b in beh for k in (1, 2)]; foot = [float(np.hypot(M.YP[s.split(":")[0]], z)) + M.YP[s.split(":")[0]] - C for s in specs for z in (float(s.split(":")[1]), M.PAIR[float(s.split(":")[1])])]
share = lambda Y, L: float(np.mean(np.min(np.abs(Y[:, None] - np.array(L)[None]), 1) <= 0.12)) if len(Y) else 0.0; rng = np.random.default_rng(0)
print(json.dumps(dict(villa=os.environ["VILLA"], false=len(B), true=len(T), **{n: [round(share(B, L), 3), round(np.mean([share(B, rng.uniform(.3, 12.5, len(L))) for _ in range(50)]), 3), round(share(T, L), 3)] for n, L in dict(mirror=mir, foot=foot, both=mir + foot).items()})))
