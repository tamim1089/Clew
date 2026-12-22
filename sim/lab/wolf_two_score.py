"""Wolf: count the two-person houses under three rules. Simulated. A 'house' is two floors, one run is one floor."""
import json, glob, numpy as np
import sys
R = [json.load(open(f)) for f in sorted(glob.glob(f"docs/debate/agents/wolf/two_{sys.argv[1]}??.json"))]
def kept(r, rule):
    M = r["found"]; ok = []
    for b, m in enumerate(M):
        if rule == "20 times" and any(q[3] >= 20 * m[3] and np.hypot(q[0] - m[0], q[1] - m[1]) <= 2.5 for q in M): continue
        if rule == "rhythm":
            gone = False
            for a in range(len(M)):
                v = r["test"].get(f"{a},{b}")
                if v and v[3] and v[0] > v[1] and 2 * v[2] > 2 * v[3] + 2.33 * np.sqrt(4 * v[3]): gone = True
            if gone: continue
        ok.append(b)
    return ok
def match(r, ok):
    u, w = {}, set()
    for q, x, y in sorted((np.hypot(p[0] - r["found"][y][0], p[1] - r["found"][y][1]), x, y) for x, p in enumerate(r["people"]) for y in ok):
        if q <= 1 and x not in u and y not in w: u[x] = y; w.add(y)
    return u, [y for y in ok if y not in w]
print(f"runs (one floor each) {len(R)}, by distance", {d: sum(r['dist'] == d for r in R) for d in (0.7, 1.5, 2.5)})
base = [match(r, kept(r, "none"))[0] for r in R]
for rule in ("none", "20 times", "rhythm"):
    got = {k: [0, 0] for k in ("standing", "sitting", "lying")}; false = 0; second = lost2 = pairs = 0; bydist = {d: [0, 0, 0] for d in (0.7, 1.5, 2.5)}
    for r, b0 in zip(R, base):
        u, rest = match(r, kept(r, rule)); false += len(rest); bydist[r["dist"]][0] += len(u); bydist[r["dist"]][1] += len(rest); bydist[r["dist"]][2] += 1
        for x, po in enumerate(r["post"]): got[po][1] += 1; got[po][0] += x in u
        if len(b0) == 2: second += 1; lost2 += len(u) < 2
    print(f"{rule:9s} found " + ", ".join(f"{k} {a}/{n}" for k, (a, n) in got.items()) + f" | false {false} = {2 * false / max(len(R), 1):.2f} a house | pairs both found {second}, second person lost {lost2} | by distance (found, false, runs) {bydist}")
