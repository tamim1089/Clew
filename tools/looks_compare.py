"""Villa by villa: one setting of the many-looks rule, early wall shift against late. Usage: looks_compare.py <setting> <looks tag A> <looks tag B> [first last]"""
import json, sys, numpy as np
k, A, B = sys.argv[1:4]; a, b = (int(q) for q in (sys.argv[4:6] or (21, 36))); P = []
for v in range(a, b + 1):
    try: r, q = (json.loads(open(f"results/oneside/held/looks/{t}_G{v}.json").read()) for t in (A, B))
    except (OSError, ValueError): continue
    P.append((r[k][:3], q[k][:3])); print(f"G{v}  {r[k][:3]}   {q[k][:3]}")
if P: X = np.array(P); print("mean", X.mean(0).round(3).tolist(), "villas", len(P))
