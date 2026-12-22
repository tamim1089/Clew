"""Which surfaces make the echoes that fill the empty floor? Lists the paths of a few antenna pairs on one side of a villa, by depth behind the outer wall and by the chain of surfaces hit. Simulated.
Usage: VILLA=G501 HARD=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 python sim/lab/fill_paths.py <side> <x,x,x> <z>"""
import os, sys, re, collections; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, villa as V, walk as W, around as A
_P = __import__("sionna.rt", fromlist=["PathSolver"]); Orig = _P.PathSolver; keep = {}
class Spy(Orig):
    def __call__(self, sc, **k): p = super().__call__(sc, **k); keep.update(p=p, sc=sc, names={o.object_id: n for n, o in sc.objects.items()}); return p
_P.PathSolver = Spy
side, xs, z = sys.argv[1], [float(q) for q in sys.argv[2].split(",")], float(sys.argv[3]); os.environ["VILLA"] += f"_fill_{side}"; W.YAW_DEG = A.YAW[side]; xml, objs = W.build("A_bnd"); T = collections.defaultdict(list); ax = {"x": 1, "y": 0, "z": 2}
for x in xs:
    t, r = [(x, -A.DIST, z)], [(x + .025, -A.DIST, z + .3)]; th, rh = A.to_house(side, t), A.to_house(side, r)
    W.run_window(xml, objs, [(*p, "p") for p in th], [(*p, "p") for p in rh], 8, int(float(os.environ.get("RAYS", 200000)))); p, sc = keep["p"], keep["sc"]
    a, tau = p.cir(normalize_delays=False, out_type="numpy"); a = np.abs(np.asarray(a)).reshape(-1); tau = np.asarray(tau).reshape(-1); n = len(tau); ok = np.asarray(p.valid.numpy()).reshape(-1).astype(bool) & (a > 0)
    I, O, X = (np.asarray(q.numpy()).reshape(-1, n, *s) for q, s in ((p.interactions, ()), (p.objects, ()), (p.vertices, (3,)))); O = O.astype(np.int64)
    ids = {sc.get(m).object_id: (o["t"], o["eps"], ax[o["axis"]]) for m, o in objs.items() if o["eps"] is not None and o["axis"] is not None}
    dl = np.real(W.slab_delay(O[:, None, None], I[:, None, None], X[:, None, None], np.asarray(th, np.float32)[:, :3], ids)).reshape(-1); L = tau * W.C0 + dl; own = L / 2 - A.DIST
    for i in np.flatnonzero(ok): T["x"].append((x, own[i], 20 * np.log10(a[i]), " > ".join(("edge " if I[d, i] == 8 else "") + keep["names"].get(int(O[d, i]), "?") for d in range(len(I)) if I[d, i] in (1, 2, 8)), int((I[:, i] == 4).sum())))
import pickle; out = os.path.join(W.ROOT, "results/oneside/around/v6/g501", f"fill_{os.environ['VILLA'].split('_')[0]}_{side}_{z}.pkl"); os.makedirs(os.path.dirname(out), exist_ok=True); pickle.dump(T["x"], open(out, "wb")); print(len(T["x"]), "paths ->", out)
for x in xs:
    R = sorted((r for r in T["x"] if r[0] == x), key=lambda r: -r[2]); top = R[0][2]; print(f"--- x {x}: {len(R)} paths, strongest {top:.0f} dB at depth {R[0][1]:.2f}")
    for lo, hi in ((.4, 1), (1, 2), (2, 3), (3, 4), (4, 6), (6, 8)):
        q = [r for r in R if lo <= r[1] < hi]; print(f" depth {lo} to {hi} m: {len(q)} paths; " + "; ".join(f"{r[1]:.2f} m {r[2] - top:.0f} dB {r[3][:90]}" for r in q[:6]))
