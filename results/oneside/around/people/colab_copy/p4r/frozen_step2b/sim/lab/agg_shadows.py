"""Table of shadows.py BOTH=1 lines. Usage: python agg_shadows.py <files>"""
import json, sys
R = [json.load(open(f)) for f in sys.argv[1:]]; print(len(R), "villas (simulated)")
for k, t in (("echo", "echo blocks"), ("new", "shadow boxes with no echo"), ("both", "together")):
    L = [r[k] for r in R]; b = sum(x["blobs"] for x in L); print(f"  {t:26s} {b} marks, {sum(x['right'] for x in L)} right, chance {sum((x['luck'] or 0) * x['blobs'] for x in L) / max(b, 1):.2f}; pieces found {sum(x['found'] for x in L)} of {sum(x['n_things'] for x in L)}")
print(f"  floor called clear {sum(r['empty_share'] for r in R) / len(R):.2f}, of it under furniture {sum(r['empty_wrong'] * r['empty_share'] for r in R) / max(sum(r['empty_share'] for r in R), 1e-9):.3f} (all floor {sum(r['furniture_share'] for r in R) / len(R):.3f})")
