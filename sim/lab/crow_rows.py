"""Crow: 'how often' rows answered from saved detector records (G501, G502, old distances, simulated). Usage: python sim/lab/crow_rows.py"""
import sys, glob, json, numpy as np
sys.path.insert(0, "sim/lab"); import people_v3_decide as DE
R = "results/oneside/around/people/v4/s3/"
d = lambda a, b: float(np.hypot(a[0] - b[0], a[1] - b[1]))
def recs(pat):
    for f in sorted(glob.glob(R + pat)):
        for l in open(f): r = json.loads(l); r.pop("pairs", None); yield r
def person(r, y):
    i = dict(r["info"][y], **r["full"][y]) if "full" in r else r["info"][y]
    return DE.W[0] + float(np.dot(DE.W[1:], DE.feat(r["found"][y], i, r["villa"])[1])) >= DE.KCUT
for pat in ("sum/cat_120_*.jsonl", "echo/own_*.jsonl"):
    n = at = called = other = 0; pm = pc = cm = cc = 0; fl = {0: [0, 0, 0], 1: [0, 0, 0]}; tot = {0: [0, 0, 0], 1: [0, 0, 0]}
    for r in recs(pat):
        n += 1; used = set(); ppl = r["people"] if "own" in pat else []
        lim = r.get("low", 6.0); ok = [y for y, m in enumerate(r["found"]) if m[2] + lim > 6.0 - 1e-9]; called_marks = [y for y in ok if person(r, y)]
        for q, x, y in sorted((d(p, r["found"][y]), x, y) for x, p in enumerate(ppl) for y in ok):
            if q <= 1 and y not in used and ("x", x) not in used:
                used |= {y, ("x", x)}; pm += 1; pc += y in called_marks
        rest = [y for y in ok if y not in used]; cat = [y for y in rest if d(r["found"][y], r["cat"]) <= 1]
        at += bool(cat); cm += len(cat); cc += sum(y in called_marks for y in cat); called += any(y in called_marks for y in cat); other += sum(y in called_marks for y in rest if y not in cat)
        if ppl:
            got = set()
            for q, x, y in sorted((d(p, r["found"][y]), x, y) for x, p in enumerate(ppl) for y in called_marks):
                if q <= 1 and x not in got and ("y", y) not in got: got |= {x, ("y", y)}
            for x, post in enumerate(r["post"]):
                k = ("standing", "sitting", "lying").index(post); tot[r["floor"]][k] += 1; fl[r["floor"]][k] += x in got
    print(f"{pat}: {n} floors; cat left a mark on {at}, called a person on {called}; other 'person' marks {other}; cat marks called person {cc} of {cm}" + (f"; people marks called person {pc} of {pm}" if pm else ""))
    if "own" in pat:
        for f in (0, 1): print(f"  {'ground' if f == 0 else 'upstairs'} standing/sitting/lying found", " ".join(f"{a}/{b}" for a, b in zip(fl[f], tot[f])))
