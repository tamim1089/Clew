"""Table of the held-out test (G21 to G40, pole against boom). Reads results/oneside/held/*.json, prints means and the paired test. Only villas with both mounts count."""
import json, glob, os, numpy as np
from scipy.stats import wilcoxon
O = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results/oneside/held"); R = {}
for f in glob.glob(O + "/two_G*.json"):
    try: r = json.load(open(f)); R[r["villa"]] = r
    except ValueError: print("unreadable", f)
V = sorted(R, key=lambda v: int(v[1:])); K = ["pole", "boom", "pole_filtered", "boom_filtered", "union", "union_filtered", "settle", "agree"]; A = {k: np.array([R[v][k][:3] for v in V]) for k in K}; print(len(V), "villas with both mounts (simulated)")
print(f"{'':16s} shown  luck  false  villas with shown >= 0.50 and false < 0.30")
for k in K: m = A[k].mean(0); print(f"{k:16s} {m[0]:.3f} {m[1]:.3f} {m[2]:.3f}  {int(((A[k][:, 0] >= .5) & (A[k][:, 2] < .3)).sum())}")
net = lambda k: A[k][:, 0] - A[k][:, 1]; t = np.array([R[v]["garden_wall_m"] >= 2.53 for v in V])
for a, b in (("boom_filtered", "pole_filtered"), ("settle", "boom_filtered"), ("settle", "pole_filtered")):
    d = net(a) - net(b); p = wilcoxon(d).pvalue if np.any(d) and len(d) > 5 else float("nan"); print(f"{a} minus {b}: shown less luck {d.mean():+.3f}, better in {int((d > 0).sum())}, worse in {int((d < 0).sum())}, p {p:.4f}; garden wall 2.53 m and over {d[t].mean():+.3f} (n {int(t.sum())}), lower {d[~t].mean():+.3f}")
for v in V: print(v, R[v]["garden_wall_m"], " ".join(f"{k} {R[v][k][0]:.2f}/{R[v][k][2]:.2f}" for k in ("pole", "pole_filtered", "boom", "boom_filtered", "settle", "agree")))
