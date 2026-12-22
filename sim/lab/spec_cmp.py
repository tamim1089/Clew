"""Does the size of the duplicate-path table change a scan window? Reads the folders of ray_seeds.py for several sizes. Simulated. Usage: python sim/lab/spec_cmp.py"""
import os, sys, glob, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = sys.argv[:1]
from path_cap_cmp import prof
B = "results/oneside/around/stand/"; D = {"64": "seeds", "134": "spec134", "268": "spec268", "536": "spec536"}; parts = ((.5, 2), (2, 4), (4, 7), (7, 10))
for x in ("6.1", "9.1"):
    P = {(k, s): prof(*[np.load(f)[q] for q in "Htr"]) for k, v in D.items() for s in ("42", "43") for f in glob.glob(f"{B}{v}/G501_back_{x}_8_{s}.npz")}; d, a = P[("268", "42")]; w = np.sqrt((np.abs(a[:, np.abs(d) < .2]) ** 2).mean(0).max())
    L = lambda q: "  ".join(f"{20 * np.log10(np.sqrt((np.abs(q[:, (d >= lo) & (d < hi)]) ** 2).mean()) / w + 1e-12):4.0f}" for lo, hi in parts)
    print(f"x {x} m, dB under the outer wall echo, parts 0.5-2, 2-4, 4-7, 7-10 m deep\n  echo              {L(a)}")
    for p, q in ((("64", "42"), ("64", "43")), (("134", "42"), ("134", "43")), (("268", "42"), ("268", "43")), (("64", "42"), ("536", "42")), (("134", "42"), ("536", "42")), (("268", "42"), ("536", "42"))):
        if p in P and q in P: print(f"  {p[0]:>3s}/{p[1]} - {q[0]:>3s}/{q[1]}   {L(P[p][1] - P[q][1])}")
