"""Which faces of a villa meet the tracer's thresholds? Per villa: parallel faces that overlap in area and lie 0 (same plane), under 0.1 mm (ray start offset), under 5 mm (coplanar test: image within 1 cm) or under 1 cm apart; parallel faces beside each other under 5 mm; level faces at an antenna height. Geometry only.
Usage: python near_planes.py G501 (one villa per run)"""
import os, sys; os.environ.update(HARD="1", HOLLOW="0", SIDE="back", VILLA=sys.argv[1]); sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, walk_hollow as K, around as A, seams
from collections import Counter
os.environ["VILLA"] += f"_np{os.getpid()}"; xml, objs = K.build("A_bnd"); d = os.path.dirname(xml) + "/meshes/"; Q = [(k, *r) for k in objs for r in seams.rectangles(*seams.read_ply(d + k + ".ply"))]; C = {}; E = {}
for ax in range(3):
    q = [r for r in Q if r[1] == ax]; B = np.array([r[2:] for r in q], float)
    for i in range(len(q)):
        g = np.abs(B[:, 0] - B[i, 0]); w = np.minimum(B[:, 2], B[i, 2]) - np.maximum(B[:, 1], B[i, 1]); h = np.minimum(B[:, 4], B[i, 4]) - np.maximum(B[:, 3], B[i, 3])
        for j in np.flatnonzero((np.arange(len(q)) > i) & (g < .0101) & (w > -2e-3) & (h > -2e-3)):
            over = w[j] > 2e-3 and h[j] > 2e-3; k = "same plane" if g[j] < 1e-6 else "under 0.1 mm" if g[j] < 1e-4 else "under 5 mm" if g[j] < 5e-3 else "5 to 10 mm"
            if not over and k in ("same plane", "5 to 10 mm"): continue
            n = (k, "overlap" if over else "side by side"); C[n] = C.get(n, 0) + 1; E.setdefault(n, Counter())[f"{q[i][0]}({objs[q[i][0]]['mat']}) + {q[j][0]}({objs[q[j][0]]['mat']})" + (f" {w[j] * h[j]:.3f} m2" if over else "")] += 1
print(sys.argv[1], "faces", len(Q), "all handled as rectangles; meshes", len(objs))
for n in C: print("  ", *n, C[n], E[n].most_common(7))
print("   level faces within 1 cm of 1.998/2.002/2.298/2.302/2.898/2.902/3.198/3.202 m:", Counter(f"{r[0]} {r[2]:.3f}" for r in Q if r[1] == 2 and min(abs(r[2] - z) for z in (1.998, 2.002, 2.298, 2.302, 2.898, 2.902, 3.198, 3.202)) < .01))
