"""Tables for people_fuse.py house lines: 3 people, a cat and a shoe at once. Usage: python agg_house.py <file> [cut-offs in dB, comma separated] [alarm margin dB]"""
import sys, json, numpy as np
R = [json.loads(l) for l in open(sys.argv[1]) if l.startswith("{")]; C = [float(q) for q in (sys.argv[2] if len(sys.argv) > 2 else "2").split(",")]; M = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
d = lambda f, p: float(np.hypot(f[0] - p[0], f[1] - p[1])); V = sorted({r["villa"] for r in R}); print(len(R), "houses with 3 people, a cat and a shoe;", len(V), "villas (simulated)")
for t in C:
    n = dict(found=0, false=0, cat=0, cat_person=0, unsure=0, unsure_true=0, all_found=0); per = {v: [0, 0] for v in V}
    for r in R:
        F = [f for f in r["found"] if f[2] >= M]; A = [f for f in F if f[4] >= t]; U = [f for f in F if f[4] < t]; hit = [any(d(f, p) <= 1 for f in A) for p in r["people"]]; n["found"] += sum(hit); n["all_found"] += all(hit); per[r["villa"]][0] += sum(hit); per[r["villa"]][1] += 3
        n["false"] += sum(all(d(f, p) > 1 for p in r["people"] + [r["cat"]]) for f in A); n["cat_person"] += any(d(f, r["cat"]) <= 1 and all(d(f, p) > 1 for p in r["people"]) for f in A); n["cat"] += any(d(f, r["cat"]) <= 1 for f in F)
        n["unsure"] += len(U); n["unsure_true"] += sum(any(d(f, p) <= 1 for f in U) and not h for p, h in zip(r["people"], hit))
    k = len(R); print(f"cut {t:3.1f} dB: people found {n['found']}/{3*k} ({n['found']/3/k:.2f}), all three {n['all_found']}/{k}, false people {n['false']} ({n['false']/k:.2f} a house), cat called person {n['cat_person']}/{k}, cat seen {n['cat']}/{k} | other marks {n['unsure']/k:.1f} a house, {n['unsure_true']} more people among them | by villa " + " ".join(f"{v} {a/b:.2f}" for v, (a, b) in per.items()))
