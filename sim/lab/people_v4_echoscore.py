"""Pair test, scoring. Simulated. Marks over 6.0 called a person are sorted by the truth: person (within 1 m, one to one), cat, false. For every ordered pair (stronger a, weaker b) the match at the place where b is strongest among the shared places.
Usage: people_v4_echoscore.py n G502               only how many marks of each kind, no match shown
       people_v4_echoscore.py show G501            distributions, only for the villa named
       people_v4_echoscore.py count G502 <limit>   one count with a fixed limit"""
import sys, json, glob, numpy as np, people_v3_decide as DE
cmd, villa = sys.argv[1:3]; R = "results/oneside/around/people/v4/s3/echo"
def load(tag): return [json.loads(l) for f in sorted(glob.glob(f"{R}/{tag}_{villa}_*.jsonl")) for l in open(f)]
def sort(r, gone=()):
    ok = [y for y, (f, i) in enumerate(zip(r["found"], r["info"])) if DE.W[0] + float(np.dot(DE.W[1:], DE.feat(f, dict(i, **r["full"][y]), r["villa"])[1])) >= DE.KCUT and y not in gone]; M = r["found"]; kind = {y: "false" for y in ok}; who = {}; u = set()
    for q, x, y in sorted((np.hypot(p[0] - M[y][0], p[1] - M[y][1]), x, y) for x, p in enumerate(r["people"]) for y in ok):
        if q <= 1 and x not in u and y not in who: u.add(x); who[y] = x; kind[y] = "person"
    for y in ok:
        if kind[y] == "false" and np.hypot(r["cat"][0] - M[y][0], r["cat"][1] - M[y][1]) <= 1: kind[y] = "cat"
    return kind, who
def best(r, b):
    """highest match of mark b with any stronger mark, at b's strongest shared place"""
    out = []; ev = np.maximum(r["info"][b]["ev"], r["info"][b]["own"])
    for p in r["pairs"]:
        if p["b"] != b or r["found"][p["a"]][2] <= r["found"][b][2] or not p["m"]: continue
        i = max(p["m"], key=lambda q: ev[int(q)]); out.append((p["m"][i][0], p["m"][i][1], p["a"], int(i)))
    return max(out) if out else (0., 0., -1, -1)
for tag in ("own", "same"):
    L = load(tag); X = {"person": [], "false": [], "cat": []}
    for r in L:
        kind, who = sort(r)
        for y, k in kind.items():
            m = best(r, y); X[k].append((m[0], m[1], r["floor"], r["draw"], r["found"][y][:3], m[3], round(float(min(np.hypot(p[0] - r["found"][y][0], p[1] - r["found"][y][1]) for p in r["people"])), 1)))
    print(f"{villa} {tag}: {len(L)} floors, people {3 * len(L)}, found {len(X['person'])}, false {len(X['false'])}, cat {len(X['cat'])}")
    if cmd == "n" or not L: continue
    if cmd == "show":
        for k in ("person", "false"):
            v = np.array([x[0] for x in X[k]]); v2 = np.array([x[1] for x in X[k]]); print(f"  {k}: match with a stronger mark, 10/50/90 %", np.quantile(v, [.1, .5, .9]).round(2) if len(v) else "-", "| with its square", np.quantile(v2, [.1, .5, .9]).round(2) if len(v) else "-")
        for x in X["false"]: print("   false", x)
    for l in ((.5, .6, .7, .8, .9) if cmd == "show" else (float(sys.argv[3]),)):          # marks that follow a stronger one are taken out first, then the floor is scored again: a person with two marks keeps the stronger one
        A = B = FA = FB = lost = 0
        for r in L:
            k0, w0 = sort(r); k1, w1 = sort(r, {y for y in k0 if best(r, y)[0] > l}); A += len(w0); B += len(w1); FA += list(k0.values()).count("false"); FB += list(k1.values()).count("false"); lost += len(set(w0.values()) - set(w1.values()))
        print(f"  limit {l}: false marks {FA} -> {FB} ({2 * FA / len(L):.2f} -> {2 * FB / len(L):.2f} per house of two floors), people found {A} -> {B}, lost {lost}")
