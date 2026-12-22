"""Do walls inside the echo bands of lines.py get lost? Per inner wall of G111 to G120 (version 3 as scored, simulated). For x walls the own depth is from the back (the street side has its own rule), for y walls from the nearer side.
Usage: python audit4_bands.py <folder of plans>"""
import sys, io, contextlib
sys.path.insert(0, __file__.rsplit("/", 1)[0])
with contextlib.redirect_stdout(io.StringIO()): import audit4_stats as S
import numpy as np
none = np.zeros((0, 2)); R = []
for v in S.VS:
    m, D = S.P["v3"][v]
    for a in "xy":
        for w in m["T"][a]:
            s, t = S.shown({k: D[k] if k == a else none for k in "xy"}, {k: [w] if k == a else [] for k in "xy"}, m["W"], m["DEPTH"], .1); at = w[0]; o = m["DEPTH"] - at if a == "x" else min(at, m["W"] - at); R.append((v, a, round(o, 2), t, s, m["damp"] > 0))
band = lambda o: any(p - .05 <= o <= q + .05 for p, q in ((3.6, 3.93), (5.7, 5.93))) or o < 2.3
from scipy.stats import fisher_exact
for name, k in (("dry villas", False), ("damp villas", True)):
    q = [r for r in R if r[5] == k]; A = [r for r in q if band(r[2])]; B = [r for r in q if not band(r[2])]; f = lambda x: sum(r[4] > .5 * r[3] for r in x)
    print(f"{name}: in a band {f(A)} of {len(A)} walls found, outside {f(B)} of {len(B)}; metres lost in bands {sum(r[3]-r[4] for r in A):.1f} of {sum(r[3]-r[4] for r in q):.1f} lost; Fisher p {fisher_exact([[f(A), len(A)-f(A)], [f(B), len(B)-f(B)]])[1]:.3f}"); [print("   ", r[0], r[1], "own depth", r[2], "length %.1f shown %.1f" % (r[3], r[4])) for r in A]
