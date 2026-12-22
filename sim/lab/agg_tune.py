"""Best settings of lines_tune.py. Usage: python agg_tune.py <files>   score: mean shown minus 2 x false share"""
import sys, json, collections
import numpy as np
T = collections.defaultdict(dict)
for f in sys.argv[1:]:
    for l in open(f):
        if l.startswith("{"): r = json.loads(l); a = [r["R"]["x"][i] + r["R"]["y"][i] for i in range(4)]; T[json.dumps(r["set"])][r["villa"]] = a
O = []
for k, v in T.items():
    a = np.array(list(v.values())); s = a[:, 0] / a[:, 1]; O.append((s.mean() - 2 * a[:, 2].sum() / a[:, 3].sum(), s.mean(), a[:, 2].sum() / a[:, 3].sum(), s.min(), len(a), k, max((q[2] / max(q[3], 1), n) for n, q in v.items())))
O.sort(reverse=True)
for o in O[:12]: print(f"shown {o[1]:.3f} false {o[2]:.3f} worst {o[3]:.2f} ({o[4]} villas) {o[5]} most false {o[6][1]} {o[6][0]:.2f}")
