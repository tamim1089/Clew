"""Step 1 for the upper floor (simulated): for every metre of real inner wall, did up4 draw it, and if not, do the soft maps hold an echo there? Method of ceiling/walls.py:
echo there = evidence of the metre above the 95 % point of 1 m pieces at depths with no wall within 0.5 m, same villa and side. Usage: VILLA=G101 HARD=1 python up5_ceiling.py <strict> <soft> <table> <out folder>"""
import sys, os, json, numpy as np, up4 as U
L, P, A, H3 = U.L, U.P, U.A, U.H3; v = os.environ["VILLA"]; tab = dict(np.load(sys.argv[3])); keep = {}
real = U.evid; U.evid = lambda *a, **k: keep.setdefault("E", real(*a, **k)); D, D0 = U.full("none", sys.argv[1], sys.argv[2], tab); E = keep["E"]; W = [w for w in H3.V.WALLS if w["name"].startswith("f_")]; n = 10; O = []
per = {s: L.hits(sys.argv[2], s, 1, D0) for s in E}; z = 6.2
for ax, use in (("x", ("back",)), ("y", ("west", "east"))):
    at0 = [w["at"] for w in W if w["axis"] == ax]; null = {}
    for s in use:
        e = E[s]; js = [j for j in range(16, e.shape[1] - 14) if all(abs((j + .5) * L.DY - q) > .5 for q in at0)]; null[s] = np.array([[e[i:i + n, j - 2:j + 3].sum(0).max() for i in range(0, e.shape[0] - n + 1, n)] for j in js[::3]]).ravel()
    for w in W:
        if w["axis"] != ax: continue
        sp = [(a, b) for a, b, z0, z1 in H3.V.wall_pieces(w) if z0 <= z <= z1]
        for p in np.arange(w["a"], w["b"] - .5, 1.):
            q = min(p + 1, w["b"]); g = np.arange(p + .025, q, .05); g = [x for x in g if any(a <= x <= b for a, b in sp)]; m = D[ax]
            if len(g) < 5: continue
            shown = np.mean([bool(len(m)) and bool(((np.abs(m[:, 0] - x) < .04) & (np.abs(m[:, 1] - w["at"]) <= .15)).any()) for x in g]) >= .5; best = (-1, None, 0, 0)
            for s in use:
                j = int(w["at"] / L.DY); i = int(p / L.DX); e = E[s]
                if not 2 < j < e.shape[1] - 3 or i + 2 > e.shape[0]: continue
                x = float(e[i:i + n, j - 2:j + 3].sum(0).max()); pc = float((null[s] < x).mean()); own = float(abs(P.along(s, np.array([[0., w["at"]]]))[0, 1])); dull = float((e[i:i + n, j - 2:j + 3] == 0).mean())
                if pc > best[0]: best = (pc, s, own, dull)
            O.append(dict(v=v, ax=ax, at=w["at"], p=round(float(p), 2), m=round(float(q - p), 2), shown=bool(shown), pc=round(best[0], 3), side=best[1], own=round(best[2], 2), dull=round(best[3], 2)))
os.makedirs(sys.argv[4], exist_ok=True); json.dump(O, open(f"{sys.argv[4]}/up_{v}.json", "w")); S = lambda f: sum(o["m"] for o in O if f(o)); t = S(lambda o: 1) or 1
print(v, "damp", H3.V.HARD_INFO["damp_db"], f"{t:.0f} m, drawn {S(lambda o: o['shown']) / t:.2f}, echo there {S(lambda o: not o['shown'] and o['pc'] >= .95) / t:.2f}, blind {S(lambda o: not o['shown'] and o['pc'] < .95 and o['dull'] > .5) / t:.2f}, no echo {S(lambda o: not o['shown'] and o['pc'] < .95 and o['dull'] <= .5) / t:.2f}", flush=True)
