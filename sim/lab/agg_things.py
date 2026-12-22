"""Table of things.py lines per setting. Usage: python agg_things.py <files>"""
import sys, json, collections
T = collections.defaultdict(list)
for f in sys.argv[1:]:
    for l in open(f):
        if l.startswith("{"): r = json.loads(l); T[(r["th"], r["least"])].append(r)
for k, R in sorted(T.items()):
    b = sum(r["blobs"] for r in R); print(f"least evidence {k[0]:.0f}, least width {k[1]} m: {len(R)} villas, {b} faces, {sum(r['right'] for r in R)} right ({sum(r['right'] for r in R) / max(b, 1):.2f}, chance {sum(r['luck'] * r['blobs'] for r in R) / max(b, 1):.2f}); pieces found {sum(r['found'] for r in R)} of {sum(r['n_things'] for r in R)}")
