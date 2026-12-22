"""Table of audit4_gapscore lines. Usage: python audit4_tab.py <files>"""
import sys, json, numpy as np
Q = {}
for f in sys.argv[1:]:
    for l in open(f):
        if l.startswith("{"): r = json.loads(l); Q[(r["gap"], r["mode"], r["villa"])] = [sum(r["R"][a][i] for a in "xy") for i in range(4)] + r["metres"][2:]
for g, m in dict.fromkeys(k[:2] for k in Q):
    a = {v: np.array(q) for (x, y, v), q in Q.items() if (x, y) == (g, m)}; s = np.array(list(a.values())); print(f"gap {g} {m:9s} {len(a)} villas: shown {np.mean(s[:,0]/s[:,1]):.3f}  false marks {s[:,2].sum()/s[:,3].sum():.3f}  wrong {s[:,5].sum():.1f} of {s[:,4].sum():.1f} m |", {v: (round(float(q[0]/q[1]), 2), round(float(q[5]), 1)) for v, q in a.items()})
