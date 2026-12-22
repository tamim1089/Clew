"""List every path of one antenna pair: apparent depth y, strength, and the surfaces it touched (same solver settings as walk.py).
Usage: VILLA=G4 HARD=1 ELEMENT=tr38901 DIFFRACTION=1 python sim/lab/list_paths.py <x tx> <x rx> <z> [rows]      env YMIN, YMAX: only that depth range"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE)]
import numpy as np, villa as V, walk as W, mitsuba as mi
import sionna.rt.path_solvers as PS
keep = {}; _P = __import__("sionna.rt", fromlist=["PathSolver"]); Orig = _P.PathSolver
class Spy(Orig):
    def __call__(self, sc, **k):
        p = super().__call__(sc, **k); keep.update(p=p, names={o.object_id: n for n, o in sc.objects.items()}); return p
_P.PathSolver = Spy
x0, x1, z = map(float, sys.argv[1:4]); n = int(sys.argv[4]) if len(sys.argv) > 4 else 24; xml, objs = W.build("A_bnd")
W.run_window(xml, objs, [(x0, V.WALK_Y, z, "p")], [(x1, V.WALK_Y, z, "p")], 8, 200000)
p = keep["p"]; a, tau = p.cir(normalize_delays=False, out_type="numpy"); a = np.abs(np.asarray(a)).reshape(-1); tau = np.asarray(tau).reshape(-1); ok = np.asarray(p.valid.numpy()).reshape(-1).astype(bool) & (a > 0)
I = np.asarray(p.interactions.numpy()).reshape(-1, len(tau)); Ob = np.asarray(p.objects.numpy()).reshape(-1, len(tau)).astype(np.int64); Vx = np.asarray(p.vertices.numpy()).reshape(-1, len(tau), 3); K = {1: "bounce", 2: "scatter", 4: "through", 8: "edge"}
L = tau * 299792458.0; y = V.WALK_Y + np.sqrt(np.maximum(L ** 2 - (x1 - x0) ** 2, 0)) / 2; idx = [i for i in np.argsort(-a) if ok[i] and float(os.environ.get('YMIN', -9)) <= y[i] <= float(os.environ.get('YMAX', 99))]
print(f"{ok.sum()} paths; garden wall {V.HARD_INFO.get('garden_wall_m')} m; depth without wall delays")
for i in idx[:n]:
    ch = [f"{K.get(int(I[d, i]), I[d, i])} {keep['names'].get(int(Ob[d, i]), '?')} (y {Vx[d, i, 1]:.2f} z {Vx[d, i, 2]:.2f})" for d in range(len(I)) if I[d, i]]; s = " > ".join(c for c in ch if not c.startswith("through")); print(f"y {y[i]:6.2f}  {20 * np.log10(a[i]):6.1f} dB  {sum(c.startswith('through') for c in ch)} walls crossed | {s}")
