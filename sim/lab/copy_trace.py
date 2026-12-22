"""Where does the garden wall's copy go? Traces single places and lists every path with three reflections and nothing else, house - garden wall - house. Simulated.
Usage: VILLA=G501 SIDE=back HARD=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 RAY_PASS=0.5 python sim/lab/copy_trace.py <x,x> <z,z> <million rays> <depth>"""
import os, sys, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, villa as V, walk as W, around as A, seams
xs, zs, mill, depth = [float(q) for q in sys.argv[1].split(",")], [float(q) for q in sys.argv[2].split(",")], float(sys.argv[3]), int(sys.argv[4])
side = os.environ["SIDE"]; os.environ["VILLA"] += f"_copy_{side}_{os.getpid()}"; W.YAW_DEG = A.YAW[side]; xml, objs = W.build("A_bnd"); keep = {}; ap = seams.apply; g = V.GAPS[side]
def spy(a, inter, verts, objects, tau, valid, xml_, sc, names):
    b = ap(a, inter, verts, objects, tau, valid, xml_, sc, names); keep.update(a0=a, a=b, I=inter, O=objects, X=verts, tau=tau, ok=valid, n={o.object_id: k for k, o in sc.objects.items()}); return b
seams.apply = spy
for z in zs:
    for x in xs:
        t, r = A.to_house(side, [(x, -A.DIST, z)]), A.to_house(side, [(x + .025, -A.DIST, z)]); s = time.time(); W.run_window(xml, objs, [(*q, "p") for q in t], [(*q, "p") for q in r], depth, int(mill * 1e6)); s = time.time() - s
        I = keep["I"].reshape(len(keep["I"]), -1); O = keep["O"].reshape(len(I), -1).astype(np.int64); X = keep["X"].reshape(len(I), -1, 3); a = np.abs(keep["a"]).max(-2).ravel(); a0 = np.abs(keep["a0"]).max(-2).ravel(); tau = keep["tau"].ravel(); ok = keep["ok"].ravel(); dep = tau * 299792458 / 2 - A.DIST; ref = a[ok & (np.abs(dep) < .1)].max()
        print(f"{side} x {x} z {z}, {mill}M rays, depth {depth}: {ok.sum()} paths, {s:.0f} s; paths within 0.15 m of the copy at {g:.2f} m:", flush=True)
        c = [i for i in np.flatnonzero(ok & (np.abs(dep - g) < .15))]
        for i in sorted(c, key=lambda i: -a0[i])[:5]: print(f"    {20 * np.log10(a[i] / ref + 1e-9):6.1f} dB (before the seam rule {20 * np.log10(a0[i] / ref + 1e-9):6.1f}) depth {dep[i]:.2f}", [(int(I[k, i]), keep["n"].get(int(O[k, i]), "?"), np.round(X[k, i], 2).tolist()) for k in range(len(I)) if I[k, i] in (1, 2, 4, 8)])
