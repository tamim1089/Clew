"""Owl: two geometric rules against false people, on saved marks. Simulated inputs. Rule M: of two marks within 1 m keep the stronger. Rule N: a mark within D m of a
mark K times stronger (summed own-pattern power over the places) is not counted as a person. Chosen on G501 echo records; checked on the separate `sum` runs of both
villas (other movement and body strength, same body spots, so not a fresh house). The sealed G502 echo records are not read.
Usage: python sim/lab/people_owl_ghost.py <walls dir>"""
import sys, json, glob, numpy as np
sys.path.insert(0, "sim/lab"); import people_v3_decide as DE
R = "results/oneside/around/people/v4/s3"
def recs(pat):
    for f in sorted(glob.glob(f"{R}/{pat}")):
        for l in open(f): r = json.loads(l); r.pop("pairs", None); yield r
def marks(r):
    ok = [y for y, (m, i) in enumerate(zip(r["found"], r["info"])) if m[2] + r.get("low", 6) > 6.0 - 1e-9 and DE.W[0] + float(np.dot(DE.W[1:], DE.feat(m, dict(i, **r["full"][y]) if "full" in r else i, r["villa"])[1])) >= DE.KCUT]
    return [(r["found"][y][0], r["found"][y][1], sum(r["info"][y]["own"])) for y in ok]
def apply(M, merge=0.0, D=0.0, K=20.0):
    keep = []
    for m in sorted(M, key=lambda m: -m[2]):
        if merge and any(np.hypot(m[0] - q[0], m[1] - q[1]) <= merge for q in keep): continue
        if D and any(q[2] >= K * m[2] and np.hypot(m[0] - q[0], m[1] - q[1]) <= D for q in M): continue
        keep.append(m)
    return keep
def score(r, M):
    d = sorted((np.hypot(p[0] - m[0], p[1] - m[1]), x, y) for x, p in enumerate(r["people"]) for y, m in enumerate(M)); u, w = set(), set()
    for q, x, y in d:
        if q <= 1 and x not in u and y not in w: u.add(x); w.add(y)
    rest = [m for y, m in enumerate(M) if y not in w]; cat = [m for m in rest if np.hypot(m[0] - r["cat"][0], m[1] - r["cat"][1]) <= 1]; return len(u), len(rest) - len(cat), int(bool(cat))
SETS = [("G501 echo (tuning)", "echo/own_G501_*.jsonl"), ("G501 sum run", "sum/people_120_G501_*.jsonl"), ("G502 sum run (not tuned on)", "sum/people_120_G502_*.jsonl")]
RULES = [("none", {}), ("merge 1 m", dict(merge=1.0)), ("near 2.5 m, 20x", dict(D=2.5)), ("merge + near", dict(merge=1.0, D=2.5)), ("merge + near 4 m, 100x", dict(merge=1.0, D=4.0, K=100.0))]
for name, pat in SETS:
    L = list(recs(pat)); print(f"{name}: {len(L)} floors")
    for rn, kw in RULES:
        a = np.array([score(r, apply(marks(r), **kw)) for r in L]).sum(0); print(f"   {rn:24s} people found {a[0]:3d}/{3 * len(L)}  false {a[1]:2d} = {2 * a[1] / len(L):.2f} per house  cat floors {a[2]}")
