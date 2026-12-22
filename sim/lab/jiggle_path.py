"""Which path makes a level jump in the jiggle test? Lists the strongest paths of one height pair and depth part that one run has and the other has not. Same scene, senders and rays as jiggle.py. Simulated.
Usage: VILLA=G503 SIDE=west X=6 RAYS=300000 TZ=2.9 RZ=3.2 PART=4,7 MOVE=0,.003,0 python jiggle_path.py"""
import os, sys; os.environ.update(HARD="1", HOLLOW="0", FAST="1", TX_PER_TRACE="0", EDGE_MIX="2", JOINTS="1", RIM_PAIRS="1"); sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, walk_hollow as K, around as A, mitsuba as mi, sionna.rt, ray_share, seam_rays, s_fix, edge_fix, edge_mix, joints, rim_pairs as P, sionna.rt as RT
side, x0, rays = os.environ["SIDE"], float(os.environ["X"]), int(os.environ["RAYS"]); K.YAW_DEG = A.YAW[side]; K.PANEL_W = 99; K.TX_PER_TRACE = 0; os.environ["VILLA"] += f"_jp{os.getpid()}"; xml, objs = K.build("A_bnd"); names = {}; ls = RT.load_scene
def load(*a, **k): sc = ls(*a, **k); names["sc"] = sc; return sc
RT.load_scene = load; got = {}; real = P.merge
def merge(a, inter, verts, objects, prims, tau, valid): b = real(a, inter, verts, objects, prims, tau, valid); got.update(a=b.copy(), i=inter.copy(), v=verts.copy(), o=objects.copy(), t=tau.copy(), ok=valid.copy()); return b
P.merge = merge; HT = (2.0, 2.3, 2.9, 3.2); U = np.linspace(-.8, .8, 7); tz, rz = HT.index(float(os.environ["TZ"])), HT.index(float(os.environ["RZ"])); lo, hi = map(float, os.environ["PART"].split(",")); mv = np.array([float(x) for x in os.environ["MOVE"].split(",")])
def run(m, seed):
    K.SEED = seed; T = [tuple(np.array((x0, -A.DIST, z)) + m) for z in HT]; R = [tuple(np.array((x0 + .025 + u, -A.DIST, z)) + m) for z in HT for u in U]; K.run_split(xml, objs, [(*p, "p") for p in A.to_house(side, T)], [(*p, "p") for p in A.to_house(side, R)], 8, rays)
    nm = {o.object_id: n for n, o in names["sc"].objects.items()}; r = {}
    for i in range(rz * 7, rz * 7 + 7):
        L = got["t"][i, tz] * 299792458. / 2 - A.DIST; k = np.flatnonzero(got["ok"][i, tz] & (L > lo) & (L < hi))
        for p in k:
            c = got["i"][:, i, tz, p]; n = int((c > 0).sum()); key = (i - rz * 7, tuple((int(c[q]), nm[int(got["o"][q, i, tz, p])]) for q in range(n)), round(float(L[p]) / .02)); r[key] = (20 * np.log10(np.abs(got["a"][i, tz, 0, p]) + 1e-15), L[p], got["v"][:n, i, tz, p].round(3).tolist())
    return r
a = {n: run(m, s) for n, m, s in (("base", 0 * mv, 42), ("seed 43", 0 * mv, 43), ("moved", mv, 42), ("moved seed 43", mv, 43))}
def has(r, k): return any((k[0], k[1], k[2] + j) in r for j in (-1, 0, 1))
for n in a: print(n, "paths", len(a[n]), "strongest", round(max(q[0] for q in a[n].values()), 1), flush=True)
allk = sorted({k for r in a.values() for k in r}, key=lambda k: -max(r[k][0] for r in a.values() if k in r)); m = 0
for k in allk:
    h = [has(r, k) for r in a.values()]
    if not all(h) and m < 12: q = next(r[k] for r in a.values() if k in r); m += 1; print(f"{q[0]:.1f} dB depth {q[1]:.2f} receiver {k[0]} in {[n for n, x in zip(a, h) if x]}: {k[1]} at {q[2]}")
