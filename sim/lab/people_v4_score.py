"""Count people_v4_run.py results. Simulated. One mark per person: marks and people are paired one to one within 1.0 m, nearest pair first; every other mark is false. Cat: a mark within 1.0 m of the cat that is left over; it counts only when called a person.
Usage: python people_v4_score.py <files .jsonl>       prints, for each number of places a mark must be heard from, people found, false people per 100 houses, cats called a person per 100 houses"""
import sys, json, numpy as np, people_v3_decide as DE
from collections import defaultdict


def rows(r, need, kind=True, low=2.5, big=1e9):
    """(people found, false people, cat called person) of one house; need = places with evidence over `low` log units."""
    M = []
    for f, i in zip(r["found"], r["info"]):
        if sum(q > low for q in i["ev"]) < need and max(i["ev"]) < big: continue
        if kind:
            x = DE.feat(f, i, r["villa"])[1]
            if DE.W[0] + float(np.dot(DE.W[1:], x)) < DE.KCUT: continue
        M.append(f[:2])
    P = r["people"]; d = sorted((np.hypot(p[0] - m[0], p[1] - m[1]), a, b) for a, p in enumerate(P) for b, m in enumerate(M)); ua, ub = set(), set()
    for q, a, b in d:
        if q <= 1 and a not in ua and b not in ub: ua.add(a); ub.add(b)
    rest = [m for b, m in enumerate(M) if b not in ub]; c = [m for m in rest if np.hypot(m[0] - r["cat"][0], m[1] - r["cat"][1]) <= 1]
    return len(ua), len(rest) - len(c), int(bool(c)), len(P)


if __name__ == "__main__":
    G = defaultdict(list)
    for fn in sys.argv[1:]:
        for l in open(fn): r = json.loads(l); G[r["villa"], r["floor"], r["places"], r["T"]].append(r)
    for k in sorted(G):
        R = G[k]; o = np.array([q for r in R for q in r["own"][:len(r["people"])]]); n = len(R); print(f"{k[0]} floor {k[1]}, {k[2]} places x {k[3]:.0f} s, {n} houses, {len(o)} people. Echo over noise 25 or more from none / at least 1 / 2 / 3 / 5 places:", *[int(((o > 25).sum(1) >= m).sum()) if m else int(((o > 25).sum(1) == 0).sum()) for m in (0, 1, 2, 3, 5)])
        for need in (1, 2, 3, 4, 5):
            a = np.array([rows(r, need) for r in R]).sum(0); b = np.array([rows(r, need, False) for r in R]).sum(0); print(f"   heard from {need}+: found and called person {a[0]}/{a[3]}, false {a[1]}, cat called person {a[2]} | any kind: found {b[0]}, false {b[1]}, cat found {b[2]}")
