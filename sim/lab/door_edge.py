"""Edge echoes of doors in one real side, library form (0) against thin slab (2) and metal (1), path by path on the same surfaces and points; medians over paths and power sums. Simulated.
Groups: leaf = the edge lies on a door leaf, jamb = on a wall within 10 cm of a door opening, other = other free rims."""
import os, sys, collections; os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"; os.environ.setdefault("SIDE", "back"); sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, walk as K, around as A, last_touch as L, edge_mix, villa as V
side = os.environ["SIDE"]; K.YAW_DEG = A.YAW[side]; os.environ["VILLA"] += f"_de{os.getpid()}"; xml, objs = K.build("A_bnd"); K.PANEL_W = 99; rays = int(sys.argv[1]); xs = [float(q) for q in sys.argv[2:]]; T = collections.defaultdict(list)
print("objects with a door in the name:", [n for n in objs if "door" in n or "leaf" in n][:40])
for x in xs:
    tx = [(*p, "p") for p in A.to_house(side, [(x, -A.DIST, 2.0)])]; rx = [(*p, "p") for p in A.to_house(side, [(x + u, -A.DIST, 2.0) for u in (-.3, .02, .3)])]; g = {}
    for m in (0, 1, 2): edge_mix.switch(m); g[m] = L.catch(8, tx, rx, rays, xml, objs, None)
    t = {m: L.table(g[m]) for m in g}
    for key, k in t[0].items():
        i, n, ob, it = key
        if 8 not in it or len(k) != 1 or any(len(t[m].get(key, [])) != 1 for m in (1, 2)): continue
        e = it.index(8); a = [abs(g[m]["a2"][i, t[m][key][0]]) for m in (0, 1, 2)]; v = g[0]["v"][e, i, k[0]]
        if min(a) <= 0: continue
        depth = g[0]["tau"][i, k[0]] * 299792458. / 2 - A.DIST; T["leaf" if "door" in ob[e] or "leaf" in ob[e] else "wall" if ob[e].startswith("wall") else "other", "0.5-7 m" if .5 < depth < 7 else "else"].append((*a, objs[ob[e]]["mat"] if ob[e] in objs else "?", *v, ob[e]))
for k in sorted(T):
    r = T[k]; a = np.array([q[:3] for q in r]); d = 20 * np.log10(a / a[:, :1]); print(k, len(r), "paths | metal form: middle %+.1f dB | thin slab: middle %+.1f dB, 10 to 90 %% %+.1f to %+.1f, power sum %+.1f" % (np.median(d[:, 1]), np.median(d[:, 2]), *np.quantile(d[:, 2], [.1, .9]), 10 * np.log10((a[:, 2] ** 2).sum() / (a[:, 0] ** 2).sum())), collections.Counter(q[3] for q in r).most_common(4))
np.savez("/tmp/claude-1000/s/314614984985/scratchpad/door.npz", a=np.array([q[:3] for k in T for q in T[k]]), v=np.array([q[4:7] for k in T for q in T[k]]), o=np.array([q[7] for k in T for q in T[k]]), w=np.array([k[1] for k in T for q in T[k]]))
