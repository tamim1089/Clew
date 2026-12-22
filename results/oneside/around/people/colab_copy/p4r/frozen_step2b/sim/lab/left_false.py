"""What is still false after the confirmed-line rule? For each false cell: depth, and offset to the nearest true facing wall at the same x.
Usage: VILLA=G21 HARD=1 python left_false.py <folder> <looks> <len> <share>"""
import sys, json, os
import numpy as np, many_looks as M
S, O, XC, ZT = M.S, M.S.O, M.S.XC, M.ZT
d = M.fuse([M.look(sys.argv[1], s) for s in sys.argv[2].split(",")], 1, float(sys.argv[3]), float(sys.argv[4])); W = S.facing(ZT); ins = set(S.INSIDE.tolist()); ob = O.scene_objects(0.0, 3.5); up = O.scene_objects(3.5, 7.0)
back = max(y for _, y, _ in W); dep, off, beyond, nowall, upw = [], [], 0, 0, 0; n = 0; WU = S.facing(4.6)
for x, y, z in d[:, :3]:
    a = int(np.clip((x + 1.0) / O.XBIN, 0, len(XC) - 1))
    if y <= 0.3 or a not in ins: continue
    n += 1; ys = [q for _, q, b in W if a in b]
    if any(abs(y - q) <= S.TOL_GHOST for q in ys) or any(b[0] - .3 <= XC[a] <= b[1] + .3 and b[2] - .25 <= y <= b[3] + .25 and b[4] <= z + .3 and b[5] >= z - .3 for _, b in ob): continue
    dep.append(y); beyond += y > back + 0.15; upw += any(a in b and abs(y - q) <= S.TOL_GHOST for _, q, b in WU); near = [y - q for _, q, b in W if y > 0.3]; off.append(min(near, key=abs)) if near else None
    nowall += any(abs(y - q) <= S.TOL_GHOST for _, q, b in W)
h = lambda v, e: np.histogram(v, e)[0].tolist()
print(json.dumps(dict(villa=os.environ["VILLA"], cells=n, false=len(dep), beyond_back=int(beyond), upstairs_wall=int(upw), right_depth_wrong_x=int(nowall), depth=h(dep, np.arange(0, 13, 1)), offset=h(off, np.arange(-1.0, 1.01, 0.1)))))
