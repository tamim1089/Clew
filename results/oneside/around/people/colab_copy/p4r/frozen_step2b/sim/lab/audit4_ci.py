"""Intervals over villas for shown and false, from score lines, paired by villa. Planned before looking: sign-flip test on the mean difference, percentile bootstrap over villas, t interval. Simulated.
Usage: python audit4_ci.py "<glob of new>" "<glob of old>"      (villa is the first G number in the file name)"""
import sys, json, glob, re, itertools
import numpy as np
def rd(g): return {re.search(r"G\d+", f.split("/")[-1])[0]: np.array([[json.loads(open(f).readline())["R"][a][i] for i in range(4)] for a in "xy"]).sum(0) for f in glob.glob(g)}
A, B = rd(sys.argv[1]), rd(sys.argv[2]); V = sorted(set(A) & set(B)); a, b = (np.array([q[v] for v in V]) for q in (A, B)); n = len(V); I = np.random.default_rng(1).integers(0, n, (100000, n)); from scipy.stats import t as T
sa, sb = a[:, 0] / a[:, 1], b[:, 0] / b[:, 1]; d = sa - sb; pc = lambda x: np.percentile(x, [2.5, 97.5]).round(3).tolist(); ti = lambda x: (x.mean() + np.array([-1, 1]) * T.ppf(.975, n - 1) * x.std(ddof=1) / n ** .5).round(3).tolist()
print(n, "villas", V)
for k, x in (("new", sa), ("old", sb), ("difference", d)): print(f"{k:10s} mean {x.mean():.3f}  bootstrap 95 % {pc(x[I].mean(1))}  t 95 % {ti(x)}  per villa {x.round(2).tolist()}")
S = np.array(list(itertools.product((1, -1), repeat=n))) if n <= 16 else np.random.default_rng(2).choice((1, -1), (200000, n)); print("sign-flip p, two-sided", np.mean(np.abs(S @ d / n) >= abs(d.mean()) - 1e-12), " better in", int((d > 0).sum()), "worse in", int((d < 0).sum()))
for k, m in (("new", a), ("old", b)): q = m[I].sum(1); print(f"{k}: false marks pooled {m[:,2].sum()/m[:,3].sum():.3f} {pc(q[:,2]/np.maximum(q[:,3],1))}, metres shown pooled {m[:,0].sum()/m[:,1].sum():.3f} {pc(q[:,0]/q[:,1])}; without the worst villa for false {(lambda j: (m[:,2].sum()-m[j,2])/(m[:,3].sum()-m[j,3]))(m[:,2].argmax()):.3f}")
